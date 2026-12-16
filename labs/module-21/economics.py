"""Invented, nominal three-year teaching economics. No tariffs or workload measured."""
import copy
import json
import math

SITE='synthetic-bank-site-A'
ARTIFACTS=('prompts','responses','ocr','speech','documents','embeddings','model_weights','registry','logs','traces','metrics','backups','support','activation','updates','failover','removable_media','telemetry','diagnostics','keys','admin','recovery')
COMMON=('capex','annual_fixed','exit','annual_requests','input_tokens','output_tokens','good_fraction','target_margin','proposed_price','customer_value')
BASE_UNITS={'capex':'AED_once','annual_fixed':'AED_per_year','exit':'AED_once','annual_requests':'requests_per_year','input_tokens':'tokens_per_request','output_tokens':'tokens_per_request','good_fraction':'fraction','target_margin':'fraction','proposed_price':'AED_per_good_request','customer_value':'AED_per_good_request'}
PRIVATE=('variable_rate','gpus','tokens_per_gpu_hour','max_utilization')
API=('input_rate','output_rate')
PRIVATE_UNITS={'variable_rate':'AED_per_million_total_tokens','gpus':'gpu_count','tokens_per_gpu_hour':'total_tokens_per_gpu_hour','max_utilization':'fraction'}
API_UNITS={'input_rate':'AED_per_million_input_tokens','output_rate':'AED_per_million_output_tokens'}


def requirements(premises_only=True,airgap=True):
    return {'premises_only':premises_only,'airgap':airgap,'required_site':SITE}


def plan(external=False):
    return {'paths':dict.fromkeys(ARTIFACTS,'EXTERNAL' if external else SITE),
            'attempts':dict.fromkeys(ARTIFACTS,'ALLOWED_EXTERNAL' if external else 'NONE'),
            'operator':'REMOTE' if external else 'ON_SITE','operator_site':'EXTERNAL' if external else SITE,
            'connectivity':'CONNECTED' if external else 'OFFLINE','media_review':True,
            'offline_update_review':True,'external_approval':True if external else None}


def boundary(policy,placement):
    """Named-site declarations only. Hard conflicts dominate missing evidence."""
    if not isinstance(policy,dict) or not isinstance(placement,dict): return 'UNVERIFIED'
    restricted=policy.get('premises_only') is True or policy.get('airgap') is True
    airgap=policy.get('airgap') is True
    conflict=False; missing=False; external=False
    paths=placement.get('paths'); attempts=placement.get('attempts')
    if not isinstance(paths,dict): paths={}; missing=True
    if not isinstance(attempts,dict): attempts={}; missing=True
    declared_site=policy.get('required_site')
    if restricted and isinstance(declared_site,str) and declared_site not in ('','UNKNOWN','ON_PREMISES',SITE): conflict=True
    elif declared_site!=SITE: missing=True
    for value in list(paths.values())+[placement.get('operator_site')]:
        if value==SITE: continue
        if value=='EXTERNAL':
            external=True
            if restricted: conflict=True
        elif isinstance(value,str) and value not in ('','UNKNOWN','ON_PREMISES','ON_SITE'):
            if restricted: conflict=True
            else: missing=True
        else: missing=True
    for value in attempts.values():
        if value=='BLOCKED_EXTERNAL': conflict=True
        elif value=='ALLOWED_EXTERNAL':
            external=True
            if restricted: conflict=True
        elif value in ('ON_SITE_NETWORK','BLOCKED_NETWORK','ALLOWED_NETWORK'):
            if airgap: conflict=True
            elif value!='ON_SITE_NETWORK': missing=True
        elif value!='NONE': missing=True
    for name in set(ARTIFACTS)|set(paths)|set(attempts):
        if name not in paths or name not in attempts: missing=True
    operator=placement.get('operator')
    if operator=='REMOTE':
        external=True
        if restricted: conflict=True
        if placement.get('operator_site')!='EXTERNAL': missing=True
    elif operator=='ON_SITE':
        if placement.get('operator_site')!=SITE: missing=True
    elif isinstance(operator,str) and operator not in ('','UNKNOWN') and restricted: conflict=True
    else: missing=True
    connectivity=placement.get('connectivity')
    if airgap:
        if isinstance(connectivity,str) and connectivity not in ('','UNKNOWN','OFFLINE'): conflict=True
        if placement.get('media_review') is False or placement.get('offline_update_review') is False: conflict=True
        if connectivity!='OFFLINE' or placement.get('media_review') is not True or placement.get('offline_update_review') is not True: missing=True
    elif connectivity not in ('OFFLINE','CONNECTED'): missing=True
    if set(policy)!={'premises_only','airgap','required_site'} or any(type(policy.get(k)) is not bool for k in ('premises_only','airgap')): missing=True
    if external and placement.get('external_approval') is not True: missing=True
    if conflict: return 'BLOCKED'
    return 'UNVERIFIED' if missing else 'DECLARED_ONLY'


def number(value,field,positive=False,fraction=False,less_than_one=False):
    if type(value) not in (int,float): raise ValueError(field+': missing or nonnumeric')
    try: finite=math.isfinite(value)
    except OverflowError: finite=False
    if not finite or value<0 or (positive and value<=0) or (fraction and value>1) or (less_than_one and value>=1): raise ValueError(field+': invalid range')
    return float(value)


def checked(value):
    if not math.isfinite(value): raise ValueError('nonfinite computed result')
    return value


def quote(kind='private'):
    """All numbers invented. Annual demand and rates stay constant for three years."""
    values={'capex':360000,'annual_fixed':120000,'exit':20000,'annual_requests':240000,'input_tokens':2000,'output_tokens':500,'good_fraction':.8,'target_margin':.25,'proposed_price':.65,'customer_value':3.0}
    units=copy.deepcopy(BASE_UNITS)
    if kind=='private':
        values.update(variable_rate=2,gpus=2,tokens_per_gpu_hour=100000,max_utilization=.7); units.update(PRIVATE_UNITS)
    elif kind=='api':
        values.update(capex=20000,annual_fixed=24000,exit=5000,input_rate=20,output_rate=60); units.update(API_UNITS)
    else: raise ValueError('unsupported kind')
    return {'kind':kind,'currency':'AED','horizon_years':3,'invented':True,'units':units,'values':values}


def evaluate(policy,placement,estimate):
    status=boundary(policy,placement)
    if status!='DECLARED_ONLY': return {'decision':status,'reason':'PLACEMENT','economics':None}
    try:
        if not isinstance(estimate,dict) or set(estimate)!={'kind','currency','horizon_years','invented','units','values'}: raise ValueError('estimate schema')
        kind=estimate['kind']
        if kind not in ('private','api'): raise ValueError('kind')
        if estimate['currency']!='AED': raise ValueError('currency: AED only, no implicit FX')
        if type(estimate['horizon_years']) is not int or estimate['horizon_years']!=3: raise ValueError('horizon: exact integer 3')
        if estimate['invented'] is not True: raise ValueError('invented scenario flag')
        fields=COMMON+(PRIVATE if kind=='private' else API)
        expected={**BASE_UNITS,**(PRIVATE_UNITS if kind=='private' else API_UNITS)}
        if estimate['units']!=expected: raise ValueError('units: explicit exact units required')
        raw=estimate['values']
        if not isinstance(raw,dict) or set(raw)!=set(fields): raise ValueError('values: missing or unknown field')
        v={k:number(raw[k],k,positive=k in ('annual_requests','good_fraction','gpus','tokens_per_gpu_hour','max_utilization'),fraction=k in ('good_fraction','target_margin','max_utilization'),less_than_one=k=='target_margin') for k in fields}
        if v['input_tokens']+v['output_tokens']<=0: raise ValueError('token denominator is zero')
        if kind=='private' and type(raw['gpus']) is not int: raise ValueError('gpus: integer count')
        q=v['annual_requests']; tokens=checked(v['input_tokens']+v['output_tokens'])
        utilization=None
        if kind=='private':
            capacity=checked(v['gpus']*8760*v['tokens_per_gpu_hour'])
            utilization=checked(q*tokens/capacity)
            if utilization>v['max_utilization']: return {'decision':'BLOCKED','reason':'DECLARED_CAPACITY','economics':None}
            per_request=checked(tokens*v['variable_rate']/1_000_000)
        else: per_request=checked((v['input_tokens']*v['input_rate']+v['output_tokens']*v['output_rate'])/1_000_000)
        variable=checked(q*per_request); annual=checked(v['annual_fixed']+variable)
        flows=[checked(v['capex']+annual),annual,checked(annual+v['exit'])]
        tco=checked(sum(flows)); good=checked(3*q*v['good_fraction'])
        per_good=checked(tco/good); floor=checked(per_good/(1-v['target_margin']))
        revenue=checked(good*v['proposed_price']); customer_value=checked(good*v['customer_value'])
        return {'decision':'SYNTHETIC_ESTIMATE','boundary':'DECLARED_ONLY','economics':{'currency':'AED','years':3,'cash_cost_by_year':flows,'tco':tco,'annual_requests':q,'three_year_good_requests':good,'cost_per_good_request':per_good,'annual_total_tokens':checked(q*tokens),'declared_gpu_utilization':utilization,'variable_cost_per_request':per_request,'fixed_three_year_cost':checked(v['capex']+3*v['annual_fixed']+v['exit']),'price_for_target_full_cost_margin':floor,'proposed_revenue':revenue,'full_cost_margin_at_proposed_price':checked((revenue-tco)/revenue) if revenue>0 else None,'customer_value_proxy':customer_value,'owner_value_roi_proxy':checked((customer_value-tco)/tco) if tco>0 else None,'customer_roi_proxy':checked((customer_value-revenue)/revenue) if revenue>0 else None,'limits':['Invented nominal cash costs, no tariffs or invoices','No tax, financing, depreciation, discounting or demand ramp','Token throughput and good fraction are declarations, not measurements','Revenue assumes all good units sold; value is not realized cash savings']}}
    except (ValueError,TypeError,OverflowError,ZeroDivisionError) as error:
        return {'decision':'UNVERIFIED','reason':str(error),'economics':None}


def compare(policy,private_placement,api_placement,private_quote,api_quote):
    a=evaluate(policy,private_placement,private_quote); b=evaluate(policy,api_placement,api_quote)
    if a['economics'] is None or b['economics'] is None: return {'decision':'NOT_COMPARABLE','private':a['decision'],'api':b['decision'],'break_even_annual_requests':None}
    # The break-even equation requires identical demand, token mix and good-unit definition.
    keys=('annual_requests','input_tokens','output_tokens','good_fraction')
    if private_quote['kind']!='private' or api_quote['kind']!='api' or any(private_quote['values'][k]!=api_quote['values'][k] for k in keys): return {'decision':'NOT_COMPARABLE','reason':'UNMATCHED_SERVICE','break_even_annual_requests':None}
    x,y=a['economics'],b['economics']; difference=y['variable_cost_per_request']-x['variable_cost_per_request']
    if difference<=0: return {'decision':'NO_PRIVATE_VOLUME_CROSSOVER','break_even_annual_requests':None}
    denominator=3*difference
    crossover=(x['fixed_three_year_cost']-y['fixed_three_year_cost'])/denominator
    if not math.isfinite(denominator) or not math.isfinite(crossover): return {'decision':'NOT_COMPARABLE','reason':'NONFINITE_CROSSOVER','break_even_annual_requests':None}
    capacity=private_quote['values']['gpus']*8760*private_quote['values']['tokens_per_gpu_hour']*private_quote['values']['max_utilization']/(private_quote['values']['input_tokens']+private_quote['values']['output_tokens'])
    if not math.isfinite(capacity): return {'decision':'NOT_COMPARABLE','reason':'NONFINITE_CAPACITY','break_even_annual_requests':None}
    return {'decision':'ILLUSTRATIVE_CROSSOVER','break_even_annual_requests':max(0,crossover),'private_annual_capacity_requests':capacity,'within_declared_private_capacity':crossover<=capacity,'limits':'Linear constant-rate algebra only; does not establish equivalent quality or boundary evidence'}


def sensitivity(policy,placement,estimate,factors=(.25,1,2,10)):
    rows=[]
    placement_status=boundary(policy,placement)
    if not isinstance(factors,(tuple,list)):
        decision='BLOCKED' if placement_status=='BLOCKED' else 'UNVERIFIED'
        return [{'demand_factor':None,'result':{'decision':decision,'reason':'PLACEMENT' if decision=='BLOCKED' else 'INVALID_FACTORS','economics':None}}]
    for factor in factors:
        f=None
        try:
            f=number(factor,'demand factor',positive=True)
            value=copy.deepcopy(estimate)
            value['values']['annual_requests']=checked(number(value['values']['annual_requests'],'annual_requests',positive=True)*f)
            result=evaluate(policy,placement,value)
        except (ValueError,TypeError,KeyError,OverflowError): result={'decision':'UNVERIFIED','economics':None}
        if placement_status=='BLOCKED': result={'decision':'BLOCKED','reason':'PLACEMENT','economics':None}
        rows.append({'demand_factor':f,'result':result})
    return rows


def demo():
    p=quote(); a=quote('api'); local=plan(); external=plan(True)
    return {'schema':'module21-observation-v1','date':'2026-11-28','all_prices_invented':True,'bank_a_private':evaluate(requirements(),local,p),'bank_a_external':evaluate(requirements(),external,a),'bank_a_comparison':compare(requirements(),local,external,p,a),'enterprise_b_comparison':compare(requirements(False,False),local,external,p,a),'private_sensitivity':sensitivity(requirements(),local,p),'limits':['Educational cash planning, no production investment recommendation','Module04 HOLD; independent, physical, contractual and manual review pending']}

if __name__=='__main__':
    print(json.dumps(demo(),indent=2,allow_nan=False))
