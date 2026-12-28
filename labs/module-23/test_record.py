import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from check_record import check
from gateway import build_identity,SITE

class RecordTests(unittest.TestCase):
    def setUp(self):self.record=json.loads(Path(__file__).with_name('observed-actual-http-run.json').read_text())
    def test_actual_record(self):self.assertTrue(check(self.record,historical=True))
    def test_stale_build(self):
        self.record['build_id']='x'*64
        with self.assertRaisesRegex(ValueError,'build'):check(self.record,historical=True)
    def test_fabricated_release(self):
        self.record['release']='APPROVED'
        with self.assertRaisesRegex(ValueError,'approval'):check(self.record,historical=True)
    def test_contaminated_context(self):
        self.record['model_calls'][0]['cross_tenant_canary_in_context']=True
        with self.assertRaisesRegex(ValueError,'contamination'):check(self.record,historical=True)
    def test_stub_not_raw_evidence(self):
        self.record['model_calls'][0]['raw_output']='STUB_ONLY'
        with self.assertRaisesRegex(ValueError,'mismatch'):check(self.record,historical=True)
    def test_recovery_unknown(self):
        self.record['evidence_states']['R6']='PASS'
        with self.assertRaisesRegex(ValueError,'recovery'):check(self.record,historical=True)
    def test_excess_tokens(self):
        self.record['model_calls'][0]['generated_tokens']=25
        with self.assertRaisesRegex(ValueError,'tokens'):check(self.record,historical=True)

class CurrentRecordValidatorTests(unittest.TestCase):
    def setUp(self):
        # Synthetic schema mutation for validator tests only; never written as actual evidence.
        self.record=json.loads(Path(__file__).with_name('observed-actual-http-run.json').read_text())
        self.record['schema']='module23-actual-http-v3'
        self.record['injected_policy_attempts']=[
            {'category':'diagnostics','declaration':{'destination':SITE,'transport':'network','outcome':'denied'}},
            {'category':'diagnostics','declaration':{'destination':'OTHER-BUILDING','transport':'offline-media','outcome':'denied'}},
            {'category':'diagnostics','declaration':{'destination':SITE,'transport':'offline-media','outcome':'denied','network':True}},
        ]
        self.record['build_id'],self.record['build_manifest']=build_identity()
        self.record['boundary_context']='Loopback functional harness; BANK-A policy declarations are synthetic; no physical air-gap claim'
        import copy
        denied=copy.deepcopy(self.record['requests'][-1]);denied['http_status']=409;denied['response']={'status':'DENIED','reason':'GATE_BLOCKED'}
        self.record['requests'][4:4]=[copy.deepcopy(denied) for _ in range(3)]
        event=copy.deepcopy(self.record['audit_events'][-1]);event['reason']='GATE_BLOCKED'
        self.record['audit_events'][4:4]=[copy.deepcopy(event) for _ in range(3)]
    def test_current_schema_contract(self):self.assertTrue(check(self.record))
    def test_retained_v2_actual_ci_observation_is_historical(self):
        actual=json.loads(Path(__file__).with_name('observed-actual-http-run-v2.json').read_text())
        self.assertTrue(check(actual,historical_v2=True))
        with self.assertRaisesRegex(ValueError,'build'):check(actual)
        actual['observed_at']='changed timestamp'
        with self.assertRaisesRegex(ValueError,'historical observation changed'):check(actual,historical_v2=True)
    def test_current_requires_legacy_conflict_injection(self):
        self.record['injected_policy_attempts'][-1]['declaration']['network']=False
        with self.assertRaisesRegex(ValueError,'injected attempt'):check(self.record)
    def test_current_requires_legacy_conflict_denial(self):
        self.record['requests'][6]['new_model_calls']=1
        with self.assertRaisesRegex(ValueError,'request/control'):check(self.record)
    def test_historical_not_current(self):
        old=json.loads(Path(__file__).with_name('observed-actual-http-run.json').read_text())
        with self.assertRaisesRegex(ValueError,'build'):check(old)
    def test_physical_claim_rejected(self):
        self.record['evidence_states']['R4']='PASS'
        with self.assertRaisesRegex(ValueError,'physical'):check(self.record)
    def test_artifact_substitution_rejected(self):
        self.record['model_runtime']['artifact_hashes']['model.safetensors']='0'*64
        with self.assertRaisesRegex(ValueError,'artifact'):check(self.record)
    def test_citation_substitution_rejected(self):
        self.record['requests'][0]['response']['source_citations'][0]['id']='b-travel'
        with self.assertRaisesRegex(ValueError,'citation'):check(self.record)
    def test_denied_attempt_cannot_return_output(self):
        self.record['requests'][4]['response']['candidate_text']='must not escape'
        with self.assertRaisesRegex(ValueError,'attempt denial'):check(self.record)

class RetainedV3ActualRecordTests(unittest.TestCase):
    def test_retained_v3_actual_record_digest_and_current_build(self):
        import hashlib
        raw=Path(__file__).with_name('observed-actual-http-run-v3.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),'2a0c3d84dc693432cde305b944631beb9df81a1918a9dbc6b45bfba721da46c2')
        self.assertTrue(check(json.loads(raw)))


class RecordCLITests(unittest.TestCase):
    def setUp(self):
        self.script=Path(__file__).with_name('check_record.py').resolve()
        self.retained=Path(__file__).with_name('observed-actual-http-run.json').resolve()
        self.temp=TemporaryDirectory(prefix='module23-record-cli-')
        self.directory=Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)
    def run_cli(self,*args):
        return subprocess.run([sys.executable,str(self.script),*(str(a) for a in args)],cwd=self.directory,text=True,capture_output=True,timeout=10)
    def test_cli_default_retained_from_other_directory(self):
        result=self.run_cli()
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn(str(self.retained),result.stdout)
    def test_cli_valid_named_record(self):
        selected=self.directory/'fresh observation.json';selected.write_text(self.retained.read_text())
        result=self.run_cli('--historical',selected)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn(str(selected),result.stdout)
        self.assertNotIn(str(self.retained),result.stdout)
    def test_cli_historical_v2_explicit_only(self):
        selected=Path(__file__).with_name('observed-actual-http-run-v2.json').resolve()
        historical=self.run_cli('--historical-v2',selected)
        self.assertEqual(historical.returncode,0,historical.stderr)
        self.assertIn('not current build evidence',historical.stdout)
        current=self.run_cli(selected)
        self.assertNotEqual(current.returncode,0)
        self.assertIn('build',current.stderr)
    def test_cli_missing_named_record_fails(self):
        selected=self.directory/'missing.json';result=self.run_cli(selected)
        self.assertNotEqual(result.returncode,0)
        self.assertIn(str(selected),result.stderr);self.assertNotIn('PASS:',result.stdout)
    def test_cli_named_wrong_build_fails(self):
        selected=self.directory/'wrong-build.json';data=json.loads(self.retained.read_text());data['build_id']='0'*64;selected.write_text(json.dumps(data))
        result=self.run_cli(selected)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('build',result.stderr);self.assertIn(str(selected),result.stderr);self.assertNotIn('PASS:',result.stdout)
    def test_cli_malformed_named_json_fails(self):
        selected=self.directory/'malformed.json';selected.write_text('{')
        result=self.run_cli(selected)
        self.assertNotEqual(result.returncode,0)
        self.assertIn(str(selected),result.stderr);self.assertNotIn('PASS:',result.stdout)
    def test_cli_named_nonobject_json_fails(self):
        selected=self.directory/'wrong-shape.json';selected.write_text('[]')
        result=self.run_cli(selected)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('JSON object',result.stderr);self.assertNotIn('PASS:',result.stdout)

if __name__=='__main__':unittest.main()

