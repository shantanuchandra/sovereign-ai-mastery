"""Bounded timed fixture rehearsal and evidence validation, not mastery assessment."""
import copy
import hashlib
import json
import math
import time
from datetime import date

ROLES = ('CTO', 'CISO', 'LEGAL', 'PROCUREMENT', 'CFO')
PATHS = ('prompts', 'responses', 'documents', 'ocr', 'speech', 'embeddings', 'weights', 'registry', 'keys', 'diagnostics', 'telemetry', 'backups', 'support', 'activation', 'updates', 'failover', 'media')
QUESTIONS = {
 'CTO': 'Which exact build was demonstrated, and what changes invalidate its evidence?',
 'CISO': 'Which denied actions were observed, and which physical or identity controls remain unverified?',
 'LEGAL': 'Which obligations are scenario assumptions and which require qualified applicability review?',
 'PROCUREMENT': 'Which exit dependencies, support paths and contract gaps could prevent substitution?',
 'CFO': 'What reverses the investment case when demand, utilization or operating costs change?'}

def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()

SITE = 'BANK-A-BUILDING-1'
EXTRA_PATHS = ('operator', 'control_plane', 'cache')
# Retain previous category names and include every Module 23 protected category.
CURRENT_PATHS = tuple(dict.fromkeys(PATHS + EXTRA_PATHS + ('logs', 'traces', 'metrics', 'operators', 'recovery')))

def historical_fixture():
    return {'build': 'course-fixture-24-v1', 'review_date': '2026-11-28',
            'boundary': {'paths': dict.fromkeys(PATHS, 'on-site'), 'operator': 'on-site', 'airgap': True, 'network': 'disconnected', 'media_review': True, 'offline_update_review': True},
            'claims': [{'id': 'C1', 'state': 'synthetic', 'build': 'course-fixture-24-v1', 'owner': 'course author', 'checked': '2026-11-28', 'expires': '2026-12-05', 'artifact': 'observed-defense-run.json', 'scope': 'structural fixture rehearsal only'}],
            'open_items': ['Physical boundary', 'Real identity', 'Qualified applicability', 'Actual buyer demand', 'Production quality and recovery']}

def previous_fixture():
    bundle = historical_fixture()
    bundle['build'] = 'course-fixture-24-v2'
    bundle['claims'][0].update(build=bundle['build'], artifact='fresh rehearsal output', scope='structural fixture only')
    boundary = bundle['boundary']
    boundary.update(site=SITE, operator=SITE, paths=dict.fromkeys(PATHS + EXTRA_PATHS, SITE), attempts={name: [] for name in PATHS + EXTRA_PATHS})
    return bundle

def fixture():
    bundle = previous_fixture()
    bundle['build'] = 'course-fixture-24-v3'
    bundle['claims'][0]['build'] = bundle['build']
    bundle['boundary']['paths'] = dict.fromkeys(CURRENT_PATHS, SITE)
    bundle['boundary']['attempts'] = {name: [] for name in CURRENT_PATHS}
    return bundle

def assess(bundle, historical=False):
    conflicts, gaps = [], []
    if not isinstance(bundle, dict): return {'decision': 'UNVERIFIED', 'conflicts': [], 'gaps': ['bundle'], 'mastery': 'NOT_ASSESSED'}
    build = bundle.get('build')
    if not isinstance(build, str) or not build.strip(): gaps.append('build')
    try:
        checked = date.fromisoformat(bundle.get('review_date', ''))
    except (TypeError, ValueError): checked = None; gaps.append('review_date')
    boundary = bundle.get('boundary')
    if not isinstance(boundary, dict): boundary = {}; gaps.append('boundary')
    paths = boundary.get('paths')
    if not isinstance(paths, dict): paths = {}; gaps.append('paths')
    expected = 'on-site' if historical else SITE
    if not historical:
        # Unrecognized top-level declarations cannot count as complete boundary evidence.
        if set(boundary) - {'site', 'paths', 'attempts', 'operator', 'airgap', 'network', 'media_review', 'offline_update_review'}:
            gaps.append('boundary:unknown-fields')
        site = boundary.get('site')
        if isinstance(site, str) and site not in (SITE, '', 'unknown'): conflicts.append('site')
        elif site != SITE: gaps.append('site')
        attempts = boundary.get('attempts')
        if not isinstance(attempts, dict): attempts = {}; gaps.append('attempts')
        for name in set(CURRENT_PATHS) | set(paths) | set(attempts):
            if paths.get(name) != SITE: gaps.append('placement:' + str(name))
            entries = attempts.get(name)
            if not isinstance(entries, list): gaps.append('attempts:' + str(name)); continue
            for entry in entries:
                if not isinstance(entry, dict): gaps.append('attempt:' + str(name)); continue
                destination = entry.get('destination')
                if isinstance(destination, str) and destination not in (SITE, '', 'unknown'): conflicts.append('attempt_destination:' + str(name))
                elif destination != SITE: gaps.append('attempt_destination:' + str(name))
                # Canonical Module 22/23 contract; a legacy true network marker
                # remains a known hard conflict even if the record is malformed.
                if entry.get('transport') == 'network' or entry.get('network') is True:
                    conflicts.append('attempt_network:' + str(name))
                if (entry.get('transport') not in ('network', 'offline-media')
                    or entry.get('outcome') not in ('denied', 'succeeded')
                    or set(entry) != {'destination', 'transport', 'outcome'}):
                    gaps.append('attempt_incomplete:' + str(name))
    for name, value in paths.items():
        if isinstance(value, str) and value not in (expected, 'unknown', ''): conflicts.append('external:' + str(name))
        elif value != expected: gaps.append('path:' + str(name))
    for name in PATHS:
        if paths.get(name) != expected: gaps.append('path:' + name)
    operator = boundary.get('operator')
    if isinstance(operator, str) and operator not in (expected, 'unknown', ''): conflicts.append('operator')
    elif operator != expected: gaps.append('operator')
    # BANK-A's physical disconnection is trusted case intent, never a caller relaxation.
    if boundary.get('airgap') is False: conflicts.append('airgap:fixed_requirement')
    elif boundary.get('airgap') is not True: gaps.append('airgap')
    network = boundary.get('network')
    if isinstance(network, str) and network not in ('disconnected', 'unknown', ''): conflicts.append('network')
    elif network != 'disconnected': gaps.append('network')
    for field in ('media_review', 'offline_update_review'):
        if boundary.get(field) is False: conflicts.append(field)
        elif boundary.get(field) is not True: gaps.append(field)
    claims = bundle.get('claims')
    if not isinstance(claims, list) or not claims: claims = []; gaps.append('claims')
    ids = set()
    for i, claim in enumerate(claims):
        if not isinstance(claim, dict): gaps.append(f'claim:{i}'); continue
        ident = claim.get('id')
        if not isinstance(ident, str) or not ident.strip() or ident in ids: gaps.append(f'claim_id:{i}')
        else: ids.add(ident)
        if claim.get('state') not in ('observed', 'synthetic', 'unverified'): gaps.append(f'claim_state:{i}')
        if claim.get('state') == 'unverified': gaps.append(f'claim_unverified:{i}')
        for field in ('owner', 'artifact', 'scope'):
            if not isinstance(claim.get(field), str) or not claim[field].strip(): gaps.append(f'{field}:{i}')
        if claim.get('build') != build: gaps.append(f'build_mismatch:{i}')
        try:
            start, end = date.fromisoformat(claim.get('checked', '')), date.fromisoformat(claim.get('expires', ''))
            if checked is None or not start <= checked <= end: gaps.append(f'evidence_date:{i}')
        except (TypeError, ValueError): gaps.append(f'evidence_date:{i}')
    items = bundle.get('open_items')
    if not isinstance(items, list) or not items or any(not isinstance(x, str) or not x.strip() for x in items): gaps.append('open_items')
    return {'decision': 'BLOCKED' if conflicts else 'UNVERIFIED' if gaps else 'DRAFT_REHEARSAL_ONLY',
            'conflicts': sorted(set(conflicts)), 'gaps': sorted(set(gaps)), 'mastery': 'NOT_ASSESSED',
            'assurance': 'DECLARATIONS_AND_STRUCTURE_ONLY'}

class Rehearsal:
    def __init__(self, bundle, budget_seconds=1200, clock=time.monotonic):
        if type(budget_seconds) not in (int, float) or not 0 < budget_seconds <= 86400 or not math.isfinite(budget_seconds): raise ValueError('budget')
        if not isinstance(bundle, dict): raise ValueError('bundle')
        fingerprint(bundle)  # Reject non-JSON and non-finite values before starting the clock.
        self.bundle = copy.deepcopy(bundle); self.clock = clock; self.start = clock(); self.budget = budget_seconds; self.turns = []
    def answer(self, role, answer, claim_ids):
        if role not in ROLES: raise ValueError('role')
        if any(t['role'] == role for t in self.turns): raise ValueError('duplicate role')
        if not isinstance(answer, str) or not answer.strip(): raise ValueError('answer')
        claims = self.bundle.get('claims', [])
        if not isinstance(claims, list): raise ValueError('claims')
        known = {c['id'] for c in claims if isinstance(c, dict) and isinstance(c.get('id'), str) and c['id'].strip()}
        if not isinstance(claim_ids, list) or not claim_ids or any(not isinstance(x, str) or x not in known for x in claim_ids): raise ValueError('claim reference')
        elapsed = self.clock() - self.start
        if not math.isfinite(elapsed) or elapsed < 0 or elapsed > self.budget: raise ValueError('time budget')
        turn = {'role': role, 'question': QUESTIONS[role], 'answer': answer, 'claim_ids': list(claim_ids), 'elapsed_seconds': round(elapsed, 6)}
        self.turns.append(turn); return copy.deepcopy(turn)
    def report(self):
        status = assess(self.bundle); elapsed = self.clock() - self.start
        if not math.isfinite(elapsed) or elapsed < 0: raise ValueError('invalid elapsed time')
        complete = set(t['role'] for t in self.turns) == set(ROLES)
        return {'gate': status, 'bundle_sha256': fingerprint(self.bundle), 'turns': copy.deepcopy(self.turns),
                'complete_role_coverage': complete, 'within_budget': 0 <= elapsed <= self.budget,
                'elapsed_seconds': round(elapsed, 6), 'budget_seconds': self.budget,
                'assessment': 'STRUCTURE_ONLY_NOT_HUMAN_MASTERY', 'answer_origin': 'CALLER_SUPPLIED_NOT_ASSESSED'}

def demo():
    r = Rehearsal(fixture())
    for role in ROLES:
        r.answer(role, 'Synthetic rehearsal: C1 supports only a local structural fixture. The corresponding real evidence remains open; retain a named owner and next test.', ['C1'])
    report = r.report(); report['synthetic_answers'] = True
    bad = fixture(); bad['boundary']['paths']['activation'] = 'external'; del bad['boundary']['paths']['ocr']
    bad['boundary']['attempts']['diagnostics'] = [{'destination': SITE, 'transport': 'network', 'outcome': 'denied'}]
    report['conflicting_counterfactual'] = assess(bad)
    report['limitations'] = ['No human executive defense occurred', 'Timing measures five programmatic answers, not learner fluency', 'Claim references and dates are declarations, not authenticated artifact provenance', 'No production, market, legal or physical assurance']
    return report

def interactive():
    print('Local rehearsal. Synthetic case, no mastery or enterprise approval.', flush=True)
    r = Rehearsal(fixture())
    for role in ROLES:
        print(role + ': ' + QUESTIONS[role], flush=True)
        answer = input('Your answer (one line): ')
        refs = input('Claim IDs, comma separated (fixture C1, no actual assurance): ').split(',')
        r.answer(role, answer, [x.strip() for x in refs])
    report = r.report(); report['answer_origin'] = 'INTERACTIVE_INPUT_NOT_AUTHENTICATED'
    print(json.dumps(report, indent=2, allow_nan=False))

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rehearse', action='store_true', help='Run a real local 20-minute response window')
    args = parser.parse_args()
    if args.rehearse: interactive()
    else: print(json.dumps(demo(), indent=2, allow_nan=False))
