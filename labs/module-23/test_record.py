import json
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from check_record import check

class RecordTests(unittest.TestCase):
    def setUp(self):self.record=json.loads(Path(__file__).with_name('observed-actual-http-run.json').read_text())
    def test_actual_record(self):self.assertTrue(check(self.record))
    def test_stale_build(self):
        self.record['build_id']='x'*64
        with self.assertRaisesRegex(ValueError,'build'):check(self.record)
    def test_fabricated_release(self):
        self.record['release']='APPROVED'
        with self.assertRaisesRegex(ValueError,'approval'):check(self.record)
    def test_contaminated_context(self):
        self.record['model_calls'][0]['cross_tenant_canary_in_context']=True
        with self.assertRaisesRegex(ValueError,'contamination'):check(self.record)
    def test_stub_not_raw_evidence(self):
        self.record['model_calls'][0]['raw_output']='STUB_ONLY'
        with self.assertRaisesRegex(ValueError,'mismatch'):check(self.record)
    def test_recovery_unknown(self):
        self.record['evidence_states']['R6']='PASS'
        with self.assertRaisesRegex(ValueError,'recovery'):check(self.record)
    def test_excess_tokens(self):
        self.record['model_calls'][0]['generated_tokens']=25
        with self.assertRaisesRegex(ValueError,'tokens'):check(self.record)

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
        result=self.run_cli(selected)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn(str(selected),result.stdout)
        self.assertNotIn(str(self.retained),result.stdout)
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

