#!/usr/bin/env python3
"""Course-wide P0 inventory and route checks. Not independent assurance."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import sys
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://shantanuchandra.github.io/sovereign-ai-mastery/'

def inventory():
    errors, routes = [], ['index.html', 'curriculum.html', 'learning/index.html',
        'learning/schedule.html', 'onboarding/index.html', 'taxonomy/ONTOLOGY.html',
        'roadmap/index.html']
    plan = json.loads((ROOT/'learning/study-plan.json').read_text())
    if [m['number'] for m in plan['modules']] != list(range(1, 25)):
        errors.append('Study plan module numbering')
    ids = [h['id'] for m in plan['modules'] for h in m['hours']]
    if len(ids) != 240 or len(set(ids)) != 240 or any(len(m['hours']) != 10 for m in plan['modules']):
        errors.append('Study plan hour inventory')
    for n in range(1, 25):
        ident = f'{n:02}'
        chapters = list((ROOT/'chapters').glob(f'{ident}-*.md'))
        keys = list((ROOT/'assessments/solutions').glob(f'{ident}-*.md'))
        lab = ROOT/f'labs/module-{ident}'
        social = ROOT/f'social/module-{ident}'
        diagrams = list((ROOT/'diagrams').glob(f'module-{ident}-*.svg'))
        if len(chapters) != 1 or len(keys) != 1 or not diagrams:
            errors.append(f'Module {ident}: chapter/key/diagram inventory')
        if not (lab/'README.md').is_file() or not list(lab.glob('test_*.py')):
            errors.append(f'Module {ident}: lab/test inventory')
        for name in ('CAROUSEL.html', 'POST.md', 'export_pdf.py'):
            path = social/name
            if not path.is_file():
                errors.append(f'Module {ident}: missing {name}')
            elif name != 'export_pdf.py' and chr(8212) in path.read_text():
                errors.append(f'Module {ident}: social em dash in {name}')
        if chapters:
            header = chapters[0].read_text(encoding='utf-8')[:3500].split('\n## ', 1)[0]
            if 'Educationally released under v4.2' not in header:
                errors.append(f'Module {ident}: release notice absent')
            if re.search(r'educational draft|educational release candidate|publication pending|publication conditional|subject to final candidate CI|deployment pending|effective upon accepted merge', header, re.I):
                errors.append(f'Module {ident}: stale release notice')
            routes.append(f'modules/{chapters[0].stem}.html')
        routes.extend([f'labs/module-{ident}/index.html',
                       f'social/module-{ident}/CAROUSEL.html',
                       f'social/module-{ident}/POST.html',
                       f'social/module-{ident}/QUESTIONS.pdf'])
        routes.extend(f'diagrams/{d.name}' for d in diagrams)
    return errors, sorted(set(routes))

def inspect_bytes(route, data):
    if route.endswith('.pdf'):
        return data.startswith(b'%PDF-')
    if route.endswith('.svg'):
        return b'<svg' in data
    return b'<html' in data.lower() and b'<title' in data.lower()

def live(route, expected_sha=None):
    """Retry transient transport failures; retain every failed attempt."""
    errors = []
    limit = 6 if expected_sha else 3
    for attempt in range(1, limit + 1):
        retry = False
        try:
            with urlopen(Request(BASE + route, headers={'User-Agent': 'SovereignAI-CourseQA/1.0', 'Cache-Control': 'no-cache'}), timeout=15) as response:
                final = response.geturl()
                data = response.read(65536)
                if not final.startswith(BASE):
                    raise ValueError('redirect outside course base: ' + final)
                if response.status != 200:
                    raise ValueError('unexpected HTTP status')
                if expected_sha:
                    if json.loads(data).get('commit') != expected_sha:
                        retry = True
                        raise ValueError('deployed commit does not match expected SHA')
                elif not inspect_bytes(route, data):
                    raise ValueError('unexpected response type')
                return {'route': route, 'status': 'PASS', 'http': response.status,
                        'attempts': attempt, 'prior_errors': errors}
        except HTTPError as exc:
            retry = exc.code in (429, 500, 502, 503, 504) or (expected_sha is not None and exc.code == 404)
            errors.append(str(exc))
        except (URLError, TimeoutError) as exc:
            retry = True
            errors.append(str(exc))
        except Exception as exc:
            errors.append(str(exc))
        if not retry or attempt == limit:
            break
        sleep(5 * attempt if expected_sha else 2 * attempt)
    return {'route': route, 'status': 'FAIL', 'error': errors[-1],
            'attempts': attempt, 'prior_errors': errors[:-1]}


def local(route):
    path = ROOT/'dist'/route
    try:
        if not inspect_bytes(route, path.read_bytes()[:65536]):
            raise ValueError('unexpected file type')
        return {'route': route, 'status': 'PASS'}
    except Exception as exc:
        return {'route': route, 'status': 'FAIL', 'error': str(exc)}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=('local', 'live'), required=True)
    parser.add_argument('--expected-sha', help='Verify deployed revision before checking live routes')
    args = parser.parse_args()
    if args.expected_sha and (args.mode != 'live' or not re.fullmatch(r'[0-9a-f]{40}', args.expected_sha)):
        parser.error('--expected-sha requires live mode and a full commit SHA')
    errors, routes = inventory()
    if args.mode == 'local':
        results = [local(route) for route in routes]
        if (ROOT/'dist/assessments').exists():
            errors.append('Facilitator assessment directory published')
        for path in (ROOT/'dist/modules').glob('*.html'):
            if 'EDUCATIONALLY RELEASED / INDEPENDENT REVIEW PENDING' not in path.read_text():
                errors.append(f'Incorrect release label: {path.name}')
    else:
        revision = live('release-revision.json', args.expected_sha) if args.expected_sha else None
        if revision and revision['status'] != 'PASS':
            errors.append('Deployed revision could not be confirmed')
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(live, routes))
        if revision:
            results.insert(0, revision)
    failed = [r for r in results if r['status'] != 'PASS']
    print(json.dumps({'mode': args.mode, 'inventory_errors': errors,
        'route_count': len(routes), 'failed_count': len(failed), 'routes': results}, indent=2))
    return int(bool(errors or failed))

if __name__ == '__main__':
    sys.exit(main())
