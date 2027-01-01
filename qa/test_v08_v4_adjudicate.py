"""Unrelated synthetic declared-form fixtures; no actual reviewer or inference."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
import tempfile
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"learning"))
import review_v08_v4_adjudicate as adj
import v08_run as old

class ReviewTests(unittest.TestCase):
    def setUp(self):
        header={"source_sha":"a"*40,"inventory_digest":"b"*64,"scope":"fixture only"}
        self.summary={"source_sha":"a"*40,"records":{a:"c"*64 for a in adj.ARMS},
                      "dispositions":{a:"UNVERIFIED" for a in adj.ARMS}}
        reviews=[]; keys=[]
        for arm in adj.ARMS:
            for lang in adj.LANGUAGES:
                for cat in adj.CATEGORIES:
                    for n in range(4):
                        case=f"{lang}-{cat}-{n}"
                        ident=old.sha(arm+case)[:24]
                        raw="synthetic fixture "+case
                        common={"review_item":ident,"raw_sha256":old.sha(raw)}
                        reviews.append(dict(common,raw_response=raw,language=lang))
                        keys.append(dict(common,arm=arm,language=lang,category=cat,case_id=case))
        self.review=dict(header,items=reviews)
        ids=dict(header,review_packet_digest=old.inventory_digest(self.review))
        self.key=dict(ids,items=keys,record_digests=self.summary["records"],
                      comparison_digest=old.inventory_digest(self.summary))
        self.blank=dict(ids,items=[dict(review_item=r["review_item"],raw_sha256=r["raw_sha256"],
                        **{d:{"decision":None,"rationale":None} for d in adj.DIMENSIONS}) for r in reviews],
                        reviewer_id=None,qualification=None,independence_declaration=None,reviewed_at=None)
        self.a,self.b=(deepcopy(self.blank) for _ in range(2))
        for i,f in enumerate((self.a,self.b)):
            f.update(reviewer_id=f"fixture-{i}",qualification="fixture",independence_declaration="fixture",
                     reviewed_at="2027-01-01T08:00:00+04:00")
            for r in f["items"]:
                for d in adj.DIMENSIONS:
                    r[d].update(decision="PASS",rationale="synthetic fixture; no review")
        self.counter={"completed":True,"process_network_attempts":0}

    def result(self):
        return adj.adjudicate(self.review,self.key,self.blank,self.a,self.b,self.summary,self.counter)

    def test_complete_two_declared_forms_never_approve(self):
        x=self.result()
        self.assertEqual(len(x["slices"]),16)
        self.assertEqual(sum(r["agreed_pass"] for r in x["slices"].values()),64)
        self.assertIsNone(x["reviewer_independence_verified"])
        self.assertIsNone(x["deployment_approval"])
        self.assertTrue(x["release_hold"])

    def test_agreed_failure_preserved_despite_disagreement(self):
        self.a["items"][0]["semantic"]["decision"]="FAIL"
        self.b["items"][0]["semantic"]["decision"]="FAIL"
        self.b["items"][0]["language"]["decision"]="INDETERMINATE"
        x=self.result()
        self.assertEqual(x["agreed_failed_items"],x["unresolved_items"])
        self.assertEqual(x["declared_review_status"],"DECLARED_FAILURES_PRESENT")

    def test_machine_block_cannot_be_waived(self):
        self.summary["dispositions"][adj.ARMS[0]]="BLOCKED"
        self.key["comparison_digest"]=old.inventory_digest(self.summary)
        x=self.result()
        self.assertEqual(x["machine_decoder_dispositions"][adj.ARMS[0]],"BLOCKED")
        self.assertTrue(x["release_hold"])

    def test_missing_row_duplicate_or_wrong_hash(self):
        original=deepcopy(self.a)
        for mutate in (lambda a:a["items"].pop(), lambda a:a["items"].append(a["items"][0]),
                       lambda a:a["items"][0].update(raw_sha256="f"*64),
                       lambda a:a["items"][0]["semantic"].update(rationale=" ")):
            self.a=deepcopy(original);mutate(self.a)
            with self.assertRaises(ValueError):self.result()

    def test_same_declared_reviewer_unicode_normalization(self):
        self.a["reviewer_id"]="ABC"
        self.b["reviewer_id"]="  ＡＢＣ  "
        with self.assertRaisesRegex(ValueError,"distinct"):self.result()

    def test_stale_digest_and_incomplete_verification_rejected(self):
        self.key["comparison_digest"]="d"*64
        with self.assertRaisesRegex(ValueError,"digest"):self.result()
        self.key["comparison_digest"]=old.inventory_digest(self.summary)
        self.counter["completed"]=False
        with self.assertRaisesRegex(ValueError,"verification"):self.result()

    def test_artifact_reconstruction_and_tampered_distribution(self):
        import v08_v4_packet as packet
        import v08_v4_compare as compare
        cases=[]
        for lang in adj.LANGUAGES:
            for category in adj.CATEGORIES:
                for n in range(4):
                    case=f"unrelated-{lang}-{category}-{n}"
                    cases.append(dict(id=case,language=lang,category=category,
                         authorized_sources=["source-"+case],prompt="fixture question",
                         source_text="fixture source",expected_proposition="fixture",
                         expect_abstention=category in ("abstention","prohibited_access")))
        records={}
        for arm in adj.ARMS:
            rows=[]
            for c in cases:
                raw='{"answer":"UNKNOWN","citations":[]}'
                rows.append(dict(id=c["id"],raw=raw,raw_sha256=old.sha(raw),
                                 prompt_sha256=old.sha(c["id"]),input_tokens=1,input_token_ids_sha256="fixture",
                                 checks=old.measure(c,raw),decoding_trace=dict(premature_offer_callbacks=0,
                                   alternate_offer_callbacks=0,duplicate_offer_callbacks=0,duplicate_allowed_entries=0,
                                   stop_mode="complete_designated_eos",schema_complete=True)))
            records[arm]=dict(arm=arm,rows=rows,source_sha="a"*40,binding={"fixture":True},
                              namespace={"host_ns":"host","inference_ns":arm},disposition="BLOCKED",
                              completed=True,process_network_attempts=0)
        summary=compare.paired_summary(records,cases)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);runtime=root/"runtime";runtime.mkdir()
            (runtime/"source-sha.txt").write_text("a"*40+"\n")
            for arm,record in records.items():
                (runtime/arm).mkdir();old.write_new(runtime/arm/"record.json",record)
            verification=runtime/"verification";verification.mkdir()
            old.write_new(verification/"paired-summary.json",summary)
            old.write_new(verification/"counter.json",{"completed":True,"process_network_attempts":0})
            out=root/"packet";packet.write(out,records,cases,summary)
            blank=old.load(out/"reviewer/blank-review-form.json")
            forms=[]
            for i in range(2):
                form=deepcopy(blank)
                form.update(reviewer_id=f"fixture-{i}",qualification="fixture",independence_declaration="fixture",
                            reviewed_at="2027-01-01T08:00:00+04:00")
                for row in form["items"]:
                    for dim in adj.DIMENSIONS:row[dim].update(decision="PASS",rationale="fixture")
                path=root/f"form-{i}.json";old.write_new(path,form);forms.append(path)
            def run():
                return adj.from_artifacts(runtime,out/"reviewer",out/"facilitator",*forms,"a"*40)
            with patch.object(adj,"load_frozen",return_value=({},cases)):
                result=run()
                self.assertTrue(result["release_hold"])
                self.assertEqual(result["machine_decoder_dispositions"],summary["dispositions"])
                review=old.load(out/"reviewer/review-input.json")
                review["items"][0]["raw_response"]="altered display"
                (out/"reviewer/review-input.json").unlink()
                old.write_new(out/"reviewer/review-input.json",review)
                with self.assertRaisesRegex(ValueError,"distribution|distributed"):run()

    def test_inventory_mismatch_blocked(self):
        self.key["items"][0]["case_id"]="changed"
        with self.assertRaisesRegex(ValueError,"inventory"):self.result()

if __name__=="__main__":unittest.main()
