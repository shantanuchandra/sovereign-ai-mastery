"""Educational release contract; not independent assurance."""
from pathlib import Path
import re
import unittest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
class Module01ReleaseContract(unittest.TestCase):
    def test_curriculum_and_rubric(self):
        chapter=(ROOT/'chapters/01-sovereign-ai-fundamentals.md').read_text()
        self.assertEqual(re.findall(r'^### 1\.([1-7]) ',chapter,re.M),list('1234567'))
        quiz=chapter.split('## 10. Knowledge check')[1].split('## 11.')[0]
        self.assertEqual(re.findall(r'^([1-6])\. ',quiz,re.M),list('123456'))
        key=(ROOT/'assessments/solutions/01-sovereign-ai-fundamentals-solutions.md').read_text()
        self.assertIn('Total 40 points',key)
        self.assertIn('No exception overrides a mandatory',key)
        self.assertNotIn('assessments/solutions/',chapter)
    def test_built_learner_contract(self):
        self.assertFalse((ROOT/'dist/assessments').exists())
        lab=BeautifulSoup((ROOT/'dist/labs/module-01/index.html').read_text(),'html.parser').get_text()
        self.assertIn('validate.py',lab)
        self.assertIn('claims.json',lab)
        for name in ('validate.py','claims.json','test_validate.py'):
            self.assertTrue((ROOT/'dist/labs/module-01'/name).is_file(),name)
        reader=BeautifulSoup((ROOT/'dist/modules/01-sovereign-ai-fundamentals.html').read_text(),'html.parser')
        self.assertTrue(reader.select_one('main'))
        self.assertNotIn('Facilitator solutions',reader.get_text())
        svg=BeautifulSoup((ROOT/'diagrams/module-01-claim-chain.svg').read_text(),'html.parser')
        self.assertTrue(svg.find('title'))
        self.assertTrue(svg.find('desc'))
if __name__=='__main__': unittest.main()
