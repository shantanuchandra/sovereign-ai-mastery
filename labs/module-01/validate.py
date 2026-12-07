#!/usr/bin/env python3
"""Validate claim structure, not real-world sovereignty or regulatory compliance."""
import json, sys
from pathlib import Path
REQUIRED = ('id','workload','scope','dimension','owner','criterion','control','test','evidence')
DIMENSIONS = {'territorial','operational','technological','legal_contractual'}
SCOPES = {'national','sectoral','enterprise','workload'}

PATHS = {'source','preprocess','inference','retrieval','output','telemetry','backup','support','activation_update'}

def boundary_check(record):
    """Return hard failures and gaps for synthetic strict-boundary assertions."""
    if not isinstance(record, dict) or record.get('mode') not in ('premises','airgap'):
        raise ValueError('Invalid strict boundary')
    site = record.get('site')
    if not isinstance(site, str) or not site.strip() or site == 'unknown':
        raise ValueError('Named site required')
    routes = record.get('routes')
    if not isinstance(routes, list):
        raise ValueError('Routes must be an array')
    failures, gaps, seen = [], [], set()
    for route in routes:
        if not isinstance(route, dict) or route.get('kind') not in PATHS or route['kind'] in seen:
            raise ValueError('Invalid or duplicate lifecycle route')
        kind = route['kind']
        seen.add(kind)
        destination = route.get('site')
        scope = route.get('network_scope', 'unknown')
        attempt = route.get('prohibited_attempt', 'unknown')
        if scope not in ('none','internal','external','unknown') or attempt not in ('none','blocked','succeeded','unknown'):
            raise ValueError('Invalid network or attempt state')
        if destination is None or destination == 'unknown' or destination == '':
            gaps.append(kind + ': destination unknown')
        elif not isinstance(destination, str):
            raise ValueError('Destination must be text')
        elif destination != site:
            failures.append(kind + ': outside named premises')
        if scope == 'external' or (record['mode'] == 'airgap' and scope == 'internal'):
            failures.append(kind + ': prohibited network')
        if attempt in ('blocked','succeeded'):
            failures.append(kind + ': prohibited attempt ' + attempt)
        if scope == 'unknown' or attempt == 'unknown':
            gaps.append(kind + ': incomplete network evidence')
    gaps.extend('Missing route: ' + kind for kind in sorted(PATHS - seen))
    return failures, gaps

def assess(claim):
    if not isinstance(claim, dict):
        return {'id':'<missing>','status':'INVALID','reason':'Claim must be an object'}
    missing=[field for field in REQUIRED if not claim.get(field)]
    if missing: return {'id':claim.get('id','<missing>'),'status':'INVALID','reason':'Missing: '+', '.join(missing)}
    if claim['scope'] not in SCOPES or claim['dimension'] not in DIMENSIONS:
        return {'id':claim['id'],'status':'INVALID','reason':'Unrecognized scope or dimension'}
    e=claim['evidence']
    if not isinstance(e,dict):return {'id':claim['id'],'status':'INVALID','reason':'Evidence must be an object'}
    gaps = []
    if 'boundary' in claim:
        try:
            failures, gaps = boundary_check(claim['boundary'])
        except ValueError as error:
            return {'id':claim['id'],'status':'INVALID','reason':str(error)}
        if failures:
            return {'id':claim['id'],'status':'BLOCKED','reason':'; '.join(failures)}
    # A known adverse observation outranks missing provenance.
    if e.get('outcome') == 'fail':
        return {'id':claim['id'],'status':'BLOCKED','reason':'Reported adverse test; preserve and investigate'}
    if e.get('outcome') not in (None, 'pass', 'unknown'):
        return {'id':claim['id'],'status':'INVALID','reason':'Unrecognized evidence outcome'}
    if gaps:
        return {'id':claim['id'],'status':'UNVERIFIED','reason':'; '.join(gaps)}
    if e.get('status') != 'tested' or not e.get('source') or not e.get('observed_at') or e.get('outcome') != 'pass':
        return {'id':claim['id'],'status':'UNVERIFIED','reason':'Dated test evidence not supplied'}
    # A reported test does not independently establish that the control passes.
    return {'id':claim['id'],'status':'REVIEW_REQUIRED','reason':'Test record present; verify outcome and authenticity separately'}

def main(path):
    obj=json.loads(Path(path).read_text())
    if not isinstance(obj.get('claims'),list):raise ValueError('claims must be an array')
    report={'results':[assess(c) for c in obj['claims']]}
    print(json.dumps(report,indent=2));return int(any(x['status']=='INVALID' for x in report['results']))
if __name__=='__main__':sys.exit(main(sys.argv[1] if len(sys.argv)>1 else str(Path(__file__).with_name('claims.json'))))