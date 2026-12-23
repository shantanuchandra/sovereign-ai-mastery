"""Adversarial tests for the fictional workflow register; no legal assurance."""
import copy
import json
from pathlib import Path
import unittest
from evaluate import evaluate_portfolio


class EvidenceGateTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name('cases.json').read_text())
        self.good = copy.deepcopy(self.data['workloads'][0])

    def evaluate(self, case):
        return evaluate_portfolio({'workloads': [case]})['results'][0]

    def test_complete_fictional_evidence_still_requires_review(self):
        result = self.evaluate(self.good)
        self.assertEqual(result['disposition'], 'REVIEW_REQUIRED')
        self.assertTrue(result['fictional_simulation'])

    def test_country_residency_does_not_satisfy_named_site(self):
        self.good['boundary'] = 'premises'
        self.good['flows'][0]['site'] = 'OTHER-SITE'
        self.assertEqual(self.evaluate(self.good)['disposition'], 'BLOCKED')

    def test_every_lifecycle_path_is_gated_independently(self):
        for i in range(len(self.good['flows'])):
            with self.subTest(path=self.good['flows'][i]['kind']):
                case = copy.deepcopy(self.good)
                case['boundary'] = 'premises'
                case['flows'][i]['site'] = 'OFFSITE-UAE'
                self.assertEqual(self.evaluate(case)['disposition'], 'BLOCKED')

    def test_airgap_forbids_inbound_activation_and_support_networks(self):
        for i in range(len(self.good['flows'])):
            case = copy.deepcopy(self.good)
            case['boundary'] = 'airgap'
            case['flows'][i].update(network=True, network_scope='internal')
            self.assertEqual(self.evaluate(case)['disposition'], 'BLOCKED')

    def test_named_site_internal_network_is_allowed(self):
        self.good['boundary'] = 'premises'
        self.good['flows'][0].update(network=True, network_scope='internal')
        self.assertEqual(self.evaluate(self.good)['disposition'], 'REVIEW_REQUIRED')

    def test_external_and_blocked_egress_are_vetoes_on_every_path(self):
        for boundary in ('premises', 'airgap'):
            for i in range(len(self.good['flows'])):
                for mutation in (
                    dict(network=True, network_scope='external'),
                    dict(egress_attempt='blocked'),
                    dict(egress_attempt='succeeded'),
                ):
                    with self.subTest(boundary=boundary, path=i, mutation=mutation):
                        case = copy.deepcopy(self.good)
                        case['boundary'] = boundary
                        case['flows'][i].update(mutation)
                        self.assertEqual(self.evaluate(case)['disposition'], 'BLOCKED')

    def test_unknown_network_or_egress_is_unverified(self):
        self.good['boundary'] = 'premises'
        self.good['flows'][0].update(network=True, network_scope='unknown')
        self.assertEqual(self.evaluate(self.good)['disposition'], 'UNVERIFIED')
        self.good['flows'][0].update(network=False, network_scope='none')
        del self.good['flows'][0]['egress_attempt']
        self.assertEqual(self.evaluate(self.good)['disposition'], 'UNVERIFIED')

    def test_conflicting_network_scope_rejected(self):
        self.good['flows'][0].update(network=False, network_scope='external')
        with self.assertRaises(ValueError):
            self.evaluate(self.good)

    def test_unknown_destination_does_not_pass(self):
        self.good['flows'][0]['country'] = 'UNKNOWN'
        self.assertEqual(self.evaluate(self.good)['disposition'], 'UNVERIFIED')

    def test_missing_backup_is_unverified(self):
        self.good['flows'] = [x for x in self.good['flows'] if x['kind'] != 'backup']
        self.assertEqual(self.evaluate(self.good)['disposition'], 'UNVERIFIED')

    def test_contract_or_transfer_mechanism_does_not_override_boundary(self):
        self.good['flows'][0]['country'] = 'OUTSIDE'
        self.good['transfer_review'] = 'reviewed'
        self.assertEqual(self.evaluate(self.good)['disposition'], 'BLOCKED')

    def test_missing_or_rejected_legal_review_is_not_approval(self):
        self.good['legal_review'] = 'pending'
        self.assertEqual(self.evaluate(self.good)['disposition'], 'UNVERIFIED')
        self.good['legal_review'] = 'rejected'
        self.assertEqual(self.evaluate(self.good)['disposition'], 'BLOCKED')

    def test_recorded_test_failure_blocks_even_if_all_reviews_complete(self):
        self.good['flows'][0]['observation']['outcome'] = 'fail'
        self.assertEqual(self.evaluate(self.good)['disposition'], 'BLOCKED')

    def test_claimed_review_without_provenance_is_unverified(self):
        self.good['review_record']['reference'] = ''
        self.assertEqual(self.evaluate(self.good)['disposition'], 'UNVERIFIED')
        self.good['flows'][0]['observation']['evidence'] = ''
        self.assertEqual(self.evaluate(self.good)['disposition'], 'UNVERIFIED')

    def test_invalid_schema_and_duplicate_ids_fail_closed(self):
        for mutate in (
            lambda c: c.update(boundary='magic'),
            lambda c: c['flows'][0].update(network='false'),
            lambda c: c['flows'][0].update(kind='unrecognised'),
            lambda c: c['flows'].append(copy.deepcopy(c['flows'][0])),
            lambda c: c.update(legal_review='approved-by-score'),
        ):
            case = copy.deepcopy(self.good)
            mutate(case)
            with self.assertRaises(ValueError):
                self.evaluate(case)
        with self.assertRaises(ValueError):
            evaluate_portfolio({'workloads': [self.good, self.good]})

    def test_non_evidence_placeholders_and_malformed_dates_stay_unverified(self):
        for field in ('reviewer', 'reference', 'date'):
            for value in ('pending', ' Unknown ', 'TBD', 'not reviewed', 'N/A', 'null'):
                with self.subTest(field=field, value=value):
                    case = copy.deepcopy(self.good)
                    case['review_record'][field] = value
                    self.assertEqual(self.evaluate(case)['disposition'], 'UNVERIFIED')
        for value in ('2026-02-30', '20261122', 'yesterday', '2026-11-22T12:30:00Z'):
            for location in ('review_record', 'observation'):
                with self.subTest(value=value, location=location):
                    case = copy.deepcopy(self.good)
                    record = case['review_record'] if location == 'review_record' else case['flows'][0]['observation']
                    record['date'] = value
                    self.assertEqual(self.evaluate(case)['disposition'], 'UNVERIFIED')

    def test_incomplete_review_provenance_cannot_mask_hard_veto(self):
        for boundary in ('premises', 'airgap'):
            for i in range(len(self.good['flows'])):
                with self.subTest(boundary=boundary, route=i):
                    case = copy.deepcopy(self.good)
                    case['boundary'] = boundary
                    case['review_record']['reference'] = 'pending'
                    case['flows'][i]['observation']['date'] = '2026-02-30'
                    case['flows'][i]['egress_attempt'] = 'blocked'
                    out = self.evaluate(case)
                    self.assertEqual(out['disposition'], 'BLOCKED')
                    self.assertTrue(out['evidence_gaps'])

    def test_case_insensitive_unknown_route_is_a_gap_not_known_export(self):
        for field in ('country', 'site'):
            case = copy.deepcopy(self.good)
            case['boundary'] = 'premises'
            case['flows'][0][field] = ' unknown '
            out = self.evaluate(case)
            self.assertEqual(out['disposition'], 'UNVERIFIED')
            self.assertFalse(out['hard_failures'])

    def test_expected_scenario_dispositions(self):
        report = evaluate_portfolio(self.data)
        self.assertEqual({r['id']: r['disposition'] for r in report['results']},
                         self.data['expected'])


if __name__ == '__main__':
    unittest.main()
