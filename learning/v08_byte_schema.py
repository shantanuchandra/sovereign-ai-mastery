"""Independent format-only byte-prefix constraint for the frozen two-key schema.

No case data, semantic repair, answer/citation enum, source lookup, retry or
postprocessing. A strict suffix-independent UTF-8/JSON state machine drives a
cached vocabulary trie. Only the designated EOS can end a complete object.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from functools import lru_cache
import json

WHITESPACE = b" \t\r\n"
KEYS = (("answer", 1), ("citations", 2))
HEX = b"0123456789abcdefABCDEF"
ESCAPES = b'"\\/bfnrt'


@dataclass(frozen=True, slots=True)
class SchemaState:
    phase: str = "root"
    seen: int = 0
    kind: str = ""
    key: str = ""
    nonempty: bool = False
    escape: str = ""
    hex_prefix: str = ""
    utf8_need: int = 0
    utf8_lo: int = 0x80
    utf8_hi: int = 0xBF

    @property
    def complete(self):
        return self.phase == "done"


def _string(seen, kind):
    return SchemaState("string", seen, kind)


def _key_candidates(state):
    return [(name, bit) for name, bit in KEYS
            if not state.seen & bit and name.startswith(state.key)]


def _key_char(state, char):
    candidate = state.key + char
    if not any(name.startswith(candidate) for name, _ in _key_candidates(state)):
        return None
    return replace(state, key=candidate, escape="", hex_prefix="")


def _utf8_lead(byte):
    if 0xC2 <= byte <= 0xDF:
        return 1, 0x80, 0xBF
    if byte == 0xE0:
        return 2, 0xA0, 0xBF
    if 0xE1 <= byte <= 0xEC or 0xEE <= byte <= 0xEF:
        return 2, 0x80, 0xBF
    if byte == 0xED:
        return 2, 0x80, 0x9F
    if byte == 0xF0:
        return 3, 0x90, 0xBF
    if 0xF1 <= byte <= 0xF3:
        return 3, 0x80, 0xBF
    if byte == 0xF4:
        return 3, 0x80, 0x8F
    return None


@lru_cache(maxsize=65536)
def step(state: SchemaState, byte: int) -> SchemaState | None:
    """Return next valid prefix state or None; never silently consume invalid bytes."""
    phase, seen = state.phase, state.seen
    if phase != "string":
        if byte in WHITESPACE:
            return state
        if phase == "root" and byte == 123:  # {
            return SchemaState("key", seen)
        if phase == "key" and byte == 34 and seen != 3:
            return _string(seen, "key")
        if phase == "colon" and byte == 58:
            return SchemaState("answer" if state.kind == "answer" else "array", seen)
        if phase == "answer" and byte == 34:
            return _string(seen, "answer")
        if phase == "array" and byte == 91:
            return SchemaState("array-first", seen)
        if phase in ("array-first", "array-next"):
            if byte == 34:
                return _string(seen, "citation")
            if phase == "array-first" and byte == 93:
                return SchemaState("object-delim", seen)
        if phase == "array-delim":
            if byte == 44:
                return SchemaState("array-next", seen)
            if byte == 93:
                return SchemaState("object-delim", seen)
        if phase == "object-delim":
            if byte == 125 and seen == 3:  # }
                return SchemaState("done", seen)
            if byte == 44 and seen != 3:
                return SchemaState("key", seen)
        return None

    # Check pending UTF-8 byte sequences independently of JSON syntax. Escape
    # handling occurs only at complete character boundaries.
    if state.utf8_need:
        if not state.utf8_lo <= byte <= state.utf8_hi:
            return None
        need = state.utf8_need - 1
        return replace(state, utf8_need=need, utf8_lo=0x80, utf8_hi=0xBF,
                       nonempty=state.nonempty or need == 0)

    if state.escape == "slash":
        if byte == 117:  # u
            return replace(state, escape="unicode", hex_prefix="")
        if state.kind != "key" and byte in ESCAPES:
            return replace(state, escape="", nonempty=True)
        return None
    if state.escape == "surrogate-slash":
        return replace(state, escape="surrogate-u") if byte == 92 else None
    if state.escape == "surrogate-u":
        return replace(state, escape="surrogate-low", hex_prefix="") if byte == 117 else None
    if state.escape in ("unicode", "surrogate-low"):
        if byte not in HEX:
            return None
        hex_prefix = state.hex_prefix + chr(byte).lower()
        if state.kind == "key":
            # Only two fixed schema keys; their escaped spellings remain legal.
            options = [f"{ord(name[len(state.key)]):04x}"
                       for name, _ in _key_candidates(state) if len(name) > len(state.key)]
            if not any(code.startswith(hex_prefix) for code in options):
                return None
            if len(hex_prefix) == 4:
                return _key_char(state, chr(int(hex_prefix, 16)))
            return replace(state, hex_prefix=hex_prefix)
        # The independent EOS oracle requires Unicode scalar strings: escaped
        # high surrogates must be followed by an escaped low surrogate, and a
        # lone low surrogate cannot begin a scalar. Preserve only the leading
        # surrogate class and escape length, not arbitrary string contents.
        if len(hex_prefix) == 1:
            hex_prefix = "d" if hex_prefix == "d" else "0"
            if state.escape == "surrogate-low" and hex_prefix != "d":
                return None
        elif len(hex_prefix) == 2:
            first, second = hex_prefix
            hex_prefix = ("d8" if first == "d" and second in "89ab" else
                          "dc" if first == "d" and second in "cdef" else "00")
            if (state.escape == "surrogate-low") != (hex_prefix == "dc"):
                return None
        else:
            hex_prefix = hex_prefix[:2] + "0" * (len(hex_prefix) - 2)
        if len(hex_prefix) == 4:
            if state.escape == "unicode" and hex_prefix.startswith("d8"):
                return replace(state, escape="surrogate-slash", hex_prefix="")
            return replace(state, escape="", hex_prefix="", nonempty=True)
        return replace(state, hex_prefix=hex_prefix)

    if byte == 34:
        if state.kind == "key":
            for name, bit in _key_candidates(state):
                if state.key == name:
                    return SchemaState("colon", seen | bit, name)
            return None
        if not state.nonempty:
            return None
        return SchemaState("object-delim" if state.kind == "answer"
                           else "array-delim", seen)
    if byte == 92:
        if state.kind == "key" and not any(len(n) > len(state.key)
                                          for n, _ in _key_candidates(state)):
            return None
        return replace(state, escape="slash")
    if byte < 0x20:
        return None
    if byte < 0x80:
        return (_key_char(state, chr(byte)) if state.kind == "key" else
                replace(state, nonempty=True))
    if state.kind == "key":
        return None
    lead = _utf8_lead(byte)
    if lead is None:
        return None
    need, lo, hi = lead
    return replace(state, utf8_need=need, utf8_lo=lo, utf8_hi=hi)


def inspect_prefix(raw: bytes, state: SchemaState = SchemaState()) -> SchemaState | None:
    """Strictly validate a byte prefix; valid incomplete UTF-8 is not completion."""
    for byte in raw:
        state = step(state, byte)
        if state is None:
            return None
    return state


def gpt2_byte_alphabet():
    """Reversible GPT-2 ByteLevel vocabulary-piece alphabet (not token ID order)."""
    bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    cs = bs[:]
    missing = [x for x in range(256) if x not in bs]
    bs += missing
    cs += list(range(256, 256 + len(missing)))
    return {chr(code): byte for code, byte in zip(cs, bs)}


def tokenizer_byte_mapping(tokenizer):
    """Fail closed unless tokenizer is the pinned ByteLevel BPE shape.

    Build IDs from actual backend model vocabulary (not a guessed ID ordering);
    exclude all added tokens, special IDs and model EOS from regular pieces.
    Artifact manifest/revision integrity must be checked by caller before this.
    """
    if not getattr(tokenizer, "is_fast", False):
        raise ValueError("ByteLevel adapter requires a fast local tokenizer")
    data = json.loads(tokenizer.backend_tokenizer.to_str())
    model, decoder = data.get("model", {}), data.get("decoder", {})
    if model.get("type") != "BPE" or decoder.get("type") != "ByteLevel":
        raise ValueError("unsupported tokenizer model/decoder, no implicit fallback")
    vocab = model.get("vocab")
    all_special = set(tokenizer.all_special_ids)
    added = {item["id"] for item in data.get("added_tokens", [])}
    eos = tokenizer.eos_token_id
    if type(eos) is not int or eos not in all_special:
        raise ValueError("invalid designated tokenizer EOS")
    if not isinstance(vocab, dict) or not vocab:
        raise ValueError("missing BPE vocabulary")
    alphabet = gpt2_byte_alphabet()
    mapping = {}
    ids = set()
    for piece, token in vocab.items():
        if type(token) is not int or token < 0 or token in ids:
            raise ValueError("invalid or duplicate BPE token ID")
        ids.add(token)
        if token in all_special or token in added:
            continue
        try:
            raw = bytes(alphabet[c] for c in piece)
        except KeyError as exc:
            raise ValueError("non-ByteLevel vocabulary piece") from exc
        if not raw:
            raise ValueError("empty regular token")
        mapping[token] = raw
    if eos in mapping:
        raise ValueError("EOS appeared as regular token")
    return mapping, eos


class _Node:
    __slots__ = ("children", "ids")

    def __init__(self):
        self.children = {}
        self.ids = []


class ByteSchemaTokenFilter:
    """Finite state + trie permit exact legal token-byte prefixes.

    Per-grammar-state allowed sets are cached; no per-case vocabulary decoding or
    per-prefix full scan. Cache is bounded and eviction recomputes exact results.
    """

    def __init__(self, token_bytes, eos_token_id, cache_states=32):
        if type(eos_token_id) is not int or eos_token_id < 0 or eos_token_id in token_bytes:
            raise ValueError("EOS cannot be a regular token")
        if not token_bytes or type(cache_states) is not int or cache_states < 1:
            raise ValueError("missing vocabulary or invalid cache size")
        self.eos = eos_token_id
        self.token_bytes = dict(token_bytes)
        self.root = _Node()
        for token, piece in self.token_bytes.items():
            if type(token) is not int or token < 0 or not isinstance(piece, bytes) or not piece:
                raise ValueError("invalid regular token")
            node = self.root
            for byte in piece:
                child = node.children.get(byte)
                if child is None:
                    child = node.children[byte] = _Node()
                node = child
            node.ids.append(token)
        self._cached = lru_cache(maxsize=cache_states)(self._enumerate)

    @classmethod
    def from_tokenizer(cls, tokenizer):
        return cls(*tokenizer_byte_mapping(tokenizer))

    def inspect_tokens(self, tokens):
        state = SchemaState()
        for token in tokens:
            raw = self.token_bytes.get(token)
            if raw is None:
                raise ValueError("unexpected special/unknown token in generated prefix")
            state = inspect_prefix(raw, state)
            if state is None:
                raise ValueError("generated prefix violates strict byte schema")
        return state

    def _enumerate(self, state):
        allowed = []
        stack = [(self.root, state)]
        while stack:
            node, current = stack.pop()
            allowed.extend(node.ids)
            for byte, child in node.children.items():
                advanced = step(current, byte)
                if advanced is not None:
                    stack.append((child, advanced))
        if state.complete:
            allowed.append(self.eos)
        if not allowed:
            # Never substitute EOS or reset parser state on a dead-end.
            raise ValueError("byte-schema decoder reached dead end; EOS not fabricated")
        return tuple(allowed)

    def allowed(self, tokens):
        return list(self._cached(self.inspect_tokens(tokens)))

    def create_delegate(self, prompt_ids):
        prompt = list(prompt_ids)

        def delegate(batch_id, sent):
            ids = sent.tolist()
            if batch_id != 0 or ids[:len(prompt)] != prompt:
                raise ValueError("unexpected prompt or batch identity")
            return self.allowed(ids[len(prompt):])

        return delegate

    def finish(self, generated_ids):
        """Integrity diagnostic only; preserve raw decode/score outside adapter.

        Budget exhaustion may leave an incomplete valid prefix. EOS must never
        occur inside an incomplete prefix, nor may another special token occur.
        """
        ids = list(generated_ids)
        stopped = bool(ids) and ids[-1] == self.eos
        prefix = ids[:-1] if stopped else ids
        state = self.inspect_tokens(prefix)
        if stopped and not state.complete:
            raise ValueError("decoder produced EOS before complete byte schema")
        return {"eos": stopped, "schema_complete": state.complete}
