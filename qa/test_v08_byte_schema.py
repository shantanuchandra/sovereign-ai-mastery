"""Standard-library fixture tests; not real Qwen/tokenizer/model validation."""
import json
import random
import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "learning"))
from v08_byte_schema import (ByteSchemaTokenFilter, SchemaState, inspect_prefix,
                             gpt2_byte_alphabet, tokenizer_byte_mapping)


class FakeTensor:
    def __init__(self, ids):
        self.ids = ids
    def tolist(self):
        return self.ids


class ByteSchemaTests(unittest.TestCase):
    def assertComplete(self, raw):
        state = inspect_prefix(raw)
        self.assertIsNotNone(state, raw)
        self.assertTrue(state.complete, raw)
        for i in range(len(raw)):
            prefix = inspect_prefix(raw[:i])
            self.assertIsNotNone(prefix, raw[:i])
            # Completion before trailing whitespace is valid.
            if prefix.complete:
                self.assertFalse(raw[i:].strip())
        return state

    def test_canonical_and_reversed_keys_escaped_keys(self):
        for raw in (b'{"answer":"a","citations":[]}',
                    b' \r\n{"citations":["x"],"answer":"a"} ',
                    br'{"\u0061nswer":"a","citat\u0069ons":["x"]}',
                    b'{"answer":" ","citations":[" "," "]}',
                    br'{"answer":"\u0041\n\t\"\\","citations":["\/"]}'):
            with self.subTest(raw=raw):
                self.assertComplete(raw)

    def test_mixed_split_unicode_and_pending_prefix(self):
        # Distinct synthetic strings; no held-out case/prompt/expected-output data.
        raw = '{"answer":"x٧é🌙","citations":["م٩"]}'.encode()
        self.assertComplete(raw)
        start = b'{"answer":"x'
        for encoded in ("٧".encode(), "é".encode(), "🌙".encode()):
            for j in range(1, len(encoded)):
                s = inspect_prefix(start + encoded[:j])
                self.assertIsNotNone(s)
                self.assertGreater(s.utf8_need, 0)
                self.assertFalse(s.complete)
                self.assertIsNone(inspect_prefix(b'"', s))
        self.assertIsNotNone(inspect_prefix(start + '٧'.encode()))
        # UTF-8 replacement character is valid when its real UTF-8 bytes occur.
        self.assertComplete('{"answer":"�","citations":[]}'.encode())

    def test_bad_utf8_and_json_structures_rejected(self):
        prefix = b'{"answer":"'
        for tail in (b'\x80',b'\xc0\x80',b'\xe0\x80\x80',
                     b'\xed\xa0\x80',b'\xf0\x80\x80\x80',
                     b'\xf4\x90\x80\x80',b'\xf5',b'\x01',b'\t',b'\n'):
            with self.subTest(tail=tail):
                self.assertIsNone(inspect_prefix(prefix + tail))
        for raw in (b'[]', b'{"answer":1,"citations":[]}',
                    b'{"answer":"","citations":[]}',
                    b'{"answer":"x","citations":[""]}',
                    b'{"answer":"x","citations":[1]}',
                    b'{"answer":"x"}', b'{"answer":"x","answer":"y","citations":[]}',
                    b'{"answer":"x","citations":[],"extra":"y"}',
                    b'{"answer":"x","citations":["x",]}',
                    b'{"answer":"x","citations":[]}{',
                    b'{"answer":"x\\q","citations":[]}',
                    b'{"answer":"x\\u00g0","citations":[]}',
                    br'{"\u0062nswer":"x","citations":[]}'):
            with self.subTest(raw=raw):
                state = inspect_prefix(raw)
                self.assertTrue(state is None or not state.complete)

    def test_strict_escaped_surrogate_pair_consistency(self):
        # Scalar pairs are valid JSON Unicode; isolated escaped surrogates
        # must not permit EOS merely because the JSON syntax is balanced.
        for raw in (br'{"answer":"\ud83c\udf33","citations":[]}',
                    br'{"answer":"\uD800\uDC00","citations":["\udbff\udfff"]}',
                    br'{"answer":"\uD7FF","citations":["\ue000"]}'):
            self.assertComplete(raw)
        for raw in (br'{"answer":"\ud800","citations":[]}',
                    br'{"answer":"\ud800x","citations":[]}',
                    br'{"answer":"\ud800\u0041","citations":[]}',
                    br'{"answer":"x","citations":["\udfff"]}',
                    br'{"answer":"\ud800\ud800","citations":[]}'):
            self.assertIsNone(inspect_prefix(raw), raw)
        pending = inspect_prefix(br'{"answer":"\ud800')
        self.assertIsNotNone(pending)
        self.assertFalse(pending.complete)
        self.assertEqual(pending.escape, "surrogate-slash")

    def test_token_trie_matches_individual_prefix_check(self):
        rng = random.Random(20261229)
        pieces = {i: bytes([i]) for i in range(256)}
        # Mixed tokens cross JSON/UTF-8 boundaries; vocabulary trie must match
        # exhaustive individual prefix checks on a deliberately small fixture.
        for i, p in enumerate((b'{"', b'",', b'\xd9\xa7', b'\xa7"', b'"} ',
                              b'[]}', b'citations', b'\\u0061'), 256):
            pieces[i] = p
        for i in range(264, 364):
            pieces[i] = bytes(rng.randrange(256) for _ in range(rng.randrange(1,5)))
        filt = ByteSchemaTokenFilter(pieces, 999)
        raw = '{"answer":"x٧","citations":["é"]}'.encode()
        for i in range(len(raw)+1):
            ids = list(raw[:i])
            state = filt.inspect_tokens(ids)
            expected = {token for token,piece in pieces.items()
                        if inspect_prefix(piece,state) is not None}
            if state.complete:
                expected.add(999)
            self.assertEqual(set(filt.allowed(ids)), expected)
            self.assertEqual(999 in filt.allowed(ids), state.complete)

    def test_delegate_split_bytes_no_early_eos(self):
        pieces = {i: bytes([i]) for i in range(256)}
        f = ByteSchemaTokenFilter(pieces, 999)
        prompt = [1999, 2999]
        delegate = f.create_delegate(prompt)
        text = '{"answer":"a٩","citations":[]}'.encode()
        generated = []
        for token in text:
            allowed = delegate(0, FakeTensor(prompt+generated))
            self.assertIn(token, allowed)
            self.assertNotIn(999, allowed)
            generated.append(token)
        self.assertIn(999, delegate(0, FakeTensor(prompt+generated)))
        self.assertEqual(f.finish(generated+[999]), {"eos":True,"schema_complete":True})
        self.assertEqual(f.finish(generated[:-1]), {"eos":False,"schema_complete":False})
        with self.assertRaisesRegex(ValueError,"before complete"):
            f.finish(generated[:-1]+[999])
        with self.assertRaisesRegex(ValueError,"unexpected special"):
            f.finish(generated+[999,999])
        with self.assertRaisesRegex(ValueError,"unexpected prompt"):
            delegate(0,FakeTensor([0]))
        with self.assertRaisesRegex(ValueError,"unexpected prompt"):
            delegate(1,FakeTensor(prompt))

    def test_dead_end_does_not_fabricate_eos(self):
        f = ByteSchemaTokenFilter({1:b'"'}, 9)
        with self.assertRaisesRegex(ValueError,"dead end"):
            f.allowed([])
        self.assertNotEqual(inspect_prefix(b'{"answer":"x').phase,"done")

    def test_backend_byte_vocab_identity_and_special_exclusion(self):
        inverse = {v:k for k,v in gpt2_byte_alphabet().items()}
        vocab = {inverse[0xD9]:51, inverse[0xA7]:52, "a":53, "special":54}
        config = {"model":{"type":"BPE","vocab":vocab},
                  "decoder":{"type":"ByteLevel"},"added_tokens":[{"id":54}]}
        class Backend:
            def to_str(self):
                return json.dumps(config)
        class Tokenizer:
            is_fast=True
            all_special_ids=[54,1000]
            eos_token_id=1000
            backend_tokenizer=Backend()
        mapping,eos = tokenizer_byte_mapping(Tokenizer())
        self.assertEqual(mapping,{51:b'\xd9',52:b'\xa7',53:b'a'})
        self.assertEqual(eos,1000)
        config["decoder"]["type"]="WordPiece"
        with self.assertRaisesRegex(ValueError,"unsupported tokenizer"):
            tokenizer_byte_mapping(Tokenizer())

    def test_complete_schema_is_not_semantic_score(self):
        # Free answer/citation values, casing, and duplicates remain schema
        # representable. Existing response gate, not the decoder, scores these.
        for s in [{"answer":"UNKNOWN","citations":["not-authorized"]},
                  {"answer":"Unknown","citations":[]},
                  {"answer":" ","citations":[" "," "]}]:
            self.assertComplete(json.dumps(s).encode())

if __name__ == "__main__":
    unittest.main()
