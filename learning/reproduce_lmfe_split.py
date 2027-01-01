"""Synthetic residual split-byte failure; run with pinned LMFE 0.11.3 wheel.

No evaluation case, actual Qwen tokenizer, model, network, or answer key.
The fake vocab has single-byte pieces: decoded root alphabet omits a Unicode
character that is valid only after joining two UTF-8 byte tokens.
"""
from copy import deepcopy
from importlib.metadata import version

from lmformatenforcer.characterlevelparser import CharacterLevelParserConfig
from lmformatenforcer.jsonschemaparser import JsonSchemaParser
from lmformatenforcer.tokenenforcer import TokenEnforcer, TokenEnforcerTokenizerData
from v08_byte_schema import ByteSchemaTokenFilter
from run_v08_format_comparison import GRAMMAR


def demonstrate():
    # This is an unrelated Arabic-Indic seven, preceded by ASCII "x".
    pieces = {i: bytes([i]) for i in range(256)}
    eos = 256
    raw = '{"answer":"x٧","citations":[]}'.encode("utf-8")
    boundary = len(b'{"answer":"x') + len("٧".encode("utf-8"))

    def decode(ids):
        return b"".join(pieces[i] for i in ids if i != eos).decode("utf-8", errors="replace")

    # Mirrors LMFE transformers integration: individual vocabulary tokens are
    # decoded with leading anchor, decoder strips provisional trailing U+FFFD.
    tokens = [(i, decode([48, i])[1:], False) for i in pieces]
    data = TokenEnforcerTokenizerData(tokens, lambda ids: decode(ids).rstrip("�"),
                                      eos, False, eos + 1)
    parser = JsonSchemaParser(deepcopy(GRAMMAR),
                              config=CharacterLevelParserConfig(alphabet=data.tokenizer_alphabet))
    old = TokenEnforcer(data, parser)
    assert "٧" not in data.tokenizer_alphabet
    sent = [eos]  # fake prompt; interpreter only constrains generated suffix
    for token in raw[:boundary]:
        allowed = old.get_allowed_tokens(sent).allowed_tokens
        assert token in allowed, f"synthetic path rejected too early: {token}"
        sent.append(token)
    collapsed = old.get_allowed_tokens(sent).allowed_tokens
    assert eos in collapsed and ord('"') not in collapsed
    print("LMFE split-byte fixture: incomplete JSON permits EOS; quote rejected")

    fixed = ByteSchemaTokenFilter(pieces, eos)
    sent = []
    for token in raw:
        allowed = fixed.allowed(sent)
        assert token in allowed and eos not in allowed
        sent.append(token)
    assert eos in fixed.allowed(sent)
    assert fixed.finish(sent + [eos])["schema_complete"]
    print("Independent byte-schema fixture: EOS only after complete JSON; PASS")


if __name__ == "__main__":
    assert version("lm-format-enforcer") == "0.11.3"
    demonstrate()
