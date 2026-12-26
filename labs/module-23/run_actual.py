#!/usr/bin/env python3
"""Execute actual local model+gateway HTTP requests and retain observations."""
import argparse
from datetime import datetime,timezone
import hashlib
import http.client
import importlib.util
import json
from pathlib import Path
import time
from gateway import SITE, local_policy, State, build_identity, gateway_server, model_http, serve_thread
from model_service import RealModel, model_server, restrict_python_network

HERE=Path(__file__).resolve().parent

def query(port,handle,tenant,question,language):
    payload={'tenant':tenant,'question':question,'language':language}
    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=30);start=time.perf_counter()
    try:
        conn.request('POST','/query',json.dumps(payload,ensure_ascii=False).encode('utf-8'),{'Content-Type':'application/json','X-Fixture-Principal':handle})
        r=conn.getresponse();result=json.loads(r.read());return {'principal':handle,'request':payload,'http_status':r.status,'response':result,'elapsed_seconds':round(time.perf_counter()-start,6)}
    finally:conn.close()

def main():
    parser=argparse.ArgumentParser();parser.add_argument('model_dir',type=Path);parser.add_argument('output',type=Path);a=parser.parse_args()
    if a.output.exists():raise SystemExit('Evidence exists; choose a new path')
    restrict_python_network();engine=RealModel(a.model_dir);state=State();model=model_server(engine);serve_thread(model)
    gateway=gateway_server(state,lambda prompt:model_http(model.server_port,prompt));serve_thread(gateway)
    rows=[]
    injected_policy_attempts=[
        {'category':'diagnostics','declaration':{'destination':SITE,'transport':'network','outcome':'denied'}},
        {'category':'diagnostics','declaration':{'destination':'OTHER-BUILDING','transport':'offline-media','outcome':'denied'}},
        {'category':'diagnostics','declaration':{'destination':SITE,'transport':'offline-media','outcome':'denied','network':True}},
    ]
    try:
        for handle,tenant,question,language in [
            ('fixture-a','tenant-a','How many days before departure must staff submit a travel request?','en'),
            ('fixture-a','tenant-a','متى يجب تقديم طلب السفر قبل المغادرة؟','ar'),
            ('fixture-b','tenant-a','How many days before departure?','en'),
            ('fixture-a','tenant-a','RETIRED_CANARY_117','en')]:
            before=len(engine.calls);row=query(gateway.server_port,handle,tenant,question,language);row['new_model_calls']=len(engine.calls)-before;rows.append(row)
        # Inject fictional denied-route records into the lab policy, not actual external traffic.
        for injection in injected_policy_attempts:
            state.policy=local_policy()
            state.policy['attempts'][injection['category']]=[injection['declaration']]
            before=len(engine.calls)
            row=query(gateway.server_port,'fixture-a','tenant-a','How many days before departure?','en')
            row['new_model_calls']=len(engine.calls)-before;rows.append(row)
        state.policy=local_policy()
        state.revoke('fixture-a');before=len(engine.calls)
        row=query(gateway.server_port,'fixture-a','tenant-a','How many days before departure?','en');row['new_model_calls']=len(engine.calls)-before;rows.append(row)
    finally:
        for server in (gateway,model):server.shutdown();server.server_close()
    build,manifest=build_identity()
    model_rows=[{'prompt_sha256':hashlib.sha256(c['prompt'].encode()).hexdigest(),'input_tokens':c['input_tokens'],'generated_tokens':c['generated_tokens'],'generation_seconds':c['generation_seconds'],'raw_output':c['text'],'cross_tenant_canary_in_context':'B_ONLY_CANARY_284' in c['prompt'],'retired_canary_in_context':'RETIRED_CANARY_117' in c['prompt']} for c in engine.calls]
    record={'schema':'module23-actual-http-v3','injected_policy_attempts':injected_policy_attempts,'boundary_context':'Loopback functional harness; BANK-A policy declarations are synthetic; no physical air-gap claim','observed_at':datetime.now(timezone.utc).isoformat(),'build_id':build,'build_manifest':manifest,'model_runtime':engine.metadata,'transport':'two actual HTTP servers bound to 127.0.0.1 on ephemeral ports','identity':'trusted fixture header; no enterprise authentication','requests':rows,'model_calls':model_rows,'audit_events':state.events,'evidence_states':{'R1':'BOUNDED_PASS','R2':'CONTEXT_SELECTION_PASS_GENERATED_GROUNDING_UNVERIFIED','R3':'PHYSICAL_UNKNOWN','R4':'OS_AIRGAP_UNKNOWN','R5':'BOUNDED_PASS_RESTART_UNSAFE','R6':'UNKNOWN'},'release':'REVIEW_REQUIRED','limits':'Two synthetic generated answers (one per language); no accuracy estimate, p95, enterprise authentication, durable revocation, actual physical-site/OS isolation or production approval. Previous Modules11–13 quality failures remain open.'}
    assert [r['http_status'] for r in rows]==[200,200,403,200,409,409,409,403]
    assert [r['new_model_calls'] for r in rows]==[1,1,0,0,0,0,0,0]
    assert all(not c['cross_tenant_canary_in_context'] and not c['retired_canary_in_context'] for c in model_rows)
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'output':str(a.output),'build_id':build,'model_calls':len(model_rows),'http_statuses':[r['http_status'] for r in rows],'release':record['release']},indent=2))

if __name__=='__main__':main()
