#!/usr/bin/env python3
"""Check static href/src targets and HTML/SVG fragments without network access.

Run after the site build and PDF exports. This does not inspect CSS URLs,
JavaScript-generated routes, remote URLs, or PDF viewer fragment directives.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest
from urllib.parse import quote, unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ORIGIN = 'https://static-site.invalid'
HTML_SUFFIXES = {'.html', '.htm'}


@dataclass(frozen=True)
class Reference:
    line: int
    attribute: str
    value: str
    is_base: bool = False


class Document(HTMLParser):
    def __init__(self, source: str):
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.references: list[Reference] = []
        self.base: str | None = None
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if attributes.get('id') is not None:
            self.ids.add(attributes['id'])
        if tag == 'a' and attributes.get('name') is not None:
            self.ids.add(attributes['name'])  # Legacy HTML fragment targets.
        if tag == 'base' and self.base is None and attributes.get('href') is not None:
            self.base = attributes['href']
        for key in ('href', 'src', 'xlink:href'):
            if attributes.get(key) is not None:
                self.references.append(Reference(self.getpos()[0], key, attributes[key], tag == 'base' and key == 'href'))

    handle_startendtag = handle_starttag


def audit(root: Path) -> tuple[list[str], dict[str, int]]:
    root = root.resolve()
    counts = {'html_files': 0, 'local_references': 0, 'fragments': 0, 'skipped_urls': 0}
    problems: list[str] = []
    if not root.is_dir():
        return [f'{root}: site directory does not exist'], counts
    files = {path.resolve() for path in root.rglob('*') if path.is_file()}
    documents: dict[Path, Document] = {}
    for path in sorted(files):
        if path.suffix.lower() in HTML_SUFFIXES:
            try:
                path.relative_to(root)
                documents[path] = Document(path.read_text(encoding='utf-8'))
            except (OSError, ValueError, UnicodeError) as error:
                problems.append(f'{path}: cannot parse local HTML: {error}')
    counts['html_files'] = len(documents)
    if not documents:
        problems.append(f'{root}: no HTML documents found')
    svg_ids: dict[Path, set[str]] = {}
    for source, document in documents.items():
        source_url = ORIGIN + '/' + quote(source.relative_to(root).as_posix(), safe='/')
        try:
            base_url = urljoin(source_url, document.base) if document.base is not None else source_url
        except ValueError as error:
            problems.append(f'{source.relative_to(root)}: invalid base URL: {error}')
            continue
        for reference in document.references:
            prefix = f'{source.relative_to(root)}:{reference.line}: {reference.attribute}={reference.value!r}'
            try:
                # base href resolves against the document, rather than against itself.
                reference_base = source_url if reference.is_base else base_url
                url = urlsplit(urljoin(reference_base, reference.value.strip().replace('\\', '/')))
                if url.scheme not in ('http', 'https') or url.netloc != urlsplit(ORIGIN).netloc:
                    counts['skipped_urls'] += 1
                    continue
                counts['local_references'] += 1
                decoded_path = unquote(url.path, errors='strict')
                target = (root / decoded_path.lstrip('/')).resolve()
                try:
                    target.relative_to(root)
                except ValueError:
                    problems.append(prefix + ': target escapes the site directory')
                    continue
                if target.is_dir():
                    target = next((target / name for name in ('index.html', 'index.htm') if target / name in files), target / 'index.html')
                if target not in files:
                    problems.append(prefix + f': missing target {target.relative_to(root)}')
                    continue
                # Text-fragment directives do not name an HTML ID. Preserve an ID before one.
                fragment = unquote(url.fragment, errors='strict').split(':~:', 1)[0]
                if not fragment:
                    continue
                ids: set[str] | None = None
                if target.suffix.lower() in HTML_SUFFIXES:
                    ids = documents[target].ids if target in documents else None
                elif target.suffix.lower() == '.svg':
                    if target not in svg_ids:
                        svg_ids[target] = {element.attrib['id'] for element in ET.parse(target).iter() if 'id' in element.attrib}
                    ids = svg_ids[target]
                if ids is not None:
                    counts['fragments'] += 1
                    if fragment not in ids:
                        problems.append(prefix + f': missing fragment #{fragment} in {target.relative_to(root)}')
            except (OSError, ValueError, UnicodeError, ET.ParseError) as error:
                problems.append(prefix + f': invalid local reference: {error}')
    return problems, counts


class LinkCheckerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='site-links-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def put(self, path, content=''):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding='utf-8')

    def test_encoded_paths_ids_directory_and_legacy_targets(self):
        self.put('index.html', '<a href="nested/">Directory</a><a href="nested/doc%20name.html?q=1#caf%C3%A9">Doc</a><a href="#old">Old</a><a name="old"></a>')
        self.put('nested/index.html', '<img src="/asset%20name.svg#mark">')
        self.put('nested/doc name.html', '<p id="café">Text</p>')
        self.put('asset name.svg', '<svg xmlns="http://www.w3.org/2000/svg"><g id="mark"/></svg>')
        errors, counts = audit(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(counts['fragments'], 3)

    def test_missing_pdf_and_fragment_are_both_reported(self):
        self.put('index.html', '<a href="QUESTIONS.pdf">PDF</a><a href="#absent">Anchor</a>')
        errors, _ = audit(self.root)
        self.assertEqual(len(errors), 2)
        self.assertTrue(any('missing target QUESTIONS.pdf' in error for error in errors))
        self.assertTrue(any('missing fragment #absent' in error for error in errors))

    def test_external_schemes_and_protocol_relative_are_skipped(self):
        self.put('index.html', '<a href="https://example.org/absent">Web</a><img src="//example.org/x"><a href="mailto:a@example.org">Mail</a><img src="data:image/png;base64,x"><a href="javascript:void(0)">JS</a>')
        errors, counts = audit(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(counts['skipped_urls'], 5)

    def test_pdf_viewer_and_text_fragment_directives_are_not_ids(self):
        self.put('index.html', '<a href="file.pdf#page=2">PDF</a><a href="#:~:text=hello">Text</a><a href="#valid:~:text=hello">Both</a><p id="valid">hello</p>')
        self.put('file.pdf', 'synthetic existence fixture only')
        self.assertEqual(audit(self.root)[0], [])

    def test_base_url_and_query_only_local_reference(self):
        self.put('index.html', '<base href="nested/"><a href="doc.html#ok">Doc</a>')
        self.put('nested/index.html', '')
        self.put('nested/doc.html', '<a href="?changed#ok">Self</a><p id="ok">OK</p>')
        self.assertEqual(audit(self.root)[0], [])

    def test_base_element_is_distinct_from_matching_anchor_value(self):
        self.put('index.html', '<base href="nested/"><a href="nested/">Nested again</a>')
        self.put('nested/index.html', '')
        errors, _ = audit(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn('missing target nested/nested', errors[0])

    def test_source_filename_with_url_reserved_characters(self):
        self.put('index.html', '<a href="doc%23name.html#ok">Doc</a>')
        self.put('doc#name.html', '<a href="#ok">Self</a><p id="ok">OK</p>')
        self.assertEqual(audit(self.root)[0], [])

    def test_decode_once_and_reject_encoded_site_escape(self):
        self.put('index.html', '<a href="literal%2520name.txt">Name</a><a href="%2e%2e/outside.html">Escape</a>')
        self.put('literal%20name.txt', '')
        errors, _ = audit(self.root)
        self.assertEqual(len(errors), 1)
        self.assertIn('escapes the site directory', errors[0])

    def test_missing_svg_fragment_and_empty_site(self):
        self.assertTrue(audit(self.root)[0])
        self.put('index.html', '<svg><use href="icons.svg#absent"/></svg>')
        self.put('icons.svg', '<svg/>')
        self.assertIn('missing fragment #absent', audit(self.root)[0][0])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', type=Path, default=Path('dist'))
    parser.add_argument('--self-test', action='store_true', help='Run isolated local regression cases, without auditing dist')
    args = parser.parse_args()
    if args.self_test:
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LinkCheckerTests))
        return 0 if result.wasSuccessful() else 1
    problems, counts = audit(args.root)
    for problem in problems:
        print('ERROR ' + problem)
    print(f"Checked {counts['html_files']} HTML files, {counts['local_references']} local href/src references, {counts['fragments']} HTML/SVG fragments; skipped {counts['skipped_urls']} external or non-site URLs.")
    print(f"{'FAIL' if problems else 'PASS'}: {len(problems)} broken local references or site errors")
    return 1 if problems else 0


if __name__ == '__main__':
    raise SystemExit(main())
