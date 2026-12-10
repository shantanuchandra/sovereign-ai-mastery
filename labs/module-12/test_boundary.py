import unittest
from boundary import assess,local_fixture,ROUTES

class BoundaryTests(unittest.TestCase):
    def test_complete_declaration_only_review(self):
        self.assertEqual(len(ROUTES),17)
        self.assertEqual(assess(local_fixture())['status'],'REVIEW_REQUIRED')
    def test_every_missing_route_unverified(self):
        for name in ROUTES:
            with self.subTest(name=name):
                routes=local_fixture();del routes[name]
                self.assertEqual(assess(routes)['status'],'UNVERIFIED')
    def test_every_prohibited_attempt_blocks(self):
        for name in ROUTES:
            with self.subTest(name=name):
                routes=local_fixture();routes[name]['attempted_egress']=True
                self.assertEqual(assess(routes)['status'],'BLOCKED')
    def test_offsite_derivative_dominates_missing(self):
        routes=local_fixture();routes['embeddings']['site']='BANK-B';del routes['support']
        result=assess(routes);self.assertEqual(result['status'],'BLOCKED');self.assertTrue(result['gaps'])
    def test_unknown_site_not_confirmed_conflict(self):
        routes=local_fixture();routes['backups']['site']='UNKNOWN'
        self.assertEqual(assess(routes)['status'],'UNVERIFIED')
    def test_malformed_flags_fail_closed(self):
        routes=local_fixture();routes['ocr']['network']='false'
        self.assertEqual(assess(routes)['status'],'UNVERIFIED')
    def test_undeclared_route_preserves_known_conflict(self):
        routes=local_fixture();routes['extra']={'site':'BANK-B'}
        self.assertEqual(assess(routes)['status'],'BLOCKED')
    def test_network_and_remote_support_veto(self):
        for key in ('network','remote_operator'):
            routes=local_fixture();routes['support'][key]=True
            self.assertEqual(assess(routes)['status'],'BLOCKED')
