import test from 'node:test';
import assert from 'node:assert/strict';
import {VERSION,PRESETS,createBlueprint,createChallenges,createRemediation,evaluateChallenge,exportJournal} from '../studio-engine.mjs';
const ids=['cost-evidence','blueprint-trace','mvp-evidence','defense-claim'];
test('four capstone decisions append without altering prior ten identities or answers',()=>{
 const q=createChallenges(PRESETS.factory);assert.equal(VERSION,'1.2.0');assert.equal(q.length,14);
 assert.deepEqual(q.slice(0,10).map(x=>x.id),['location','operations','portability','evidence','rag-permissions','optimization-evidence','agent-approval','recovery-evidence','discovery-evidence','acceptance-trace']);
 assert.deepEqual(q.slice(0,10).map(x=>x.correct),[1,2,0,1,1,2,1,2,1,0]);assert.deepEqual(q.slice(10).map(x=>x.id),ids);assert.deepEqual(q.slice(10).map(x=>x.correct),[1,0,2,1]);
});
test('each missed capstone concept transfers to a distinct followup and canonical lesson',()=>{
 const qs=createChallenges(PRESETS.factory);
 ids.forEach((id,i)=>{const q=qs.find(q=>q.id===id),bad=evaluateChallenge(q,(q.correct+1)%3),f=createRemediation(q,PRESETS.factory);assert.equal(bad.ok,false);assert.match(bad.lesson.url,new RegExp('/'+(21+i)+'-'));assert.notEqual(f.question,q.question);assert.equal(evaluateChallenge(f,f.correct).ok,true);});
});
test('economic and capstone guidance does not imply feasibility, identity, mastery or approval',()=>{
 const q=createChallenges(PRESETS.factory).slice(10);assert.match(q[0].options[1].text,/same currency.*capacity/);assert.match(q[1].options[0].text,/Declared traceability only/);assert.match(q[2].options[2].text,/Arabic quality gap.*identity\/physical/);assert.match(q[3].options[1].text,/permitted next activity.*stop condition/);
});
test('all preset exports retain final lessons and hard conflicts survive even perfect quiz answers',()=>{
 for(const p of Object.values(PRESETS)){const b=createBlueprint(p),qs=createChallenges(p),answers=Object.fromEntries(qs.map(q=>[q.id,q.correct]));const md=exportJournal(b,qs,answers);for(let n=21;n<=24;n++)assert.match(md,new RegExp('/'+n+'-'));if(b.status==='BLOCKED'){assert.equal(createBlueprint(p).status,'BLOCKED');assert.equal(b.pattern,'gated');}}
});
test('journal distinguishes original misses from transfer success for all four capstone concepts',()=>{
 const p=PRESETS.factory,b=createBlueprint(p),qs=createChallenges(p).slice(10),answers={},remediationAnswers={};for(const q of qs){answers[q.id]=(q.correct+1)%3;const f=createRemediation(q,p);remediationAnswers[f.id]=f.correct;}
 const md=exportJournal(b,createChallenges(p),answers,'',remediationAnswers);assert.equal((md.match(/- Result: Needs review/g)||[]).length,4);assert.equal((md.match(/Follow-up result: Correct reasoning/g)||[]).length,4);
});
