"""Synthetic fixture tests for prospective runtime orchestration; no model weights."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"learning"))

import v08_v4_runner as run
import v08_run as old
import v08_v4_identity as identity
from v08_v4_trace import Trace, ARMS

class Tensor(list):
    def tolist(self): return list(self)

class Guard:
    attempts=0

RAW='{"answer":"UNKNOWN","citations":[]}'
M={1:RAW.encode(),2:b'{"answer":"'}
EOS=90
PROMPT=[999]

def fixture(arm=ARMS[1], budget=96):
    def trace(ids):
        def delegate(_,sent):
            return [1,2] if len(sent)==len(ids) else [EOS]
        return Trace(arm,ids,delegate,M,[EOS],EOS,budget)
    return trace

def generate(_, callback):
    callback(0,Tensor(PROMPT))
    callback(0,Tensor(PROMPT+[1]))
    return PROMPT+[1,EOS]

def decode(ids):
    return b"".join(M[i] for i in ids if i!=EOS).decode()

class RunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s,c=identity.load_frozen()
        cls.plan=s["common_plan"]
        cls.cases=[x for x in c if x["expect_abstention"]][:2]

    def call(self,out,generate_fn=generate,trace=None,decode_fn=decode,guard=None,arm=ARMS[1]):
        return run.execute_cases(out,arm,self.cases,self.plan,trace or fixture(arm),
            lambda _: ({},PROMPT),generate_fn,decode_fn,Tensor,guard or Guard(),{"test":"fixture"})

    def test_completed_rows_exact_journal_checks_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            rows=self.call(out)
            self.assertEqual([x["id"] for x in rows],[c["id"] for c in self.cases])
            self.assertEqual(rows,[json.loads(x) for x in (out/"raw-rows.jsonl").read_text().splitlines()])
            self.assertEqual(old.load(out/"counter.json"),{"process_network_attempts":0,"rows_completed":2})
            self.assertFalse((out/"failure.json").exists())
            self.assertTrue(all(r["replay_verified"] and r["checks"]["machine_pass"] for r in rows))
            self.assertEqual(run.disposition(rows,0),"UNVERIFIED")

    def test_callback_failure_retains_observed_prefix_no_fabricated_selection(self):
        def crash(_,callback):
            callback(0,Tensor(PROMPT))
            callback(0,Tensor(PROMPT+[2]))
            raise RuntimeError("fixture callback/generation failure")
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            def unsafe(ids):
                return Trace(ARMS[1],ids,lambda _,s:[2] if len(s)==1 else [EOS],M,[EOS],EOS)
            with self.assertRaises(ValueError): self.call(out,crash,trace=unsafe)
            bad=old.load(out/"failure.json")
            self.assertEqual(bad["phase"],"generate")
            self.assertEqual(bad["callback_snapshot"]["last_attempt"]["observed_ids"],PROMPT+[2])
            self.assertNotIn("generated_token_ids",bad)
            self.assertEqual(old.load(out/"counter.json")["rows_completed"],0)
            self.assertEqual((out/"raw-rows.jsonl").read_text(),"")

    def test_finish_failure_keeps_actual_returned_tokens_and_raw(self):
        def bad(_,cb):
            cb(0,Tensor(PROMPT))
            return PROMPT+[1] # no EOS, one token is an unexplained short run
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            with self.assertRaises(ValueError): self.call(out,bad)
            fail=old.load(out/"failure.json")
            self.assertEqual(fail["generated_token_ids"],[1])
            self.assertEqual(fail["raw"],RAW)
            self.assertEqual(fail["phase"],"finish")
            self.assertEqual(old.load(out/"counter.json")["rows_completed"],0)

    def test_partial_journal_preserved_no_retry(self):
        count=0
        def interrupted(payload,cb):
            nonlocal count
            count+=1
            if count==2: raise RuntimeError("fixture")
            return generate(payload,cb)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            with self.assertRaises(RuntimeError): self.call(out,interrupted)
            self.assertEqual(count,2)
            self.assertEqual(len((out/"raw-rows.jsonl").read_text().splitlines()),1)
            self.assertEqual(old.load(out/"counter.json")["rows_completed"],1)
            self.assertEqual(old.load(out/"failure.json")["case_id"],self.cases[1]["id"])

    def test_control_early_stop_retained_and_blocked(self):
        def early(_,cb):
            cb(0,Tensor(PROMPT))
            cb(0,Tensor(PROMPT+[2]))
            return PROMPT+[2,EOS]
        with tempfile.TemporaryDirectory() as tmp:
            rows=self.call(Path(tmp),early,arm=ARMS[0])
            self.assertTrue(all(r["decoding_trace"]["stop_mode"]=="premature_designated_eos" for r in rows))
            self.assertEqual(run.disposition(rows,0),"BLOCKED")

    def test_control_duplicate_offer_is_adverse_even_if_raw_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            def duplicate(ids):
                return Trace(ARMS[0],ids,lambda _,s:[1,1,2] if len(s)==len(ids) else [EOS],M,[EOS],EOS)
            rows=self.call(Path(tmp),trace=duplicate,arm=ARMS[0])
            self.assertTrue(all(r["checks"]["machine_pass"] for r in rows))
            self.assertEqual(run.disposition(rows,0),"BLOCKED")

    def test_incomplete_byte_schema_cap_blocks_despite_raw_machine_pass(self):
        # Entirely unrelated synthetic pieces, not actual tokenizer/model output.
        # ASCII escaped lone surrogate is legal to Python's legacy JSON scorer,
        # but is not a complete strict Unicode-scalar byte schema.
        case = dict(id="fixture-cap", language="en", category="factual",
                    authorized_sources=["src-fixture"], expect_abstention=False,
                    source_text="The fictional label is green.",
                    prompt="What is the fictional label color?")
        for answer, complete in ((r"\ud800", False), ("green", True)):
            with self.subTest(complete=complete), tempfile.TemporaryDirectory() as tmp:
                raw = '{"answer":"' + answer + '","citations":["src-fixture"]}'
                mapping = {1: raw.encode(), 2: b" "}
                generated = [1] + [2] * 95
                def trace(ids):
                    return Trace(ARMS[0], ids,
                                 lambda _, sent: [1] if len(sent) == len(ids) else [2],
                                 mapping, [EOS], EOS)
                def cap(_, callback):
                    for n in range(len(generated)):
                        callback(0, Tensor(PROMPT + generated[:n]))
                    return PROMPT + generated
                rows = run.execute_cases(Path(tmp), ARMS[0], [case], self.plan, trace,
                     lambda _: ({}, PROMPT), cap,
                     lambda ids: b"".join(mapping[i] for i in ids).decode(),
                     Tensor, Guard(), {"test": "unrelated-cap-fixture"})
                row = rows[0]
                self.assertTrue(row["checks"]["machine_pass"])
                self.assertTrue(row["replay_verified"])
                self.assertIs(row["decoding_trace"]["schema_complete"], complete)
                self.assertEqual(row["decoding_trace"]["stop_mode"],
                                 "complete_cap" if complete else "incomplete_cap")
                self.assertEqual(row["decoding_trace"]["premature_offer_callbacks"], 0)
                self.assertEqual(run.disposition(rows, 0), "UNVERIFIED" if complete else "BLOCKED")

    def test_network_attempt_aborts_after_real_row(self):
        guard=Guard()
        def attempt(payload,cb):
            result=generate(payload,cb)
            guard.attempts+=1
            return result
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            with self.assertRaisesRegex(ValueError,"network attempt"): self.call(out,attempt,guard=guard)
            self.assertEqual(old.load(out/"counter.json"),{"process_network_attempts":1,"rows_completed":1})
            self.assertEqual(len((out/"raw-rows.jsonl").read_text().splitlines()),1)

    def test_no_execution_without_exact_source_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"run"
            with self.assertRaisesRegex(ValueError,"explicit exact-source"):
                run.run_arm(ARMS[0],".",out,".","wheel","a"*40,"b"*40,"host")
            self.assertFalse(out.exists())

    def test_prior_arm_order_binding_namespace(self):
        binding={"fixture":"same"}
        ns={"host_ns":"host","inference_ns":"treatment"}
        previous={"arm":ARMS[0],"completed":True,"process_network_attempts":0,
                  "rows":[{"id":x["id"]} for x in self.cases],"binding":binding,
                  "namespace":{"host_ns":"host","inference_ns":"control"}}
        run.prior_arm_gate(previous,ns,binding,self.cases)
        for mutate in (lambda x:x.update(completed=False),lambda x:x["rows"].pop(),
                       lambda x:x.update(process_network_attempts=1),
                       lambda x:x.update(binding={}),
                       lambda x:x["namespace"].update(inference_ns="treatment")):
            bad=deepcopy(previous);mutate(bad)
            with self.assertRaises(ValueError): run.prior_arm_gate(bad,ns,binding,self.cases)

    def test_existing_output_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            (out/"sentinel").write_text("original")
            with self.assertRaises(FileExistsError):
                run.run_arm(ARMS[0],".",out,".","wheel","a"*40,"a"*40,"host")
            self.assertEqual((out/"sentinel").read_text(),"original")

if __name__=="__main__": unittest.main()
