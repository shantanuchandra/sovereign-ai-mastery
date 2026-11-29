import test from 'node:test';
import assert from 'node:assert/strict';
import {DEFAULTS, LABELS, PRESETS, normalize, createBlueprint, createChallenges, compareBlueprints, exportJournal} from '../studio-engine.mjs';

test('old drafts retain their choices and gain a boundary-contained recovery requirement',()=>{
  const old=Object.freeze({location:'premises',connectivity:'allowlist',operator:'onsite_partner',capacity:'onsite_cpu'});
  const v=normalize(old);
  assert.equal(DEFAULTS.recovery,'within_boundary');
  assert.equal(v.recovery,'within_boundary');
  for(const [key,value] of Object.entries(old))assert.equal(v[key],value,key);
  assert.equal(createBlueprint(old).status,'BLOCKED');
  for(const recovery of ['within_boundary','same_site','approved_sites','approved_geography']){
    assert.ok(Object.hasOwn(LABELS.recovery,recovery),recovery);
    assert.equal(normalize({...old,recovery}).recovery,recovery);
  }
});

test('single-premises networking permits only local or disconnected operation',()=>{
  for(const connectivity of Object.keys(LABELS.connectivity)){
    const b=createBlueprint({...PRESETS.onsite,connectivity});
    const compatible=['isolated','disconnected'].includes(connectivity);
    assert.equal(b.status,compatible?'PROVISIONAL':'BLOCKED',connectivity);
    assert.equal(b.input.connectivity,connectivity,'never repair a conflicting selection silently');
    assert.equal(b.restrictedDataDeployment.status,'BLOCKED',connectivity);
  }
});

test('approved enterprise sites permit conditional private or restricted links, never unrestricted internet',()=>{
  for(const connectivity of Object.keys(LABELS.connectivity)){
    const b=createBlueprint({...PRESETS.onsite,location:'approved_sites',connectivity});
    const compatible=['isolated','disconnected','private_links','allowlist'].includes(connectivity);
    assert.equal(b.status,compatible?'PROVISIONAL':'BLOCKED',connectivity);
    assert.equal(b.input.location,'approved_sites');
    assert.ok(b.flows.every(f=>/approved.*premises|approved.*sites|approved.*facilit/i.test(f.destination)));
  }
});

test('hardware ownership does not grant remote administrative authority',()=>{
  for(const capacity of ['onsite_cpu','onsite_gpu']){
    assert.match(LABELS.capacity[capacity],/vendor/i,capacity);
    for(const operator of Object.keys(LABELS.operator)){
      const b=createBlueprint({...PRESETS.onsite,capacity,operator});
      assert.equal(b.status,['enterprise','onsite_partner'].includes(operator)?'PROVISIONAL':'BLOCKED',`${capacity}/${operator}`);
    }
  }
});

test('geographic use cases choose managed services and provider authority separately',()=>{
  for(const location of ['country','region','zone','approved']){
    const provider=createBlueprint({...DEFAULTS,location,capacity:'managed',operator:'provider'});
    assert.equal(provider.status,'PROVISIONAL',location);
    assert.equal(provider.restrictedDataDeployment.status,'BLOCKED',location);
    const enterprise=createBlueprint({...provider.input,operator:'enterprise'});
    assert.equal(enterprise.status,'BLOCKED',location);
  }
});

test('local-LAN premises use controlled offline updates and cannot depend on external activation',()=>{
  const b=createBlueprint({...PRESETS.onsite,connectivity:'isolated'});
  const updates=b.flows.find(f=>f.id==='updates');
  const licensing=b.flows.find(f=>f.id==='licensing');
  assert.equal(updates.network,'LOCAL_ONLY');
  assert.equal(licensing.network,'LOCAL_ONLY');
  assert.match(updates.test,/offline|removable.*media/i);
  assert.match(updates.test,/inspect|scan|malware/i);
  assert.match(updates.test,/sign|verif/i);
  assert.match(licensing.test,/without external|no external|offline|without.*external/i);
  assert.match(licensing.test,/restart/i);
  assert.ok(b.flows.every(f=>f.evidence==='UNVERIFIED'));
});

test('recovery placement stays inside each unchanged physical boundary',()=>{
  for(const location of ['premises','airgap','approved_sites']){
    for(const recovery of Object.keys(LABELS.recovery)){
      const b=createBlueprint({...PRESETS.onsite,location,recovery,connectivity:location==='airgap'?'disconnected':'isolated'});
      const conflict=['premises','airgap'].includes(location)
        ?['approved_sites','approved_geography'].includes(recovery)
        :recovery==='approved_geography';
      assert.equal(b.status,conflict?'BLOCKED':'PROVISIONAL',`${location}/${recovery}`);
      assert.equal(b.input.location,location);
      assert.equal(b.input.recovery,recovery);
      if(conflict){
        assert.ok(b.conflicts.some(c=>/recovery|backup|failover/i.test(c)),`${location}/${recovery}`);
        assert.ok(b.flows.every(f=>f.evidence==='BLOCKED'));
      }
    }
  }
});

test('every hard conflict has an accountable compatible next step without rewriting inputs',()=>{
  const raw=Object.freeze({...PRESETS.onsite,capacity:'public_cloud',operator:'provider',connectivity:'internet',recovery:'approved_sites'});
  const before={...raw},b=createBlueprint(raw);
  assert.deepEqual(raw,before);
  assert.deepEqual(b.input,before);
  assert.equal(b.status,'BLOCKED');
  assert.ok(b.conflicts.length>=4);
  assert.equal(b.resolutions.length,b.conflicts.length);
  for(const conflict of b.conflicts){
    const resolution=b.resolutions.find(r=>r.conflict===conflict);
    assert.ok(resolution,conflict);
    assert.ok(typeof resolution.action==='string'&&resolution.action.trim(),conflict);
    assert.ok(typeof resolution.owner==='string'&&resolution.owner.trim(),conflict);
  }
  assert.deepEqual(createBlueprint(PRESETS.onsite).resolutions,[]);
});

test('evidence labels and release stages cannot authorize restricted-data deployment',()=>{
  for(const evidence of Object.keys(LABELS.evidence))for(const stage of Object.keys(LABELS.stage)){
    const b=createBlueprint({...PRESETS.onsite,evidence,stage});
    assert.equal(b.status,evidence==='adverse'?'BLOCKED':'PROVISIONAL',`${evidence}/${stage}`);
    assert.equal(b.restrictedDataDeployment.status,'BLOCKED',`${evidence}/${stage}`);
    assert.ok(b.restrictedDataDeployment.reason.length>0);
    assert.ok(b.controls.every(c=>!['PASS','APPROVED','CERTIFIED'].includes(c.evidence)));
  }
});

test('tutor conflict reasoning follows the selected network and recovery constraints',()=>{
  for(const changes of [{connectivity:'allowlist'},{recovery:'approved_sites'}]){
    const b=createBlueprint({...PRESETS.onsite,...changes});
    const questions=createChallenges(b.input),operations=questions.find(q=>q.id==='operations');
    assert.equal(questions.length,14);
    assert.match(operations.question,/conflict/i);
    assert.match(operations.options[operations.correct].text,/block/i);
  }
});

test('comparison remains a preview and journals preserve conflicts, recovery and both statuses',()=>{
  const raw=Object.freeze({...PRESETS.onsite,recovery:'same_site'});
  const comparison=compareBlueprints(raw,{...raw,recovery:'approved_sites'});
  assert.deepEqual(comparison.changed,['recovery']);
  assert.equal(comparison.previous.status,'PROVISIONAL');
  assert.equal(comparison.current.status,'BLOCKED');
  assert.equal(raw.recovery,'same_site');
  const b=comparison.current;
  const md=exportJournal(b,createChallenges(b.input),{},'Preserve the premises requirement.');
  assert.ok(md.includes(LABELS.recovery.approved_sites));
  assert.match(md,/restricted.data deployment/i);
  assert.match(md,/BLOCKED/);
  for(const resolution of b.resolutions){
    assert.ok(md.includes(resolution.conflict));
    assert.ok(md.includes(resolution.action));
    assert.ok(md.includes(resolution.owner));
  }
});

test('implementation steps honor disconnected and isolated networks before geographic flexibility',()=>{
  for(const location of ['premises','approved_sites','country']){
    for(const capacity of ['onsite_cpu','onsite_gpu'])for(const operator of ['enterprise','onsite_partner']){
      for(const connectivity of ['disconnected','isolated']){
        const b=createBlueprint({...PRESETS.onsite,location,capacity,operator,connectivity});
        const context=`${location}/${capacity}/${operator}/${connectivity}`;
        assert.equal(b.status,'PROVISIONAL',context);
        const steps=b.steps.join('\n');
        if(connectivity==='disconnected'){
          assert.match(steps,/without (?:any )?network|no network|network.*disconnect/i,context);
          assert.doesNotMatch(steps,/internal network|private links|restricted external connections/i,context);
        }else{
          assert.match(steps,/internal network only|local.network.only/i,context);
          assert.match(steps,/deny every external|no external|external connections denied/i,context);
          assert.doesNotMatch(steps,/private links|restricted external connections/i,context);
          assert.doesNotMatch(steps,/(?:allow|permit|enable|use) external connections/i,context);
        }
      }
    }
  }
});

test('enterprise compute retains the selected on-site authority instead of inventing provider serving',()=>{
  for(const location of ['country','region','flexible']){
    for(const capacity of ['onsite_cpu','onsite_gpu','private_dc','gpu','colo']){
      for(const operator of ['enterprise','onsite_partner']){
        const b=createBlueprint({...PRESETS.onsite,location,capacity,operator,connectivity:'allowlist'});
        const context=`${location}/${capacity}/${operator}`;
        assert.equal(b.status,'PROVISIONAL',context);
        assert.ok(['onprem','private'].includes(b.pattern),context);
        const model=b.architectures.find(layer=>layer.name==='Inference and model').detail;
        const operations=b.architectures.find(layer=>layer.name==='Operations and identity').detail;
        assert.doesNotMatch(model,/managed inference|provider endpoint|external inference/i,context);
        assert.doesNotMatch(operations,/provider.*roles|provider administrators|contracted platform operations/i,context);
        if(operator==='onsite_partner')assert.match(operations,/on.site.*contractor|contractor.*on.site/i,context);
        else assert.match(operations,/enterprise/i,context);
      }
    }
  }
});
