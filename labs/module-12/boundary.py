"""Declared synthetic BANK-A policy, not observed physical assurance."""
ROUTES=("sources","ocr","normalized_text","chunks","embeddings","index_replicas","reranking","prompts","outputs","diagnostics","telemetry","cache","backups","media_transfer","activation_update","support","recovery")

def local_fixture():
    return {name:{"site":"BANK-A","network":False,"remote_operator":False,"attempted_egress":False} for name in ROUTES}

def assess(routes):
    blocked=[];gaps=[]
    if not isinstance(routes,dict):
        return {"status":"UNVERIFIED","blocked":[],"gaps":["route inventory missing"]}
    for name in sorted(set(ROUTES)|set(routes),key=str):
        if name not in ROUTES: gaps.append(f"unexpected route: {name}")
        route=routes.get(name)
        if not isinstance(route,dict):
            gaps.append(f"{name}: missing declaration");continue
        site=route.get("site")
        if not isinstance(site,str) or not site.strip() or site.strip().upper()=="UNKNOWN": gaps.append(f"{name}: unknown site")
        elif site!="BANK-A": blocked.append(f"{name}: outside BANK-A")
        for key in ("network","remote_operator","attempted_egress"):
            value=route.get(key)
            if type(value) is not bool: gaps.append(f"{name}: missing/invalid {key}")
            elif value: blocked.append(f"{name}: {key} prohibited")
    return {"status":"BLOCKED" if blocked else "UNVERIFIED" if gaps else "REVIEW_REQUIRED","blocked":blocked,"gaps":gaps}
