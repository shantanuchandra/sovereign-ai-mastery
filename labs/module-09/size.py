#!/usr/bin/env python3
"""Course-authored arithmetic on declarations, never hardware discovery or approval."""
import json
import math
from pathlib import Path
import sys

ROUTES = ('ingestion', 'training', 'embeddings', 'speech_ocr', 'inference', 'outputs',
          'diagnostics', 'telemetry', 'backup', 'support', 'activation', 'updates',
          'failover', 'retirement')

def number(data, key, low, high, integer=False):
    value = data.get(key)
    if type(value) not in (int, float) or not low <= value <= high or not math.isfinite(value):
        raise ValueError(key + ': finite number required')
    if integer and type(value) is not int:
        raise ValueError(key + ': integer required')
    if not low <= value <= high:
        raise ValueError(key + ': outside supported teaching range')
    return value

def text(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(key + ': explicit value required')
    return value

def estimate(data):
    if not isinstance(data, dict):
        raise ValueError('configuration must be an object')
    fields = {
        'parameters_billion': (.001, 10000, False), 'weight_bits': (2, 32, True),
        'layers': (1, 10000, True), 'kv_heads': (1, 10000, True),
        'head_dim': (1, 10000, True), 'context_tokens': (1, 10000000, True),
        'concurrent_sequences': (1, 1000000, True), 'kv_bytes': (1, 8, True),
        'runtime_overhead_gib': (0, 1000000, False),
        'available_memory_gib': (.001, 10000000, False),
        'headroom_fraction': (0, .9, False), 'arrival_rps': (.001, 100000000, False),
        'profile_rps': (.001, 100000000, False),
        'target_utilization': (.01, .99, False), 'installed_replicas': (1, 1000000, True),
        'spare_replicas': (0, 1000000, True), 'p95_ms': (0, 100000000, False),
        'slo_p95_ms': (.001, 100000000, False), 'error_rate': (0, 1, False),
        'max_error_rate': (0, 1, False), 'device_kw': (0, 1000000, False),
        'hours_per_month': (0, 744, False), 'energy_price_per_kwh': (0, 1000000, False),
        'fixed_monthly_cost': (0, 1000000000000, False),
        'monthly_successful_requests': (1, 1000000000000000, True),
    }
    blocked, gaps = [], []
    def present(value):
        return isinstance(value, str) and bool(value.strip())
    def known(value):
        return present(value) and value.strip().casefold() not in ("unknown", "tbd", "n/a", "unverified", "unspecified", "none", "pending")
    for target, actual in (('required_site','compute_site'),('required_country','compute_country')):
        if known(data.get(target)) and known(data.get(actual)) and data[target]!=data[actual]:
            blocked.append('Compute placement conflicts with the declared premises/country requirement.')
    airgap = data.get('physical_airgap')
    if data.get('external_network_dependencies') is True:
        blocked.append('External network dependency conflicts with named premises.')
    routes = data.get('routes')
    seen = set()
    if not isinstance(routes, list):
        gaps.append('Routes: list of declarations required.')
        routes = []
    for route in routes:
        if not isinstance(route, dict):
            gaps.append('Malformed route declaration.')
            continue
        rid=route.get('id')
        label=rid if present(rid) else '(unidentified route)'
        for target, actual in (('required_site','site'),('required_country','country')):
            if known(data.get(target)) and known(route.get(actual)) and data[target]!=route[actual]:
                blocked.append('Prohibited declared route destination: '+label)
        scope, attempt, network = route.get('scope'), route.get('attempt'), route.get('network')
        if scope=='external' or (airgap is True and (network is True or scope=='internal_network')):
            blocked.append('Prohibited network route, even if denied: '+label)
        if scope not in ('local','media','internal_network','external') or attempt not in ('completed','denied') or type(network) is not bool:
            gaps.append('Missing or malformed route evidence: '+label)
        elif network != (scope in ('internal_network','external')):
            gaps.append('Inconsistent route scope: '+label)
        if attempt=='denied':
            gaps.append('Denied route is not successful execution: '+label)
        if not all(known(route.get(k)) for k in ('id','site','country')):
            gaps.append('Missing route identity or location: '+label)
        if not present(rid):
            continue
        if rid not in ROUTES:
            gaps.append('Unclassified lifecycle route: '+rid)
        if rid in seen:
            gaps.append('Duplicate route needs reconciliation: '+rid)
        seen.add(rid)
    for missing in sorted(set(ROUTES)-seen):
        gaps.append('Missing lifecycle declaration: '+missing)
    v = {}
    for key,bounds in fields.items():
        try:
            v[key]=number(data,key,*bounds)
        except ValueError as error:
            gaps.append(str(error))
    for key in ('required_site','compute_site','required_country','compute_country','candidate_build','profile_build','currency'):
        if not known(data.get(key)):
            gaps.append(key+': explicit value required')
    for key in ('physical_airgap','external_network_dependencies'):
        if type(data.get(key)) is not bool:
            gaps.append(key+': Boolean required')
    if data.get('profile_evidence') not in ('assumption','synthetic_test','deployment_test'):
        gaps.append('profile_evidence: explicit type required')
    if {'p95_ms','slo_p95_ms'}.issubset(v) and v['p95_ms']>v['slo_p95_ms'] or {'error_rate','max_error_rate'}.issubset(v) and v['error_rate']>v['max_error_rate']:
        blocked.append('Declared latency/error result fails the selected acceptance criterion.')
    # Evaluate independent hard gates whenever their own inputs are valid.
    memory_keys={'parameters_billion','weight_bits','layers','kv_heads','head_dim','context_tokens',
                 'kv_bytes','concurrent_sequences','runtime_overhead_gib','headroom_fraction','available_memory_gib'}
    replica_keys={'arrival_rps','profile_rps','target_utilization','spare_replicas','installed_replicas'}
    if memory_keys.issubset(v):
        w=v['parameters_billion']*1e9*v['weight_bits']/8/2**30
        k=2*v['layers']*v['kv_heads']*v['head_dim']*v['context_tokens']*v['kv_bytes']*v['concurrent_sequences']/2**30
        if (w+k+v['runtime_overhead_gib'])*(1+v['headroom_fraction'])>v['available_memory_gib']:
            blocked.append('Estimated per-replica memory exceeds the declared available memory.')
    if replica_keys.issubset(v):
        if math.ceil(v['arrival_rps']/(v['profile_rps']*v['target_utilization']))+v['spare_replicas']>v['installed_replicas']:
            blocked.append('Installed replicas cannot meet the arithmetic load plus spare requirement.')
    if len(v)!=len(fields) or not known(data.get('currency')):
        return {'state':'BLOCKED' if blocked else 'UNVERIFIED','blocked':blocked,'gaps':gaps,
                'limits':'Incomplete arithmetic inputs; estimates withheld.'}

    weights = v['parameters_billion'] * 1e9 * v['weight_bits'] / 8 / 2**30
    kv = (2 * v['layers'] * v['kv_heads'] * v['head_dim'] * v['context_tokens']
          * v['kv_bytes'] * v['concurrent_sequences'] / 2**30)
    memory = (weights + kv + v['runtime_overhead_gib']) * (1 + v['headroom_fraction'])
    active = math.ceil(v['arrival_rps'] / (v['profile_rps'] * v['target_utilization']))
    required = active + v['spare_replicas']
    if data.get('profile_evidence') == 'assumption':
        gaps.append('Performance profile is an assumption, not an observed result.')
    if data.get('profile_build') != data.get('candidate_build'):
        gaps.append('Performance profile does not match the candidate build.')
    energy = v['installed_replicas'] * v['device_kw'] * v['hours_per_month'] * v['energy_price_per_kwh']
    total = v['fixed_monthly_cost'] + energy
    return {
        'state': 'BLOCKED' if blocked else 'UNVERIFIED' if gaps else 'REVIEW_REQUIRED',
        'blocked': blocked, 'gaps': gaps,
        'weights_gib': round(weights, 4), 'kv_gib': round(kv, 4),
        'memory_with_headroom_gib': round(memory, 4),
        'active_replicas': active, 'required_installed_replicas': required,
        'monthly_energy_cost': round(energy, 2), 'monthly_total_cost': round(total, 2),
        'cost_per_1000_successes': round(total / v['monthly_successful_requests'] * 1000, 4),
        'currency': data['currency'],
        'limits': 'Arithmetic on supplied declarations. No model benchmark, topology discovery, legal approval or certification. Memory formula omits implementation-specific allocations.'
    }

if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name('factory.json')
    print(json.dumps(estimate(json.loads(path.read_text())), indent=2))
