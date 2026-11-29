"""Validate retained observation consistency, not independent authenticity."""
import argparse
import json
import math
from pathlib import Path
from gateway import build_identity,MODEL,REVISION

def check(record):
    if not isinstance(record,dict):raise ValueError('record must be a JSON object')
    build,manifest=build_identity()
    if record.get('schema')!='module23-actual-http-v1' or record.get('build_id')!=build or record.get('build_manifest')!=manifest:raise ValueError('stale or mismatched build')
    runtime=record.get('model_runtime',{})
    if runtime.get('model')!=MODEL or runtime.get('revision')!=REVISION or runtime.get('torch','').split('+')[0]!='2.9.1' or runtime.get('transformers')!='4.57.3':raise ValueError('unexpected runtime')
    if runtime.get('device')!='cpu' or runtime.get('dtype')!='float32' or runtime.get('max_new_tokens')!=24 or runtime.get('do_sample') is not False:raise ValueError('unexpected generation policy')
    hashes=runtime.get('artifact_hashes',{})
    if len(hashes)!=9 or any(not isinstance(v,str) or len(v)!=64 for v in hashes.values()):raise ValueError('artifact inventory required')
    rows=record.get('requests',[]);calls=record.get('model_calls',[])
    if len(rows)!=5 or [r.get('http_status') for r in rows]!=[200,200,403,200,403] or [r.get('new_model_calls') for r in rows]!=[1,1,0,0,0]:raise ValueError('request/control observations changed')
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
    if any(set(e)!={'tenant','operation','outcome','reason','context_count'} for e in record.get('audit_events',[])):raise ValueError('unexpected audit fields')
    return True

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record',nargs='?',type=Path,default=Path(__file__).with_name('observed-actual-http-run.json'),help='Observation to check; defaults to the retained actual run')
    args=parser.parse_args()
    try:
        record=json.loads(args.record.read_text())
        check(record)
    except (OSError,ValueError,TypeError,AttributeError,KeyError) as error:
        parser.exit(1,f'FAIL: {args.record}: {error}\n')
    print(f'PASS: {args.record} matches bounded service build; not independent provenance')

if __name__=='__main__':main()
