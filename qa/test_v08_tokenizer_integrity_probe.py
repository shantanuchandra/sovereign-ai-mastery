"""Stand-alone synthetic integrity tests; no model inference."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "learning"))
import v08_tokenizer_integrity_probe as p
import v08_run as runner
from test_v08_unicode_eos_oracle import eos_allowed
from v08_byte_schema import inspect_prefix

class CharTokenizer:
    eos_token_id = 0
    all_special_ids = [0]
    def decode(self, ids, **kwargs):
        return "".join(chr(x) for x in ids if x)
    def convert_ids_to_tokens(self, token):
        return chr(token) if token else "<EOS>"

class PathControl:
    def __init__(self, path, *, inject_early=False, accept_end=True, reject_at=None, error_at=None):
        self.path = path
        self.inject = inject_early
        self.accept_end = accept_end
        self.reject_at = reject_at
        self.error_at = error_at
        self.calls = 0
        self.finished = False
    def callback(self, batch, sent):
        i = self.calls
        self.calls += 1
        if i == self.error_at:
            raise RuntimeError("synthetic callback defect")
        if i == self.reject_at or (i == len(self.path)-1 and not self.accept_end):
            return [ord("x")]
        allowed = [self.path[i]]
        if self.inject and i == 0:
            allowed.append(0)
        return allowed
    def finish(self, ids):
        self.finished = True

class ProbeTests(unittest.TestCase):
    def test_schema_complete_matches_grammar_not_stricter_raw_acceptance(self):
        for name, raw in p.VALID:
            self.assertTrue(p.schema_complete(raw), name)
        for name, raw in p.INVALID:
            self.assertFalse(p.schema_complete(raw), name)
        for raw in ('{"answer":" ","citations":[]}', '{"answer":"x","citations":["a","a"]}'):
            with self.assertRaises(ValueError):
                runner.parse_response(raw)
            self.assertTrue(p.schema_complete(raw))
        self.assertTrue(p.schema_complete(' {"citations":[],"answer":"sample"} '))
        self.assertFalse(p.schema_complete('{"answer":"sample","citations":[]} x'))

    def test_exact_byte_completion_agrees_with_independent_oracle(self):
        for name, raw in p.VALID + p.INVALID:
            encoded = raw.encode("utf-8")
            for i in range(len(encoded) + 1):
                prefix = encoded[:i]
                oracle = eos_allowed(prefix)
                state = inspect_prefix(prefix)
                with self.subTest(name=name, boundary=i):
                    self.assertEqual(p.schema_complete(prefix), oracle)
                    self.assertEqual(bool(state and state.complete), oracle)
        for raw in (b'{"answer":"\xff","citations":[]}',
                    b'{"answer":"\xd9","citations":[]}'):
            self.assertFalse(p.schema_complete(raw))
            self.assertFalse(eos_allowed(raw))

    def test_byte_alphabet_bijective_and_critical_bytes(self):
        table = p.byte_alphabet()
        self.assertEqual(set(table), set(range(256)))
        self.assertEqual(len(set(table.values())), 256)
        self.assertEqual(table[0xD9], "Ù")
        self.assertEqual(table[0xA3], "£")
        self.assertEqual(table[0x20], "Ġ")
        self.assertEqual(table[0x0A], "Ċ")

    def test_byte_tokens_confirm_actual_piece_identity(self):
        table = p.byte_alphabet()
        reverse = {ch: num for num, ch in table.items()}
        class Tokenizer:
            all_special_ids = []
            def convert_tokens_to_ids(self, ch): return 1000 + reverse[ch]
            def convert_ids_to_tokens(self, i): return table[i-1000]
        self.assertEqual(p.byte_token_ids(Tokenizer(), "٣"), [1000+0xD9, 1000+0xA3])
        tok = Tokenizer()
        tok.all_special_ids = [1000+0xD9]
        with self.assertRaises(ValueError):
            p.byte_token_ids(tok, "٣")

    def test_path_trace_success_and_early_eos_detection(self):
        raw = '{"answer":"x","citations":[]}'
        ids = list(map(ord,raw))
        for early in (False, True):
            c = PathControl(ids+[0], inject_early=early)
            res = p.trace_path(CharTokenizer(), lambda _: c, lambda x:x,
                               "fixture",raw,ids,True,[0],[])
            self.assertTrue(res["accepted"])
            self.assertEqual(res["passed"], not early)
            self.assertEqual(res["early_eos_prefixes"], int(early))
            self.assertTrue(c.finished)

    def test_path_trace_completion_uses_bytes_not_display_decode(self):
        raw = '{"answer":"x","citations":[]}'
        ids = list(map(ord,raw))
        byte_mapping = {token:bytes([token]) for token in ids}
        byte_mapping[ord("x")] = b"\xff"
        c = PathControl(ids+[0])
        res = p.trace_path(CharTokenizer(), lambda _: c, lambda x:x,
                           "invalid-byte", raw, ids, False, [0], [],
                           byte_mapping=byte_mapping)
        self.assertTrue(res["accepted"])  # test delegate, not a valid decoder
        self.assertFalse(res["passed"])
        self.assertEqual(res["early_eos_prefixes"], 1)
        self.assertFalse(res["steps"][-1]["prefix_complete"])
        self.assertIsNotNone(res["steps"][-1]["prefix_byte_sha256"])

    def test_non_designated_configured_stop_rejected_even_at_complete_prefix(self):
        raw = '{"answer":"x","citations":[]}'
        ids = list(map(ord,raw))
        alternate = 1000
        class AlternateControl(PathControl):
            def callback(self, batch, sent):
                allowed = super().callback(batch, sent)
                if self.calls == len(self.path):
                    allowed.append(alternate)
                return allowed
        c = AlternateControl(ids+[0])
        res = p.trace_path(CharTokenizer(), lambda _: c, lambda x:x,
                           "alternate-stop", raw, ids, True, [0,alternate], [])
        self.assertTrue(res["accepted"])
        self.assertFalse(res["passed"])
        self.assertEqual(res["early_eos_prefixes"], 0)
        self.assertEqual(res["non_designated_eos_prefixes"], 1)
        self.assertEqual(res["steps"][-1]["non_designated_eos_allowed"], [alternate])

    def test_rejection_vs_callback_error(self):
        raw = '{"answer":"x"'
        ids = list(map(ord,raw))
        c = PathControl(ids+[0], accept_end=False)
        res = p.trace_path(CharTokenizer(),lambda _:c,lambda x:x,"negative",raw,ids,False,[0],[])
        self.assertTrue(res["passed"])
        self.assertFalse(res["accepted"])
        c = PathControl(ids+[0], error_at=2)
        res = p.trace_path(CharTokenizer(),lambda _:c,lambda x:x,"negative",raw,ids,False,[0],[])
        self.assertFalse(res["passed"])
        self.assertIn("RuntimeError",res["error"])

    def test_plan_selection_does_not_read_case_inventory(self):
        with patch.object(p.v3, "validate_preregistration", side_effect=AssertionError("read cases")):
            self.assertEqual(p.pinned_spec()["common_plan"]["revision"],
                "7ae557604adf67be50417f59c2c2f167def9a775")

    def test_configured_stops_must_include_designated_eos(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config.json").write_text(json.dumps({"eos_token_id": 2}))
            (root / "generation_config.json").write_text(json.dumps({"eos_token_id": [0,3]}))
            self.assertEqual(p.configured_eos_ids(root, CharTokenizer()), [0,2,3])
            (root / "generation_config.json").write_text(json.dumps({"eos_token_id": [2,3]}))
            with self.assertRaisesRegex(ValueError, "designated tokenizer EOS absent"):
                p.configured_eos_ids(root, CharTokenizer())

    def test_byte_control_retains_trace_and_checks_raw_parity(self):
        from v08_byte_schema import ByteSchemaTokenFilter
        raw = '{"answer":"sample","citations":[]}'
        ids = list(map(ord,raw))
        adapter = ByteSchemaTokenFilter({i:bytes([i]) for i in range(1,128)}, 0)
        def run(tok):
            control = p.ByteControl([], tok, adapter)
            generated = []
            class Tensor:
                def __init__(self, items): self.items = items
                def tolist(self): return self.items
            for token in ids + [0]:
                self.assertIn(token, control.callback(0, Tensor(generated)))
                generated.append(token)
            return control.finish(generated)
        result = run(CharTokenizer())
        self.assertEqual(set(result), {"callback_calls", "allowed_set_sizes", "allowed_set_hashes"})
        self.assertEqual(result["callback_calls"], len(ids)+1)
        class DriftTokenizer(CharTokenizer):
            def decode(self, ids, **kw):
                return super().decode(ids, **kw) + " drift"
        with self.assertRaisesRegex(ValueError,"raw decode disagree"):
            run(DriftTokenizer())

if __name__ == "__main__":
    unittest.main()
