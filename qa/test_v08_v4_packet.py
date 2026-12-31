"""Synthetic packet separation tests; no actual inference or reviewer judgment."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"learning"))
import v08_v4_packet as packet
import v08_v4_compare as compare
import v08_v4_identity as identity
import v08_run as old
from v08_v4_trace import ARMS

class PacketTests(unittest.TestCase):
    def fixtures(self):
        spec,cases=identity.load_frozen()
        plan=spec["common_plan"]
        records={}
        for arm in ARMS:
            rows=[]
            for c in cases:
                raw='{"answer":"UNKNOWN","citations":[]}'
                rows.append(dict(id=c["id"],raw=raw,raw_sha256=old.sha(raw),
                           prompt_sha256=old.sha(old.prompt(plan,c)),input_tokens=1,input_token_ids_sha256="fixture",
                           checks=old.measure(c,raw),decoding_trace={"premature_offer_callbacks":0,
                           "alternate_offer_callbacks":0,"duplicate_offer_callbacks":0,
                           "duplicate_allowed_entries":0,"stop_mode":"complete_designated_eos","schema_complete":True}))
            records[arm]=dict(arm=arm,rows=rows,source_sha="a"*40,binding={"fixture":True},
                              namespace={"host_ns":"host","inference_ns":arm},disposition="BLOCKED")
        return records,cases,compare.paired_summary(records,cases)

    def test_separated_64_items_and_blank_form(self):
        records,cases,summary=self.fixtures()
        review,key,blank=packet.build(records,cases,summary)
        self.assertEqual(len(review["items"]),64)
        self.assertEqual(old.inventory_digest(review),blank["review_packet_digest"])
        self.assertEqual(blank["review_packet_digest"],key["review_packet_digest"])
        self.assertEqual({i["review_item"] for i in review["items"]},{i["review_item"] for i in key["items"]})
        for item in review["items"]:
            self.assertEqual(set(item),{"review_item","language","question","authorized_sources","raw_response","raw_sha256"})
        for item in blank["items"]:
            for d in packet.DIMENSIONS:
                self.assertEqual(item[d],{"decision":None,"rationale":None})
        self.assertEqual(key["record_digests"],summary["records"])
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"packet"
            packet.write(root,records,cases,summary)
            self.assertEqual({p.name for p in (root/"reviewer").iterdir()},{"review-input.json","blank-review-form.json"})
            self.assertEqual({p.name for p in (root/"facilitator").iterdir()},{"facilitator-key.json"})

    def test_tamper_and_incomplete_pair_rejected(self):
        records,cases,summary=self.fixtures()
        bad=deepcopy(records);bad[ARMS[1]]["rows"][0]["raw"]="changed"
        with self.assertRaises(ValueError): packet.build(bad,cases,summary)
        with self.assertRaises(ValueError): packet.build(records,cases[:-1],summary)
        bad=deepcopy(summary);bad["overall"]["denominator"]=63
        with self.assertRaises(ValueError): packet.build(records,cases,bad)

if __name__=="__main__":unittest.main()
