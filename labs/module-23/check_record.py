"""Validate retained observation consistency, not independent authenticity."""
import argparse
import json
import hashlib
import math
from pathlib import Path
from gateway import build_identity,MODEL,REVISION,SITE

HISTORICAL = Path(__file__).with_name('observed-actual-http-run.json')
HISTORICAL_SHA256 = '3ca303c23a2af6c1404af2264352d6727994933f1a88a79c7682dab0100214d1'
HISTORICAL_V2 = Path(__file__).with_name('observed-actual-http-run-v2.json')
HISTORICAL_V2_SHA256 = 'c8a0632e2686c81ca1933ca873208d48d814490897bed29292c59a18a43c14d0'

def historical_record():
    raw=HISTORICAL.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=HISTORICAL_SHA256:raise ValueError('historical observation digest changed')
    return json.loads(raw)

def historical_v2_record():
    raw=HISTORICAL_V2.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=HISTORICAL_V2_SHA256:raise ValueError('historical v2 observation digest changed')
    return json.loads(raw)

def check(record, historical=False, historical_v2=False):
    if not isinstance(record,dict):raise ValueError('record must be a JSON object')
    if historical and historical_v2:raise ValueError('choose one historical observation')
    original=historical_record()
    selected=original if historical else historical_v2_record() if historical_v2 else None
    build,manifest=(selected['build_id'],selected['build_manifest']) if selected is not None else build_identity()
    expected_schema='module23-actual-http-v1' if historical else 'module23-actual-http-v2' if historical_v2 else 'module23-actual-http-v3'
    if record.get('schema')!=expected_schema or record.get('build_id')!=build or record.get('build_manifest')!=manifest:raise ValueError('stale or mismatched build')
    runtime=record.get('model_runtime',{})
    if runtime.get('model')!=MODEL or runtime.get('revision')!=REVISION or runtime.get('torch','').split('+')[0]!='2.9.1' or runtime.get('transformers')!='4.57.3':raise ValueError('unexpected runtime')
    if runtime.get('device')!='cpu' or runtime.get('dtype')!='float32' or runtime.get('max_new_tokens')!=24 or runtime.get('do_sample') is not False:raise ValueError('unexpected generation policy')
    hashes=runtime.get('artifact_hashes',{})
    if hashes!=original['model_runtime']['artifact_hashes']:raise ValueError('pinned artifact inventory mismatch')
    rows=record.get('requests',[]);calls=record.get('model_calls',[])
    expected=[200,200,403,200,403] if historical else [200,200,403,200,409,409,403] if historical_v2 else [200,200,403,200,409,409,409,403]
    if selected is None:
        expected_attempts=[
            {'category':'diagnostics','declaration':{'destination':SITE,'transport':'network','outcome':'denied'}},
            {'category':'diagnostics','declaration':{'destination':'OTHER-BUILDING','transport':'offline-media','outcome':'denied'}},
            {'category':'diagnostics','declaration':{'destination':SITE,'transport':'offline-media','outcome':'denied','network':True}},
        ]
        if record.get('injected_policy_attempts')!=expected_attempts:raise ValueError('injected attempt declaration mismatch')
    if len(rows)!=len(expected) or [r.get('http_status') for r in rows]!=expected or [r.get('new_model_calls') for r in rows]!=[1,1]+[0]*(len(expected)-2):raise ValueError('request/control observations changed')
    for i,row in enumerate(rows):
        prior=original['requests'][i if i<4 else 4]
        if row.get('request')!=prior['request'] or row.get('principal')!=prior['principal']:raise ValueError('unexpected fixture request')
        if i<2:
            if row['response'].get('source_citations')!=prior['response']['source_citations']:raise ValueError('citation mismatch')
        elif not historical and 4<=i<len(expected)-1:
            if row['response']!={'status':'DENIED','reason':'GATE_BLOCKED'}:raise ValueError('attempt denial mismatch')
        elif row['response']!=prior['response']:raise ValueError('denied/abstained response mismatch')
    if not historical and record.get('boundary_context')!='Loopback functional harness; BANK-A policy declarations are synthetic; no physical air-gap claim':raise ValueError('boundary scope missing')
    if len(calls)!=2:raise ValueError('two actual generations required')
    for i,call in enumerate(calls):
        if call.get('cross_tenant_canary_in_context') is not False or call.get('retired_canary_in_context') is not False:raise ValueError('context contamination')
        if not isinstance(call.get('raw_output'),str) or not call['raw_output'].strip() or call['raw_output']!=rows[i]['response'].get('candidate_text'):raise ValueError('raw output mismatch')
        if type(call.get('generated_tokens')) is not int or not 1<=call['generated_tokens']<=24:raise ValueError('invalid generated tokens')
        if type(call.get('input_tokens')) is not int or not 1<=call['input_tokens']<=1024:raise ValueError('invalid input tokens')
        if type(call.get('generation_seconds')) not in (int,float) or not 0<=call['generation_seconds']<math.inf:raise ValueError('invalid generation timing')
        if rows[i]['response'].get('release')!='REVIEW_REQUIRED':raise ValueError('unsupported release claim')
    if record.get('release')!='REVIEW_REQUIRED':raise ValueError('unsupported approval')
    if record.get('evidence_states',{}).get('R6')!='UNKNOWN':raise ValueError('recovery not demonstrated')
    if record.get('evidence_states')!=original['evidence_states']:raise ValueError('unsupported evidence or physical assurance claim')
    events=original['audit_events']
    if not historical:events=events[:4]+[{'tenant':'tenant-a','operation':'query','outcome':'DENIED','reason':'GATE_BLOCKED','context_count':0}]*(len(expected)-5)+events[4:]
    if record.get('audit_events')!=events:raise ValueError('unexpected audit fields or outcomes')
    if selected is not None and record!=selected:raise ValueError('historical observation changed')
    return True

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record',nargs='?',type=Path,help='Fresh observation to check; omit for original historical run')
    history=parser.add_mutually_exclusive_group()
    history.add_argument('--historical',action='store_true',help='Check an exact copy of the v1 historical observation, never current-build evidence')
    history.add_argument('--historical-v2',action='store_true',help='Check an exact copy of the superseded v2 observation, never current-build evidence')
    args=parser.parse_args()
    historical=args.historical or (args.record is None and not args.historical_v2)
    args.record=args.record or (HISTORICAL_V2 if args.historical_v2 else HISTORICAL)
    try:
        record=json.loads(args.record.read_text())
        check(record,historical=historical,historical_v2=args.historical_v2)
    except (OSError,ValueError,TypeError,AttributeError,KeyError) as error:
        parser.exit(1,f'FAIL: {args.record}: {error}\n')
    print(f'PASS: {args.record} matches '+('historical v2 record, not current build evidence' if args.historical_v2 else 'original historical record, not current build evidence' if historical else 'current bounded service build')+'; not independent provenance')

if __name__=='__main__':main()
