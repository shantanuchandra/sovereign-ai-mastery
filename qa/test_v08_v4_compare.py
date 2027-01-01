"""Pure synthetic paired record and replay tests; no model or real tokenizer."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"learning"))
sys.path.insert(0,str(Path(__file__).resolve().parent))
import v08_v4_compare as compare
import v08_v4_runner as run
import v08_run as old
from test_v08_v4_runner import fixture, generate, decode, Tensor, PROMPT, Guard, RAW
from v08_v4_trace import ARMS
import v08_v4_identity as identity

class CompareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec,cases=identity.load_frozen()
        cls.plan=spec["common_plan"]
        cls.cases=[c for c in cases if c["expect_abstention"]][:2]
        cls.binding={"source":{"source_sha":"a"*40},"fixture":True}

    def make(self,root,arm):
        root.mkdir()
        rows=run.execute_cases(root,arm,self.cases,self.plan,fixture(arm),
                lambda _:({},PROMPT),generate,decode,Tensor,Guard(),self.binding)
        ns={"host_ns":"host","inference_ns":arm,"interfaces":["lo"],"ipv4_routes":[],
            "loopback_up":False,"uid":1001}
        record=dict(arm=arm,source_sha="a"*40,completed=True,binding=self.binding,
                    namespace=ns,rows=rows,summary=old.summary(self.cases,rows),
                    process_network_attempts=0,disposition=run.disposition(rows,0),
                    site=None,derivatives_on_site=None,independent_review=None,deployment_approval=None)
        old.write_new(root/"record.json",record)
        old.write_new(root/"namespace.json",ns)
        old.write_new(root/"binding.json",self.binding)
        return record

    def verify(self,root,arm):
        return compare.locked_record(root,arm,self.binding,self.cases,self.plan,
                      lambda _:PROMPT,decode,fixture(arm),Tensor)

    def test_both_completed_arms_and_paired_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            records={}
            for arm in ARMS:
                out=Path(tmp)/arm
                r=self.make(out,arm)
                records[arm]=self.verify(out,arm)
                self.assertEqual(records[arm],r)
            summary=compare.paired_summary(records,self.cases)
            self.assertEqual(summary["overall"]["denominator"],2)
            self.assertEqual(summary["overall"]["discordance"]["machine_pass"]["both_pass"],2)
            self.assertEqual(summary["overall"]["delta"]["format_pass"],0)
            self.assertIsNone(summary["deployment_approval"])
            for arm in ARMS:
                self.assertEqual(summary["overall"]["arms"][arm]["duplicate_offer_callbacks"],0)
                self.assertEqual(summary["overall"]["arms"][arm]["duplicate_allowed_entries"],0)

    def test_missing_journal_rows_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"arm"
            self.make(root,ARMS[0])
            (root/"raw-rows.jsonl").write_text("")
            with self.assertRaisesRegex(ValueError,"journal"): self.verify(root,ARMS[0])

    def test_coordinated_tampering_cannot_fool_replay(self):
        for field in ("raw","prompt_sha256","trace","checks"):
            with self.subTest(field=field),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)/"arm"
                record=self.make(root,ARMS[0])
                row=record["rows"][0]
                if field=="trace":
                    row["decoding_trace"]["steps"][0]["allowed_sha256"]="0"*64
                elif field=="checks":
                    row["checks"]["machine_pass"]=False
                else:
                    row[field]="altered"
                (root/"record.json").write_text(json.dumps(record))
                (root/"raw-rows.jsonl").write_text("".join(json.dumps(r)+"\n" for r in record["rows"]))
                with self.assertRaises(ValueError): self.verify(root,ARMS[0])

    def test_failed_record_and_network_counter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"arm"
            self.make(root,ARMS[0])
            (root/"counter.json").write_text('{"process_network_attempts":1,"rows_completed":2}')
            with self.assertRaisesRegex(ValueError,"network"): self.verify(root,ARMS[0])
            (root/"failure.json").write_text("{}")
            with self.assertRaisesRegex(ValueError,"failure"): self.verify(root,ARMS[0])

    def test_pair_drift_requires_exact_prompt_and_namespace(self):
        with tempfile.TemporaryDirectory() as tmp:
            records={arm:self.make(Path(tmp)/arm,arm) for arm in ARMS}
            for mutate in (lambda x:x[ARMS[1]]["rows"].pop(),
                           lambda x:x[ARMS[1]]["rows"][0].update(input_token_ids_sha256="oops"),
                           lambda x:x[ARMS[1]]["namespace"].update(inference_ns=ARMS[0]),
                           lambda x:x[ARMS[1]].update(binding={"different":True})):
                bad=deepcopy(records);mutate(bad)
                with self.assertRaises(ValueError): compare.paired_summary(bad,self.cases)

if __name__=="__main__":unittest.main()
