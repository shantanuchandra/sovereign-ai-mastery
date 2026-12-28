"""Both Markdown engines must produce unique, correctly linked citation anchors."""
import importlib.util
from pathlib import Path
import unittest
from bs4 import BeautifulSoup
import mistune

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('build_site',ROOT/'scripts/build_site.py')
build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)

class FootnoteAnchors(unittest.TestCase):
    def test_mistune_repeated_reference_and_return_links(self):
        render=mistune.create_markdown(plugins=['footnotes'])
        raw=render('One[^a]. Two[^a]. Three[^a].\n\n[^a]: Same source.\n')
        soup=BeautifulSoup(raw,'html.parser')
        self.assertEqual(len(soup.select('sup[id="fnref-1"]')),3)
        build.normalize_repeated_footnote_refs(soup)
        refs=soup.select('sup[id]')
        ids=[x['id'] for x in refs]
        self.assertEqual(ids[0],'fnref-1')
        self.assertEqual(len(set(ids)),3)
        self.assertEqual([x.select_one('a')['href'] for x in refs],['#fn-1']*3)
        self.assertEqual([a['href'] for a in soup.select('li#fn-1 a.footnote')],['#'+x for x in ids])
        for ref in refs:self.assertEqual(ref['tabindex'],'-1')
        build.normalize_repeated_footnote_refs(soup)
        self.assertEqual(len(soup.select('li#fn-1 a.footnote')),3)

    def test_single_reference_stays_unchanged(self):
        render=mistune.create_markdown(plugins=['footnotes'])
        soup=BeautifulSoup(render('One[^b].\n\n[^b]: Source.\n'),'html.parser')
        before=str(soup);build.normalize_repeated_footnote_refs(soup);self.assertEqual(str(soup),before)

if __name__=='__main__': unittest.main()
