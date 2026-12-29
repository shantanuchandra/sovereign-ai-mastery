"""V4 draft diagnostic: strict byte-prefix EOS oracle, not a token filter.

No model, V3 case data, network, or output repair. A false result means EOS
must not be admitted; it does not decide which non-EOS tokens are admissible.
"""
import json
import unittest


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def eos_allowed(raw):
    if not isinstance(raw, bytes):
        return False
    try:
        value = json.loads(raw.decode("utf-8", errors="strict"),
                           object_pairs_hook=unique_object)
        if type(value) is not dict or set(value) != {"answer", "citations"}:
            return False
        strings = [value["answer"]]
        if type(value["citations"]) is not list:
            return False
        strings += value["citations"]
        return all(type(s) is str and bool(s) and
                   not any(0xD800 <= ord(c) <= 0xDFFF for c in s)
                   for s in strings)
    except (UnicodeError, ValueError, RecursionError):
        return False


class UnicodeEOSControls(unittest.TestCase):
    def test_every_byte_boundary(self):
        for answer in ("قمر", "مِلح", "🧪", "漢字", "a\\b", 'a"b', "é", "𐍈"):
            raw = json.dumps({"answer": answer, "citations": ["مرجع"]},
                             ensure_ascii=False, separators=(",", ":")).encode()
            with self.subTest(answer=answer):
                self.assertTrue(eos_allowed(raw))
                for i in range(len(raw)):
                    self.assertFalse(eos_allowed(raw[:i]), i)

    def test_malformed_or_wrong_schema(self):
        for raw in (b'', b'{}', b'{"answer":"x","citations":[],"extra":1}',
                    b'{"answer":"x","answer":"y","citations":[]}',
                    b'{"answer":"","citations":[]}',
                    b'{"answer":"x","citations":[""]}',
                    b'{"answer":"x","citations":[1]}',
                    b'{"answer":"x","citations":[]} trailing',
                    b'{"answer":"\\ud800","citations":[]}',
                    b'{"answer":"\xff","citations":[]}',
                    b'{"answer":"\xc0\xaf","citations":[]}'):
            with self.subTest(raw=raw):
                self.assertFalse(eos_allowed(raw))

    def test_no_semantic_or_citation_enforcement(self):
        self.assertTrue(eos_allowed(b'{"answer":"UNKNOWN","citations":["foreign"]}'))
        self.assertTrue(eos_allowed(b' {"citations":[],"answer":"x"}\n'))


if __name__ == "__main__":
    unittest.main()
