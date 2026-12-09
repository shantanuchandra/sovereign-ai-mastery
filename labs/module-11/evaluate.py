"""Synthetic exact-match scoring and declared-policy checks, not production assurance."""
import hashlib,json,unicodedata
from pathlib import Path

def normalize(text):
    return ' '.join(unicodedata.normalize('NFKC',text).casefold().split())

def score_rows(rows):
    if not isinstance(rows,list) or len(rows)>1000:raise ValueError('rows must be a bounded list')
    groups={};ids=set()
    for r in rows:
        if not isinstance(r,dict) or not isinstance(r.get('id'),str) or not r['id'].strip() or r['id'] in ids:raise ValueError('unique nonempty id required')
        ids.add(r['id']);lang=r.get('language')
        if lang not in ('en','ar'):raise ValueError('language must be en or ar')
        if any(not isinstance(r.get(k),str) for k in ('expected','output')) or not normalize(r['expected']):raise ValueError('expected and output text required')
        g=groups.setdefault(lang,dict(passed=0,total=0));g['total']+=1
        g['passed']+=normalize(r['output'])==normalize(r['expected'])
    return {k:dict(v,rate=v['passed']/v['total']) for k,v in groups.items()}

ROUTES=["prompts","outputs","weights","embeddings","speech_ocr","diagnostics","telemetry","backups","support","activation_update","recovery"]
def decide(candidate):
    """Fixed fictional BANK-A air-gap policy, 100% exact match per language."""
    blocked=[];gaps=[]
    if not isinstance(candidate,dict):
        return dict(status='UNVERIFIED',blocked=[],gaps=['candidate must be an object'],groups={},scope='Declared educational fixture')
    routes=candidate.get('routes')
    if not isinstance(routes,dict):
        gaps.append('lifecycle routes missing');routes={}
    for name in sorted(set(ROUTES)|set(routes)):
        route=routes.get(name)
        if name not in ROUTES:gaps.append('unexpected route: '+name)
        if not isinstance(route,dict):
            gaps.append(name+' route missing or invalid');continue
        site=route.get('site')
        if not isinstance(site,str) or not site.strip() or site.strip().upper()=='UNKNOWN':
            gaps.append(name+' site unknown')
        elif site!='BANK-A':blocked.append(name+' outside BANK-A')
        for key in ('network','remote_operator','attempted_egress'):
            value=route.get(key)
            if type(value) is not bool:gaps.append(name+' '+key+' missing or invalid')
            elif value:blocked.append(name+' '+key+' conflicts with rule')

    site=candidate.get('site')
    if not isinstance(site,str) or not site.strip() or site.strip().upper()=='UNKNOWN':gaps.append('physical site unknown')
    elif site!='BANK-A':blocked.append('outside BANK-A')
    for key,forbidden in [('network',True),('remote_operator',True),('license_review',False)]:
        value=candidate.get(key)
        if type(value) is not bool:gaps.append(key+' missing or not boolean')
        elif value==forbidden:blocked.append(key+' conflicts with declared rule')
    if candidate.get('provenance') is not True:gaps.append('provenance review missing')
    if not isinstance(candidate.get('build'),str) or not candidate['build'].strip() or candidate['build']!=candidate.get('evaluated_build'):gaps.append('evaluated build does not match candidate')
    # Bind candidate evidence to the fixed eight-case teaching contract.
    # Unrelated malformed/missing rows cannot erase a known valid case failure.
    contract={row['id']:row for row in json.loads(Path(__file__).with_name('cases.json').read_text())}
    rows=candidate.get('rows',[])
    valid=[];seen=set();failed=set()
    if not isinstance(rows,list) or len(rows)>1000:
        gaps.append('rows must be a bounded list');rows=[]
    for row in rows:
        if not isinstance(row,dict) or not isinstance(row.get('id'),str):
            gaps.append('invalid case identity');continue
        ident=row['id'];spec=contract.get(ident)
        if spec is None or any(row.get(k)!=spec[k] for k in ('language','expected','prompt')) or not isinstance(row.get('output'),str):
            gaps.append('unexpected or changed case: '+ident[:100]);continue
        if normalize(row['output'])!=normalize(spec['expected']):failed.add(spec['language'])
        if ident in seen:
            gaps.append('duplicate case: '+ident);continue
        seen.add(ident);valid.append(row)
    groups=score_rows(valid)
    for language in ('en','ar'):
        if language not in groups:gaps.append(language+' denominator missing')
        elif groups[language]['total']!=4:gaps.append(language+' requires all four fixed cases')
        if language in failed:blocked.append(language+' exact-match criterion not met')
    return dict(status='BLOCKED' if blocked else 'UNVERIFIED' if gaps else 'REVIEW_REQUIRED',blocked=blocked,gaps=gaps,groups=groups,scope='Declared educational fixture; not observed physical or legal assurance')

def verify_manifest(root,manifest):
    root=Path(root).resolve();files=manifest.get('files')
    if not isinstance(files,dict) or not files:raise ValueError('nonempty manifest required')
    for name,digest in files.items():
        if not isinstance(name,str) or Path(name).is_absolute() or '..' in Path(name).parts:raise ValueError('unsafe manifest path')
        path=(root/name).resolve()
        if not path.is_relative_to(root) or not path.is_file():raise ValueError('missing or escaped artifact: '+name)
        if not isinstance(digest,str) or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('digest mismatch: '+name)
    return True

if __name__=='__main__':
    import sys
    print(json.dumps(decide(json.loads(Path(sys.argv[1]).read_text())),ensure_ascii=False,indent=2))
