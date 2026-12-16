import copy
import json
from pathlib import Path
import unittest
from economics import ARTIFACTS, boundary, compare, demo, evaluate, plan, quote, requirements, sensitivity

class EconomicsTests(unittest.TestCase):
    def setUp(self): self.policy=requirements(); self.local=plan(); self.q=quote()
    def result(self,q=None): return evaluate(self.policy,self.local,self.q if q is None else q)
    def test_three_year_cash_no_double_count_depreciation(self):
        e=self.result()['economics']; self.assertEqual(e['cash_cost_by_year'],[481200,121200,141200]); self.assertEqual(e['tco'],743600)
    def test_declared_denominators(self):
        e=self.result()['economics']; self.assertEqual(e['annual_total_tokens'],600000000); self.assertEqual(e['three_year_good_requests'],576000)
        self.assertAlmostEqual(e['cost_per_good_request'],743600/576000)
    def test_pricing_margin_and_value_not_revenue(self):
        e=self.result()['economics']; self.assertAlmostEqual(e['price_for_target_full_cost_margin'],743600/576000/.75)
        self.assertEqual(e['proposed_revenue'],374400); self.assertEqual(e['customer_value_proxy'],1728000)
        self.assertAlmostEqual(e['customer_roi_proxy'],(1728000-374400)/374400)
        self.assertAlmostEqual(e['owner_value_roi_proxy'],(1728000-743600)/743600)
        self.assertLess(e['full_cost_margin_at_proposed_price'],0)
    def test_unknown_is_not_zero(self):
        for value in (None,'',False):
            q=quote(); q['values']['annual_fixed']=value; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
    def test_finite_nonnegative_inputs(self):
        for value in (float('nan'),float('inf'),-1,10**1000):
            q=quote(); q['values']['capex']=value; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
    def test_fraction_ranges(self):
        for field,value in (('good_fraction',0),('good_fraction',1.01),('target_margin',1),('max_utilization',0),('max_utilization',2)):
            q=quote(); q['values'][field]=value; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
    def test_zero_denominators(self):
        for field in ('annual_requests','tokens_per_gpu_hour','gpus'):
            q=quote(); q['values'][field]=0; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
        q=quote(); q['values'].update(input_tokens=0,output_tokens=0); self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
    def test_unit_mismatch(self):
        for field,unit in (('annual_requests','requests_per_month'),('variable_rate','AED_per_token'),('capex','USD_once')):
            q=quote(); q['units'][field]=unit; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
    def test_currency_requires_conversion_outside_fixture(self):
        q=quote(); q['currency']='USD'; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
    def test_horizon_and_gpu_exact_types(self):
        for value in (True,3.0,2):
            q=quote(); q['horizon_years']=value; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
        q=quote(); q['values']['gpus']=2.0; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
    def test_missing_and_extra_cost_fields(self):
        q=quote(); del q['values']['exit']; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
        q=quote(); q['values']['discount_rate']=.1; self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
    def test_every_external_path_blocked(self):
        for name in ARTIFACTS:
            with self.subTest(path=name):
                p=plan();p['paths'][name]='EXTERNAL'; self.assertEqual(evaluate(self.policy,p,self.q)['decision'],'BLOCKED')
    def test_conflict_before_unknown_cost_and_missing_path(self):
        p=plan();p['paths']={'failover':'EXTERNAL'};q=quote();q['values']['annual_fixed']=None
        self.assertEqual(evaluate(self.policy,p,q)['decision'],'BLOCKED')
    def test_airgap_operator_media_and_connectivity(self):
        for field,value in (('operator','REMOTE'),('connectivity','CONNECTED'),('media_review',False)):
            p=plan();p[field]=value;self.assertEqual(evaluate(self.policy,p,self.q)['decision'],'BLOCKED')
    def test_unknown_boundary(self):
        for p in ({},None,{'paths':None}):self.assertEqual(evaluate(self.policy,p,self.q)['decision'],'UNVERIFIED')
        p=plan();del p['paths']['ocr'];self.assertEqual(boundary(self.policy,p),'UNVERIFIED')
    def test_airgap_blocks_external_routes_without_premises_only(self):
        policy=requirements(False,True)
        for artifact in ARTIFACTS:
            with self.subTest(artifact=artifact):
                p=plan();p['paths'][artifact]='EXTERNAL';p['external_approval']=True
                self.assertEqual(evaluate(policy,p,self.q)['decision'],'BLOCKED')
        p=plan(True);p.update(operator='ON_SITE',connectivity='OFFLINE')
        self.assertEqual(boundary(policy,p),'BLOCKED')
    def test_airgap_extra_external_route_dominates_missing_inputs(self):
        policy={'airgap':True};p={'paths':{'extra-diagnostics':'EXTERNAL'}}
        self.assertEqual(evaluate(policy,p,None)['decision'],'BLOCKED')
        rows=sensitivity(policy,p,None,[1])
        self.assertEqual(rows[0]['result']['decision'],'BLOCKED')
    def test_malformed_sensitivity_factor_container(self):
        for factors in (None,True,3,'1,2',{}):
            with self.subTest(factors=factors):
                rows=sensitivity(self.policy,self.local,self.q,factors)
                self.assertEqual(rows[0]['result']['decision'],'UNVERIFIED')
                self.assertEqual(rows[0]['result']['reason'],'INVALID_FACTORS')
                blocked=sensitivity(requirements(False,True),{'paths':{'extra':'EXTERNAL'}},None,factors)
                self.assertEqual(blocked[0]['result']['decision'],'BLOCKED')
    def test_external_approval_not_assumed(self):
        p=plan(True);p['external_approval']=None
        self.assertEqual(evaluate(requirements(False,False),p,quote('api'))['decision'],'UNVERIFIED')
    def test_external_never_compared_for_bank(self):
        c=compare(self.policy,self.local,plan(True),self.q,quote('api'))
        self.assertEqual(c['decision'],'NOT_COMPARABLE');self.assertIsNone(c['break_even_annual_requests'])
    def test_algebraic_crossover_beyond_capacity(self):
        c=compare(requirements(False,False),self.local,plan(True),self.q,quote('api'))
        self.assertAlmostEqual(c['break_even_annual_requests'],3297435.8974358975)
        self.assertEqual(c['private_annual_capacity_requests'],490560);self.assertFalse(c['within_declared_private_capacity'])
    def test_unmatched_comparison_rejected(self):
        a=quote('api');a['values']['output_tokens']=600
        self.assertEqual(compare(requirements(False,False),self.local,plan(True),self.q,a)['decision'],'NOT_COMPARABLE')
    def test_no_private_volume_crossover(self):
        a=quote('api');a['values'].update(input_rate=0,output_rate=0)
        self.assertEqual(compare(requirements(False,False),self.local,plan(True),self.q,a)['decision'],'NO_PRIVATE_VOLUME_CROSSOVER')
    def test_capacity_and_sensitivity(self):
        rows=sensitivity(self.policy,self.local,self.q)
        self.assertEqual([r['result']['decision'] for r in rows],['SYNTHETIC_ESTIMATE']*3+['BLOCKED'])
        self.assertGreater(rows[0]['result']['economics']['cost_per_good_request'],rows[2]['result']['economics']['cost_per_good_request'])
    def test_invalid_sensitivity_factors(self):
        rows=sensitivity(self.policy,self.local,self.q,[None,-1,float('nan'),10**1000])
        self.assertTrue(all(r['result']['decision']=='UNVERIFIED' for r in rows));json.dumps(rows,allow_nan=False)
    def test_computed_overflow_unverified(self):
        q=quote();q['values']['annual_fixed']=1e308;self.assertEqual(self.result(q)['decision'],'UNVERIFIED')
    def test_zero_revenue_or_cost_ratios_not_fabricated(self):
        q=quote();q['values'].update(proposed_price=0,capex=0,annual_fixed=0,exit=0,variable_rate=0)
        e=self.result(q)['economics'];self.assertIsNone(e['full_cost_margin_at_proposed_price']);self.assertIsNone(e['customer_roi_proxy'])
    def test_pure_repeat_and_no_input_mutation(self):
        before=copy.deepcopy(self.q);self.assertEqual(self.result(),self.result());self.assertEqual(self.q,before)
        sensitivity(self.policy,self.local,self.q);self.assertEqual(self.q,before)
    def test_sensitivity_conflict_dominates_malformed_inputs(self):
        rows=sensitivity(self.policy,plan(True),None,[None,1])
        self.assertTrue(all(r['result']['decision']=='BLOCKED' for r in rows))
    def test_named_site_and_unknown_generic_placement(self):
        for artifact in ARTIFACTS:
            p=plan(); p['paths'][artifact]='synthetic-bank-site-B'
            self.assertEqual(evaluate(self.policy,p,self.q)['decision'],'BLOCKED')
        p=plan(); p['paths']['embeddings']='ON_PREMISES'
        self.assertEqual(boundary(self.policy,p),'UNVERIFIED')
        p=plan(); p['operator_site']='synthetic-bank-site-B'
        self.assertEqual(boundary(self.policy,p),'BLOCKED')
        p=plan(); policy=requirements(); policy['required_site']='synthetic-bank-site-B'
        self.assertEqual(boundary(policy,p),'BLOCKED')
    def test_blocked_attempt_precedes_unknown_cost(self):
        for artifact in ARTIFACTS:
            for attempt in ('BLOCKED_EXTERNAL','ALLOWED_EXTERNAL'):
                p=plan(); p['paths']={}; p['attempts'][artifact]=attempt
                self.assertEqual(evaluate(self.policy,p,None)['decision'],'BLOCKED')
        p=plan(); p['attempts']['extra']='BLOCKED_EXTERNAL'
        self.assertEqual(sensitivity(self.policy,p,None,[None])[0]['result']['decision'],'BLOCKED')
        self.assertIsNone(compare(self.policy,self.local,p,self.q,quote('api'))['break_even_annual_requests'])
    def test_airgap_all_network_attempts_and_offline_review(self):
        for attempt in ('ON_SITE_NETWORK','BLOCKED_NETWORK','ALLOWED_NETWORK'):
            p=plan(); p['attempts']['updates']=attempt
            self.assertEqual(boundary(requirements(False,True),p),'BLOCKED')
        p=plan(); p['offline_update_review']=False
        self.assertEqual(boundary(self.policy,p),'BLOCKED')
    def test_complete_paired_inventory(self):
        from economics import SITE
        p=plan(); p['paths']['extra']=SITE
        self.assertEqual(boundary(self.policy,p),'UNVERIFIED')
        p['attempts']['extra']='NONE'
        self.assertEqual(boundary(self.policy,p),'DECLARED_ONLY')
        del p['paths']['extra']
        self.assertEqual(boundary(self.policy,p),'UNVERIFIED')
        p['attempts']['extra']='BLOCKED_EXTERNAL'
        self.assertEqual(boundary(self.policy,p),'BLOCKED')
        p=plan(); p['attempts']=None
        self.assertEqual(boundary(self.policy,p),'UNVERIFIED')
    def test_explicit_permissive_external_attempt_approval(self):
        p=plan(True); self.assertEqual(boundary(requirements(False,False),p),'DECLARED_ONLY')
        p['external_approval']=None
        self.assertEqual(boundary(requirements(False,False),p),'UNVERIFIED')
        p['external_approval']=True; p['attempts']['prompts']='BLOCKED_EXTERNAL'
        self.assertEqual(boundary(requirements(False,False),p),'BLOCKED')
    def test_retained_observation_matches(self):
        self.assertEqual(json.loads(Path(__file__).with_name('observed-economics-run.json').read_text()),demo())

if __name__=='__main__':unittest.main()
