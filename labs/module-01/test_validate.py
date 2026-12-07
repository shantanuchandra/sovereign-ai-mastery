import unittest
from validate import assess, PATHS
class LabTests(unittest.TestCase):
    def setUp(self):
        self.claim=dict(id='X',workload='W',scope='enterprise',dimension='territorial',owner='P',criterion='C',control='K',test='T',evidence={'status':'missing'})
    def test_missing_evidence_is_unverified(self):
        self.assertEqual(assess(self.claim)['status'],'UNVERIFIED')
    def test_missing_owner_is_invalid(self):
        self.claim['owner']=''
        self.assertEqual(assess(self.claim)['status'],'INVALID')
    def test_bad_scope_is_invalid(self):
        self.claim['scope']='universal'
        self.assertEqual(assess(self.claim)['status'],'INVALID')
    def test_test_record_is_not_compliance(self):
        self.claim['evidence']={'status':'tested','source':'mock','observed_at':'2026-11-17','outcome':'pass'}
        self.assertEqual(assess(self.claim)['status'],'REVIEW_REQUIRED')
    def test_adverse_observation_blocks_even_without_provenance(self):
        self.claim['evidence']={'status':'missing','outcome':'fail'}
        self.assertEqual(assess(self.claim)['status'],'BLOCKED')
    def test_dated_record_without_outcome_is_unverified(self):
        self.claim['evidence']={'status':'tested','source':'mock','observed_at':'2026-11-17'}
        self.assertEqual(assess(self.claim)['status'],'UNVERIFIED')
    def test_unknown_outcome_is_unverified(self):
        self.claim['evidence']={'status':'tested','source':'mock','observed_at':'2026-11-17','outcome':'unknown'}
        self.assertEqual(assess(self.claim)['status'],'UNVERIFIED')
    def test_invalid_outcome_is_invalid(self):
        self.claim['evidence']={'outcome':'approved'}
        self.assertEqual(assess(self.claim)['status'],'INVALID')
    def strict_claim(self, mode='premises'):
        self.claim['evidence']={'status':'tested','source':'mock','observed_at':'2026-12-07','outcome':'pass'}
        self.claim['boundary']={'mode':mode,'site':'PLANT-A','routes':[
            {'kind':kind,'site':'PLANT-A','network_scope':'internal' if mode=='premises' else 'none','prohibited_attempt':'none'}
            for kind in sorted(PATHS)]}
        return self.claim['boundary']['routes']
    def test_every_derivative_offsite_blocks(self):
        for kind in PATHS:
            with self.subTest(kind=kind):
                routes=self.strict_claim()
                next(r for r in routes if r['kind']==kind)['site']='PLANT-B'
                self.assertEqual(assess(self.claim)['status'],'BLOCKED')
    def test_external_and_denied_attempt_block(self):
        for field,value in [('network_scope','external'),('prohibited_attempt','blocked'),('prohibited_attempt','succeeded')]:
            with self.subTest(field=field,value=value):
                routes=self.strict_claim()
                routes[0][field]=value
                routes.pop()
                self.assertEqual(assess(self.claim)['status'],'BLOCKED')
    def test_airgap_internal_network_blocks(self):
        routes=self.strict_claim('airgap')
        routes[0]['network_scope']='internal'
        self.assertEqual(assess(self.claim)['status'],'BLOCKED')
    def test_missing_route_or_scope_is_unverified(self):
        routes=self.strict_claim()
        routes.pop()
        self.assertEqual(assess(self.claim)['status'],'UNVERIFIED')
        routes=self.strict_claim()
        routes[0]['network_scope']='unknown'
        self.assertEqual(assess(self.claim)['status'],'UNVERIFIED')
    def test_complete_strict_records_only_review_required(self):
        for mode in ('premises','airgap'):
            self.strict_claim(mode)
            self.assertEqual(assess(self.claim)['status'],'REVIEW_REQUIRED')
    def test_duplicate_route_invalid(self):
        routes=self.strict_claim()
        routes.append(dict(routes[0]))
        self.assertEqual(assess(self.claim)['status'],'INVALID')
if __name__=='__main__':unittest.main()