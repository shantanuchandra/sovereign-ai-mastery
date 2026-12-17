import copy
import json
import unittest
from pathlib import Path
from blueprint import ARTIFACTS, REQS, demo, fixture, plan_id, validate

class BlueprintTests(unittest.TestCase):
    def setUp(self): self.p=fixture()
    def test_complete(self): self.assertEqual(validate(self.p)['decision'],'READY_FOR_MVP_REVIEW')
    def test_region_alternative(self): self.assertEqual(validate(fixture('approved-region'))['decision'],'READY_FOR_MVP_REVIEW')
    def test_no_production_approval(self): self.assertIs(validate(self.p)['production_approval'],False)
    def test_every_external_artifact(self):
        for artifact in (*ARTIFACTS,'extra-support-copy'):
            with self.subTest(artifact=artifact):
                p=copy.deepcopy(self.p); p['paths'][artifact]='domestic-other-building'; p['evidence']=[]
                self.assertEqual(validate(p)['decision'],'BLOCKED')
    def test_every_missing_artifact(self):
        for artifact in ARTIFACTS:
            p=copy.deepcopy(self.p); del p['paths'][artifact]
            self.assertEqual(validate(p)['decision'],'UNKNOWN')
    def test_external_node(self):
        self.p['graph']['nodes'][0]['location']='remote'
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_external_flow(self):
        self.p['graph']['flows'][0]['location']='outside'
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_malformed_inventory_does_not_hide_network(self):
        self.p['paths']=None;self.p['offline']['network']='internet'
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_failed_offline_reviews(self):
        for key in ('media_review','update_review','operator_review'):
            p=copy.deepcopy(self.p);p['offline'][key]=False;p['evidence']=[]
            self.assertEqual(validate(p)['decision'],'BLOCKED')
    def test_unknown_offline_reviews(self):
        self.p['offline']['media_review']=None
        self.assertEqual(validate(self.p)['decision'],'UNKNOWN')
    def test_region_rejected(self):
        self.p=fixture('approved-region');self.p['buyer']['placement_review']=False
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_missing_evidence_each_requirement(self):
        for rid in REQS:
            p=copy.deepcopy(self.p);p['evidence']=[r for r in p['evidence'] if r['requirement_id']!=rid]
            self.assertEqual(validate(p)['decision'],'UNKNOWN')
    def test_failed_evidence_dominates_missing(self):
        self.p['evidence'][0]={'requirement_id':'R1','status':'FAIL'}
        self.p['evidence'].pop()
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_wrong_build(self):
        self.p['evidence'][0]['build_id']='a'*64
        self.assertEqual(validate(self.p)['decision'],'UNKNOWN')
    def test_wrong_blueprint_binding(self):
        self.p['evidence'][0]['blueprint_id']='a'*64
        self.assertEqual(validate(self.p)['decision'],'UNKNOWN')
    def test_changed_graph_invalidates_identity(self):
        self.p['graph']['nodes'][0]['owner']='new-owner'
        self.assertIn('blueprint:identity',validate(self.p)['unknowns'])
    def test_bad_build_values(self):
        for val in (None,[],True,'','a'*63,'x'*64,10**400):
            p=copy.deepcopy(self.p);p['build_id']=val
            self.assertEqual(validate(p)['decision'],'UNKNOWN')
    def test_invalid_dates(self):
        for val in (None,{},True,'2026-11-29','2026-02-30'):
            p=copy.deepcopy(self.p);p['evidence'][0]['observed_at']=val
            self.assertEqual(validate(p)['decision'],'UNKNOWN')
    def test_missing_provenance(self):
        self.p['evidence'][0]['artifact']=''
        self.assertEqual(validate(self.p)['decision'],'UNKNOWN')
    def test_duplicate_evidence(self):
        self.p['evidence'].append(copy.deepcopy(self.p['evidence'][0]))
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_duplicate_requirements(self):
        self.p['requirements'].append(copy.deepcopy(self.p['requirements'][0]))
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_dangling_edge(self):
        self.p['graph']['flows'][0]['to']='absent'
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_missing_required_flow(self):
        self.p['graph']['flows'].pop()
        self.assertEqual(validate(self.p)['decision'],'UNKNOWN')
    def test_duplicate_node(self):
        self.p['graph']['nodes'].append(copy.deepcopy(self.p['graph']['nodes'][0]))
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_auth_cannot_be_optional(self):
        self.p['contracts'][0]['auth']='optional';self.p['evidence']=[]
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_contract_mutation_changes_identity(self):
        self.p['contracts'][0]['path']='/new'
        self.assertNotEqual(plan_id(self.p),self.p['blueprint_id'])
    def test_malformed_top_level(self):
        for p in (None,[],42): self.assertEqual(validate(p)['decision'],'UNKNOWN')
    def test_unknown_preserved(self):
        self.p['evidence'][0]['status']='UNKNOWN'
        self.assertEqual(validate(self.p)['decision'],'UNKNOWN')
    def test_no_mutation(self):
        before=copy.deepcopy(self.p);validate(self.p);self.assertEqual(before,self.p)
    def test_bank_boundary_cannot_be_relabeled(self):
        self.p=fixture('approved-region');self.p['buyer']['id']='BANK-A'
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_unknown_top_level_field(self):
        self.p['hidden_remote_route']='external'
        self.assertEqual(validate(self.p)['decision'],'UNKNOWN')
    def test_external_approved_region_route(self):
        self.p=fixture('approved-region');self.p['paths']['support']='unapproved-region'
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def rebind_design(self, plan):
        plan['blueprint_id']=plan_id(plan)
        for record in plan['evidence']:
            record['blueprint_id']=plan['blueprint_id']
    def test_unattributed_failure_blocks_with_complete_coverage(self):
        self.p['evidence'].append({'status':'FAIL'})
        result=validate(self.p)
        self.assertEqual(result['decision'],'BLOCKED')
        self.assertIn('evidence:unattributed:failed',result['conflicts'])
    def test_unattributed_failure_dominates_missing_evidence(self):
        for rid in (None,'',[], '   '):
            with self.subTest(requirement_id=rid):
                p=copy.deepcopy(self.p)
                p['evidence']=[{'requirement_id':rid,'status':'FAIL'}]
                result=validate(p)
                self.assertEqual(result['decision'],'BLOCKED')
                self.assertIn('evidence:unattributed:failed',result['conflicts'])
    def test_unknown_contract_field_rejected_after_rebinding(self):
        for key,value in (('auth_optional',True),('undeclared_flag',False)):
            with self.subTest(key=key):
                p=copy.deepcopy(self.p);p['contracts'][0][key]=value
                self.rebind_design(p)
                result=validate(p)
                self.assertEqual(result['decision'],'BLOCKED')
                self.assertIn('contract:query:unknown-fields',result['conflicts'])
                self.assertNotIn('blueprint:identity',result['unknowns'])
    def test_wrong_flow_artifact_rejected_after_rebinding(self):
        self.p['graph']['flows'][0]['artifact']='health-only'
        self.rebind_design(self.p)
        result=validate(self.p)
        self.assertEqual(result['decision'],'BLOCKED')
        self.assertIn('graph:flow-contract',result['conflicts'])
        self.assertIn('graph:required-flows',result['unknowns'])
        self.assertNotIn('blueprint:identity',result['unknowns'])
    def test_unexpected_flow_rejected_after_rebinding(self):
        self.p['graph']['flows'].append({'from':'gateway','to':'model','artifact':'unfiltered-context','location':'onsite'})
        self.rebind_design(self.p)
        self.assertIn('graph:flow-contract',validate(self.p)['conflicts'])
    def test_duplicate_typed_flow_rejected(self):
        self.p['graph']['flows'].append(copy.deepcopy(self.p['graph']['flows'][0]))
        self.assertIn('graph:duplicate-flow',validate(self.p)['conflicts'])
    def test_named_site_cannot_be_rebound(self):
        self.p['buyer']['site']='OTHER-BUILDING'
        self.rebind_design(self.p)
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_every_denied_external_attempt(self):
        for key in ARTIFACTS:
            p=copy.deepcopy(self.p);p['attempts'][key]=[{'destination':'outside-building','transport':'offline-media','outcome':'denied'}]
            p['evidence']=[]
            self.assertEqual(validate(p)['decision'],'BLOCKED')
    def test_airgap_network_even_to_same_site(self):
        for outcome in ('denied','succeeded',None):
            p=copy.deepcopy(self.p);p['attempts']['activation']=[{'destination':p['buyer']['site'],'transport':'network','outcome':outcome}]
            self.rebind_design(p)
            self.assertEqual(validate(p)['decision'],'BLOCKED')
    def test_missing_and_extra_attempt_inventory(self):
        del self.p['attempts']['logs']
        self.p['paths']['extra']=self.p['buyer']['site']
        self.rebind_design(self.p)
        self.assertEqual(validate(self.p)['decision'],'UNKNOWN')
        self.assertIn('attempts:extra',validate(self.p)['unknowns'])
        self.p['attempts']['unpaired']=[]
        self.rebind_design(self.p)
        self.assertIn('path:unpaired',validate(self.p)['unknowns'])
    def test_conflict_survives_malformed_sibling(self):
        self.p['paths']=None
        self.p['attempts']['support']=[None,{'destination':'outside','transport':'network','outcome':None}]
        self.assertEqual(validate(self.p)['decision'],'BLOCKED')
    def test_region_attempt_is_not_external_permission(self):
        p=fixture('approved-region')
        p['attempts']['support']=[{'destination':'outside','transport':'network','outcome':'denied'}]
        self.rebind_design(p)
        self.assertEqual(validate(p)['decision'],'BLOCKED')
    def test_attempt_inventory_changes_identity(self):
        self.p['attempts']['media']=[{'destination':self.p['buyer']['site'],'transport':'offline-media','outcome':'succeeded'}]
        self.assertNotEqual(plan_id(self.p),self.p['blueprint_id'])
        self.assertEqual(validate(self.p)['decision'],'UNKNOWN')
    def test_expected_v2_run(self):
        self.assertEqual(demo(),json.loads(Path(__file__).with_name('expected-blueprint-v2.json').read_text()))
if __name__=='__main__':unittest.main()
