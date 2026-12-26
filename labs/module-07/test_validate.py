import copy,json,unittest
from pathlib import Path
from validate import validate,mermaid,PATHS,PLANES

class GraphTests(unittest.TestCase):
    def setUp(self):self.graph=json.loads(Path(__file__).with_name('factory.json').read_text())
    def test_complete_declarations_require_review(self):self.assertEqual(validate(self.graph)['status'],'REVIEW_REQUIRED')
    def test_every_lifecycle_network_path_blocks_airgap(self):
        for kind in PATHS:
            g=copy.deepcopy(self.graph);next(e for e in g['edges'] if e['kind']==kind)['transport']='network'
            self.assertEqual(validate(g)['status'],'BLOCKED',kind)
    def test_every_component_plane_is_scoped(self):
        for plane in PLANES:
            g=copy.deepcopy(self.graph);next(n for n in g['nodes'] if n['plane']==plane)['site']='CAMPUS-B'
            self.assertEqual(validate(g)['status'],'BLOCKED',plane)
    def test_country_scope_differs_from_premises(self):
        self.graph['boundary']='country';self.graph['nodes'][0]['site']='CAMPUS-B'
        self.assertEqual(validate(self.graph)['status'],'REVIEW_REQUIRED')
        self.graph['nodes'][0]['country']='OTHER'
        self.assertEqual(validate(self.graph)['status'],'BLOCKED')
    def test_duplicate_node_cannot_hide_known_offsite_copy(self):
        duplicate=copy.deepcopy(self.graph['nodes'][0]);duplicate['site']='OFFSITE'
        self.graph['nodes'].append(duplicate)
        r=validate(self.graph);self.assertEqual(r['status'],'BLOCKED');self.assertTrue(any('duplicate_node' in g for g in r['gaps']))
    def test_missing_path_and_dangling_reference_are_gaps(self):
        self.graph['edges'].pop();self.graph['edges'][0]['to']='missing'
        self.assertEqual(validate(self.graph)['status'],'UNVERIFIED')
    def test_stale_build_and_failed_test_precedence(self):
        self.graph['edges'][0]['build_id']='old'
        self.assertEqual(validate(self.graph)['status'],'UNVERIFIED')
        self.graph['edges'][1]['outcome']='fail'
        self.assertEqual(validate(self.graph)['status'],'BLOCKED')
    def test_zone_crossing_requires_explicit_authorization(self):
        next(e for e in self.graph['edges'] if e['kind']=='diagnostics')['authorization']='implicit'
        self.assertEqual(validate(self.graph)['status'],'UNVERIFIED')
    def test_protected_derivative_cannot_drop_label(self):
        self.graph['edges'][0]['protected']=False
        self.assertTrue(any('protection_downgrade' in g for g in validate(self.graph)['gaps']))
    def test_malformed_records_do_not_become_review_ready(self):
        for obj in [None,[],42,{'nodes':[None,{'id':[],'plane':[]}],'edges':[None,{'from':[],'kind':[]}]}]:
            self.assertEqual(validate(obj)['status'],'UNVERIFIED')
    def test_unknown_path_retains_network_conflict(self):
        self.graph['edges'][0].update(kind='unknown',transport='network')
        self.assertEqual(validate(self.graph)['status'],'BLOCKED')
    def test_missing_plane_is_unverified(self):
        self.graph['nodes']=[n for n in self.graph['nodes'] if n['plane']!='management']
        self.assertIn('missing_plane:management',validate(self.graph)['gaps'])
    def test_export_is_deterministic_and_injection_resistant(self):
        self.graph['nodes'].append({'id':'x"]\nclick x "https://evil.invalid"'})
        output=mermaid(self.graph)
        self.assertNotIn('evil.invalid',output);self.assertEqual(output,mermaid(self.graph))
        self.assertIn('updates',output)
    def test_each_lifecycle_denied_or_succeeded_network_attempt_blocks(self):
        for kind in PATHS:
            for boundary,scope in [('airgap','internal'),('airgap','external'),('premises','external')]:
                for attempt in ('denied','succeeded'):
                    with self.subTest(kind=kind,boundary=boundary,scope=scope,attempt=attempt):
                        g=copy.deepcopy(self.graph);g['boundary']=boundary
                        next(e for e in g['edges'] if e['kind']==kind).update(scope=scope,attempt=attempt)
                        self.assertEqual(validate(g)['status'],'BLOCKED')
    def test_denied_permitted_route_leaves_gap(self):
        for i,edge in enumerate(self.graph['edges']):
            for boundary,scope in [('premises','internal'),('country','internal'),('country','external')]:
                for transport in ('network','local','media'):
                    with self.subTest(kind=edge['kind'],boundary=boundary,scope=scope,transport=transport):
                        g=copy.deepcopy(self.graph);g['boundary']=boundary
                        g['edges'][i].update(scope=scope,attempt='denied',transport=transport)
                        result=validate(g)
                        self.assertEqual(result['status'],'UNVERIFIED')
                        self.assertIn(f'edge:{i}:denied_route',result['gaps'])
                        self.assertFalse(result['blockers'])
    def test_unattempted_network_route_is_not_favorable_evidence(self):
        for i,edge in enumerate(self.graph['edges']):
            for transport in ('network','local','media'):
                with self.subTest(kind=edge['kind'],transport=transport):
                    g=copy.deepcopy(self.graph);g['boundary']='premises'
                    g['edges'][i].update(scope='internal',attempt='none',transport=transport)
                    result=validate(g)
                    self.assertEqual(result['status'],'UNVERIFIED')
                    self.assertIn(f'edge:{i}:route_consistency',result['gaps'])
    def test_scope_and_attempt_evidence_and_precedence(self):
        for field in ('scope','attempt'):
            for value in (None,[],{},'unknown'):
                g=copy.deepcopy(self.graph);g['edges'][0][field]=value
                self.assertEqual(validate(g)['status'],'UNVERIFIED')
                g['edges'][1].update(scope='external',attempt='denied')
                self.assertEqual(validate(g)['status'],'BLOCKED')
        self.graph['boundary']='premises'
        self.graph['edges'][0].update(scope='none',attempt='denied')
        self.assertEqual(validate(self.graph)['status'],'UNVERIFIED')
    def test_malformed_node_id_cannot_hide_known_offsite_location(self):
        for bad in (None,[],{},'INVALID'):
            g=copy.deepcopy(self.graph)
            g['nodes'].append(dict(id=bad,site='OFFSITE',country='UAE'))
            self.assertEqual(validate(g)['status'],'BLOCKED')
    def test_premises_internal_network_and_external_scope(self):
        self.graph['boundary']='premises'
        self.graph['edges'][0].update(scope='internal',transport='network',attempt='succeeded')
        self.assertEqual(validate(self.graph)['status'],'REVIEW_REQUIRED')
        self.graph['edges'][0]['scope']='external'
        self.assertEqual(validate(self.graph)['status'],'BLOCKED')
    def test_contradictory_route_scope_is_unverified(self):
        g=copy.deepcopy(self.graph);g['boundary']='country'
        g['edges'][0].update(scope='internal',transport='local',attempt='none')
        self.assertIn('edge:0:route_consistency',validate(g)['gaps'])
        g['edges'][0].update(transport='network',attempt='succeeded')
        next(n for n in g['nodes'] if n['id']==g['edges'][0]['to'])['site']='CAMPUS-B'
        self.assertIn('edge:0:scope_site_mismatch',validate(g)['gaps'])
        self.assertEqual(validate(g)['status'],'UNVERIFIED')
    def test_protected_edge_requires_destination_protection(self):
        for value in (False,None):
            g=copy.deepcopy(self.graph)
            next(n for n in g['nodes'] if n['id']==g['edges'][0]['to'])['protected']=value
            self.assertIn('edge:0:destination_protection',validate(g)['gaps'])
            self.assertEqual(validate(g)['status'],'UNVERIFIED')
    def test_input_is_not_mutated_and_acceptance_does_not_override(self):
        original=copy.deepcopy(self.graph);validate(self.graph);self.assertEqual(original,self.graph)
        self.graph['edges'][0]['transport']='network';self.graph['acceptance']='CEO approved'
        self.assertEqual(validate(self.graph)['status'],'BLOCKED')

if __name__=='__main__':unittest.main()
