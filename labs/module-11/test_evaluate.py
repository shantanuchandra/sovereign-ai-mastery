import unittest
from evaluate import score_rows, decide, verify_manifest, ROUTES
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,json

class EvaluationTests(unittest.TestCase):
    def rows(self):
        return [dict(x,output=x['expected']) for x in json.loads(Path(__file__).with_name('cases.json').read_text())]
    def candidate(self):
        return dict(site='BANK-A',network=False,remote_operator=False,license_review=True,provenance=True,build='abc',evaluated_build='abc',rows=self.rows(),routes={k:dict(site='BANK-A',network=False,remote_operator=False,attempted_egress=False) for k in ROUTES})
    def test_network_guard(self):
        from run_local import deny_network
        self.assertRaises(RuntimeError,deny_network,('example.invalid',443))
    def test_score(self):self.assertEqual(score_rows(self.rows())['ar'],dict(passed=4,total=4,rate=1))
    def test_normalization(self):
        r=self.rows();r[2]['output']='  ＬＯＣＡＬ\n';self.assertEqual(score_rows(r)['en']['passed'],4)
    def test_no_substring_credit(self):
        r=self.rows();r[2]['output']='not local';self.assertEqual(score_rows(r)['en']['passed'],3)
    def test_favorable_only_review(self):self.assertEqual(decide(self.candidate())['status'],'REVIEW_REQUIRED')
    def test_arabic_failure(self):
        c=self.candidate();c['rows'][4]['output']='wrong';self.assertEqual(decide(c)['status'],'BLOCKED')
    def test_missing_arabic_unknown(self):
        c=self.candidate();c['rows']=c['rows'][:4];self.assertEqual(decide(c)['status'],'UNVERIFIED')
    def test_license_false(self):
        c=self.candidate();c['license_review']=False;self.assertEqual(decide(c)['status'],'BLOCKED')
    def test_license_missing(self):
        c=self.candidate();del c['license_review'];self.assertEqual(decide(c)['status'],'UNVERIFIED')
    def test_conflict_survives_missing(self):
        c=self.candidate();c['site']='DC-B';del c['license_review'];self.assertEqual(decide(c)['status'],'BLOCKED')
    def test_network_block(self):
        c=self.candidate();c['network']=True;self.assertEqual(decide(c)['status'],'BLOCKED')
    def test_remote_operator_block(self):
        c=self.candidate();c['remote_operator']=True;self.assertEqual(decide(c)['status'],'BLOCKED')
    def test_unknown_site(self):
        c=self.candidate();c['site']=None;self.assertEqual(decide(c)['status'],'UNVERIFIED')
    def test_build_mismatch(self):
        c=self.candidate();c['evaluated_build']='old';self.assertEqual(decide(c)['status'],'UNVERIFIED')
    def test_string_bool_rejected(self):
        c=self.candidate();c['network']='false';self.assertEqual(decide(c)['status'],'UNVERIFIED')
    def test_duplicate_id(self):
        r=self.rows();r.append(r[0]);self.assertRaises(ValueError,score_rows,r)
    def test_unknown_language(self):
        r=self.rows();r[0]['language']='xx';self.assertRaises(ValueError,score_rows,r)
    def test_empty_expected(self):
        r=self.rows();r[0]['expected']=' ';self.assertRaises(ValueError,score_rows,r)
    def test_missing_output(self):
        r=self.rows();del r[0]['output'];self.assertRaises(ValueError,score_rows,r)
    def test_empty_rows_not_success(self):self.assertEqual(score_rows([]),{})
    def test_manifest_mutation(self):
        with TemporaryDirectory() as d:
            p=Path(d);(p/'a').write_text('safe');m={'files':{'a':hashlib.sha256(b'safe').hexdigest()}}
            verify_manifest(p,m);(p/'a').write_text('changed');self.assertRaises(ValueError,verify_manifest,p,m)
    def test_manifest_escape(self):
        with TemporaryDirectory() as d:self.assertRaises(ValueError,verify_manifest,Path(d),{'files':{'../x':'a'*64}})
    def test_empty_manifest(self):
        with TemporaryDirectory() as d:self.assertRaises(ValueError,verify_manifest,Path(d),{'files':{}})
    def test_one_case_per_language_not_complete(self):
        c=self.candidate();c['rows']=[c['rows'][0],c['rows'][4]]
        self.assertEqual(decide(c)['status'],'UNVERIFIED')
    def test_changed_prompt_expected_or_language_not_complete(self):
        for key in ('prompt','expected','language'):
            c=self.candidate();c['rows'][0][key]='changed'
            self.assertEqual(decide(c)['status'],'UNVERIFIED',key)
    def test_known_failure_survives_malformed_other_row(self):
        c=self.candidate();c['rows'][4]['output']='wrong';c['rows'][0]=None
        result=decide(c);self.assertEqual(result['status'],'BLOCKED');self.assertTrue(result['gaps'])
    def test_duplicate_failed_observation_cannot_hide(self):
        c=self.candidate();c['rows'].append(dict(c['rows'][4],output='wrong'))
        result=decide(c);self.assertEqual(result['status'],'BLOCKED');self.assertTrue(result['gaps'])
    def test_unknown_case_cannot_replace_missing_case(self):
        c=self.candidate();c['rows'][0]['id']='invented'
        self.assertEqual(decide(c)['status'],'UNVERIFIED')
    def test_missing_route(self):
        c=self.candidate();del c['routes']['backups']
        self.assertEqual(decide(c)['status'],'UNVERIFIED')
    def test_denied_attempt_blocks_even_with_missing_route(self):
        c=self.candidate();del c['routes']['backups'];c['routes']['telemetry']['attempted_egress']=True
        self.assertEqual(decide(c)['status'],'BLOCKED')
    def test_offsite_derivative(self):
        c=self.candidate();c['routes']['embeddings']['site']='DC-B'
        self.assertEqual(decide(c)['status'],'BLOCKED')
    def test_unknown_route_site(self):
        c=self.candidate();c['routes']['weights']['site']=' unknown '
        self.assertEqual(decide(c)['status'],'UNVERIFIED')
    def test_malformed_candidate(self):
        self.assertEqual(decide(None)['status'],'UNVERIFIED')
    def test_unexpected_route_conflict(self):
        c=self.candidate();c['routes']['extra']=dict(site='DC-B',network=False,remote_operator=False,attempted_egress=False)
        self.assertEqual(decide(c)['status'],'BLOCKED')
    def test_caught_network_attempt_not_clean(self):
        from run_local import NetworkGuard
        guard=NetworkGuard()
        with self.assertRaises(RuntimeError):guard.deny('example.invalid')
        with self.assertRaises(RuntimeError):guard.require_clean()
    def test_placeholder_identity_not_evidence(self):
        for value in ('UNKNOWN',' unknown ','TBD','N/A','Unverified','unspecified','none','pending'):
            with self.subTest(value=value):
                c=self.candidate();c.update(build=value,evaluated_build=value,site=value)
                c['routes']['weights']['site']=value
                self.assertEqual(decide(c)['status'],'UNVERIFIED')
                c['routes']['telemetry']['attempted_egress']=True
                self.assertEqual(decide(c)['status'],'BLOCKED')
    def test_exact_staged_model_inventory(self):
        with TemporaryDirectory() as d:
            p=Path(d);(p/'a').write_text('safe')
            m={'model':'fixture','revision':'v1','files':{'a':hashlib.sha256(b'safe').hexdigest()}}
            (p/'manifest.json').write_text(json.dumps(m))
            (p/'.cache').mkdir()
            self.assertTrue(verify_manifest(p,m))
            for name in ('adapter_config.json','chat_template.jinja','extra.safetensors'):
                extra=p/name;extra.write_text('unlisted')
                with self.assertRaises(ValueError):verify_manifest(p,m)
                extra.unlink()
            (p/'unlisted').mkdir()
            with self.assertRaises(ValueError):verify_manifest(p,m)
            (p/'unlisted').rmdir()
            (p/'manifest.json').write_text('{}')
            with self.assertRaises(ValueError):verify_manifest(p,m)
            (p/'manifest.json').write_text(json.dumps(m))
            (p/'a').unlink()
            with self.assertRaises(ValueError):verify_manifest(p,m)
    def test_manifest_rejects_internal_symlink(self):
        with TemporaryDirectory() as d:
            p=Path(d);(p/'actual').write_text('safe');(p/'a').symlink_to(p/'actual')
            with self.assertRaises(ValueError):verify_manifest(p,{'files':{'a':hashlib.sha256(b'safe').hexdigest()}})

if __name__=='__main__':unittest.main()
