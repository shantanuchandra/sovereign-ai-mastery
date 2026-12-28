#!/usr/bin/env python3
"""Bounded Chromium accessibility regressions; not screen-reader or WCAG certification."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os
import unittest

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / 'dist'
AXE_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


class AccessibilityBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert (DIST / 'learning/index.html').exists(), 'Build the site first'
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(DIST)))
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.origin = f'http://127.0.0.1:{cls.server.server_port}'
        cls.pw = sync_playwright().start()
        browser_options = {'headless': True}
        if os.environ.get('ACCESSIBILITY_CHROMIUM'):
            browser_options['executable_path'] = os.environ['ACCESSIBILITY_CHROMIUM']
        cls.browser = cls.pw.chromium.launch(**browser_options)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.ctx = self.browser.new_context(viewport={'width':320,'height':900}, reduced_motion='reduce')
        self.ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(self.origin+'/') else r.abort())
        self.page = self.ctx.new_page()
        self.errors = []
        self.page.on('pageerror', lambda e: self.errors.append(str(e)))

    def tearDown(self):
        self.ctx.close()

    def go(self, route):
        self.page.goto(self.origin+'/'+route, wait_until='domcontentloaded')
        self.page.wait_for_function('document.readyState === "complete"')
        self.assertFalse(self.errors, f'{route}: {self.errors}')

    def test_reader_navigation_and_notes_state(self):
        self.go('modules/01-sovereign-ai-fundamentals.html')
        self.page.keyboard.press('Tab')
        expect(self.page.locator('.skip-link')).to_be_focused()
        self.page.keyboard.press('Enter')
        expect(self.page.locator('#main')).to_be_focused()
        menu=self.page.locator('.mobile-menu')
        notes=self.page.locator('#notes-toggle')
        expect(notes).to_have_attribute('aria-expanded','false')
        expect(self.page.locator('#reader-notes')).to_be_hidden()
        menu.focus(); self.page.keyboard.press('Enter')
        expect(self.page.locator('#contents-close')).to_be_focused()
        expect(menu).to_have_attribute('aria-expanded','true')
        self.page.keyboard.press('Escape')
        expect(menu).to_be_focused()
        expect(menu).to_have_attribute('aria-expanded','false')
        notes.focus(); self.page.keyboard.press('Enter')
        expect(self.page.locator('#notes-close')).to_be_focused()
        expect(notes).to_have_attribute('aria-expanded','true')
        self.assertTrue(self.page.evaluate('''()=>{const list=document.querySelector('.notes-list'),
            card=document.querySelector('.sync-card');return list.scrollHeight<=list.clientHeight+2 &&
            list.getBoundingClientRect().bottom<=card.getBoundingClientRect().top+2}'''))
        self.page.keyboard.press('Escape')
        expect(notes).to_be_focused()
        expect(notes).to_have_attribute('aria-expanded','false')
        self.page.set_viewport_size({'width':1280,'height':900})
        expect(notes).to_have_attribute('aria-expanded','true')
        expect(self.page.locator('#reader-notes')).to_be_visible()
        notes.focus();self.page.keyboard.press('Enter')
        expect(self.page.locator('#reader-notes')).to_be_hidden()
        expect(notes).to_have_attribute('aria-expanded','false')
        self.page.keyboard.press('Enter')
        expect(self.page.locator('#reader-notes')).to_be_visible()

    def test_keyboard_passage_note_and_local_reload(self):
        self.go('modules/01-sovereign-ai-fundamentals.html')
        self.page.locator('#notes-toggle').focus();self.page.keyboard.press('Enter')
        self.page.locator('#note-passage').focus();self.page.keyboard.press('Home')
        self.page.keyboard.press('Tab')
        expect(self.page.locator('#annotate-passage')).to_be_focused()
        self.page.keyboard.press('Enter')
        dialog=self.page.get_by_role('dialog',name='What are you thinking?')
        expect(dialog).to_be_visible()
        expect(self.page.locator('#note-body')).to_be_focused()
        self.page.keyboard.type('Synthetic keyboard-only note')
        self.page.locator('#save-note').focus();self.page.keyboard.press('Enter')
        expect(dialog).to_be_hidden()
        expect(self.page.locator('#annotate-passage')).to_be_focused()
        expect(self.page.locator('.note-body')).to_have_text('Synthetic keyboard-only note')
        self.assertGreater(self.page.locator('mark.reader-mark').count(),0)
        self.page.reload()
        self.page.locator('#notes-toggle').focus();self.page.keyboard.press('Enter')
        expect(self.page.locator('.note-body')).to_have_text('Synthetic keyboard-only note')

    def test_studio_closed_rail_and_feedback(self):
        self.go('learning/index.html')
        self.page.keyboard.press('Tab')
        expect(self.page.locator('.skip')).to_be_focused()
        self.page.keyboard.press('Tab')
        expect(self.page.locator('#toc-toggle')).to_be_focused()
        self.page.keyboard.press('Enter')
        expect(self.page.locator('#toc-close')).to_be_focused()
        self.page.keyboard.press('Escape')
        expect(self.page.locator('#toc-toggle')).to_be_focused()
        expect(self.page.locator('#toc-toggle')).to_have_attribute('aria-expanded','false')
        self.page.locator('.table-wrap').focus()
        expect(self.page.locator('.table-wrap')).to_be_focused()
        before=self.page.locator('.table-wrap').evaluate('(n)=>n.scrollLeft')
        self.page.keyboard.press('ArrowRight')
        self.page.wait_for_function('document.querySelector(".table-wrap").scrollLeft > 0')
        self.assertGreater(self.page.locator('.table-wrap').evaluate('(n)=>n.scrollLeft'),before)
        choice=self.page.locator('.answer').first
        choice.focus();self.page.keyboard.press('Enter')
        expect(self.page.locator('.feedback-wrap').filter(has_text='Next corrective test').first).to_be_focused()

    def test_all_public_html_reflow_and_basic_semantics(self):
        routes=sorted(str(p.relative_to(DIST)) for p in DIST.rglob('*.html'))
        self.assertGreaterEqual(len(routes),126)
        for route in routes:
            with self.subTest(route=route):
                self.page.set_viewport_size({'width':320,'height':900})
                self.go(route)
                self.assertTrue(self.page.locator('html').get_attribute('lang'))
                self.assertTrue(self.page.title().strip())
                for width in (320,1280):
                    self.page.set_viewport_size({'width':width,'height':900})
                    dims=self.page.evaluate('''() => ({width:document.documentElement.clientWidth,
                        scroll:document.documentElement.scrollWidth})''')
                    self.assertLessEqual(dims['scroll']-dims['width'],2,f'{width}px: {dims}')
                self.assertEqual(self.page.evaluate('''()=>{const ids=[...document.querySelectorAll('[id]')].map(n=>n.id);
                    return [...new Set(ids.filter((id,i)=>ids.indexOf(id)!==i))]}'''),[])
        print(f'{len(routes)} actual HTML pages, both widths, basic semantics')

    def test_reader_regions_and_current_page(self):
        self.go('modules/01-sovereign-ai-fundamentals.html')
        expect(self.page.locator('nav.toc-nav [aria-current="page"]')).to_have_count(1)
        self.assertGreater(self.page.locator('.prose .scroll-table').count(),0)
        self.assertEqual(self.page.locator('.prose table').count(),self.page.locator('.prose .scroll-table[tabindex="0"] table').count())
        self.assertEqual(self.page.locator('.prose pre:not([tabindex="0"])').count(),0)
        table=self.page.locator('.scroll-table').first
        table.focus();expect(table).to_be_focused()
        self.go('labs/module-01/index.html')
        expect(self.page.locator('nav.toc-nav [aria-current="page"]')).to_have_count(0)

    def test_axe_representative_routes(self):
        axe=os.environ.get('ACCESSIBILITY_AXE')
        if not axe:
            self.skipTest('Set ACCESSIBILITY_AXE to a pinned axe-core JS file')
        routes=['index.html','curriculum.html','modules/01-sovereign-ai-fundamentals.html',
                'modules/05-laws-regulation-jurisdiction.html','modules/23-build-validate-platform-mvp.html',
                'learning/index.html','learning/schedule.html','onboarding/index.html','roadmap/index.html']
        routes += [str(p.relative_to(DIST)) for p in sorted(DIST.glob('social/*/CAROUSEL.html'))]
        for width in (320,1280):
            self.page.set_viewport_size({'width':width,'height':900})
            for route in routes:
                with self.subTest(route=route,width=width):
                    self.go(route);self.page.add_script_tag(path=axe)
                    result=self.page.evaluate('''async tags=>{const r=await axe.run({runOnly:{type:'tag',values:tags}});
                      return r.violations.map(v=>({id:v.id,count:v.nodes.length,example:v.nodes[0].target,
                        detail:v.nodes[0].failureSummary}));}''',AXE_TAGS)
                    self.assertEqual(result,[],json.dumps(result,ensure_ascii=False))
        print(f'axe-core: {len(routes)} routes × 2 widths; machine-detectable tagged rules only')

    def test_axe_interaction_states(self):
        axe=os.environ.get('ACCESSIBILITY_AXE')
        if not axe:
            self.skipTest('Set ACCESSIBILITY_AXE to a pinned axe-core JS file')
        def scan(state):
            result=self.page.evaluate("""async tags=>{const r=await axe.run({runOnly:{type:'tag',values:tags}});
                return r.violations.map(v=>({id:v.id,count:v.nodes.length,example:v.nodes[0].target}));}""",AXE_TAGS)
            self.assertEqual(result,[],f'{state}: {result}')
        self.go('modules/01-sovereign-ai-fundamentals.html')
        self.page.add_script_tag(path=axe)
        self.page.locator('.mobile-menu').click();scan('reader contents open');self.page.keyboard.press('Escape')
        self.page.locator('#notes-toggle').click();scan('reader notes open')
        self.page.locator('#annotate-passage').click();scan('annotation dialog open');self.page.keyboard.press('Escape')
        self.go('learning/index.html')
        self.page.add_script_tag(path=axe)
        self.page.locator('#toc-toggle').click();scan('Studio contents open');self.page.keyboard.press('Escape')
        self.page.locator('.answer').first.click();scan('Studio generated feedback')

    def test_intermediate_widths_and_text_spacing(self):
        for route in ('index.html','modules/01-sovereign-ai-fundamentals.html','learning/index.html',
                      'learning/schedule.html','onboarding/index.html','roadmap/index.html'):
            with self.subTest(route=route):
                self.go(route)
                for width in (640,900):
                    self.page.set_viewport_size({'width':width,'height':900})
                    self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'),2)
                self.page.set_viewport_size({'width':320,'height':900})
                self.page.add_style_tag(content="""*{line-height:1.5!important;letter-spacing:.12em!important;
                    word-spacing:.16em!important} p{margin-bottom:2em!important}""")
                overflow=self.page.evaluate('''()=>({delta:document.documentElement.scrollWidth-document.documentElement.clientWidth,
                    examples:[...document.querySelectorAll('body *')].filter(n=>n.getBoundingClientRect().right>innerWidth+2
                    && !n.closest('.scroll-table,.table-wrap,.chart-scroll,.comparison,.savings-table,.roadmap-table-scroll,.diagram-viewport,pre'))
                    .slice(0,8).map(n=>n.tagName+'.'+String(n.className))})''')
                self.assertLessEqual(overflow['delta'],2,overflow)


if __name__=='__main__':unittest.main(verbosity=2)
