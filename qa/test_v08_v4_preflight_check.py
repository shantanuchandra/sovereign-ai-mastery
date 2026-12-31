"""Fixture tests of runtime fixed-path replay. No tokenizer/model execution."""
import hashlib
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"learning"))
from v08_v4_preflight_check import replay_fixed_path
from v08_v4_trace import ARMS,Trace
from v08_evidence_gate import inventory_digest
from v08_tokenizer_integrity_probe import schema_complete

class Tensor(list):
    def tolist(self): return list(self)

ANCHOR=[999]
EOS=90
RAW='{"answer":"test","citations":[]}'
M={1:RAW.encode(),2:b'{"answer":"',3:b"x"}

def make(ids,offers,arm):
    seq=ids+[EOS]
    steps=[]
    for idx,allowed in enumerate(offers):
        raw=b"".join(M[i] for i in seq[:idx])
        steps.append(dict(prefix_byte_sha256=hashlib.sha256(raw).hexdigest(),
                          prefix_complete=schema_complete(raw),eos_allowed=sorted(set(allowed)&{EOS}),
                          allowed_count=len(set(allowed)),allowed_hash=inventory_digest(sorted(set(allowed))),
                          selected_allowed=seq[idx] in allowed))
        if seq[idx] not in allowed: break
    accepted=len(steps)==len(seq) and all(x["selected_allowed"] for x in steps)
    raw=b"".join(M[i] for i in ids).decode()
    return {"name":"fixture","adapter":arm,"token_ids":ids,"synthetic_json":raw,
            "steps":steps,"accepted":accepted}

def factory(arm,offers,calls):
    def new(ids):
        def delegate(_,sent):
            prefix=sent[len(ids):]
            calls.append(list(prefix))
            return offers[len(prefix)]
        return Trace(arm,ids,delegate,M,[EOS],EOS)
    return new

def decode(ids): return b"".join(M[i] for i in ids if i!=EOS).decode()

class IntegrationTests(unittest.TestCase):
    def test_complete_fixed_path_replays_actual_callbacks(self):
        offers=[[1],[EOS]]
        row=make([1],offers,ARMS[1]);calls=[]
        result=replay_fixed_path(row,ANCHOR,factory(ARMS[1],offers,calls),decode,Tensor,EOS)
        self.assertEqual(result["stop_mode"],"complete_designated_eos")
        self.assertEqual(calls,[[],[1],[],[1]])
        self.assertTrue(result["completed_trace_replay"])

    def test_rejected_proposal_is_not_submitted_as_selection(self):
        offers=[[2],[3]]
        row=make([2],offers,ARMS[1]);calls=[]
        result=replay_fixed_path(row,ANCHOR,factory(ARMS[1],offers,calls),decode,Tensor,EOS)
        self.assertFalse(result["completed_trace_replay"])
        self.assertEqual(result["proposed_token_rejected"],EOS)
        self.assertEqual(calls,[[],[2],[],[2]])
        self.assertTrue(result["rejected_prefix_replay_verified"])

    def test_adverse_control_early_eos_retained(self):
        offers=[[2],[EOS]]
        row=make([2],offers,ARMS[0]);calls=[]
        result=replay_fixed_path(row,ANCHOR,factory(ARMS[0],offers,calls),decode,Tensor,EOS)
        self.assertEqual(result["stop_mode"],"premature_designated_eos")
        self.assertTrue(result["accepted_fixed_path"])

    def test_control_duplicate_retained_with_fixed_membership(self):
        offers=[[1,1],[EOS,EOS]]
        result=replay_fixed_path(make([1],offers,ARMS[0]),ANCHOR,
                                 factory(ARMS[0],offers,[]),decode,Tensor,EOS)
        self.assertEqual(result["trace"]["duplicate_allowed_entries"],2)
        self.assertEqual(result["trace"]["duplicate_offer_callbacks"],2)

    def test_failure_snapshot_retains_current_callback(self):
        offers=[[1,1],[EOS]]
        evidence={}
        with self.assertRaisesRegex(ValueError,"treatment duplicate"):
            replay_fixed_path(make([1],offers,ARMS[1]),ANCHOR,
                              factory(ARMS[1],offers,[]),decode,Tensor,EOS,evidence)
        self.assertEqual(evidence["current_fixed_path_snapshot"]["steps"][0]["duplicate_allowed_entries"],1)

    def test_offer_digest_tampering_detected(self):
        offers=[[1],[EOS]]
        row=make([1],offers,ARMS[1]);row["steps"][0]["allowed_hash"]="0"*64
        with self.assertRaisesRegex(ValueError,"trace differs"):
            replay_fixed_path(row,ANCHOR,factory(ARMS[1],offers,[]),decode,Tensor,EOS)

if __name__=="__main__":unittest.main()
