#!/usr/bin/env python3
"""Build the zero-tracker, book-style Sovereign AI Mastery reader.

Markdown is canonical; static HTML, CSS and JS are the publication output.
Solutions are deliberately not copied to dist/.
"""
from pathlib import Path
import re, html, subprocess, shutil, os, json
from urllib.parse import urlsplit, urlunsplit
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
MOD = ROOT / 'chapters/05-laws-regulation-jurisdiction.md'
PART_NAMES = [
    ('I', 'Foundations', '01–03'), ('II', 'Governance & policy', '04–06'),
    ('III', 'Infrastructure', '07–10'), ('IV', 'Models & agents', '11–14'),
    ('V', 'Security & operations', '15–18'), ('VI', 'Product & business', '19–21'),
    ('VII', 'Platform capstone', '22–24'),
]

def modules():
    data = (ROOT/'TOC.md').read_text(encoding='utf-8')
    found = re.findall(r'^### Module\s+(\d{2})\s+—\s+(.+?)(?:\s+\(Week \d+\))?\s*$', data, re.M)
    assert len(found) == 24, f'Expected 24 modules, found {len(found)}'
    return [(int(n), title) for n,title in found]

def chapter_files():
    """Published and draft chapter sources; the sidebar can link to any authored module."""
    return {int(p.name[:2]): p for p in sorted((ROOT/'chapters').glob('[0-9][0-9]-*.md'))}

def educational_release_numbers():
    """Read recorded release decisions, never infer acceptance from authored files."""
    manifest = ROOT / 'learning/PROGRESS_MANIFEST.md'
    if not manifest.is_file():
        return set()
    released = set()
    for line in manifest.read_text(encoding='utf-8').splitlines():
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if len(cells) >= 4 and re.fullmatch(r'\d{2}', cells[0]) and cells[3].startswith('Educationally released'):
            released.add(int(cells[0]))
    return released


def render_md(path):
    if shutil.which('pandoc'):
        p=subprocess.run(['pandoc','--from=markdown+footnotes+pipe_tables+fenced_code_blocks+auto_identifiers','--to=html5','--wrap=none'], input=path.read_text(encoding='utf-8'), capture_output=True, text=True, check=True)
        return p.stdout
    import mistune
    return mistune.create_markdown(plugins=['footnotes','table','strikethrough','url'])(path.read_text(encoding='utf-8'))


def normalize_repeated_footnote_refs(soup):
    """Mistune repeats fnref-N IDs when a note is cited more than once.
    Keep the first existing anchor stable; give every citation its own
    target and a return link from the same note.
    """
    refs={}
    for sup in soup.select('sup[id]'):
        original=sup.get('id','')
        if re.fullmatch(r'fnref-\d+',original):
            refs.setdefault(original,[]).append(sup)
    reserved={node['id'] for node in soup.select('[id]')}
    for original,occurrences in refs.items():
        if len(occurrences)<2:continue
        backlinks=soup.find_all('a',href='#'+original)
        # The first target and the original backlink stay stable.
        for j,sup in enumerate(occurrences,1):
            ident=original
            if j>1:
                ident=f'{original}-occurrence-{j}'
                while ident in reserved:ident+='-ref'
                reserved.add(ident);sup['id']=ident
            sup['tabindex']='-1'
            citation=sup.find('a',href=True)
            if citation:
                citation['aria-label']=f'Footnote {original.split("-")[-1]}, citation {j}'
            if j==1:
                for link in backlinks:link['aria-label']=f'Return to citation 1 for footnote {original.split("-")[-1]}'
            else:
                for link in backlinks:
                    new=soup.new_tag('a',attrs={'href':'#'+ident,'class':'footnote',
                        'aria-label':f'Return to citation {j} for footnote {original.split("-")[-1]}'})
                    new.string=f'↩{j}'
                    link.parent.append(' ');link.parent.append(new)

def article_content(path,dest,diagram=False):
    soup=BeautifulSoup(render_md(path),'html.parser')
    normalize_repeated_footnote_refs(soup)
    routing={
      'TOC.md':'curriculum.html',
      'STYLE_GUIDE.md':'editorial.html',
      'CHAPTER_TEMPLATE.md':'CHAPTER_TEMPLATE.html',
      'taxonomy/ONTOLOGY.md':'taxonomy/ONTOLOGY.html',
      'chapters/05-laws-regulation-jurisdiction.md':'modules/05-laws-regulation-jurisdiction.html',
      'chapters/01-sovereign-ai-fundamentals.md':'modules/01-sovereign-ai-fundamentals.html',
      'labs/module-01/README.md':'labs/module-01/index.html',
      'labs/module-02/README.md':'labs/module-02/index.html',
      'labs/module-03/README.md':'labs/module-03/index.html',
      'labs/module-04/README.md':'labs/module-04/index.html',
      'social/module-01/POST.md':'social/module-01/POST.html',
      'social/module-02/POST.md':'social/module-02/POST.html',
      'labs/module-05/README.md':'labs/module-05/index.html',
      'labs/module-06/README.md':'labs/module-06/index.html',
      'labs/module-09/README.md':'labs/module-09/index.html',
      'labs/module-12/README.md':'labs/module-12/index.html',
      'labs/module-12/REQUIREMENTS.md':'labs/module-12/REQUIREMENTS.html',
      'social/module-12/POST.md':'social/module-12/POST.html',
      'labs/module-13/README.md':'labs/module-13/index.html',
      'labs/module-13/TRADEOFF_MEMO.md':'labs/module-13/TRADEOFF_MEMO.html',
      'social/module-13/POST.md':'social/module-13/POST.html',
      'labs/module-14/README.md':'labs/module-14/index.html',
      'labs/module-14/CONTROL_SPEC.md':'labs/module-14/CONTROL_SPEC.html',
      'social/module-14/POST.md':'social/module-14/POST.html',
      'labs/module-17/README.md':'labs/module-17/index.html',
      'labs/module-17/OPERATING_MODEL.md':'labs/module-17/OPERATING_MODEL.html',
      'social/module-17/POST.md':'social/module-17/POST.html',
      'labs/module-21/README.md':'labs/module-21/index.html',
      'labs/module-21/BUSINESS_CASE.md':'labs/module-21/BUSINESS_CASE.html',
      'social/module-21/POST.md':'social/module-21/POST.html',
      'labs/module-22/README.md':'labs/module-22/index.html',
      'labs/module-22/CAPSTONE_PRD.md':'labs/module-22/CAPSTONE_PRD.html',
      'social/module-22/POST.md':'social/module-22/POST.html',
      'labs/module-23/README.md':'labs/module-23/index.html',
      'labs/module-23/ACCEPTANCE_REPORT.md':'labs/module-23/ACCEPTANCE_REPORT.html',
      'social/module-23/POST.md':'social/module-23/POST.html',
      'labs/module-24/README.md':'labs/module-24/index.html',
      'labs/module-24/EXECUTIVE_PORTFOLIO.md':'labs/module-24/EXECUTIVE_PORTFOLIO.html',
      'social/module-24/POST.md':'social/module-24/POST.html',
      'labs/module-23/OPERATING_MANUAL.md':'labs/module-23/OPERATING_MANUAL.html',
      'labs/module-20/README.md':'labs/module-20/index.html',
      'labs/module-20/PLATFORM_PRD.md':'labs/module-20/PLATFORM_PRD.html',
      'social/module-20/POST.md':'social/module-20/POST.html',
      'labs/module-19/README.md':'labs/module-19/index.html',
      'labs/module-19/OPPORTUNITY_ASSESSMENT.md':'labs/module-19/OPPORTUNITY_ASSESSMENT.html',
      'social/module-19/POST.md':'social/module-19/POST.html',
      'labs/module-18/README.md':'labs/module-18/index.html',
      'labs/module-18/EXIT_PLAN.md':'labs/module-18/EXIT_PLAN.html',
      'social/module-18/POST.md':'social/module-18/POST.html',
      'labs/module-16/README.md':'labs/module-16/index.html',
      'labs/module-16/CUSTODY_REVIEW.md':'labs/module-16/CUSTODY_REVIEW.html',
      'social/module-16/POST.md':'social/module-16/POST.html',
      'labs/module-15/README.md':'labs/module-15/index.html',
      'labs/module-15/THREAT_MODEL.md':'labs/module-15/THREAT_MODEL.html',
      'social/module-15/POST.md':'social/module-15/POST.html',
      'labs/module-11/README.md':'labs/module-11/index.html',
      'labs/module-11/MODEL_MATRIX.md':'labs/module-11/MODEL_MATRIX.html',
      'social/module-11/POST.md':'social/module-11/POST.html',
      'labs/module-10/README.md':'labs/module-10/index.html',
      'labs/module-10/ADR.md':'labs/module-10/ADR.html',
      'social/module-10/POST.md':'social/module-10/POST.html',
      'labs/module-09/WORKSHEET.md':'labs/module-09/WORKSHEET.html',
      'social/module-09/POST.md':'social/module-09/POST.html',
      'labs/module-08/README.md':'labs/module-08/index.html',
      'labs/module-08/CONTROL_SPEC.md':'labs/module-08/CONTROL_SPEC.html',
      'social/module-08/POST.md':'social/module-08/POST.html',
      'labs/module-07/README.md':'labs/module-07/index.html',
      'labs/module-07/ADR.md':'labs/module-07/ADR.html',
      'social/module-07/POST.md':'social/module-07/POST.html',
      'social/module-06/POST.md':'social/module-06/POST.html',
      'social/module-06/SLIDES.md':'social/module-06/SLIDES.html',
      'social/module-05/SLIDES.md':'social/module-05/SLIDES.html',
      'social/module-05/POST.md':'social/module-05/POST.html',
    }
    routing.update({
        chapter.relative_to(ROOT).as_posix(): f'modules/{chapter.stem}.html'
        for chapter in chapter_files().values()
    })
    outdir=(DIST/dest).parent
    for a in soup.select('a[href]'):
        href=a['href'];parts=urlsplit(href)
        if parts.scheme or parts.netloc or not parts.path:continue
        raw=parts.path
        target=(path.parent/raw).resolve()
        try: canonical=target.relative_to(ROOT).as_posix()
        except ValueError: continue
        if not (ROOT/canonical).exists() and canonical not in routing:
            # Older authoring links sometimes use ../labs or ../social even
            # from files already within that same folder.
            fallback=re.search(r'(?:labs|social|taxonomy|diagrams)/[^?#]+',raw)
            if fallback:canonical=fallback.group(0)
        target_route=routing.get(canonical,canonical)
        if target_route.endswith('.md'):
            target_route=target_route[:-3]+'.html'
        # Some relative links name the source readme or docs directly.
        if target_route=='labs/module-05/index.html' and not (ROOT/'labs/module-05/index.html').exists():pass
        relative=os.path.relpath(DIST/target_route,outdir).replace(os.sep,'/')
        a['href']=urlunsplit(parts._replace(path=relative))
    # Pre-render course-authored Mermaid flowcharts as accessible SVG.
    # The Markdown remains the canonical editable Mermaid source.
    source_key=path.relative_to(ROOT).as_posix()
    diagram_assets={
      'chapters/14-agents-apis-enterprise-integrations.md': ('diagrams/module-14-agents.svg','Separate user, agent and tool identities, exact-action approval, current authorization, expiry and replay checks before execution and redacted audit.'),
      'chapters/17-mlops-llmops-observability.md': ('diagrams/module-17-operations.svg','Versioned release gates and privacy-conscious operations.'),
      'chapters/21-economics-procurement-go-to-market.md': ('diagrams/module-21-economics.svg','Economics and procurement evidence flow.'),
      'chapters/22-product-architecture-blueprint.md': ('diagrams/module-22-blueprint.svg','Capstone blueprint evidence flow.'),
      'chapters/23-build-validate-platform-mvp.md': ('diagrams/module-23-mvp.svg','Integrated platform MVP evidence flow.'),
      'chapters/24-executive-defense-mastery-review.md': ('diagrams/module-24-defense.svg','Executive defense evidence flow.'),
      'chapters/20-platform-product-strategy-prds.md': ('diagrams/module-20-platform.svg','Product requirements and tenant onboarding.'),
      'chapters/19-enterprise-market-use-case-discovery.md': ('diagrams/module-19-discovery.svg','Evidence-based enterprise discovery.'),
      'chapters/18-resilience-audit-vendor-exit.md': ('diagrams/module-18-resilience.svg','Recovery and vendor-exit evidence.'),
      'chapters/16-cryptography-identity-confidential-computing.md': ('diagrams/module-16-custody.svg','Identity, key custody and attestation limits.'),
      'chapters/15-ai-security-threat-modeling.md': ('diagrams/module-15-threat-model.svg','Security threat boundaries and acceptance tests.'),
      'chapters/13-fine-tuning-optimization-evaluation.md': ('diagrams/module-13-optimization.svg','Matched baseline and candidate builds with workload, timings, failures and language-quality slices kept separate before a bounded release decision.'),
      'chapters/12-sovereign-rag-systems.md': ('diagrams/module-12-rag.svg','Identity-derived tenant and current permissions before ranking, context assembly and cached response reuse; citations do not grant access.'),
      'chapters/11-sovereign-models-model-strategy.md': ('diagrams/module-11-model-choice.svg','Model selection through rights and boundary gates, complete artifact bundle, separate English and Arabic observations and conditional review. Known conflicts block; missing evidence stays unverified.'),
      'chapters/10-sovereign-cloud-deployment-patterns.md': ('diagrams/module-10-deployment.svg','Three fictional deployment patterns compared against placement, operator and recovery gates. Local-private requires review; off-site managed and hybrid paths remain blocked under the stated premises-only rule.'),
      'chapters/09-gpus-compute-networking-platform-engineering.md': ('diagrams/module-09-capacity.svg','Workload and lifecycle constraints pass through physical gates, per-replica memory and load/spare arithmetic, then candidate-build tests and evidence review'),
      'chapters/08-data-sovereignty-engineering.md': ('diagrams/module-08-lineage.svg','Source, derived chunks and lexical vectors, tenant-scoped retrieval and registered snapshots governed by a separate protected retirement ledger'),
      'chapters/01-sovereign-ai-fundamentals.md': ('diagrams/module-01-claim-chain.svg','Sovereignty claim evidence chain'),
      'chapters/03-enterprise-sovereignty-requirements-strategy.md': ('diagrams/module-03-workload-gates.svg','Workload classification by sensitivity, criticality and impact, followed by fail-closed physical and network architecture gates'),
      'chapters/04-uae-gcc-global-sovereign-ai-ecosystems.md': ('diagrams/module-04-ecosystem-evidence.svg','Conceptual UAE AI ecosystem chain with independent verification of model rights, infrastructure control paths and business outcomes'),
      'taxonomy/ONTOLOGY.md': ('diagrams/sovereignty-ontology.svg','Enterprise sovereignty ontology showing relationships between claims, controls and evidence'),
      'chapters/05-laws-regulation-jurisdiction.md': ('diagrams/module-05-control-graph.svg','Legal control and evidence graph'),
      'chapters/07-end-to-end-sovereign-ai-stack-reference-architecture.md': ('diagrams/module-07-planes.svg','Four responsibility planes within a declared physical boundary'),
      'chapters/06-governance-responsible-ai-risk.md': ('diagrams/module-06-governance-gates.svg','Governance gates: known conflicts block; gaps remain unverified; favorable evidence goes to human review and monitoring')
    }
    for pre in list(soup.find_all('pre')):
        code=pre.find('code')
        classes=set(pre.get('class') or []) | set(code.get('class') or []) if code else set(pre.get('class') or [])
        if 'mermaid' not in classes and 'language-mermaid' not in classes:
            continue
        if source_key not in diagram_assets:
            if source_key.startswith('chapters/') or source_key.startswith('taxonomy/'):
                raise RuntimeError('Missing website SVG for Mermaid diagram in '+source_key)
            continue  # Template documentation displays authoring syntax.
        asset,alt=diagram_assets[source_key]
        if not (ROOT/asset).exists():
            raise FileNotFoundError('Missing pre-rendered diagram: '+asset)
        figure=soup.new_tag('figure',attrs={'class':'diagram diagram-rendered'})
        image_route=os.path.relpath(DIST/asset,outdir).replace(os.sep,'/')
        viewport=soup.new_tag('div',attrs={'class':'diagram-viewport','role':'region','aria-label':'Scrollable diagram','tabindex':'0'})
        link=soup.new_tag('a',href=image_route,target='_blank',rel='noopener',title='Open full-size diagram in a new tab')
        img=soup.new_tag('img',src=image_route,alt=alt,loading='lazy')
        link.append(img)
        viewport.append(link)
        figure.append(viewport)
        caption=soup.new_tag('figcaption')
        caption.string='Source-authored Mermaid flowchart, pre-rendered to SVG for reliable reading. Expand below to inspect the original definition.'
        figure.append(caption)
        details=soup.new_tag('details',attrs={'class':'diagram-source'})
        summary=soup.new_tag('summary')
        summary.string='View Mermaid source'
        details.append(summary)
        example=soup.new_tag('pre')
        source=soup.new_tag('code')
        source['class']='language-mermaid'
        source.string=pre.get_text()
        example.append(source)
        details.append(example)
        figure.append(details)
        pre.replace_with(figure)
    # Mistune does not add heading IDs by default; pandoc does.
    # Keep in-page navigation usable whichever renderer GitHub Actions has.
    used={tag['id'] for tag in soup.select('[id]') if tag.name not in ('h1','h2','h3','h4','h5','h6')}
    for heading in soup.select('h1,h2,h3,h4,h5,h6'):
        anchor=heading.get('id')
        if not anchor:
            anchor=re.sub(r'[^a-z0-9-]', '', re.sub(r'\s+', '-', heading.get_text(' ', strip=True).lower())).strip('-') or 'section'
            # Match pandoc auto_identifiers: a heading ID begins at its first letter.
            anchor=re.sub(r'^[^a-z]+', '', anchor) or 'section'
        seed=anchor
        k=2
        while anchor in used:
            anchor=f'{seed}-{k}'
            k+=1
        heading['id']=anchor
        used.add(anchor)
    # Preserve native table semantics inside named keyboard-scrollable containers.
    for i,table in enumerate(soup.find_all('table'),1):
        heading=table.find_previous(['h2','h3','h4'])
        context=heading.get_text(' ',strip=True) if heading else path.stem
        wrapper=soup.new_tag('div',attrs={'class':'scroll-table','role':'region','tabindex':'0','aria-label':f'Table {i}: {context}'})
        table.wrap(wrapper)
        for th in table.select('thead th'):
            if not th.get('scope'):th['scope']='col'
    for i,pre in enumerate(soup.find_all('pre'),1):
        pre['tabindex']='0'
        pre['role']='region'
        pre['aria-label']=f'Code or source example {i}'
    ids=[tag['id'] for tag in soup.select('[id]')]
    if len(ids)!=len(set(ids)):
        raise ValueError(f'Duplicate rendered IDs in {path}: '+', '.join(sorted({x for x in ids if ids.count(x)>1})))
    sections=[(h.get('id'),h.get_text(' ',strip=True)) for h in soup.find_all('h2') if h.get('id')]
    return str(soup),sections

def relroute(num):
    authored = chapter_files()
    if num in authored:
        return f'modules/{authored[num].stem}.html'
    if num == 5:
        return 'modules/05-laws-regulation-jurisdiction.html'
    return f'curriculum.html#module-{num:02}'

def book_sidebar(page,prefix='',current_chapter=False):
    current_module = int(page[-2:]) if re.fullmatch(r'module\d{2}', page) else (5 if page=='module' else None)
    current_label = f'{current_module:02}' if current_module is not None else '01'
    links=[('index','Opening pages','index.html'),('curriculum','Complete contents','curriculum.html'),('ontology','Taxonomy & ontology','taxonomy/ONTOLOGY.html'),('studio','Quick decision questionnaire','onboarding/index.html'),('learning','Architecture & Learning Studio','learning/index.html'),('schedule','Hourly study plan','learning/schedule.html'),('roadmap','90-day product roadmap','roadmap/')]
    def current(active):
        return ' aria-current="page"' if active else ''
    core=''.join(f'<a class="toc-special {"is-active" if page==name else ""}" href="{prefix}{route}"{current(page==name)}>{html.escape(label)}</a>' for name,label,route in links)
    parts=[]; seq=modules(); j=0
    for roman,title,range_text in PART_NAMES:
        lo,hi=[int(x) for x in range_text.split('–')]
        items=[]
        for n,t in seq:
            if lo <= n <= hi:
                active=(current_module==n)
                items.append(f'<a class="toc-chapter {"is-active" if active else ""}" href="{prefix}{relroute(n)}" title="{html.escape(t,quote=True)}"{current(active and current_chapter)}><span class="chapter-num">{n:02}</span><span class="chapter-text">{html.escape(t)}</span>{"<span class=\"read-dot\" title=\"Chapter authored; see review status\"></span>" if n in chapter_files() else ""}</a>')
        opened= ' open' if (current_module is not None and lo<=current_module<=hi) else ''
        parts.append(f'<details class="toc-part"{opened}><summary><span class="roman">{roman}</span><span>{html.escape(title)}</span><span class="chevron">⌄</span></summary><div class="toc-chapters">{"".join(items)}</div></details>')
    return f'''<aside class="book-sidebar" id="book-sidebar" aria-label="Book table of contents">
      <button type="button" class="drawer-close" id="contents-close">Close contents ×</button><div class="book-logo"><span class="logo-glyph">S<span>/</span>A</span><span class="logo-copy">THE SOVEREIGN AI<br><strong>FIELD GUIDE</strong></span></div>
      <div class="sidebar-label"><span>YOUR READING DESK</span><span>{current_label} / 24</span></div>
      <nav class="toc-nav" aria-label="Course contents"><div class="toc-top">{core}</div><div class="toc-heading">TABLE OF CONTENTS <span>24 CHAPTERS</span></div>{''.join(parts)}</nav>
      <div class="sidebar-bottom"><span class="bottom-icon">✦</span><span>Written for the thoughtful<br><strong>AI product leader.</strong></span></div>
    </aside>'''

def topbar(page,prefix=''):
    return f'''<div class="reader-topbar"><button class="mobile-menu" type="button" aria-label="Contents" aria-controls="book-sidebar" aria-expanded="false">☰ <span>Contents</span></button><a class="mobile-brand" href="{prefix}index.html">S/A <span>FIELD GUIDE</span></a><span class="edition-label">A READER'S EDITION <span class="tiny-sep">/</span> 2026</span><div class="top-actions"><a href="{prefix}learning/index.html">Learning studio <span>↗</span></a><a href="{prefix}taxonomy/ONTOLOGY.html">Ontology <span>↗</span></a><button type="button" id="notes-toggle" aria-controls="reader-notes" aria-expanded="false"><span id="notes-label">My notes</span><span class="notes-count" id="notes-count">0</span></button></div></div>'''

def notes_panel():
    return '''<aside class="notes-rail" id="reader-notes" aria-label="Personal annotations"><button type="button" class="drawer-close" id="notes-close">Close notes ×</button><div class="notes-header"><div class="section-number">THE MARGIN</div><h2>Your field notes <span>✎</span></h2><p>Highlight a sentence in the text. Save a thought beside it.</p></div>
      <div id="passage-picker" class="passage-picker" hidden><label for="note-passage">Choose a text passage</label><select id="note-passage"></select><button type="button" id="annotate-passage" class="sync-button">Add note to passage</button></div><div class="notes-toolbar"><button id="show-all-notes" type="button" class="text-action">All notes</button><span id="sync-status" aria-live="polite">Local draft</span></div>
      <div id="notes-list" class="notes-list"><div class="empty-notes"><span>“</span><p>Good reading leaves traces.<br>Select a passage to begin.</p></div></div>
      <div class="sync-card"><div class="sync-top"><span class="sync-mark">↗</span><strong>Sync with GitHub</strong></div><p>This is a <b>public learning journal</b>. GitHub-sync makes your highlights and notes visible to everyone. Never write secrets or customer data.</p><details id="sync-details"><summary>Connect for sync</summary><label for="notes-repo">Public notes repository</label><input id="notes-repo" type="text" value="shantanuchandra/sovereign-ai-mastery" autocomplete="off" spellcheck="false"><label for="github-token">Fine-grained GitHub token</label><input id="github-token" type="password" autocomplete="off" spellcheck="false" placeholder="github_pat_…"><p class="token-help">Scope: this repository only; Contents: read & write. Token is held in memory, never written to local storage or the repository.</p><button type="button" id="connect-github" class="sync-button">Connect & sync</button><button type="button" id="disconnect-github" class="text-action" hidden>Disconnect</button></details><button id="sync-now" class="text-action" type="button">Load shared notes from GitHub ↗</button></div>
      <div class="rail-end">ANNOTATIONS / V1 <span>•</span> MARKUP AS MEMORY</div></aside>'''

def frame(body,page,title,prefix='',article=False,toc=None):
    if article:
        toc_lines=''.join(f'<a href="#{html.escape(k,quote=True)}">{html.escape(v)}</a>' for k,v in (toc or []))
        match = re.fullmatch(r'Module (\d{2})', title)
        status = ('EDUCATIONALLY RELEASED / INDEPENDENT REVIEW PENDING'
                  if int(match.group(1)) in educational_release_numbers()
                  else 'DRAFT / RELEASE NOT RECORDED') if match else 'LEARNING RESOURCE'
        body=f'''<div class="read-content-header"><div class="book-eyebrow">THE LIBRARY <span>/</span> {html.escape(title)}</div><div class="reading-tools"><span class="chapter-status">{status}</span><span class="reading-time">READ / ANNOTATE / REVISIT</span></div></div><div class="prose" data-annotatable="true" data-page-id="{html.escape(page)}">{body}</div><nav class="on-page" aria-label="In this chapter"><div class="section-number">IN THIS CHAPTER</div>{toc_lines}</nav>'''
        if page=='module01' and title=='Module 01':
            body+='''<section class="chapter-next"><div class="section-number">AFTER THIS CHAPTER</div><h2>Test the sovereignty claim.</h2><p>Build a claim register, run its local structural checks and review the question-led carousel.</p><a class="simple-link" href="../labs/module-01/index.html">Open practical lab ↗</a><a class="simple-link" href="../onboarding/index.html">Try Decision Studio ↗</a><a class="simple-link" href="../learning/index.html">Practice with the adaptive tutor ↗</a><a class="simple-link" href="../social/module-01/CAROUSEL.html">Open question deck ↗</a></section>'''
        if page=='module04' and title=='Module 04':
            body+='''<section class="chapter-next"><div class="section-number">AFTER THIS CHAPTER</div><h2>Test a GCC ecosystem claim before buying.</h2><p>Cross-check public issuer sources, classify fictional workload routes, and reject hard-boundary violations.</p><a class="simple-link" href="../labs/module-04/index.html">Open Module 04 evidence lab ↗</a><a class="simple-link" href="../social/module-04/CAROUSEL.html">Explore the eight-question deck ↗</a><a class="simple-link" href="../social/module-04/POST.html">Read the teaching post ↗</a><a class="simple-link" href="../learning/index.html">Try Architecture Studio ↗</a></section>'''
        if page=='module03' and title=='Module 03':
            body+='''<section class="chapter-next"><div class="section-number">AFTER THIS CHAPTER</div><h2>Verify the requirement before buying the architecture.</h2><p>Evaluate fictional enterprise constraints, trace controls to evidence and explain the release decision.</p><a class="simple-link" href="../labs/module-03/index.html">Open Module 03 lab ↗</a><a class="simple-link" href="../learning/index.html">Practice in Architecture Studio ↗</a><a class="simple-link" href="../social/module-03/CAROUSEL.html">Explore the eight-question deck ↗</a><a class="simple-link" href="../social/module-03/POST.html">Read the teaching post ↗</a></section>'''
        if page=='module02' and title=='Module 02':
            body+='''<section class="chapter-next"><div class="section-number">AFTER THIS CHAPTER</div><h2>Test a maturity claim before approving it.</h2><p>Run the synthetic scoring lab and examine its hard-gate evidence.</p><a class="simple-link" href="../labs/module-02/index.html">Open Module 02 lab ↗</a><a class="simple-link" href="../learning/index.html">Try Architecture Studio ↗</a><a class="simple-link" href="../social/module-02/CAROUSEL.html">Explore the eight-question deck ↗</a><a class="simple-link" href="../social/module-02/POST.html">Read the teaching post ↗</a></section>'''
        if page in ('module','module05') and title=='Module 05':
            body+='''<section class="chapter-next"><div class="section-number">AFTER THIS CHAPTER</div><h2>Turn the question into a decision.</h2><p>Try the local lab, then explore the HTML version of the LinkedIn question deck.</p><a class="simple-link" href="../labs/module-05/index.html">Open practical lab ↗</a><a class="simple-link" href="../social/module-05/CAROUSEL.html">Open question deck ↗</a></section>'''
    outer=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{html.escape(title)} — Sovereign AI Field Guide</title><meta name="description" content="A sourced, annotated book on enterprise sovereign AI product leadership."><link rel="stylesheet" href="{prefix}assets/site.css"></head>
    <body data-repo="shantanuchandra/sovereign-ai-mastery" data-page="{html.escape(page)}"><a class="skip-link" href="#main">Skip to chapter</a><div class="reading-layout">{book_sidebar(page,prefix,bool(re.fullmatch(r"Module \d{2}",title)))}<div class="reading-main">{topbar(page,prefix)}<div class="reading-grid"><main class="book-page" id="main" tabindex="-1">{body}<div class="page-bottom"><span>THE SOVEREIGN AI FIELD GUIDE</span><span>◆</span><span>LEARN • BUILD • QUESTION</span></div></main>{notes_panel()}</div></div></div>
    <div class="selection-toolbar" id="selection-toolbar" hidden role="toolbar" aria-label="Selection options"><button type="button" id="add-highlight">Highlight</button><button type="button" id="add-note">✎ Add note</button></div>
    <dialog id="note-dialog" aria-labelledby="note-dialog-title"><form method="dialog" id="note-form"><div class="dialog-eyebrow">FIELD NOTE / YOUR READER'S MARGIN</div><h2 id="note-dialog-title">What are you thinking?</h2><blockquote id="selected-quote"></blockquote><label for="note-body">Your note</label><textarea id="note-body" rows="5" maxlength="2000" placeholder="Question an assumption, note a decision, or connect this to your work…"></textarea><div class="dialog-actions"><button type="button" id="cancel-note">Cancel</button><button type="submit" id="save-note">Save note</button></div></form></dialog>
    <script defer src="{prefix}assets/site.js"></script><script defer src="{prefix}assets/annotations.js"></script></body></html>'''
    return outer

def write(path,s):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(s,encoding='utf-8')

def home():
    return '''<div class="home-cover" data-annotatable="true" data-page-id="index">
      <div class="book-eyebrow">VOLUME I <span>——</span> AN EXECUTIVE FIELD GUIDE</div>
      <div class="cover-ornament" aria-hidden="true"><span>✳</span><i></i><span>✳</span></div>
      <div class="cover-title"><span class="cover-pretitle">THE QUESTION THAT STARTS EVERYTHING</span><h1>Who controls<br>the <em>intelligence?</em></h1><p class="cover-deck">A working book about sovereign AI: the architecture, the power structures, and the decisions behind enterprise autonomy.</p></div>
      <div class="cover-rule"></div>
      <div class="cover-meta"><div><span>THE COURSE</span><strong>24 chapters<br>7 parts</strong></div><div><span>THE PRACTICE</span><strong>Technical labs<br>Product decisions</strong></div><div><span>THE FOCUS</span><strong>UAE & GCC<br>Global perspective</strong></div></div>
      <div class="opening-note"><span class="section-number">EDITOR'S NOTE / 001</span><p>Most discussions about sovereign AI begin with a map. <strong>Where is the data?</strong> That is only one of several necessary questions. The harder questions concern who can change a model, who can operate the infrastructure, whose laws apply, and what happens when a vendor relationship ends.</p><p>This field guide is built for product leaders who must answer those questions in architecture reviews, boardrooms, and actual deployments. Not by borrowing certainty from a vendor brochure, but by tracing each claim to a control and to evidence.</p><a class="reading-link" href="modules/01-sovereign-ai-fundamentals.html">Begin with Module 01 <span>↗</span></a></div>
    </div>
    <div class="reading-section" data-annotatable="true" data-page-id="index-section">
      <div class="section-intro"><span class="section-number">01 / THE FRAMEWORK</span><h2>Four questions before one architecture.</h2><p>Sovereignty is not a binary product label. Start with four dimensions of control and make every claim testable.</p></div>
      <div class="dimension-grid"><a href="taxonomy/ONTOLOGY.html"><span>01</span><strong>Territorial</strong><p>Where are data, compute, backups, and logs actually located?</p><b>↗</b></a><a href="taxonomy/ONTOLOGY.html"><span>02</span><strong>Operational</strong><p>Who has administrative access, key custody, and shutdown authority?</p><b>↗</b></a><a href="taxonomy/ONTOLOGY.html"><span>03</span><strong>Technological</strong><p>Can models, platforms and vendors be replaced without losing capability?</p><b>↗</b></a><a href="taxonomy/ONTOLOGY.html"><span>04</span><strong>Legal</strong><p>Which entities, laws, obligations and contracts govern the system?</p><b>↗</b></a></div>
      <div class="manifesto"><span class="quote-mark">“</span><p>A sovereignty claim without a control and an evidence trail is a hypothesis, not an assurance.</p><span class="manifesto-foot">COURSE PRINCIPLE / A DECISION FRAMEWORK, NOT AN OFFICIAL STANDARD</span></div>
    </div>
    <div class="reading-section chapter-preview"><div class="section-intro"><span class="section-number">02 / AN OPEN CHAPTER</span><h2>A worked example, not a brochure.</h2><p>Begin with Module 01: a sourced introduction to enterprise control, concrete classification and testable sovereignty claims.</p></div>
      <a class="chapter-feature" href="modules/01-sovereign-ai-fundamentals.html"><div class="feature-index"><span>PART I</span><span>01</span></div><div class="feature-copy"><div class="feature-type">FIRST PUBLISHED CHAPTER <span>·</span> FOUNDATIONS</div><h3>Who controls the intelligence?</h3><p>Classify a sovereignty claim. Inspect dependencies and evidence. Run the local lab. Make the product decision.</p><span class="feature-action">Read chapter 01 <b>↗</b></span></div></a>
      <div class="after-feature"><a href="learning/index.html">Explore the Architecture & Learning Studio <span>↗</span></a><a href="onboarding/index.html">Try the quick questionnaire <span>↗</span></a><a href="taxonomy/ONTOLOGY.html">Explore the ontology <span>↗</span></a><a href="social/module-01/CAROUSEL.html">View the HTML question deck <span>↗</span></a><a href="curriculum.html">Browse all 24 modules <span>↗</span></a></div>
    </div>'''

def study_plan():
    plan = json.loads((ROOT/'learning/study-plan.json').read_text())
    authored = chapter_files()
    assert len(plan['modules']) == 24 and sum(len(m['hours']) for m in plan['modules']) == 240
    options = '<option value="all">All 24 modules</option>'
    sections = []
    for module in plan['modules']:
        number = module['number']
        ident = f'{number:02}'
        title = html.escape(module['title'])
        options += f'<option value="{ident}">{ident} · {title}</option>'
        if number in authored:
            state = ('Educationally released; independent validation pending.' if number in educational_release_numbers() else 'Chapter authored; educational release not recorded.')
            destination = f'../modules/{authored[number].stem}.html'
            action = f'<a href="{destination}">Open Module {ident} ↗</a>'
        else:
            state = 'Planned module; full lesson and practical materials are not yet authored.'
            action = f'<a href="../curriculum.html#module-{ident}">View syllabus ↗</a>'
        hours = []
        for hour in module['hours']:
            key = html.escape(hour['id'], quote=True)
            hours.append(f'''<li><label for="{key}"><input id="{key}" type="checkbox" data-hour="{key}"> Hour {hour['hour']:02} · {html.escape(hour['title'])}</label><p>{html.escape(hour['activity'])}</p><p class="study-output"><strong>Keep:</strong> {html.escape(hour['output'])}</p></li>''')
        sections.append(f'''<section data-module="{ident}" id="module-{ident}" class="study-module"><h2>Module {ident} — {title}</h2><p class="study-state">{state} {action}</p><p><strong>Scenario:</strong> {html.escape(module['scenario'])}. <strong>PM artifact:</strong> {html.escape(module['artifact'])}.</p><ol class="study-hours">{''.join(hours)}</ol></section>''')
    body = f'''<div class="prose"><div class="book-eyebrow">24 MODULES / 240 STUDY HOURS</div><h1 id="study-plan">One deliberate hour at a time.</h1><p>Each module has ten one-hour sessions: study, map, build, challenge and defend. Use one module per week or choose your own pace. These are relative study hours, not booked appointments or delivery promises.</p><p>{html.escape(plan['notice'])}</p><p>The status beside each module reflects the recorded educational release decision, not independent approval. Use only published synthetic instructions; never enter confidential data.</p><label for="plan-module">Choose a module</label><select id="plan-module">{options}</select><p id="plan-progress" role="status">0 of 240 study hours marked complete</p><p id="plan-status">Progress is stored in this browser. Export a study record to keep a copy. No data is sent to a server.</p><button type="button" id="export-plan">Export study record (.md)</button><noscript><p>All 240 sessions are readable without JavaScript. Saving, filtering and exporting require JavaScript.</p></noscript>{''.join(sections)}</div>'''
    result = frame(body, 'schedule', 'Hourly study plan', '../')
    return result.replace('</body>', '<script type="module" src="./study-plan.mjs"></script></body>')


def main():
    print("Markdown renderer: "+("pandoc" if shutil.which("pandoc") else "mistune"))
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    shutil.copytree(ROOT/'site/assets', DIST/'assets')
    for name in ['diagrams','labs','social','onboarding','learning','roadmap']:
        if (ROOT/name).exists():
            shutil.copytree(ROOT/name, DIST/name, ignore=shutil.ignore_patterns('__pycache__','*.pyc','tests'))
    (DIST/'taxonomy').mkdir(exist_ok=True)
    shutil.copy2(ROOT/'taxonomy/ontology.yaml',DIST/'taxonomy/ontology.yaml')
    write(DIST/'index.html',frame(home(),'index','Opening pages'))
    write(DIST/'learning/schedule.html', study_plan())
    paths=[
      ('TOC.md','curriculum.html','curriculum','Complete contents'),
      ('taxonomy/ONTOLOGY.md','taxonomy/ONTOLOGY.html','ontology','Taxonomy & ontology'),
      ('STYLE_GUIDE.md','editorial.html','editorial','Editorial standards'),
      ('CHAPTER_TEMPLATE.md','CHAPTER_TEMPLATE.html','editorial','Chapter template'),
      ('chapters/05-laws-regulation-jurisdiction.md','modules/05-laws-regulation-jurisdiction.html','module05','Module 05'),
      ('labs/module-01/README.md','labs/module-01/index.html','module01','Module 01 lab'),
      ('labs/module-02/README.md','labs/module-02/index.html','module02','Module 02 lab'),
      ('labs/module-03/README.md','labs/module-03/index.html','module03','Module 03 requirements lab'),
      ('labs/module-04/README.md','labs/module-04/index.html','module04','Module 04 GCC evidence lab'),
      ('social/module-01/POST.md','social/module-01/POST.html','module01','LinkedIn post draft 01'),
      ('social/module-02/POST.md','social/module-02/POST.html','module02','LinkedIn post draft 02'),
      ('social/module-03/POST.md','social/module-03/POST.html','module03','LinkedIn post draft 03'),
      ('social/module-04/POST.md','social/module-04/POST.html','module04','LinkedIn post draft 04'),
      ('social/module-05/SLIDES.md','social/module-05/SLIDES.html','module','Question deck outline'),
      ('social/module-05/POST.md','social/module-05/POST.html','module','LinkedIn post draft'),
      ('labs/module-05/README.md','labs/module-05/index.html','module05','Module 05 lab'),
      ('labs/module-06/README.md','labs/module-06/index.html','module06','Module 06 governance lab'),
      ('labs/module-09/README.md','labs/module-09/index.html','module09','Module 09 compute lab'),
      ('labs/module-12/README.md','labs/module-12/index.html','module12','Module 12 lab'),
      ('labs/module-12/REQUIREMENTS.md','labs/module-12/REQUIREMENTS.html','module12','Sovereign RAG requirements'),
      ('social/module-12/POST.md','social/module-12/POST.html','module12','Module 12 post'),
      ('labs/module-13/README.md','labs/module-13/index.html','module13','Module 13 lab'),
      ('labs/module-13/TRADEOFF_MEMO.md','labs/module-13/TRADEOFF_MEMO.html','module13','Optimization tradeoff memo'),
      ('social/module-13/POST.md','social/module-13/POST.html','module13','Module 13 post'),
      ('labs/module-14/README.md','labs/module-14/index.html','module14','Module 14 lab'),
      ('labs/module-14/CONTROL_SPEC.md','labs/module-14/CONTROL_SPEC.html','module14','Agent control specification'),
      ('social/module-14/POST.md','social/module-14/POST.html','module14','Module 14 post'),
      ('labs/module-17/README.md','labs/module-17/index.html','module17','Module 17 lab'),
      ('labs/module-17/OPERATING_MODEL.md','labs/module-17/OPERATING_MODEL.html','module17','Versioned release gates and privacy-conscious operations'),
      ('social/module-17/POST.md','social/module-17/POST.html','module17','Module 17 post'),
      ('labs/module-21/README.md','labs/module-21/index.html','module21','Module 21 lab'),
      ('labs/module-21/BUSINESS_CASE.md','labs/module-21/BUSINESS_CASE.html','module21','Economics and procurement'),
      ('social/module-21/POST.md','social/module-21/POST.html','module21','Module 21 post'),
      ('labs/module-22/README.md','labs/module-22/index.html','module22','Module 22 lab'),
      ('labs/module-22/CAPSTONE_PRD.md','labs/module-22/CAPSTONE_PRD.html','module22','Capstone blueprint'),
      ('social/module-22/POST.md','social/module-22/POST.html','module22','Module 22 post'),
      ('labs/module-23/README.md','labs/module-23/index.html','module23','Module 23 lab'),
      ('labs/module-23/ACCEPTANCE_REPORT.md','labs/module-23/ACCEPTANCE_REPORT.html','module23','Integrated platform MVP'),
      ('social/module-23/POST.md','social/module-23/POST.html','module23','Module 23 post'),
      ('labs/module-24/README.md','labs/module-24/index.html','module24','Module 24 lab'),
      ('labs/module-24/EXECUTIVE_PORTFOLIO.md','labs/module-24/EXECUTIVE_PORTFOLIO.html','module24','Executive defense'),
      ('social/module-24/POST.md','social/module-24/POST.html','module24','Module 24 post'),
      ('labs/module-23/OPERATING_MANUAL.md','labs/module-23/OPERATING_MANUAL.html','module23','MVP operating manual'),
      ('labs/module-20/README.md','labs/module-20/index.html','module20','Module 20 lab'),
      ('labs/module-20/PLATFORM_PRD.md','labs/module-20/PLATFORM_PRD.html','module20','Product requirements and tenant onboarding'),
      ('social/module-20/POST.md','social/module-20/POST.html','module20','Module 20 post'),
      ('labs/module-19/README.md','labs/module-19/index.html','module19','Module 19 lab'),
      ('labs/module-19/OPPORTUNITY_ASSESSMENT.md','labs/module-19/OPPORTUNITY_ASSESSMENT.html','module19','Evidence-based enterprise discovery'),
      ('social/module-19/POST.md','social/module-19/POST.html','module19','Module 19 post'),
      ('labs/module-18/README.md','labs/module-18/index.html','module18','Module 18 lab'),
      ('labs/module-18/EXIT_PLAN.md','labs/module-18/EXIT_PLAN.html','module18','Recovery and vendor-exit evidence'),
      ('social/module-18/POST.md','social/module-18/POST.html','module18','Module 18 post'),
      ('labs/module-16/README.md','labs/module-16/index.html','module16','Module 16 lab'),
      ('labs/module-16/CUSTODY_REVIEW.md','labs/module-16/CUSTODY_REVIEW.html','module16','Identity, key custody and attestation limits'),
      ('social/module-16/POST.md','social/module-16/POST.html','module16','Module 16 post'),
      ('labs/module-15/README.md','labs/module-15/index.html','module15','Module 15 lab'),
      ('labs/module-15/THREAT_MODEL.md','labs/module-15/THREAT_MODEL.html','module15','Security threat boundaries and acceptance tests'),
      ('social/module-15/POST.md','social/module-15/POST.html','module15','Module 15 post'),
      ('labs/module-11/README.md','labs/module-11/index.html','module11','Module 11 local model lab'),
      ('labs/module-11/MODEL_MATRIX.md','labs/module-11/MODEL_MATRIX.html','module11','Model-choice matrix'),
      ('social/module-11/POST.md','social/module-11/POST.html','module11','Model strategy post'),
      ('labs/module-10/README.md','labs/module-10/index.html','module10','Module 10 deployment lab'),
      ('labs/module-10/ADR.md','labs/module-10/ADR.html','module10','Deployment scorecard and ADR'),
      ('social/module-10/POST.md','social/module-10/POST.html','module10','Deployment decisions post'),
      ('labs/module-09/WORKSHEET.md','labs/module-09/WORKSHEET.html','module09','Compute-sizing worksheet'),
      ('social/module-09/POST.md','social/module-09/POST.html','module09','Compute decisions post'),
      ('labs/module-08/README.md','labs/module-08/index.html','module08','Module 08 data lifecycle lab'),
      ('labs/module-08/CONTROL_SPEC.md','labs/module-08/CONTROL_SPEC.html','module08','Data-control specification'),
      ('social/module-08/POST.md','social/module-08/POST.html','module08','Data lifecycle post'),
      ('labs/module-07/README.md','labs/module-07/index.html','module07','Module 07 architecture lab'),
      ('labs/module-07/ADR.md','labs/module-07/ADR.html','module07','Architecture decision record'),
      ('social/module-07/POST.md','social/module-07/POST.html','module07','Architecture post'),
      ('social/module-06/POST.md','social/module-06/POST.html','module06','LinkedIn post draft 06'),
      ('social/module-06/SLIDES.md','social/module-06/SLIDES.html','module06','Question deck outline 06'),
    ]
    # Publish every source-authored chapter as soon as it has substantive content.
    # Module 05 retains its legacy HTML fallback until its Markdown source exists.
    for number, chapter in chapter_files().items():
        if number != 5:
            paths.append((chapter.relative_to(ROOT).as_posix(),
                          f'modules/{chapter.stem}.html',
                          f'module{number:02}', f'Module {number:02}'))
    for source,dest,page,title in paths:
        if not (ROOT/source).exists():
            # Temporary compatibility for reference chapters published before
            # the source-first build workflow was introduced.
            old_html=ROOT/dest
            if old_html.exists():
                (DIST/dest).parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(old_html,DIST/dest)
            continue
        content,sections=article_content(ROOT/source,dest,diagram=(page=='module' and source.startswith('chapters/') and source.startswith('chapters/05')))
        if page=='curriculum':
            soup=BeautifulSoup(content,'html.parser')
            for h in soup.find_all('h3'):
                m=re.match(r'Module (\d{2})',h.get_text())
                if m:h['id']=f'module-{m.group(1)}'
            content=str(soup)
        prefix='../'*dest.count('/')
        write(DIST/dest,frame(content,page,title,prefix,True,sections))
    # Custom-designed HTML carousels, independent of Markdown rendering.
    for n in ('01','02','03','04','05','06','07','08','09'):
        if (ROOT/f'social/module-{n}/CAROUSEL.html').exists():
            shutil.copy2(ROOT/f'social/module-{n}/CAROUSEL.html',DIST/f'social/module-{n}/CAROUSEL.html')
    print('Built',len(list(DIST.rglob('*.html'))),'HTML pages in', DIST)

if __name__ == '__main__':
    main()
