import copy
import json
import unittest
from pathlib import Path
from defense import *

class DefenseTests(unittest.TestCase):
    def test_baseline_is_draft_not_approval(self):
        self.assertEqual(assess(fixture())['decision'], 'DRAFT_REHEARSAL_ONLY')
        self.assertEqual(assess(fixture())['mastery'], 'NOT_ASSESSED')
    def test_every_external_path_dominates_gap(self):
        for name in PATHS + ('unclassified-copy',):
            with self.subTest(name=name):
                x=fixture(); x['boundary']['paths'][name]='external'; x['claims']=None
                self.assertEqual(assess(x)['decision'],'BLOCKED')
    def test_missing_routes_are_not_pass(self):
        for name in PATHS:
            x=fixture(); del x['boundary']['paths'][name]
            self.assertEqual(assess(x)['decision'],'UNVERIFIED')
    def test_airgap_conflict(self):
        for field,value in [('operator','remote'),('network','internet'),('media_review',False)]:
            x=fixture(); x['boundary'][field]=value; x['claims']=[]
            self.assertEqual(assess(x)['decision'],'BLOCKED')
    def test_bad_build_and_dates(self):
        for field,value in [('build','old'),('checked','2026-11-29'),('expires','2026-11-27'),('checked','2026-11-28junk')]:
            x=fixture(); x['claims'][0][field]=value
            self.assertEqual(assess(x)['decision'],'UNVERIFIED')
    def test_unknown_claim_state_and_scope(self):
        for field,value in [('state','approved'),('state','unverified'),('owner',''),('scope',None),('artifact',[])]:
            x=fixture(); x['claims'][0][field]=value
            self.assertEqual(assess(x)['decision'],'UNVERIFIED')
    def test_malformed_and_duplicates(self):
        for value in (None,[],1,{}, {'claims':[None]}): self.assertEqual(assess(value)['decision'],'UNVERIFIED')
        x=fixture(); x['claims'].append(copy.deepcopy(x['claims'][0])); self.assertEqual(assess(x)['decision'],'UNVERIFIED')
    def test_synthetic_evidence_never_becomes_observed(self):
        x=fixture(); assess(x); self.assertEqual(x['claims'][0]['state'],'synthetic')
    def test_bad_budget(self):
        for n in (True,0,-1,10**400,float('inf'),float('nan'),'20'):
            with self.assertRaises(ValueError): Rehearsal(fixture(),n)
    def test_time_and_references(self):
        clock=[10.0];r=Rehearsal(fixture(),10,lambda:clock[0]);clock[0]=15
        self.assertEqual(r.answer('CTO','A bounded answer',['C1'])['elapsed_seconds'],5)
        with self.assertRaises(ValueError):r.answer('CISO','A',['missing'])
        clock[0]=21
        with self.assertRaises(ValueError):r.answer('CISO','A',['C1'])
        self.assertEqual(len(r.turns),1)
    def test_roles_answers_and_duplicate(self):
        r=Rehearsal(fixture())
        for args in [('CEO','A',['C1']),('CTO','', ['C1']),('CTO','A',None)]:
            with self.assertRaises(ValueError):r.answer(*args)
        r.answer('CTO','A',['C1'])
        with self.assertRaises(ValueError):r.answer('CTO','Again',['C1'])
    def test_defensive_copy(self):
        x=fixture();r=Rehearsal(x);x['build']='changed';t=r.answer('CTO','A',['C1']);t['claim_ids'].clear()
        report=r.report();report['turns'].clear();self.assertEqual(len(r.turns),1);self.assertEqual(r.bundle['build'],'course-fixture-24-v3')
    def test_demo_actual_clock_and_scope(self):
        r=demo();self.assertTrue(r['complete_role_coverage']);self.assertTrue(r['within_budget']);self.assertEqual(len(r['turns']),5)
        self.assertEqual(r['conflicting_counterfactual']['decision'],'BLOCKED');self.assertEqual(r['assessment'],'STRUCTURE_ONLY_NOT_HUMAN_MASTERY')
    def test_malformed_constructor_and_claims(self):
        for x in (None, [], 4, {'bad': float('nan')}):
            with self.assertRaises((ValueError, TypeError)): Rehearsal(x)
        r=Rehearsal({'claims':None})
        with self.assertRaises(ValueError):r.answer('CTO','A',['C1'])
        self.assertEqual(r.turns,[])
    def test_interactive_cli_programmatic_smoke(self):
        import subprocess,sys
        result=subprocess.run([sys.executable,str(Path(__file__).with_name('defense.py')),'--rehearse'],input='Synthetic answer\nC1\n'*5,text=True,capture_output=True,timeout=10,check=True)
        record=json.loads(result.stdout[result.stdout.index('{\n'):])
        self.assertEqual(record['answer_origin'],'INTERACTIVE_INPUT_NOT_AUTHENTICATED')
        self.assertTrue(record['complete_role_coverage'])
        self.assertEqual(record['assessment'],'STRUCTURE_ONLY_NOT_HUMAN_MASTERY')
    def test_fixed_airgap_cannot_be_relabeled(self):
        x=fixture();x['boundary'].update(airgap=False,network='internet',media_review=False)
        self.assertEqual(assess(x)['decision'],'BLOCKED')
    def test_extra_malformed_paths_and_update_review(self):
        for value in ([],None,'unknown'):
            x=fixture();x['boundary']['paths']['extra']=value
            self.assertEqual(assess(x)['decision'],'UNVERIFIED')
            x['boundary']['paths']['activation']='external'
            self.assertEqual(assess(x)['decision'],'BLOCKED')
        x=fixture();x['boundary']['offline_update_review']=False
        self.assertEqual(assess(x)['decision'],'BLOCKED')
    def test_blank_ids_and_nonfinite_report_clock(self):
        x=fixture();x['claims'][0]['id']='   '
        self.assertEqual(assess(x)['decision'],'UNVERIFIED')
        r=Rehearsal(x)
        with self.assertRaises(ValueError):r.answer('CTO','A',['   '])
        clock=[0];r=Rehearsal(fixture(),clock=lambda:clock[0]);clock[0]=float('nan')
        with self.assertRaises(ValueError):r.report()
    def test_retained_observation(self):
        r=json.loads(Path(__file__).with_name('observed-defense-run.json').read_text())
        self.assertEqual(r['gate'],assess(historical_fixture(), historical=True));self.assertEqual(r['bundle_sha256'],fingerprint(historical_fixture()))
        self.assertTrue(r['complete_role_coverage']);self.assertEqual([t['role'] for t in r['turns']],list(ROLES))
        self.assertTrue(all(type(t['elapsed_seconds']) is float and 0<=t['elapsed_seconds']<=r['budget_seconds'] for t in r['turns']))
        self.assertEqual(r['conflicting_counterfactual']['decision'],'BLOCKED')
    def test_named_site_and_attempts(self):
        for name in CURRENT_PATHS + ('extra',):
            x=fixture(); x['boundary']['paths'][name]=SITE
            x['boundary']['attempts'][name]=[{'destination':SITE,'transport':'network','outcome':'denied'}]
            x['claims']=None
            self.assertEqual(assess(x)['decision'],'BLOCKED')
            x['boundary']['attempts'][name]=[{'destination':'external','transport':'offline-media','outcome':'denied'}]
            self.assertEqual(assess(x)['decision'],'BLOCKED')
    def test_unknown_boundary_fields_create_gaps_without_hiding_conflicts(self):
        x=fixture(); x['boundary']['undeclared_route']={'destination':'unreviewed'}
        result=assess(x)
        self.assertEqual(result['decision'],'UNVERIFIED')
        self.assertIn('boundary:unknown-fields',result['gaps'])
        x['boundary']['attempts']['diagnostics']=[{'destination':SITE,'transport':'network','outcome':'denied'}]
        result=assess(x)
        self.assertEqual(result['decision'],'BLOCKED')
        self.assertIn('boundary:unknown-fields',result['gaps'])
        self.assertIn('attempt_network:diagnostics',result['conflicts'])
    def test_missing_attempts_and_wrong_site(self):
        x=fixture(); del x['boundary']['attempts']['cache']
        self.assertEqual(assess(x)['decision'],'UNVERIFIED')
        x['boundary']['site']='OTHER-BUILDING'
        self.assertEqual(assess(x)['decision'],'BLOCKED')
    def test_extra_unpaired_placement(self):
        x=fixture(); x['boundary']['paths']['extra']=SITE
        self.assertEqual(assess(x)['decision'],'UNVERIFIED')
    def test_missing_or_invalid_attempt_outcome_transport(self):
        for row in (
            {'destination':SITE,'transport':'offline-media'},
            {'destination':SITE,'transport':'offline-media','outcome':'unknown'},
            {'destination':SITE,'outcome':'denied'},
            {'destination':SITE,'network':False,'outcome':'denied'},
            {'destination':SITE,'transport':'offline-media','outcome':'denied','extra':True}):
            x=fixture();x['boundary']['attempts']['updates']=[row]
            self.assertEqual(assess(x)['decision'],'UNVERIFIED')
    def test_known_conflicts_dominate_invalid_attempts(self):
        for row in (
            {'destination':SITE,'transport':'network'},
            {'destination':'external','transport':'offline-media'},
            {'destination':SITE,'network':True}):
            x=fixture();x['claims']=None;x['boundary']['attempts']['diagnostics']=[None,row]
            self.assertEqual(assess(x)['decision'],'BLOCKED')
    def test_all_current_protected_categories_required(self):
        for name in CURRENT_PATHS:
            for inventory in ('paths','attempts'):
                x=fixture();del x['boundary'][inventory][name]
                self.assertEqual(assess(x)['decision'],'UNVERIFIED')
    def test_reviewed_offline_same_site_scope(self):
        for result in ('denied','succeeded'):
            x=fixture();x['boundary']['attempts']['updates']=[{'destination':SITE,'transport':'offline-media','outcome':result}]
            self.assertEqual(assess(x)['decision'],'DRAFT_REHEARSAL_ONLY')
    def test_retained_v2_is_historical_not_current(self):
        r=json.loads(Path(__file__).with_name('observed-defense-run-v2.json').read_text())
        self.assertEqual(r['bundle_sha256'],fingerprint(previous_fixture()))
        self.assertNotEqual(r['bundle_sha256'],fingerprint(fixture()))
        self.assertEqual(r['gate']['decision'],'DRAFT_REHEARSAL_ONLY')
        self.assertEqual(r['assessment'],'STRUCTURE_ONLY_NOT_HUMAN_MASTERY')
        self.assertEqual(r['conflicting_counterfactual']['decision'],'BLOCKED')
        self.assertEqual([t['role'] for t in r['turns']],list(ROLES))
    def test_retained_v3_matches_current_bundle(self):
        r=json.loads(Path(__file__).with_name('observed-defense-run-v3.json').read_text())
        self.assertEqual(r['bundle_sha256'],fingerprint(fixture()))
        self.assertEqual(r['gate'],assess(fixture()))
        self.assertEqual(r['conflicting_counterfactual']['decision'],'BLOCKED')
        self.assertIn('attempt_network:diagnostics',r['conflicting_counterfactual']['conflicts'])
        self.assertEqual([t['role'] for t in r['turns']],list(ROLES))
        self.assertTrue(r['synthetic_answers'])
        self.assertEqual(r['assessment'],'STRUCTURE_ONLY_NOT_HUMAN_MASTERY')
if __name__=='__main__':unittest.main()
