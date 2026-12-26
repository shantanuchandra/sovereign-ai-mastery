"""V03 teaching-source edition and boundary regressions, not live legal verification."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
MP = ROOT / 'reviews/module-05/v03-source-register-2026-12-23.json'
C4 = ROOT / 'chapters/04-uae-gcc-global-sovereign-ai-ecosystems.md'
C5 = ROOT / 'chapters/05-laws-regulation-jurisdiction.md'
K5 = ROOT / 'assessments/solutions/05-laws-regulation-jurisdiction-solutions.md'


class V03SourceContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.register = json.loads(MP.read_text())
        cls.rows = {row['id']: row for row in cls.register['records']}
        cls.c4, cls.c5, cls.key = (p.read_text() for p in (C4, C5, K5))

    def test_register_complete_and_not_an_independent_approval(self):
        self.assertEqual(self.register['as_of'], '2026-12-23')
        self.assertEqual(self.register['independent_legal_approval'], 'PENDING')
        self.assertEqual(len(self.rows), len(self.register['records']))
        self.assertEqual(set(self.rows), {
            'UAE-FED', 'UAE-HEALTH', 'UAE-BANK', 'DIFC-LAW', 'DIFC-REG',
            'ADGM', 'KSA-LAW', 'KSA-TRANSFER-2024', 'KSA-TRANSFER-2023',
            'EU-GDPR', 'EU-AIA', 'UAE-EXEC',
        })
        for ident, row in self.rows.items():
            with self.subTest(ident=ident):
                self.assertIn(row['status'], ('TEXT_VERIFIED', 'HISTORICAL_ONLY', 'NOT_LOCATED'))
                for field in ('regime', 'edition', 'primary', 'pinpoints', 'limit', 'owner'):
                    self.assertTrue(row[field], field)
                for url in row['primary']:
                    parsed = urlsplit(url)
                    self.assertEqual(parsed.scheme, 'https')
                    self.assertIn(parsed.hostname, {
                        'www.uaelegislation.gov.ae', 'uaelegislation.gov.ae',
                        'rulebook.centralbank.ae', 'assets.difc.com', 'www.difc.com',
                        'en.adgm.thomsonreuters.com', 'dgp.sdaia.gov.sa',
                        'laws.boe.gov.sa', 'www.uqn.gov.sa', 'sdaia.gov.sa',
                        'eur-lex.europa.eu',
                    })

    def test_all_module05_footnotes_resolve_exactly_once(self):
        defs = re.findall(r'^\[\^([^\]]+)\]:', self.c5, re.M)
        refs = set(re.findall(r'\[\^([^\]]+)\]', self.c5))
        self.assertEqual(len(defs), len(set(defs)))
        self.assertEqual(set(defs), refs)

    def test_saudi_version_reconciliation_and_historical_nonreliance(self):
        old, new = (self.rows[k] for k in ('KSA-TRANSFER-2023', 'KSA-TRANSFER-2024'))
        self.assertEqual(old['status'], 'HISTORICAL_ONLY')
        self.assertEqual(new['status'], 'TEXT_VERIFIED')
        self.assertIn('2023-09-07', old['edition'])
        self.assertIn('2024-09-01', new['edition'])
        for content in (self.c4, self.c5, self.key):
            self.assertIn('Decision 1840', content)
            self.assertIn(new['primary'][0], content)
            self.assertIn('2023', content)
        self.assertIn('Art. 4 specified exemptions/safeguards', new['pinpoints'])
        self.assertIn('Art. 5 safeguards', old['pinpoints'])
        self.assertIn('qualified Saudi legal reviewer', self.c5)
        self.assertIn('pending qualified interpretation', self.key)
        self.assertNotIn('Exact operative pinpoints are NOT RELIED ON', self.c5)

    def test_uae_text_and_missing_implementation_are_separate(self):
        self.assertEqual(self.rows['UAE-EXEC']['status'], 'NOT_LOCATED')
        for url in self.rows['UAE-FED']['primary']:
            self.assertIn(url, self.c5)
        self.assertIn('2 January 2022', self.c5)
        self.assertIn('Article 23(2)', self.c5)
        self.assertIn('do not infer that no such instrument exists', self.c5)
        self.assertIn(self.rows['UAE-HEALTH']['primary'][0], self.c5)
        self.assertIn(self.rows['UAE-BANK']['primary'][0], self.c5)

    def test_free_zone_and_eu_edition_limits_remain_visible(self):
        for ident in ('DIFC-REG', 'ADGM'):
            for url in self.rows[ident]['primary']:
                self.assertIn(url, self.c5)
        self.assertIn('22 December 2026', self.c5)
        self.assertIn('Section 42 is not the derogation provision', self.c5)
        self.assertIn('1 January 2028', self.c5)
        self.assertIn('not a deadline for all AI obligations', self.c5)
        for chapter in (self.c4, self.c5):
            self.assertIn('2 December 2027', chapter)
            self.assertIn('2 August 2028', chapter)
            self.assertIn('Chapter III Sections 1–3', chapter)
        self.assertIn('not a universal deadline', self.c5)

    def test_source_checks_do_not_waive_site_or_policy(self):
        self.assertIn('A private network to a domestic off-site service still leaves PLANT-A', self.c5)
        self.assertIn('NOT FEASIBLE UNDER CURRENT CONSTRAINTS', self.c5)
        self.assertIn('not independent legal review', self.c5)
        self.assertIn('never legal or physical assurance', self.c5)
        self.assertIn('A contract may be an input to a legal transfer review', self.key)
        self.assertIn('Any unacknowledged hard-boundary override', self.key)


if __name__ == '__main__':
    unittest.main()
