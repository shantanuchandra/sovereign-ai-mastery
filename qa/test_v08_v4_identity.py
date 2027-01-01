"""Synthetic identity fixtures; no model loading or held-out generation."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"learning"))
import v08_v4_identity as ident
from v08_evidence_gate import inventory_digest

class Tokenizer:
    eos_token_id=90
    all_special_ids=[90,91,92]

class Tests(unittest.TestCase):
    def test_real_frozen_plan(self):
        spec,cases=ident.load_frozen()
        self.assertEqual(len(cases),32)
        self.assertEqual(spec["arms"],list(ident.ARMS))

    def test_frozen_bytes_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name in (ident.SPEC,ident.INVENTORY):
                p=root/name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes((ident.ROOT/name).read_bytes())
            (root/ident.INVENTORY).write_bytes((root/ident.INVENTORY).read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError,"byte identity"):
                ident.load_frozen(root)

    def test_resolved_config_preserves_defaults_and_overrides_only_shared_fields(self):
        config={"eos_token_id":[90,91], "do_sample":True,"temperature":0.7,"top_k":20,
                "num_beams":1,"num_return_sequences":1}
        before=deepcopy(config)
        actual=ident.resolved_generation(config,90,[90,91],{"max_new_tokens":96,"do_sample":False})
        self.assertEqual(config,before)
        self.assertEqual(actual["temperature"],0.7)
        self.assertFalse(actual["do_sample"])
        self.assertEqual(actual["max_new_tokens"],96)
        self.assertEqual(actual["pad_token_id"],90)

    def test_generation_modifier_rejections(self):
        for key,value in (("forced_eos_token_id",90),("stop_strings",["stop"]),("num_beams",2),
                          ("min_new_tokens",3),("no_repeat_ngram_size",3),
                          ("repetition_penalty",1.2),("token_healing",True)):
            with self.subTest(key=key),self.assertRaises(ValueError):
                ident.resolved_generation({"eos_token_id":[90,91],key:value},90,[90,91],
                                          {"max_new_tokens":96,"do_sample":False})

    def test_pinned_non_neutral_penalty_preserved_and_drift_rejected(self):
        settings={"max_new_tokens":96,"do_sample":False}
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            path=root/"generation_config.json"
            path.write_text(json.dumps({"repetition_penalty":1.05}))
            common={"artifact_hashes":{"generation_config.json":hashlib.sha256(path.read_bytes()).hexdigest()}}
            pinned=ident.pinned_repetition_penalty(root,common)
            self.assertEqual(pinned,1.05)
            result=ident.resolved_generation({"eos_token_id":[90,91],"repetition_penalty":1.05},
                                             90,[90,91],settings,pinned_penalty=pinned)
            self.assertEqual(result["repetition_penalty"],1.05)
            for drift in (None,True,1.0,1.2,float("nan"),float("inf")):
                with self.subTest(drift=drift),self.assertRaises(ValueError):
                    ident.resolved_generation({"eos_token_id":[90,91],"repetition_penalty":drift},
                                              90,[90,91],settings,pinned_penalty=pinned)
            path.write_text(json.dumps({"repetition_penalty":1.2}))
            with self.assertRaisesRegex(ValueError,"bytes differ"):
                ident.pinned_repetition_penalty(root,common)

    def test_config_invalid_eos(self):
        for eos in ([91],[90,90],[90,99],True,None):
            with self.subTest(eos=eos),self.assertRaises(ValueError):
                ident.resolved_generation({"eos_token_id":eos},90,[90,91],
                                          {"max_new_tokens":96,"do_sample":False})

    def test_manifest_hash_and_extra_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            p=root/"weights"
            p.write_bytes(b"synthetic")
            common={"model":"test","revision":"test","artifact_hashes":{"weights":hashlib.sha256(b"synthetic").hexdigest()}}
            manifest={"model":"test","revision":"test","files":common["artifact_hashes"],
                      "license_declaration":"fixture declaration","license_url":"fixture URL"}
            (root/"manifest.json").write_text(json.dumps(manifest))
            self.assertEqual(ident.model_binding(root,common),manifest)
            p.write_bytes(b"changed")
            with self.assertRaises(ValueError): ident.model_binding(root,common)
            p.write_bytes(b"synthetic")
            (root/"extra").write_text("unexpected")
            with self.assertRaises(ValueError): ident.model_binding(root,common)

    def test_token_map_and_configured_stop_binding(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            (root/"config.json").write_text(json.dumps({"eos_token_id":91}))
            (root/"generation_config.json").write_text(json.dumps({"eos_token_id":[90,91]}))
            (root/"tokenizer.json").write_text(json.dumps({"added_tokens":[{"id":93}]}))
            pieces={1:b"a",2:b"b"}
            digest=inventory_digest([[1,"61"],[2,"62"]])
            with patch.multiple(ident,MAP_SIZE=2,MAP_DIGEST=digest):
                result=ident.token_binding(root,Tokenizer(),pieces,{"eos_token_id":[90,91]})
                self.assertEqual(result["effective_eos_ids"],[90,91])
                self.assertEqual(result["regular_byte_map_sha256"],digest)
                for extra in (90,91,92,93):
                    with self.assertRaisesRegex(ValueError,"special/added"):
                        ident.token_binding(root,Tokenizer(),{1:b"a",extra:b"b"},{"eos_token_id":[90,91]})
                with self.assertRaisesRegex(ValueError,"regular byte map"):
                    ident.token_binding(root,Tokenizer(),{1:b"a",2:b"z"},{"eos_token_id":[90,91]})
                with self.assertRaises(ValueError):
                    ident.token_binding(root,Tokenizer(),pieces,{"eos_token_id":[91]})
                with self.assertRaisesRegex(ValueError,"pinned generation config"):
                    ident.token_binding(root,Tokenizer(),pieces,{"eos_token_id":[90]})

class RetainedDiagnosticTests(unittest.TestCase):
    def test_retained_actual_report_and_adverse_tampering(self):
        import zipfile
        archive=ident.ROOT/ident.DIAGNOSTIC
        if not archive.exists():
            self.skipTest("retained archive not materialized in this partial local checkout")
        self.assertEqual(ident.file_sha(archive),ident.DIAGNOSTIC_SHA)
        with zipfile.ZipFile(archive) as z:
            report=json.loads(z.read("probe/diagnostics.json"))
            namespace=json.loads(z.read("probe/namespace.json"))
        spec,_=ident.load_frozen()
        tokens={"configured_eos_ids":report["eos_ids"],"designated_eos":report["designated_eos"],
                "byte_vocabulary_size":report["byte_vocabulary_size"],
                "regular_byte_map_sha256":report["regular_byte_map_sha256"]}
        args=(namespace,report["source_sha"],tokens,spec["common_plan"])
        bound=ident.prearm_binding(report,*args)
        self.assertEqual(bound["counts"][ident.ARMS[1]]["passed"],26)
        for mutate in (lambda r:r.update(generated_cases=1),
                       lambda r:r["rows"].pop(),
                       lambda r:r["rows"][0].update(error="synthetic failure"),
                       lambda r:r["rows"][0]["steps"][0].update(early_eos=True),
                       lambda r:r["counts"][ident.ARMS[0]].update(passed=26),
                       lambda r:r["rows"][0]["steps"][0].update(allowed_hash="0"*64)):
            bad=deepcopy(report)
            mutate(bad)
            with self.assertRaises(ValueError):
                ident.prearm_binding(bad,*args)

if __name__=="__main__": unittest.main()
