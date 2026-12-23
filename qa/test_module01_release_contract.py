"""Educational release contract; not independent assurance."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET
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
        carousel=BeautifulSoup((ROOT/'dist/social/module-01/CAROUSEL.html').read_text(),'html.parser')
        self.assertIsNotNone(carousel.select_one('a[href="QUESTIONS.pdf"]'))
        reader=BeautifulSoup((ROOT/'dist/modules/01-sovereign-ai-fundamentals.html').read_text(),'html.parser')
        self.assertTrue(reader.select_one('main'))
        self.assertNotIn('Facilitator solutions',reader.get_text())
        ns={'s':'http://www.w3.org/2000/svg'}
        for path in (ROOT/'diagrams/module-01-claim-chain.svg',ROOT/'dist/diagrams/module-01-claim-chain.svg'):
            svg=ET.parse(path).getroot()
            self.assertEqual(svg.get('role'),'img')
            title=svg.find('s:title',ns)
            desc=svg.find('s:desc',ns)
            self.assertIsNotNone(title)
            self.assertIsNotNone(desc)
            self.assertTrue(title.text.strip())
            self.assertTrue(desc.text.strip())
            self.assertEqual(svg.get('aria-labelledby').split(),[title.get('id'),desc.get('id')])
if __name__=='__main__': unittest.main()
