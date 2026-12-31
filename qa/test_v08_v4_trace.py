"""Pure synthetic fixture tests, not real tokenizer/held-out generation."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "learning"))
from v08_v4_trace import ARMS, Trace, verify_replay
from v08_evidence_gate import inventory_digest

class Tensor(list):
    def tolist(self): return list(self)

M = {1:b'{"answer":"', 2:b'\xd8', 3:b'\xa7","citations":[]}', 4:b' ',
     5:b'not json', 6:b'{"answer":"x","citations":[]}'}
EOS, ALT = 90, 91

def make(arm, offers, budget=96):
    return Trace(arm, [999], lambda _, sent: offers[len(sent)-1], M, [EOS, ALT], EOS, budget)

def run(t, ids, raw):
    for n in range(len(ids)):
        t.callback(0, Tensor([999]+ids[:n]))
    return t.finish(ids, raw)

class TraceTests(unittest.TestCase):
    def test_split_utf8_and_complete_eos(self):
        raw='{"answer":"ا","citations":[]}'
        offers=[[1],[2],[3],[EOS,4]]
        record=run(make(ARMS[1],offers),[1,2,3,EOS],raw)
        self.assertEqual(record["stop_mode"],"complete_designated_eos")
        self.assertFalse(record["steps"][2]["schema_complete"])
        self.assertTrue(record["steps"][3]["schema_complete"])
        self.assertEqual(record,verify_replay(record,make(ARMS[1],offers),raw,Tensor))

    def test_control_retains_early_eos(self):
        record=run(make(ARMS[0],[[1],[EOS]]),[1,EOS],'{"answer":"')
        self.assertEqual(record["stop_mode"],"premature_designated_eos")
        self.assertEqual(record["premature_offer_callbacks"],1)

    def test_control_duplicate_entries_preserved_and_recorded(self):
        offered = [6,4,6]
        t = make(ARMS[0],[offered,[EOS,EOS]])
        self.assertEqual(t.callback(0,Tensor([999])),offered)
        self.assertEqual(t.callback(0,Tensor([999,6])),[EOS,EOS])
        final = t.finish([6,EOS],M[6].decode())
        st = final["steps"][0]
        self.assertEqual(st["allowed_size"],2)
        self.assertEqual(st["allowed_list_size"],3)
        self.assertEqual(st["allowed_multiset_sha256"],inventory_digest([4,6,6]))
        self.assertEqual(final["duplicate_offer_callbacks"],2)
        self.assertEqual(final["duplicate_allowed_entries"],2)
        verify_replay(final,make(ARMS[0],[[6,4,6],[EOS,EOS]]),M[6].decode(),Tensor)
        with self.assertRaises(ValueError):
            verify_replay(final,make(ARMS[0],[[6,4],[EOS,EOS]]),M[6].decode(),Tensor)

    def test_treatment_duplicate_and_control_empty_rejected(self):
        for arm, offered in ((ARMS[1],[6,6]),(ARMS[0],[])):
            t=make(arm,[offered])
            with self.assertRaises(ValueError): t.callback(0,Tensor([999]))
            self.assertEqual(t.failure_snapshot()["steps"][0]["allowed_list_size"],len(offered))
            self.assertEqual(t.failure_snapshot()["last_attempt"]["observed_ids"],[999])

    def test_control_alternate_offer_distinct_from_selection(self):
        record=run(make(ARMS[0],[[6,ALT],[EOS,ALT]]),[6,EOS],M[6].decode())
        self.assertEqual(record["stop_mode"],"complete_designated_eos")
        self.assertEqual(record["alternate_offer_callbacks"],2)
        alt=run(make(ARMS[0],[[ALT]]),[ALT],"")
        self.assertEqual(alt["stop_mode"],"alternate_stop")

    def test_treatment_unsafe_offer_is_retained(self):
        for offered in ([EOS,1],[ALT,1],[99,1],[]):
            with self.subTest(offered=offered):
                t=make(ARMS[1],[offered])
                with self.assertRaises(ValueError): t.callback(0,Tensor([999]))
                snap=t.failure_snapshot()
                self.assertEqual(snap["steps"][0]["allowed_size"],len(offered))
                self.assertEqual(snap["last_attempt"]["observed_ids"],[999])

    def test_complete_and_incomplete_caps(self):
        for tokens,text,mode in [([6],M[6].decode(),"complete_cap"),
                                 ([1,2],'{"answer":"�',"incomplete_cap")]:
            offers=[[i] for i in tokens]
            r=run(make(ARMS[1],offers,budget=len(tokens)),tokens,text)
            self.assertEqual(r["stop_mode"],mode)

    def test_unexplained_short_and_selected_drift(self):
        t=make(ARMS[0],[[1]])
        t.callback(0,Tensor([999]))
        for ids in ([5],[1],[]):
            with self.assertRaises(ValueError): t.finish(ids,"")

    def test_prefix_and_callback_drift(self):
        t=make(ARMS[0],[[1],[2]])
        t.callback(0,Tensor([999]))
        with self.assertRaises(ValueError): t.callback(0,Tensor([999,5]))
        self.assertEqual(t.failure_snapshot()["last_attempt"]["observed_ids"],[999,5])

    def test_replay_detects_trace_and_raw_tamper(self):
        offers=[[6],[EOS]]
        raw=M[6].decode()
        r=run(make(ARMS[1],offers),[6,EOS],raw)
        for field in ("allowed_sha256","schema_complete","prefix_bytes_sha256"):
            wrong=copy.deepcopy(r)
            wrong["steps"][0][field]=None
            with self.assertRaises(ValueError):
                verify_replay(wrong,make(ARMS[1],offers),raw,Tensor)
        with self.assertRaises(ValueError):
            verify_replay(r,make(ARMS[1],offers),"different",Tensor)

    def test_invalid_map_stops(self):
        with self.assertRaises(ValueError):
            Trace(ARMS[1],[999],lambda *_:[],{EOS:b'x'},[EOS],EOS)

    def test_complete_requires_designated_offer(self):
        t=make(ARMS[1],[[6],[4]])
        t.callback(0,Tensor([999]))
        with self.assertRaises(ValueError): t.callback(0,Tensor([999,6]))

    def test_unknown_pre_final_control_token(self):
        t=make(ARMS[0],[[99],[EOS]])
        t.callback(0,Tensor([999]))
        with self.assertRaises(ValueError): t.callback(0,Tensor([999,99]))

if __name__ == "__main__": unittest.main()
