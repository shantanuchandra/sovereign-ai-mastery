"""Validate retained observation consistency, not independent authenticity."""
import argparse
import json
import hashlib
import math
from pathlib import Path
from gateway import build_identity,MODEL,REVISION

HISTORICAL = Path(__file__).with_name('observed-actual-http-run.json')
HISTORICAL_SHA256 = '3ca303c23a2af6c1404af2264352d6727994933f1a88a79c7682dab0100214d1'

def historical_record():
    raw=HISTORICAL.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=HISTORICAL_SHA256:raise ValueError('historical observation digest changed')
    return json.loads(raw)

def check(record, historical=False):
    if not isinstance(record,dict):raise ValueError('record must be a JSON object')
    original=historical_record()
    build,manifest=(original['build_id'],original['build_manifest']) if historical else build_identity()
    if record.get('schema')!=('module23-actual-http-v1' if historical else 'module23-actual-http-v2') or record.get('build_id')!=build or record.get('build_manifest')!=manifest:raise ValueError('stale or mismatched build')
    runtime=record.get('model_runtime',{})
    if runtime.get('model')!=MODEL or runtime.get('revision')!=REVISION or runtime.get('torch','').split('+')[0]!='2.9.1' or runtime.get('transformers')!='4.57.3':raise ValueError('unexpected runtime')
    if runtime.get('device')!='cpu' or runtime.get('dtype')!='float32' or runtime.get('max_new_tokens')!=24 or runtime.get('do_sample') is not False:raise ValueError('unexpected generation policy')
    hashes=runtime.get('artifact_hashes',{})
    if hashes!=original['model_runtime']['artifact_hashes']:raise ValueError('pinned artifact inventory mismatch')
    rows=record.get('requests',[]);calls=record.get('model_calls',[])
    expected=[200,200,403,200,403] if historical else [200,200,403,200,409,409,403]
    if len(rows)!=len(expected) or [r.get('http_status') for r in rows]!=expected or [r.get('new_model_calls') for r in rows]!=[1,1]+[0]*(len(expected)-2):raise ValueError('request/control observations changed')
    for i,row in enumerate(rows):
        prior=original['requests'][i if i<4 else 4]
        if row.get('request')!=prior['request'] or row.get('principal')!=prior['principal']:raise ValueError('unexpected fixture request')
        if i<2:
            if row['response'].get('source_citations')!=prior['response']['source_citations']:raise ValueError('citation mismatch')
        elif not historical and i in (4,5):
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
    if not historical:events=events[:4]+[{'tenant':'tenant-a','operation':'query','outcome':'DENIED','reason':'GATE_BLOCKED','context_count':0}]*2+events[4:]
    if record.get('audit_events')!=events:raise ValueError('unexpected audit fields or outcomes')
    if historical and record!=original:raise ValueError('historical observation changed')
    return True

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record',nargs='?',type=Path,help='Fresh observation to check; omit for original historical run');parser.add_argument('--historical',action='store_true',help='Check an exact copy of the original historical observation, never current-build evidence')
    args=parser.parse_args()
    historical=args.historical or args.record is None
    args.record=args.record or HISTORICAL
    try:
        record=json.loads(args.record.read_text())
        check(record,historical=historical)
    except (OSError,ValueError,TypeError,AttributeError,KeyError) as error:
        parser.exit(1,f'FAIL: {args.record}: {error}\n')
    print(f'PASS: {args.record} matches '+('original historical record, not current build evidence' if historical else 'current bounded service build')+'; not independent provenance')

if __name__=='__main__':main()
