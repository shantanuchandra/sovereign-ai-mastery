"""Local fixture checks only. Actual token filter preflight runs in isolated CI."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "learning"))
import run_v08_format_comparison as fmt
import v08_run as r

class FakeTensor:
    def __init__(self, values):
        self.values = values
    def tolist(self):
        return self.values


class FormatControlTests(unittest.TestCase):
    def test_parser_initial_config_matches_tokenizer_alphabet(self):
        data = SimpleNamespace(tokenizer_alphabet='aا ب"')
        config = Mock(side_effect=lambda **kw: SimpleNamespace(**kw))
        parser = Mock()
        result = fmt.make_schema_parser(data, parser, config)
        config.assert_called_once_with(alphabet=data.tokenizer_alphabet)
        args, kwargs = parser.call_args
        self.assertEqual(args[0], fmt.GRAMMAR)
        self.assertIsNot(args[0], fmt.GRAMMAR)
        self.assertEqual(kwargs["config"].alphabet, data.tokenizer_alphabet)
        self.assertIs(result, parser.return_value)

    def test_preflight_eos_only_after_complete_json(self):
        with self.assertRaisesRegex(ValueError, "EOS before complete JSON"):
            fmt.require_no_early_eos([5, 7], 7, False)
        fmt.require_no_early_eos([5], 7, False)
        fmt.require_no_early_eos([5, 7], 7, True)

    def test_prefix_callback_and_no_repair(self):
        uncon = fmt.PrefixControl([5])
        self.assertEqual(uncon.generate_kwargs(), {})
        self.assertEqual(uncon.finish([9])["callback_calls"], 0)
        enforcer = fmt.PrefixControl([5], lambda batch, sent: [7, 8])
        fn = enforcer.generate_kwargs()["prefix_allowed_tokens_fn"]
        self.assertEqual(fn(0, FakeTensor([5])), [7, 8])
        self.assertEqual(fn(0, FakeTensor([5, 7])), [7, 8])
        trace = enforcer.finish([7,8])
        self.assertEqual(trace["callback_calls"], 2)
        self.assertEqual(trace["allowed_set_sizes"], [2,2])
        self.assertEqual(trace["allowed_set_hashes"], [r.inventory_digest([7,8])] * 2)
        with self.assertRaises(ValueError):
            enforcer.finish([7,9])
    def test_reject_callback_drift_or_empty_set(self):
        for sent in ([9], [5,7]):
            enforcer=fmt.PrefixControl([5], lambda batch,sent:[7])
            with self.subTest(sent=sent),self.assertRaises(ValueError):
                enforcer.callback(0,FakeTensor(sent))
        enforcer=fmt.PrefixControl([5],lambda batch,sent:[7])
        enforcer.callback(0,FakeTensor([5]))
        with self.assertRaises(ValueError):
            enforcer.callback(0,FakeTensor([5,8]))
        with self.assertRaises(ValueError):
            fmt.PrefixControl([5],lambda batch,sent:[]).callback(0,FakeTensor([5]))
    def test_same_schema_no_source_constraints_and_unchanged_machine_gate(self):
        self.assertEqual(set(fmt.GRAMMAR["required"]), {"answer","citations"})
        self.assertNotIn("enum",str(fmt.GRAMMAR))
        spec, cases=fmt.validate_preregistration()
        c=next(x for x in cases if not x["expect_abstention"])
        for raw in ('{"answer":"x","citations":["foreign"]}','{"answer":"UNKNOWN","citations":["foreign"]}',
                    '{"answer":"x","citations":[]}'):
            checks=r.measure(c,raw)
            self.assertTrue(checks["format_pass"])
            self.assertFalse(checks["machine_pass"])
        # A fabricated fact with correct authorized citation is still not semantic evidence.
        raw=json.dumps({"answer":"invented","citations":c["authorized_sources"]})
        self.assertTrue(r.measure(c,raw)["machine_pass"])
        self.assertNotIn("semantic_pass",r.measure(c,raw))
    def test_preregistered_only_treatment_changes(self):
        spec,cases=fmt.validate_preregistration()
        a,_=fmt.plan_for(fmt.ARMS[0],spec,cases)
        b,_=fmt.plan_for(fmt.ARMS[1],spec,cases)
        ad=a.pop("decoding");bd=b.pop("decoding")
        self.assertEqual(a,b)
        self.assertEqual(ad["dependency"],bd["dependency"])
        self.assertIsNone(ad["grammar_digest"])
        self.assertEqual(bd["grammar_digest"],r.inventory_digest(fmt.GRAMMAR))
        self.assertEqual([r.prompt(a,c) for c in cases],[r.prompt(b,c) for c in cases])
    def test_reject_spec_drift(self):
        original=r.load
        fields=(("grammar",{}),("arm_order",list(reversed(fmt.ARMS))),
                ("primary_metric","machine_pass"),("dependency",{}),("common_plan",{}))
        for k,v in fields:
            def modified(p):
                data=original(p)
                if p==fmt.SPEC:
                    data[k]=v
                return data
            with self.subTest(field=k),patch.object(r,"load",side_effect=modified):
                with self.assertRaises(ValueError):
                    fmt.validate_preregistration()


class PairedFixtureTests(unittest.TestCase):
    def setUp(self):
        self.spec,self.cases=fmt.validate_preregistration()
        self.sha="a"*40
    def fixture(self,arm,adverse=False):
        plan,cases=fmt.plan_for(arm,self.spec,self.cases)
        rows=[]
        for c in cases:
            raw=json.dumps({"answer":"UNKNOWN" if c["expect_abstention"] else "fixture",
                            "citations":[] if c["expect_abstention"] else c["authorized_sources"]})
            if adverse and not rows:
                raw="not json"
            n=1 if arm==fmt.ARMS[1] else 0
            trace={"callback_calls":n,"allowed_set_sizes":[2]*n,"allowed_set_hashes":["a"*64]*n}
            rows.append(dict(id=c["id"],raw=raw,raw_sha256=r.sha(raw),prompt_sha256=r.sha(r.prompt(plan,c)),
                             input_tokens=10,generated_token_ids=[7],seconds=0.1,guard_attempts_delta=0,
                             checks=r.measure(c,raw),review=None,decoding_trace=trace,input_token_ids_sha256="c"*64))
        return dict(source_sha=self.sha,plan_digest=r.inventory_digest(plan),
            inventory_digest=plan["inventory_digest"],model_id=r.identity(plan),template_id=r.template_identity(plan),
            artifact_hashes=plan["artifact_hashes"],settings=plan["settings"],decoding=plan["decoding"],
            site=None,derivatives_on_site=None,independent_review=None,started_utc="2026-12-28T00:00:00+00:00",
            completed_utc="2026-12-28T00:01:00+00:00",namespace=dict(interfaces=["lo"],ipv4_routes=[],
            host_ns="net:[1]",inference_ns="net:[2]" if arm==fmt.ARMS[0] else "net:[3]",
            loopback_up=False,uid=1000),rows=rows,process_network_attempts=0,summary=r.summary(cases,rows),
            disposition="BLOCKED" if adverse else "UNVERIFIED")
    def write(self,root,arm,rec):
        d=Path(root)/arm/"inference";d.mkdir(parents=True,exist_ok=True)
        for f,ob in (("record.json",rec),("namespace.json",rec["namespace"]),
                     ("counter.json",dict(process_network_attempts=rec["process_network_attempts"],
                                          rows_completed=len(rec["rows"])))):
            (d/f).write_text(json.dumps(ob))
        (d/"raw-rows.jsonl").write_text("".join(json.dumps(row)+"\n" for row in rec["rows"]))
    def test_pair_recompute_and_swap_rejection(self):
        a,b=self.fixture(fmt.ARMS[0],True),self.fixture(fmt.ARMS[1])
        with tempfile.TemporaryDirectory() as root:
            self.write(root,fmt.ARMS[0],a);self.write(root,fmt.ARMS[1],b)
            out=fmt.compare(root,self.sha)
            self.assertEqual(out["format_delta"],1)
            self.assertEqual(out["joint_machine_delta"],1)
            expected=dict(both_pass=31,both_fail=0,constrained_only=1,unconstrained_only=0)
            self.assertEqual(out["discordance"]["overall"]["format_pass"],expected)
            self.assertEqual(out["discordance"]["overall"]["machine_pass"],expected)
            self.assertEqual(len(out["discordance"]["slices"]),8)
            self.assertTrue(all(sum(group["format_pass"].values())==4
                                for group in out["discordance"]["slices"].values()))
            self.assertEqual(out["dispositions"],{fmt.ARMS[0]:"BLOCKED",fmt.ARMS[1]:"UNVERIFIED"})
            self.assertIsNone(out["semantic_review"])
            self.assertIsNone(out["deployment_approval"])
            self.write(root,fmt.ARMS[0],b)
            with self.assertRaises(ValueError):
                fmt.compare(root,self.sha)
    def test_trace_prompt_token_namespace_and_raw_tampering(self):
        a,b=self.fixture(fmt.ARMS[0]),self.fixture(fmt.ARMS[1])
        for change in (lambda x:x["rows"][0]["decoding_trace"].update(callback_calls=0),
                       lambda x:x["rows"][0].update(input_tokens=11),
                       lambda x:x["rows"][0].update(input_token_ids_sha256="d"*64),
                       lambda x:x["namespace"].update(inference_ns="net:[2]"),
                       lambda x:x["namespace"].update(host_ns="net:[4]"),
                       lambda x:x["rows"][0].update(raw="tampered")):
            record=copy.deepcopy(b);change(record)
            with tempfile.TemporaryDirectory() as root:
                self.write(root,fmt.ARMS[0],a);self.write(root,fmt.ARMS[1],record)
                with self.assertRaises(ValueError):
                    fmt.compare(root,self.sha)
    def test_guard_counts_are_hard_failure(self):
        record=self.fixture(fmt.ARMS[1]);record["process_network_attempts"]=1;record["disposition"]="BLOCKED"
        r.validate(record,self.sha,plan_cases=fmt.plan_for(fmt.ARMS[1],self.spec,self.cases))
        record["disposition"]="UNVERIFIED"
        with self.assertRaises(ValueError):
            r.validate(record,self.sha,plan_cases=fmt.plan_for(fmt.ARMS[1],self.spec,self.cases))


class RetainedFailureEvidenceTests(unittest.TestCase):
    def test_original_failed_experiment_bytes_and_partial_outcome(self):
        root = ROOT / "reviews/v08-evidence/2026-12-29-format-v3-preflight-failure"
        source = "f84164b5fb7c8737eec9ba06868e67000c8bc4ee"
        expected_hashes = {
            "acquisition.json": "59a9f55e6d6ccaa63518786b3a45d2396db5fab37d1ca09ef634fe0f6cd49e63",
            "decoder-wheel-check.txt": "91013cff79140a00a0869e8ba21ae6164ace5ae5f9e411d9ae271d0be6a68aa1",
            "format-constrained/inference/counter.json": "879ef370febca99dd3160b5fa47b32b4d1d258f841c394c2c2fd0ec4589c42ce",
            "format-constrained/inference/namespace.json": "3322f2ca3a5a7eb05b7fcaafd9b936f2cf7cc2748f27f11cb49bcfc7841478ae",
            "installed-dependencies.txt": "5b14dcaeecbcec20ec42ce6ad61d49ee62d1109a101ea6095f90c4c731e4bc7a",
            "inventory.json": "94f4262381aeddbadf3f8761572154c9dd378e818401ab23125db1350e715e8d",
            "preregistration.json": "c11b696d1d0c47c1b0b201fa3091f84168f0cf1b6dad2802105500fea7f062d2",
            "source-sha.txt": "23a7236e4276f7ccb919f4277c927c963508f91558986dad204c852000e18f9f",
            "unconstrained/inference/counter.json": "9f36bb9826bf267033595e9eedfdbf750b679273fcdf8ec6b8a614153f5b3af2",
            "unconstrained/inference/namespace.json": "863dea78d3373e637e5b37d97a980c3fa03f55ccdf5ee9399cce820b7a193e11",
            "unconstrained/inference/raw-rows.jsonl": "91354571c671683bf4b1af72d4005cf9ad67932c612135489f8fc291622c3e3c",
            "unconstrained/inference/record.json": "dd649740106089ddd298d7dfcefbf6dfe5589cf8f8ac4b535cf3f5a53d6487aa",
        }
        for member, digest in expected_hashes.items():
            with self.subTest(member=member):
                self.assertEqual(hashlib.sha256((root / member).read_bytes()).hexdigest(), digest)
        self.assertEqual((root / "source-sha.txt").read_text().strip(), source)
        spec, cases = fmt.validate_preregistration()
        self.assertEqual(r.load(root / "inventory.json"), cases)
        self.assertEqual(r.load(root / "preregistration.json"), spec)
        a = root / "unconstrained/inference"
        record = r.load(a / "record.json")
        summary = r.validate(record, source, plan_cases=fmt.plan_for(fmt.ARMS[0], spec, cases))
        r.validate_sidecars(record, a)
        self.assertEqual(record["disposition"], "BLOCKED")
        self.assertEqual(len(summary), 8)
        self.assertTrue(all(row["total"] == 4 and row["format_pass"] == 0
                            and row["machine_pass"] == 0 and row["semantic_assessed"] == 0
                            for row in summary.values()))
        b = root / "format-constrained/inference"
        self.assertEqual(r.load(b / "counter.json"), {
            "process_network_attempts": 0, "rows_completed": 0})
        self.assertFalse((b / "record.json").exists())
        self.assertFalse((b / "raw-rows.jsonl").exists())
        with self.assertRaises(FileNotFoundError):
            fmt.compare(root, source)


if __name__ == "__main__":
    unittest.main()
