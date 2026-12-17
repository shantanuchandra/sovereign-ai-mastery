"""Validate synthetic blueprint traceability; never inspect a physical deployment."""
import copy
import hashlib
import json
from datetime import date
from pathlib import Path

REQS = {'R1':'T-TENANT','R2':'T-GROUNDING','R3':'T-PREMISES','R4':'T-OFFLINE','R5':'T-CURRENT','R6':'T-RESTORE'}
NODES = ('user','gateway','identity','retriever','corpus','model','audit','backup','operator','updates')
ARTIFACTS = ('prompts','responses','documents','ocr','speech','embeddings','weights','logs','traces','metrics','backups','support','updates','activation','recovery','media','keys','registry','diagnostics','operators','control_plane','cache')
SITES = {'BANK-A':'BANK-A-BUILDING-1','REGION-B':'REGION-B-APPROVED-REGION'}
CONTRACTS = {'query':('POST','/query'),'health':('GET','/health')}
CONTRACT_FIELDS = {'id','method','path','auth','unknown_fields','response_fields'}
FLOW_CONTRACTS = (
    ('user','gateway','prompts'),
    ('gateway','identity','principal'),
    ('gateway','retriever','query'),
    ('retriever','corpus','documents'),
    ('retriever','model','context'),
    ('gateway','audit','minimized-event'),
    ('corpus','backup','snapshot'),
    ('operator','gateway','administration'),
    ('updates','model','offline-bundle'),
)


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def plan_id(plan):
    """Digest the design, excluding submitted observations and implementation identity."""
    fields=('schema','buyer','graph','paths','requirements','contracts','offline','attempts')
    return hashlib.sha256(canonical({k:plan.get(k) for k in fields})).hexdigest()


def text(value): return isinstance(value,str) and bool(value.strip())


def validate(plan):
    conflicts, unknown = [], []
    if not isinstance(plan,dict): plan={}; unknown.append('plan:invalid')
    buyer=plan.get('buyer')
    if not isinstance(buyer,dict): buyer={}; unknown.append('buyer')
    if set(plan)-{'schema','buyer','graph','paths','offline','requirements','contracts','build_id','blueprint_id','evidence','attempts'}: unknown.append('plan:unknown-fields')
    mode=buyer.get('mode')
    if buyer.get('id')=='BANK-A' and mode!='premises-offline': conflicts.append('buyer:BANK-A-boundary')
    if not text(buyer.get('id')): unknown.append('buyer:id')
    if mode not in ('premises-offline','approved-region'): unknown.append('buyer:mode')
    buyer_id=buyer.get('id')
    site=SITES.get(buyer_id) if isinstance(buyer_id,str) else None
    if site is None: unknown.append('buyer:unrecognized')
    elif not text(buyer.get('site')): unknown.append('buyer:site')
    elif buyer['site']!=site: conflicts.append('buyer:site')
    if buyer_id=='REGION-B' and mode!='approved-region': conflicts.append('buyer:REGION-B-boundary')
    paths=plan.get('paths')
    if not isinstance(paths,dict): paths={}; unknown.append('paths')
    graph=plan.get('graph')
    if not isinstance(graph,dict): graph={}; unknown.append('graph')
    nodes=graph.get('nodes')
    if not isinstance(nodes,list): nodes=[]; unknown.append('nodes')
    flows=graph.get('flows')
    if not isinstance(flows,list): flows=[]; unknown.append('flows')
    # Independently inspect every provided location before completeness gates.
    locations=list(paths.items())
    locations += [(f'node:{n.get("id","unknown")}',n.get('location')) for n in nodes if isinstance(n,dict)]
    locations += [(f'flow:{i}',f.get('location')) for i,f in enumerate(flows) if isinstance(f,dict)]
    for label,location in locations:
        if mode in ('premises-offline','approved-region') and text(location) and location not in (site,'unknown'):
            conflicts.append(f'external:{label}')
        elif not text(location) or location=='unknown': unknown.append(f'location:{label}')
    # Every supplied placement and attempted-route category must have a counterpart.
    attempts=plan.get('attempts')
    if not isinstance(attempts,dict): attempts={}; unknown.append('attempts')
    for key in set(ARTIFACTS)|set(paths)|set(attempts):
        if key not in paths: unknown.append(f'path:{key}')
        if key not in attempts: unknown.append(f'attempts:{key}')
        records=attempts.get(key)
        if not isinstance(records,list):
            unknown.append(f'attempts:{key}:invalid'); continue
        for i,record in enumerate(records):
            label=f'attempt:{key}:{i}'
            if not isinstance(record,dict): unknown.append(label+':invalid'); continue
            dest=record.get('destination'); transport=record.get('transport')
            # Scan known conflicts even if outcome or sibling fields are malformed.
            if text(dest) and dest!='unknown' and dest!=site: conflicts.append(label+':external')
            if (mode=='premises-offline' or buyer_id=='BANK-A') and transport=='network':
                conflicts.append(label+':network')
            if not text(dest) or dest=='unknown' or transport not in ('network','offline-media') or record.get('outcome') not in ('denied','succeeded'):
                unknown.append(label+':incomplete')
            if set(record)-{'destination','transport','outcome'}: unknown.append(label+':unknown-fields')
    offline=plan.get('offline')
    if not isinstance(offline,dict): offline={}; unknown.append('offline')
    if mode=='premises-offline':
        if offline.get('network') not in (None,'unknown','disconnected'): conflicts.append('offline:connected')
        elif offline.get('network')!='disconnected': unknown.append('offline:network')
        for key in ('media_review','update_review','operator_review'):
            if offline.get(key) is False: conflicts.append(f'offline:{key}')
            elif offline.get(key) is not True: unknown.append(f'offline:{key}')
        for key in ARTIFACTS:
            if paths.get(key)!=site: unknown.append(f'path:{key}')
    elif mode=='approved-region':
        if buyer.get('placement_review') is False: conflicts.append('region:rejected')
        elif buyer.get('placement_review') is not True: unknown.append('region:placement-review')
        for key in ARTIFACTS:
            if paths.get(key)!=site: unknown.append(f'path:{key}')
    if plan.get('schema')!='capstone-blueprint-v2': unknown.append('schema')
    node_ids=[]
    for n in nodes:
        if not isinstance(n,dict) or not text(n.get('id')) or not text(n.get('owner')):
            unknown.append('node:invalid'); continue
        node_ids.append(n['id'])
    if len(node_ids)!=len(set(node_ids)): conflicts.append('graph:duplicate-node')
    if set(node_ids)!=set(NODES): unknown.append('graph:required-nodes')
    typed_flows=set()
    for f in flows:
        if not isinstance(f,dict) or not all(text(f.get(k)) for k in ('from','to','artifact','location')):
            unknown.append('flow:invalid'); continue
        if f['from'] not in node_ids or f['to'] not in node_ids: conflicts.append('graph:dangling-edge')
        typed=(f['from'],f['to'],f['artifact'])
        if typed not in FLOW_CONTRACTS: conflicts.append('graph:flow-contract')
        if typed in typed_flows: conflicts.append('graph:duplicate-flow')
        typed_flows.add(typed)
    if not set(FLOW_CONTRACTS) <= typed_flows: unknown.append('graph:required-flows')
    requirements=plan.get('requirements')
    if not isinstance(requirements,list): requirements=[]; unknown.append('requirements')
    ids=[]
    for req in requirements:
        if not isinstance(req,dict) or not text(req.get('id')):
            unknown.append('requirement:invalid'); continue
        ids.append(req['id'])
        if not text(req.get('owner')) or req.get('test_id')!=REQS.get(req['id']): unknown.append(f'requirement:{req["id"]}:mapping')
    if len(ids)!=len(set(ids)): conflicts.append('requirement:duplicate')
    if set(ids)!=set(REQS): unknown.append('requirements:coverage')
    contracts=plan.get('contracts')
    if not isinstance(contracts,list): contracts=[]; unknown.append('contracts')
    operations=[]
    for c in contracts:
        if not isinstance(c,dict) or not text(c.get('id')): unknown.append('contract:invalid'); continue
        operations.append(c['id'])
        if set(c)-CONTRACT_FIELDS: conflicts.append(f'contract:{c["id"]}:unknown-fields')
        if CONTRACTS.get(c['id'])!=(c.get('method'),c.get('path')): unknown.append(f'contract:{c["id"]}:route')
        if c.get('auth')!='current-fixture-principal': conflicts.append(f'contract:{c["id"]}:auth')
        if c.get('unknown_fields')!='reject' or c.get('response_fields')!=(['answer','citations','decision'] if c['id']=='query' else ['decision']): unknown.append(f'contract:{c["id"]}:shape')
    if len(operations)!=len(set(operations)): conflicts.append('contract:duplicate')
    if set(operations)!=set(CONTRACTS): unknown.append('contract:coverage')
    try: calculated=plan_id(plan)
    except (ValueError,TypeError,OverflowError): calculated=None; unknown.append('plan:non-json')
    if calculated is None or plan.get('blueprint_id')!=calculated: unknown.append('blueprint:identity')
    build=plan.get('build_id')
    if not text(build) or len(build)!=64 or any(c not in '0123456789abcdef' for c in build): unknown.append('build:identity')
    evidence=plan.get('evidence')
    if not isinstance(evidence,list): evidence=[]; unknown.append('evidence')
    seen=[]
    for record in evidence:
        if not isinstance(record,dict): unknown.append('evidence:invalid'); continue
        rid=record.get('requirement_id')
        # Scan known failures before completeness; unattributed failures need triage.
        if record.get('status')=='FAIL':
            conflicts.append(f'evidence:{rid if text(rid) else "unattributed"}:failed')
        if not text(rid): unknown.append('evidence:requirement'); continue
        seen.append(rid)
        if record.get('status')!='PASS': unknown.append(f'evidence:{rid}:not-pass')
        if record.get('build_id')!=build or record.get('blueprint_id')!=calculated or record.get('test_id')!=REQS.get(rid): unknown.append(f'evidence:{rid}:binding')
        if not text(record.get('artifact')) or not text(record.get('owner')): unknown.append(f'evidence:{rid}:provenance')
        try:
            checked=date.fromisoformat(record.get('observed_at'))
            if checked!=date(2026,11,28): unknown.append(f'evidence:{rid}:review-date')
        except (ValueError,TypeError): unknown.append(f'evidence:{rid}:date')
    if len(seen)!=len(set(seen)): conflicts.append('evidence:duplicate')
    if set(seen)!=set(REQS): unknown.append('evidence:coverage')
    return {'decision':'BLOCKED' if conflicts else 'UNKNOWN' if unknown else 'READY_FOR_MVP_REVIEW',
            'blueprint_id':calculated,'build_id':build if text(build) else None,
            'conflicts':sorted(set(conflicts)),'unknowns':sorted(set(unknown)),
            'assurance':'SYNTHETIC_DECLARATIONS_ONLY','production_approval':False}


def fixture(mode='premises-offline'):
    location=SITES['BANK-A' if mode=='premises-offline' else 'REGION-B']
    p={'schema':'capstone-blueprint-v2','buyer':{'id':'BANK-A' if mode=='premises-offline' else 'REGION-B','mode':mode,'placement_review':True,'site':location},
       'graph':{'nodes':[{'id':n,'owner':'fictional-'+n,'location':location} for n in NODES],
                'flows':[{'from':a,'to':b,'artifact':c,'location':location} for a,b,c in FLOW_CONTRACTS]},
       'paths':dict.fromkeys(ARTIFACTS,location),'attempts':{a:[] for a in ARTIFACTS},'offline':{'network':'disconnected','media_review':True,'update_review':True,'operator_review':True},
       'requirements':[{'id':r,'owner':'fictional-control-owner','test_id':t} for r,t in REQS.items()],
       'contracts':[{'id':i,'method':m,'path':path,'auth':'current-fixture-principal','unknown_fields':'reject','response_fields':['answer','citations','decision'] if i=='query' else ['decision']} for i,(m,path) in CONTRACTS.items()],
       'build_id':hashlib.sha256(b'synthetic-module22-build-manifest').hexdigest()}
    p['blueprint_id']=plan_id(p)
    p['evidence']=[{'requirement_id':r,'test_id':t,'blueprint_id':p['blueprint_id'],'build_id':p['build_id'],'status':'PASS','owner':'fictional-test-owner','observed_at':'2026-11-28','artifact':'synthetic-declaration:'+t} for r,t in REQS.items()]
    return p


def demo():
    base=fixture(); missing=copy.deepcopy(base); missing['evidence'].pop()
    external=copy.deepcopy(missing); external['paths']['diagnostics']='outside-building'
    changed=copy.deepcopy(base); changed['contracts'][0]['path']='/changed-query'
    return {'scope':'blueprint consistency only; evidence records are invented','complete':validate(base),'missing':validate(missing),'external_and_missing':validate(external),'changed_contract':validate(changed),'approved_region':validate(fixture('approved-region'))}

if __name__=='__main__': print(json.dumps(demo(),indent=2))
