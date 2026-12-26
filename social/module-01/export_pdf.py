#!/usr/bin/env python3
"""Export and verify Module 01 portrait teaching PDF, not accessibility certification."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'social'))
from pdf_role_map import map_emphasis_roles
HTML = ROOT / 'social/module-01/CAROUSEL.html'
OUTPUT = ROOT / 'dist/social/module-01/QUESTIONS.pdf'

def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            page = browser.new_page(viewport={'width':1280,'height':900})
            page.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file:') else route.abort())
            page.goto(HTML.as_uri(), wait_until='load')
            headings = page.locator('.slide .question').all_text_contents()
            assert len(headings) == 8 and all(q.strip().endswith('?') for q in headings)
            for width in (1280,390,320):
                page.set_viewport_size({'width':width,'height':900})
                assert page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2'), width
                slides = page.locator('.slide').evaluate_all("""ss => ss.map(s => ({x:s.scrollWidth-s.clientWidth,y:s.scrollHeight-s.clientHeight,label:s.getAttribute('aria-labelledby'),id:s.querySelector('.question').id}))""")
                assert all(s['x'] <= 2 and s['y'] <= 2 and s['label']==s['id'] for s in slides), (width,slides)
            page.set_viewport_size({'width':1280,'height':900})
            page.emulate_media(media='print')
            # Slides are peer sections in the print document; keep the visual HTML unchanged.
            page.locator("section.slide :is(h1, h2)").evaluate_all("""headings => {
                for (const h of headings) {
                    h.setAttribute('role', 'heading');
                    h.setAttribute('aria-level', '1');
                }
            }""")
            page.pdf(path=str(OUTPUT), print_background=True, prefer_css_page_size=True, tagged=True, outline=True)
        finally:
            browser.close()
    map_emphasis_roles(OUTPUT)
    pdf = PdfReader(str(OUTPUT))
    assert len(pdf.pages)==8
    for i,p in enumerate(pdf.pages,1):
        assert abs(float(p.mediabox.width)-576)<=1 and abs(float(p.mediabox.height)-720)<=1
        txt=''.join((p.extract_text() or '').split())
        assert len(txt)>80 and f'{i:02d}/08' in txt, i
    print('Eight question slides, responsive geometry and extractable portrait PDF checked.')

if __name__ == '__main__':
    main()
