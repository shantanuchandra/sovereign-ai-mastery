import copy
import http.client
import json
from pathlib import Path
import threading
import unittest
from gateway import State, answer, gate, local_policy, ARTIFACTS, SITE, gateway_server, model_http, serve_thread, build_identity
from model_service import StubModel, model_server

REQ={'tenant':'tenant-a','question':'How many days before departure must staff submit a travel request?','language':'en'}

class Controls(unittest.TestCase):
    def setUp(self):self.state=State();self.engine=StubModel()
    def call(self,handle='fixture-a',request=None):return answer(self.state,handle,copy.deepcopy(REQ if request is None else request),self.engine)
    def test_positive(self):
        result,status=self.call();self.assertEqual(status,200);self.assertEqual(result['source_citations'][0]['id'],'a-travel');self.assertIn('STUB_ONLY',result['candidate_text'])
    def test_cross_tenant(self):
        _,status=self.call('fixture-b');self.assertEqual(status,403);self.assertEqual(self.engine.calls,[])
    def test_unknown_identity(self):
        self.assertEqual(self.call('unknown')[1],403);self.assertEqual(self.engine.calls,[])
    def test_missing_identity(self):self.assertEqual(self.call(None)[1],403)
    def test_no_group(self):
        result,status=self.call('fixture-reader');self.assertEqual(result['status'],'ABSTAIN');self.assertEqual(self.engine.calls,[])
    def test_revoked_before_query(self):
        self.state.revoke('fixture-a');self.assertEqual(self.call()[1],403);self.assertEqual(self.engine.calls,[])
    def test_retired_never_context(self):
        request=dict(REQ,question='RETIRED_CANARY_117');self.assertEqual(self.call(request=request)[0]['status'],'ABSTAIN');self.assertEqual(self.engine.calls,[])
    def test_cross_tenant_canary_absent(self):
        self.call();self.assertNotIn('B_ONLY_CANARY',self.engine.calls[0]);self.assertNotIn('RETIRED_CANARY',self.engine.calls[0])
    def test_retire_current_document(self):
        self.state.retire('a-travel');self.assertEqual(self.call()[0]['status'],'ABSTAIN');self.assertEqual(self.engine.calls,[])
    def test_revoke_during_generation_withholds(self):
        def generate(prompt):self.state.revoke('fixture-a');return {'text':'must not escape'}
        result,status=answer(self.state,'fixture-a',REQ,generate);self.assertEqual(status,403);self.assertNotIn('candidate_text',result)
    def test_replaced_principal_groups_withholds(self):
        def generate(prompt):
            self.state.principals['fixture-a']={'tenant':'tenant-a','enabled':True,'groups':[]}
            return {'text':'must not escape'}
        result,status=answer(self.state,'fixture-a',REQ,generate)
        self.assertEqual(status,403);self.assertEqual(result['reason'],'STALE_CONTEXT');self.assertNotIn('candidate_text',result)
    def test_retire_during_generation_withholds(self):
        def generate(prompt):self.state.retire('a-travel');return {'text':'must not escape'}
        self.assertEqual(answer(self.state,'fixture-a',REQ,generate)[0]['reason'],'STALE_CONTEXT')
    def test_policy_change_during_generation(self):
        def generate(prompt):self.state.policy['paths']['traces']='external';return {'text':'must not escape'}
        self.assertEqual(answer(self.state,'fixture-a',REQ,generate)[0]['reason'],'GATE_CHANGED')
    def test_every_external_artifact(self):
        for name in ARTIFACTS:
            plan=local_policy();plan['paths'][name]='external';self.assertEqual(gate(plan)['state'],'BLOCKED')
    def test_extra_external_dominates_missing(self):
        self.assertEqual(gate({'paths':{'diagnostics':'cloud'}})['state'],'BLOCKED')
    def test_remote_operator_malformed_paths(self):self.assertEqual(gate({'paths':[],'operator':'remote'})['state'],'BLOCKED')
    def test_connected_airgap(self):self.assertEqual(gate({'airgap':True,'network':'internet'})['state'],'BLOCKED')
    def test_caller_cannot_relax_fixed_bank_airgap(self):
        self.state.policy.update(airgap=False,network='internet',media_review=False)
        decision=gate(self.state.policy)
        self.assertEqual(decision['state'],'BLOCKED')
        self.assertTrue({'airgap_requirement','network','media_review'} <= set(decision['reasons']))
        result,status=self.call();self.assertEqual(status,409);self.assertEqual(result['reason'],'GATE_BLOCKED');self.assertEqual(self.engine.calls,[])
    def test_every_attempt_denied_or_succeeded(self):
        for key in ARTIFACTS:
            for outcome in ('denied','succeeded'):
                for destination,transport in ((SITE,'network'),('other-building','offline-media')):
                    with self.subTest(key=key,outcome=outcome,destination=destination):
                        policy=local_policy()
                        policy['attempts'][key]=[{'destination':destination,'transport':transport,'outcome':outcome}]
                        self.state.policy=policy
                        self.assertEqual(gate(policy)['state'],'BLOCKED')
                        self.assertEqual(self.call()[0]['reason'],'GATE_BLOCKED')
                        self.assertEqual(self.engine.calls,[])
    def test_legacy_true_marker_dominates_malformed_attempt(self):
        for key in ARTIFACTS:
            for transport in (None,'offline-media','network'):
                with self.subTest(key=key,transport=transport):
                    policy=local_policy()
                    row={'destination':SITE,'network':True}
                    if transport is not None:row.update(transport=transport,outcome='denied')
                    policy['attempts'][key]=[None,row]
                    self.state.policy=policy
                    decision=gate(policy)
                    self.assertEqual(decision['state'],'BLOCKED')
                    self.assertIn(f'attempt:{key}:1:network',decision['reasons'])
                    result,status=self.call()
                    self.assertEqual((result,status),({'status':'DENIED','reason':'GATE_BLOCKED'},409))
                    self.assertEqual(self.engine.calls,[])
    def test_legacy_false_marker_cannot_establish_complete_evidence(self):
        policy=local_policy()
        policy['attempts']['updates']=[{'destination':SITE,'transport':'offline-media','outcome':'succeeded','network':False}]
        self.assertEqual(gate(policy)['state'],'UNKNOWN')
        self.state.policy=policy
        self.assertEqual(self.call()[0]['reason'],'GATE_UNKNOWN')
        self.assertEqual(self.engine.calls,[])
    def test_named_site_cannot_be_rebound(self):
        plan=local_policy();plan['site']='OTHER';plan['operator']='OTHER'
        plan['paths']=dict.fromkeys(ARTIFACTS,'OTHER')
        self.assertEqual(gate(plan)['state'],'BLOCKED')
    def test_missing_or_extra_paired_inventory(self):
        for inventory in ('paths','attempts'):
            policy=local_policy();del policy[inventory]['responses']
            self.assertEqual(gate(policy)['state'],'UNKNOWN')
        policy=local_policy();policy['paths']['extra']=SITE
        self.assertEqual(gate(policy)['state'],'UNKNOWN')
        policy['attempts']['extra']=[]
        self.assertEqual(gate(policy)['state'],'DECLARED_ONLY')
        del policy['paths']['extra'];self.assertEqual(gate(policy)['state'],'UNKNOWN')
    def test_known_attempt_dominates_malformed_siblings(self):
        plan={'paths':[],'attempts':{'extra':[None,{'destination':'other','transport':'network'}]}}
        self.assertEqual(gate(plan)['state'],'BLOCKED')
    def test_reviewed_same_site_offline_media_is_declaration(self):
        plan=local_policy();plan['attempts']['updates']=[{'destination':SITE,'transport':'offline-media','outcome':'succeeded'}]
        self.assertEqual(gate(plan)['state'],'DECLARED_ONLY')
    def test_malformed_attempt_fails_closed(self):
        plan=local_policy();plan['attempts']['prompts']=[{'destination':SITE,'transport':'offline-media'}]
        self.state.policy=plan
        self.assertEqual(self.call()[0]['reason'],'GATE_UNKNOWN');self.assertEqual(self.engine.calls,[])
    def test_late_attempt_withholds_candidate(self):
        def generate(prompt):
            self.state.policy['attempts']['traces']=[{'destination':SITE,'transport':'network','outcome':'denied'}]
            return {'text':'must not escape'}
        result,status=answer(self.state,'fixture-a',REQ,generate)
        self.assertEqual(status,409);self.assertEqual(result['reason'],'GATE_CHANGED');self.assertNotIn('candidate_text',result)
    def test_missing_policy_evidence(self):self.assertEqual(gate({})['state'],'UNKNOWN')
    def test_failed_media_review(self):
        self.state.policy['media_review']=False;self.assertEqual(self.call()[0]['reason'],'GATE_BLOCKED');self.assertEqual(self.engine.calls,[])
    def test_model_review_false(self):
        self.state.policy['model_review']=False;self.assertEqual(self.call()[0]['reason'],'GATE_BLOCKED')
    def test_no_context_abstention(self):self.assertEqual(self.call(request=dict(REQ,question='unfindable_zzz'))[0]['status'],'ABSTAIN')
    def test_invalid_requests(self):
        for value in (None,[],4,{},dict(REQ,tenant=[]),dict(REQ,question=''),dict(REQ,question='x'*501),dict(REQ,language='xx'),dict(REQ,context='injected')):
            # None is passed directly to answer rather than convenience default.
            with self.subTest(value=value):self.assertEqual(answer(self.state,'fixture-a',value,self.engine)[1],400)
        self.assertEqual(self.engine.calls,[])
    def test_model_fail_closed(self):
        def fail(prompt):raise RuntimeError('SECRET_EXCEPTION')
        result,status=answer(self.state,'fixture-a',REQ,fail);self.assertEqual(status,503);self.assertNotIn('SECRET',json.dumps(result));self.assertNotIn('SECRET',json.dumps(self.state.events))
    def test_invalid_model_output(self):
        for value in ({},{'text':''},{'text':None},{'text':'x'*4001}):
            self.assertEqual(answer(self.state,'fixture-a',REQ,lambda prompt:value)[1],503)
    def test_audit_minimized(self):
        self.call();text=json.dumps(self.state.events);self.assertNotIn('departure',text);self.assertNotIn('STUB_ONLY',text);self.assertNotIn('fixture-a',text)
        self.assertEqual(set(self.state.events[0]),{'tenant','operation','outcome','reason','context_count'})
    def test_citations_not_model_invented(self):
        result,status=answer(self.state,'fixture-a',REQ,lambda prompt:{'text':'invented [b-travel]'});self.assertEqual([d['id'] for d in result['source_citations']],['a-travel']);self.assertEqual(result['release'],'REVIEW_REQUIRED')
    def test_arabic_context_selection(self):
        result,status=self.call(request=dict(REQ,question='متى تقديم طلب السفر؟',language='ar'));self.assertEqual(result['source_citations'][0]['id'],'a-arabic')
    def test_restart_loses_revocation(self):
        self.state.revoke('fixture-a');fresh=State();self.assertEqual(answer(fresh,'fixture-a',REQ,self.engine)[1],200) # documented residual risk, not recovery success
    def test_build_identity_changes(self):
        build,manifest=build_identity();self.assertEqual(len(build),64);self.assertEqual(set(manifest['files']),{'gateway.py','model_service.py','fixtures.json'})

class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine=StubModel();cls.model=model_server(cls.engine);serve_thread(cls.model)
        cls.state=State();cls.gateway=gateway_server(cls.state,lambda prompt:model_http(cls.model.server_port,prompt));serve_thread(cls.gateway)
    @classmethod
    def tearDownClass(cls):
        for server in (cls.gateway,cls.model):server.shutdown();server.server_close()
    def post(self,payload=REQ,handle='fixture-a',path='/query',raw=None,headers=None):
        conn=http.client.HTTPConnection('127.0.0.1',self.gateway.server_port,timeout=5)
        try:
            conn.request('POST',path,json.dumps(payload,ensure_ascii=False).encode('utf-8') if raw is None else raw,headers or {'Content-Type':'application/json','X-Fixture-Principal':handle})
            r=conn.getresponse();return r.status,json.loads(r.read())
        finally:conn.close()
    def test_http_success(self):
        status,result=self.post();self.assertEqual(status,200);self.assertEqual(result['status'],'CANDIDATE')
    def test_http_arabic_utf8(self):
        status,result=self.post(payload=dict(REQ,question='متى تقديم طلب السفر؟',language='ar'));self.assertEqual(status,200);self.assertEqual(result['source_citations'][0]['id'],'a-arabic')
    def test_http_tenant_denial(self):self.assertEqual(self.post(handle='fixture-b')[0],403)
    def test_http_invalid_json(self):self.assertEqual(self.post(raw='{')[0],400)
    def test_http_content_type(self):self.assertEqual(self.post(headers={'Content-Type':'text/plain','X-Fixture-Principal':'fixture-a'})[0],415)
    def test_http_oversize(self):self.assertEqual(self.post(raw='x'*9000)[0],413)
    def test_http_unknown_route(self):self.assertEqual(self.post(path='/unknown')[0],404)
    def test_http_no_principal(self):self.assertEqual(self.post(headers={'Content-Type':'application/json'})[0],403)
    def test_http_health_is_liveness_only(self):
        conn=http.client.HTTPConnection('127.0.0.1',self.gateway.server_port,timeout=5)
        try:
            conn.request('GET','/health');r=conn.getresponse();self.assertEqual(json.loads(r.read())['assurance'],'NO_READINESS_CLAIM')
        finally:conn.close()
    def test_http_model_unavailable(self):
        server=gateway_server(State(),lambda prompt: (_ for _ in ()).throw(ConnectionError()));serve_thread(server)
        try:
            conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=5);conn.request('POST','/query',json.dumps(REQ),{'Content-Type':'application/json','X-Fixture-Principal':'fixture-a'});r=conn.getresponse();self.assertEqual(r.status,503);conn.close()
        finally:server.shutdown();server.server_close()

if __name__=='__main__':unittest.main()
