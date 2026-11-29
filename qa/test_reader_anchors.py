"""Reader links must resolve with the renderer used by GitHub Pages."""
import importlib.util
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('reader_builder_anchor_test',ROOT/'scripts/build_site.py')
builder=importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

class ReaderAnchorRegression(TestCase):
    def test_numbered_chapter_links_resolve_in_fallback_output(self):
        cases=[('02-classifications-components-maturity-models','sovereignty-maturity-evidence-gaps-and-scorecards'),('03-enterprise-sovereignty-requirements-strategy','executive-brief-what-enterprise-problem-justifies-the-investment')]
        with patch.object(builder.shutil,'which',return_value=None):
            for slug,anchor in cases:
                with self.subTest(chapter=slug):
                    content,_=builder.article_content(ROOT/'chapters'/f'{slug}.md',f'modules/{slug}.html')
                    soup=BeautifulSoup(content,'html.parser')
                    self.assertIsNotNone(soup.find('a',href='#'+anchor))
                    self.assertIsNotNone(soup.find(id=anchor))
