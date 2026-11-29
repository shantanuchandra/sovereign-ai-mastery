"""Invented, nominal three-year teaching economics. No tariffs or workload measured."""
import copy
import json
import math
from pathlib import Path

ARTIFACTS=('prompts','responses','ocr','speech','documents','embeddings','model_weights','registry','logs','traces','metrics','backups','support','activation','updates','failover','removable_media')
COMMON=('capex','annual_fixed','exit','annual_requests','input_tokens','output_tokens','good_fraction','target_margin','proposed_price','customer_value')
BASE_UNITS={'capex':'AED_once','annual_fixed':'AED_per_year','exit':'AED_once','annual_requests':'requests_per_year','input_tokens':'tokens_per_request','output_tokens':'tokens_per_request','good_fraction':'fraction','target_margin':'fraction','proposed_price':'AED_per_good_request','customer_value':'AED_per_good_request'}
PRIVATE=('variable_rate','gpus','tokens_per_gpu_hour','max_utilization')
API=('input_rate','output_rate')
PRIVATE_UNITS={'variable_rate':'AED_per_million_total_tokens','gpus':'gpu_count','tokens_per_gpu_hour':'total_tokens_per_gpu_hour','max_utilization':'fraction'}
API_UNITS={'input_rate':'AED_per_million_input_tokens','output_rate':'AED_per_million_output_tokens'}


def requirements(premises_only=True,airgap=True):
    return {'premises_only':premises_only,'airgap':airgap}


def plan(external=False):
    return {'paths':dict.fromkeys(ARTIFACTS,'EXTERNAL' if external else 'ON_PREMISES'),'operator':'REMOTE' if external else 'ON_SITE','connectivity':'CONNECTED' if external else 'OFFLINE','media_review':True,'external_approval':True if external else None}


def boundary(policy,placement):
    """Declarations only. Known hard conflicts take precedence over missing fields."""
    if not isinstance(policy,dict) or not isinstance(placement,dict): return 'UNVERIFIED'
    paths=placement.get('paths'); values=list(paths.values()) if isinstance(paths,dict) else []
    if (policy.get('premises_only') is True or policy.get('airgap') is True) and ('EXTERNAL' in values or placement.get('operator')=='REMOTE'): return 'BLOCKED'
    if policy.get('airgap') is True and (placement.get('connectivity')=='CONNECTED' or placement.get('media_review') is False or placement.get('operator')=='REMOTE'): return 'BLOCKED'
    if set(policy)!={'premises_only','airgap'} or any(type(v) is not bool for v in policy.values()): return 'UNVERIFIED'
    if not isinstance(paths,dict) or set(paths)!=set(ARTIFACTS) or any(v not in ('ON_PREMISES','EXTERNAL') for v in values): return 'UNVERIFIED'
    if placement.get('operator') not in ('ON_SITE','REMOTE') or placement.get('connectivity') not in ('OFFLINE','CONNECTED'): return 'UNVERIFIED'
    if policy['airgap'] and placement.get('media_review') is not True: return 'UNVERIFIED'
    if ('EXTERNAL' in values or placement.get('operator')=='REMOTE') and placement.get('external_approval') is not True: return 'UNVERIFIED'
    return 'DECLARED_ONLY'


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
    result=demo(); Path(__file__).with_name('observed-economics-run.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n'); print(json.dumps(result,indent=2,allow_nan=False))
