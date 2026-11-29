/**
 * Sovereignty Learning Studio: transparent, deterministic, educational rules.
 * No external models, telemetry, vendor verification or legal determinations.
 * These outputs are architecture hypotheses, not certifications.
 */

export const VERSION = '1.3.0';
/** All option values are stable IDs: old saved v1 selections still normalize correctly. */
export const LABELS = Object.freeze({
  workload: {
    knowledge:'Employee knowledge and policy assistant', customer:'Customer support assistant', regulated:'Regulated document review',
    healthcare:'Clinical notes and medical record assistant', imaging:'Medical imaging and diagnostics research',
    banking:'Banking KYC and AML review', fraud:'Fraud monitoring and investigation',
    government:'Government citizen service assistant', defense:'Defense and national-security analysis',
    manufacturing:'Factory predictive maintenance', industrial:'Industrial control / OT knowledge assistant',
    telecom:'Telecom network operations copilot', legal:'Confidential legal and contract analysis',
    hr:'HR and payroll assistant', developer:'Internal code and software engineering assistant',
    research:'Research and intellectual-property discovery', language:'Arabic and multilingual language assistant',
    media:'Public content drafting and classification', edge:'Retail, branch or edge-device inference',
    platform:'Enterprise multi-tenant AI platform',
    insurance:'Insurance claims and loss assessment', procurement:'Procurement and supplier document review',
    education:'Education and student services assistant', energy:'Energy and utilities field operations',
    geospatial:'Geospatial and satellite imagery analysis', speech:'Speech transcription and voice assistant'
  },
  data: {
    public:'Public and openly licensed information', synthetic:'Synthetic test data only',
    internal:'Internal business documents', confidential:'Confidential business / financial files',
    personal:'Personal information', sensitive:'Sensitive or regulated information',
    health:'Patient or protected health information', payments:'Financial transactions and payment records',
    secrets:'Trade secrets / restricted intellectual property', classified:'Classified or national-security information',
    mixed:'Mixed classes; highest restriction governs'
  },
  location: {
    airgap:'Single premises, physically air-gapped (no network)',
    premises:'Single premises only; no data or derivatives may leave',
    approved_sites:'Only specified enterprise premises / campuses',
    country:'Selected country only', region:'Specific provider / cloud region only',
    zone:'Approved geographic zone (multiple regions)', approved:'Named permitted countries or processing locations',
    flexible:'No strict processing geography'
  },
  connectivity: {
    disconnected:'Air-gapped: no inbound or outbound network',
    isolated:'Local network only; no external egress',
    allowlist:'Restricted outbound with explicit no-data-egress controls',
    private_links:'Private connectivity to explicitly approved destinations',
    internet:'General internet access including external service endpoints',
    flexible:'No special network isolation requirement'
  },
  operator: {
    enterprise:'Enterprise employees administer all layers',
    onsite_partner:'Approved contractor, physically on-site under enterprise control',
    dedicated:'Dedicated outsourced team with supervised remote access',
    local:'Approved managed-service operators (location varies)',
    shared:'Shared enterprise/provider administration',
    provider:'Provider administration permitted by contract'
  },
  portability: {
    owned:'Model artifacts, serving and data must be enterprise-portable',
    essential:'Mandatory provider exit; rehearsed migration',
    strong:'Strong preference for replaceable models and interfaces',
    useful:'Important but negotiable',
    low:'Low priority for current pilot',
    lockin:'Proprietary dependency explicitly accepted, with review'
  },
  capacity: {
    laptop:'Laptop / local learning prototype only',
    onsite_cpu:'Verified on-site CPU / edge hardware (enterprise- or vendor-owned)',
    onsite_gpu:'Verified on-site GPU servers (enterprise- or vendor-owned)',
    private_dc:'Enterprise-run data center, site not yet verified',
    gpu:'Enterprise-operated production compute, site not yet verified',
    colo:'Enterprise-controlled colocation (outside own premises)',
    managed:'Approved managed AI platform',
    hybrid:'Hybrid enterprise + managed compute',
    public_cloud:'Public cloud compute / APIs only'
  },
  recovery: {
    within_boundary:'Targets to be specified within this use case’s data boundary',
    same_site:'Backup and recovery within the same physical site',
    approved_sites:'Recovery at another explicitly approved enterprise site',
    approved_geography:'Recovery at a named site or service within the approved geography'
  },
  evidence: {
    none:'No mapped evidence', assertions:'Vendor or project claims only', design:'Architecture and contracts only',
    contracts:'Executed contracts, runtime not assessed', configuration:'Configurations and diagrams inspected',
    logs:'Runtime logs captured, no completed acceptance review',
    tested:'Test records exist but are not reviewed',
    independent:'Independent review record exists; scope not validated here',
    adverse:'A test reportedly violated a requirement'
  },
  jurisdiction: {
    uae:'UAE federal / general context', difc:'UAE: DIFC entity / processing', adgm:'UAE: ADGM entity / processing',
    saudi:'Saudi Arabia', qatar:'Qatar', bahrain:'Bahrain', oman:'Oman', kuwait:'Kuwait',
    eu:'European Union', uk:'United Kingdom', us:'United States', india:'India', other:'Other / multiple / undetermined'
  },
  stage: {
    discovery:'Requirements discovery', prototype:'Exploration / technical prototype', poc:'Proof of concept',
    pilot:'Controlled pilot', beta:'Limited production beta', production:'Production rollout',
    critical:'Mission-critical deployment', migration:'Migration of an existing AI system', sunset:'Retirement and data deletion'
  }
});
export const DEFAULTS = Object.freeze({
  workload:'knowledge', data:'internal', location:'country', connectivity:'allowlist', operator:'local', portability:'essential',
  capacity:'managed', recovery:'within_boundary', evidence:'none', jurisdiction:'uae', stage:'pilot'
});
export const PRESETS = Object.freeze({
  assistant:{...DEFAULTS},
  banking:{...DEFAULTS,workload:'banking',data:'payments',location:'country',operator:'enterprise',capacity:'laptop',stage:'production'},
  support:{...DEFAULTS,workload:'customer',data:'public',location:'zone',operator:'provider',portability:'low',connectivity:'internet',capacity:'managed',jurisdiction:'saudi',stage:'pilot'},
  onsite:{...DEFAULTS,workload:'research',data:'secrets',location:'premises',operator:'enterprise',capacity:'onsite_gpu',connectivity:'isolated',portability:'owned',stage:'production'},
  hospital:{...DEFAULTS,workload:'imaging',data:'health',location:'premises',operator:'onsite_partner',capacity:'onsite_cpu',connectivity:'isolated',stage:'pilot'},
  factory:{...DEFAULTS,workload:'industrial',data:'secrets',location:'airgap',operator:'enterprise',capacity:'onsite_gpu',connectivity:'disconnected',stage:'critical'},
  defense:{...DEFAULTS,workload:'defense',data:'classified',location:'airgap',operator:'enterprise',capacity:'onsite_gpu',connectivity:'disconnected',stage:'prototype'},
  legal:{...DEFAULTS,workload:'legal',data:'confidential',location:'approved_sites',operator:'enterprise',capacity:'private_dc',connectivity:'private_links',stage:'pilot'},
  telecom:{...DEFAULTS,workload:'telecom',data:'internal',location:'country',operator:'shared',capacity:'hybrid',connectivity:'private_links',stage:'production'},
  retail:{...DEFAULTS,workload:'edge',data:'personal',location:'premises',operator:'enterprise',capacity:'onsite_cpu',connectivity:'isolated',stage:'pilot'},
  hr:{...DEFAULTS,workload:'hr',data:'personal',location:'region',operator:'dedicated',capacity:'managed',connectivity:'allowlist',stage:'pilot'},
  publicservice:{...DEFAULTS,workload:'government',data:'public',location:'country',operator:'local',capacity:'managed',connectivity:'allowlist',stage:'beta'},
  devtools:{...DEFAULTS,workload:'developer',data:'secrets',location:'approved_sites',operator:'enterprise',capacity:'onsite_gpu',connectivity:'isolated',stage:'poc'},
  multilingual:{...DEFAULTS,workload:'language',data:'public',location:'flexible',operator:'provider',capacity:'public_cloud',connectivity:'internet',portability:'useful',stage:'prototype'},
  platform:{...DEFAULTS,workload:'platform',data:'mixed',location:'approved',operator:'shared',capacity:'hybrid',connectivity:'private_links',portability:'essential',stage:'production'},
  insurance:{...DEFAULTS,workload:'insurance',data:'sensitive',location:'country',operator:'shared',capacity:'managed',stage:'pilot'},
  procurement:{...DEFAULTS,workload:'procurement',data:'confidential',location:'approved_sites',operator:'enterprise',capacity:'onsite_gpu',connectivity:'private_links',recovery:'approved_sites',stage:'poc'},
  education:{...DEFAULTS,workload:'education',data:'personal',location:'region',operator:'local',capacity:'managed',stage:'pilot'},
  energy:{...DEFAULTS,workload:'energy',data:'secrets',location:'airgap',operator:'onsite_partner',capacity:'onsite_gpu',connectivity:'disconnected',stage:'critical'},
  geospatial:{...DEFAULTS,workload:'geospatial',data:'internal',location:'premises',operator:'enterprise',capacity:'onsite_gpu',connectivity:'isolated',stage:'poc'},
  speech:{...DEFAULTS,workload:'speech',data:'sensitive',location:'premises',operator:'enterprise',capacity:'onsite_gpu',connectivity:'isolated',stage:'pilot'}
});
export const PRESET_LABELS = Object.freeze({
  assistant:'UAE employee knowledge assistant',banking:'Banking review with unresolved compute',support:'Saudi public information bot',
  onsite:'Strict on-premises IP research assistant',hospital:'On-site clinical imaging reviewer',
  factory:'Air-gapped factory operations',defense:'Disconnected defense analysis (fictional)',
  legal:'Legal review across approved enterprise sites',telecom:'Telecom hybrid operations',
  retail:'Store / branch edge inference',hr:'HR personal-data assistant',publicservice:'Public sector citizen service',
  devtools:'Internal code and IP copilot',multilingual:'Arabic multilingual research',platform:'Multi-tenant enterprise AI platform',
  insurance:'Insurance claims with document OCR',procurement:'Supplier review across approved facilities',
  education:'Student services with personal information',energy:'Disconnected utility field operations',
  geospatial:'On-premises satellite imagery research',speech:'Premises-only speech transcription'
});
export function normalize(raw={}) {
  const config={};
  for(const [key,values] of Object.entries(LABELS)) config[key]=Object.hasOwn(values,raw[key])?raw[key]:DEFAULTS[key];
  return config;
}
const step=(key,label,consequence,category='constraint')=>({key,label,consequence,category});
const control=(id,dimension,claim,implementation,test,evidence='UNVERIFIED')=>({id,dimension,claim,implementation,test,evidence});
const MODS=Object.freeze({
  foundations:{label:'Module 01: bounded sovereignty claims',url:'../modules/01-sovereign-ai-fundamentals.html'},
  ontology:{label:'Sovereignty taxonomy and ontology',url:'../taxonomy/ONTOLOGY.html'},
  data:{label:'Module 08: data lineage, retention and recovery',url:'../modules/08-data-sovereignty-engineering.html'},
  compute:{label:'Module 09: memory, capacity and failure evidence',url:'../modules/09-gpus-compute-networking-platform-engineering.html'},
  infrastructure:{label:'Module 10: placement, operations and recovery evidence',url:'../modules/10-sovereign-cloud-deployment-patterns.html'},
  models:{label:'Module 11: model rights, bundle and language evidence',url:'../modules/11-sovereign-models-model-strategy.html'},
  rag:{label:'Module 12: authorized retrieval and grounded responses',url:'../modules/12-sovereign-rag-systems.html'},
  optimization:{label:'Module 13: measured optimization and evaluation',url:'../modules/13-fine-tuning-optimization-evaluation.html'},
  agents:{label:'Module 14: scoped agents and approval evidence',url:'../modules/14-agents-apis-enterprise-integrations.html'},
  threats:{label:'Module 15: AI security and threat modeling',url:'../modules/15-ai-security-threat-modeling.html'},
  security:{label:'Module 16: key custody and identity',url:'../modules/16-cryptography-identity-confidential-computing.html'},
  llmops:{label:'Module 17: release gates and private observability',url:'../modules/17-mlops-llmops-observability.html'},
  economics:{label:'Module 21: economics and procurement',url:'../modules/21-economics-procurement-go-to-market.html'},
  blueprint:{label:'Module 22: capstone architecture and verification',url:'../modules/22-product-architecture-blueprint.html'},
  mvp:{label:'Module 23: actual local MVP and acceptance',url:'../modules/23-build-validate-platform-mvp.html'},
  defense:{label:'Module 24: executive defense and evidence',url:'../modules/24-executive-defense-mastery-review.html'},
  resilience:{label:'Module 18: recovery, audit and vendor exit',url:'../modules/18-resilience-audit-vendor-exit.html'},
  discovery:{label:'Module 19: enterprise discovery and evidence',url:'../modules/19-enterprise-market-use-case-discovery.html'},
  strategy:{label:'Module 20: platform requirements and acceptance',url:'../modules/20-platform-product-strategy-prds.html'},
  architecture:{label:'Module 07: architecture and control planes',url:'../modules/07-end-to-end-sovereign-ai-stack-reference-architecture.html'},
  governance:{label:'Module 06: governance and risk evidence',url:'../modules/06-governance-responsible-ai-risk.html'},
  regulation:{label:'Module 05: legal jurisdiction',url:'../modules/05-laws-regulation-jurisdiction.html'}
});

// Required design paths, never observations of an actual deployed system.
function createFlows(v,blocked){
  const physical=['premises','airgap','approved_sites'].includes(v.location);
  const offline=v.location==='airgap'||v.connectivity==='disconnected';
  const offlineImports=offline||v.location==='premises'||v.connectivity==='isolated';
  const local=physical||['isolated','disconnected'].includes(v.connectivity);
  const destination=local?(v.location==='approved_sites'?'Explicitly approved enterprise premises only':'Inside the approved physical premises only'):`Explicit destinations within: ${LABELS.location[v.location]}`;
  const network=offline?'NONE':v.location==='premises'||v.connectivity==='isolated'?'LOCAL_ONLY':v.location==='approved_sites'&&v.connectivity==='private_links'?'APPROVED_SITES':'APPROVED_DESTINATIONS';
  const recoveryDestination=v.recovery==='same_site'?'Same physical site, within the declared data boundary':v.recovery==='approved_sites'?'Another explicitly approved enterprise premises, within the declared data boundary':v.recovery==='approved_geography'?'Named recovery target within the declared geographic boundary':destination+'; exact recovery targets not yet specified';
  const rows=[
    ['ingestion','Source ingestion','Source files, uploads and staging copies','Enterprise data owner','Trace staging, scanning and temporary files; reject unauthorized destinations.'],
    ['retrieval','Retrieval and embeddings','Chunks, embeddings, vector indexes and query context','Data platform lead','Trace embedding calls and index replicas, including failed requests and re-indexing; derive tenant scope from verified identity and apply expiry before ranking.'],
    ['inference','Model inference','Prompts, context, generated tokens and inference caches','Model serving lead','Measure candidate-build memory, successful throughput, p95 and errors under load and replica loss; exercise timeouts/failover without a prohibited external model fallback.'],
    ['outputs','Application outputs','Responses, reports, downloads and conversation history','Application owner','Test response access, export permissions, retention and temporary output files.'],
    ['telemetry','Observability and evaluation','Logs, traces, crash reports, evaluation sets and metrics','Security operations lead','Trigger a synthetic error and inspect log collectors, telemetry queues and diagnostic exports.'],
    ['backup','Backup and recovery','Snapshots, replicas, archives and disaster-recovery copies','Recovery lead',`Selected recovery: ${LABELS.recovery[v.recovery]}. Measure recovery point and restoration time separately for a named host/site failure and candidate build. Restore an old synthetic snapshot with a separate protected retirement ledger; confirm retired source rows, chunks and vectors stay excluded, and inspect every replica and recovery destination. A same-site backup cannot demonstrate recovery from loss of that site.`],
    ['support','Administration and support','Admin sessions, screen captures and support bundles','Identity and support lead',local?'Deny remote support and test on-site access; keep restricted diagnostic bundles within approved premises.':'Exercise break-glass access and inspect provider support and subprocessor paths.'],
    ['updates','Model and software updates','Weights, packages, signatures and dependency manifests','Supply chain lead',offlineImports?'Approved on-site staff must inspect and verify signed inbound offline media, malware checks, dependency integrity and rollback before import; prohibit restricted exports through removable media.':'Verify approved update sources, signatures and rollback; ensure updaters cannot upload restricted artifacts.'],
    ['licensing','Licensing and service dependencies','Activation, entitlement checks, identity and key services','Platform operations lead',offline?'Test offline activation, cold restart and restore without any network, including licence renewal and identity dependencies.':offlineImports?'Test activation, licence renewal, cold restart, identity and key services on the local network with all external connections denied; no external activation or cloud fallback is permitted.':'Test restart, licence renewal, key access and identity outages; trace any external activation request.']
  ];
  if(['speech','language','healthcare','customer','government'].includes(v.workload))rows.splice(1,0,
    ['speech','Speech preprocessing and synthesis','Audio recordings, transcripts, speaker metadata and synthesized speech','Speech pipeline lead','Trace ASR and TTS endpoints, audio caches and failure paths; prevent unauthorized remote transcription.']);
  if(['regulated','imaging','banking','legal','insurance','procurement'].includes(v.workload))rows.splice(1,0,
    ['ocr','Document OCR and image preprocessing','Scans, images, extracted text, OCR caches and document metadata','Document pipeline lead','Trace OCR and image preprocessing, temporary uploads and error fallbacks; keep derivatives within the declared boundary.']);
  if(['energy','manufacturing','industrial','geospatial'].includes(v.workload))rows.splice(1,0,
    ['sensor','Sensor and imagery preprocessing','Sensor readings, imagery tiles, features and preprocessing caches','Field data lead','Trace acquisition and preprocessing paths; test disconnected buffering and prohibit unapproved remote analysis.']);
  return rows.map(([id,name,artifacts,owner,test])=>({id,name,artifacts,destination:id==='backup'&&!blocked?recoveryDestination:destination,network,owner,test,evidence:blocked?'BLOCKED':'UNVERIFIED'}));
}

export function createBlueprint(raw={}) {
  const v=normalize(raw);
  const siteOnly=['premises','airgap','approved_sites'].includes(v.location);
  const airgap=v.location==='airgap';
  const strictCountry=['country','region','zone','approved'].includes(v.location);
  const owned=v.operator==='enterprise';
  const onsiteOperator=['enterprise','onsite_partner'].includes(v.operator);
  const onsiteCompute=['onsite_cpu','onsite_gpu'].includes(v.capacity);
  const enterpriseCompute=['onsite_cpu','onsite_gpu','private_dc','gpu','colo'].includes(v.capacity);
  const sensitive=!['public','synthetic','internal'].includes(v.data);
  const critical=['production','critical','migration','beta'].includes(v.stage);
  const networkStep=v.connectivity==='disconnected'?'Operate without any network connections; keep inference, identity, licensing, keys and audit services offline':v.connectivity==='isolated'||v.location==='premises'?'Permit the internal network only; deny every external connection and keep identity, licensing and logging local':v.connectivity==='private_links'&&v.location==='approved_sites'?'Inventory private links between explicitly approved enterprise sites only; prohibit connections to other destinations':'Inventory permitted connections; any restricted external connection must prevent protected data from leaving its declared boundary';
  const conflicts=[],resolutions=[],trace=[],gates=[];
  const block=(conflict,gate,action,owner)=>{
    conflicts.push(conflict);gates.push(gate);resolutions.push({conflict,action,owner});
  };
  let id,title,why,steps,model,operations,traffic;
  if(airgap&&v.connectivity!=='disconnected'){
    block('An air-gapped site cannot have an external or internal network mode selected.',
      'Block the proposed deployment: the selected no-network air-gap requirement remains fixed.',
      'Use standalone local services and controlled offline imports. No implementation can satisfy both a no-network requirement and a required network connection; keep that contradiction blocked.', 'Network lead');
  }
  if(siteOnly&&!onsiteCompute){
    block(`Data must remain within selected premises, but ${LABELS.capacity[v.capacity]} is not explicitly confirmed as compute physically located there.`,
      'Block production processing of the restricted workload until physically on-site compute is provided and verified.',
      'Provide verified CPU or GPU hardware inside the selected premises, including vendor-owned equipment only when its administration meets the chosen access requirement. Benchmark the candidate; do not substitute an external API.', 'Infrastructure lead');
  }
  if(siteOnly&&!onsiteOperator){
    block('Premises-only processing requires enterprise administrators or physically supervised on-site contractors; remote provider access is not currently compatible.',
      'Block operational acceptance until privileged and support access is physically bounded to the approved premises.',
      'Identify an on-site administrative and support path permitted by this use case. If the selected authority requires off-site access, no compatible path is established and the design remains blocked.', 'Identity and support lead');
  }
  if((v.location==='premises'&&!['isolated','disconnected'].includes(v.connectivity))||(v.location==='approved_sites'&&['internet','flexible'].includes(v.connectivity))){
    block(v.location==='premises'?'Single-premises operation permits only the internal network; external connections, including allow-listed and off-site private links, are prohibited.':'Unrestricted outbound connectivity is incompatible with the approved-enterprise-sites requirement.',
      'Block prohibited outbound connections. Require verified deny-by-default egress and review software updates and telemetry.',
      v.location==='premises'?'Keep serving, identity, keys, logs and backups on-site; deny all external connections and use inspected offline update imports. Required external dependencies remain blocked.':'Use private links between explicitly approved sites, or explicitly restricted external connections carrying no protected data outside those sites. Test every destination and failure path.', 'Network lead');
  }
  if(v.connectivity==='disconnected'&&!onsiteCompute){
    block('No-network operation cannot rely on unspecified cloud or off-site managed inference.',
      'Require local model inference, storage, identity and audit capability before a disconnected deployment.',
      'Provide local inference, storage, identity, keys and audit services that can cold-start and recover without network services.', 'Platform operations lead');
  }
  if(['disconnected','isolated'].includes(v.connectivity)&&!onsiteOperator){
    block('Disconnected or site-only networking cannot rely on remote provider administration; operators must be physically on-site.',
      'Review all administrator sessions and support procedures for on-site access without external connections.',
      'Demonstrate a physically on-site operator already permitted by the chosen authority. A mandatory remote-only operator remains incompatible with the fixed network requirement.', 'Identity and support lead');
  }
  if(v.connectivity==='isolated'&&!onsiteCompute){
    block('A local-network-only architecture cannot use compute that is not explicitly verified inside the site.',
      'Provide local inference capability inside the fixed local-network boundary.',
      'Provide verified on-site inference hardware and local dependencies; retain the selected network boundary and test that no cloud fallback occurs.', 'Infrastructure lead');
  }
  if(v.operator==='onsite_partner'&&['managed','hybrid','public_cloud'].includes(v.capacity)){
    block('Physically on-site-only operator control is not demonstrated by managed or shared cloud compute.',
      'Review provider privileged access without relaxing the selected on-site operator requirement.',
      'Provide equipment with a verified on-site administrative path and no mandatory remote provider control. Vendor ownership alone neither grants nor forbids access.', 'Identity and support lead');
  }
  if(owned&&!enterpriseCompute){
    block('Enterprise-only administration conflicts with a compute option that does not establish an enterprise-operated production service.',
      'Block production until enterprise-operated capacity is available under the unchanged operator requirement.',
      'Provide capacity that enterprise administrators can operate across all layers. Do not infer enterprise control from equipment ownership or a hosting label.', 'Platform operations lead');
  }
  if((['premises','airgap'].includes(v.location)&&['approved_sites','approved_geography'].includes(v.recovery))||(v.location==='approved_sites'&&v.recovery==='approved_geography')){
    block('The selected recovery placement extends beyond this use case’s declared physical data boundary.',
      'Block off-boundary backup, replication and failover; recovery must remain within the unchanged data boundary.',
      'Provide backup and recovery targets inside the declared boundary, including logs, replicas and restored indexes. If the recovery objective requires an excluded site, record it as infeasible and keep the design blocked.', 'Recovery lead');
  }
  if(v.evidence==='adverse'){
    block('A reported adverse test requires triage before any launch claim can be accepted.',
      'Block launch pending RCA, corrective action and a documented passing retest covering the original acceptance criterion.',
      'Contain the observed violation, assign an owner, correct the implementation and obtain reviewed retest evidence on the exact candidate build. Do not change the requirement to erase a failing result.', 'Assurance lead');
  }
  if(conflicts.length){
    id='gated';title=siteOnly?'Gated premises-only feasibility design':'Gated prototype and architecture decision';
    why=`The selected inputs contain ${conflicts.length} hard constraint conflict(s). Requirements remain unchanged; no prohibited service is a permissible fallback. Use fictional or approved synthetic data only in a separately confined local feasibility exercise, then resolve each blocker.`;
    steps=['Document the required physical, operational and connectivity boundary','Use synthetic data for a confined proof of concept only','Assign an owner and acceptance test for every blocker before real data or production'];
    model=siteOnly?'Local prototype only; NO cloud or off-prem model inference':'Prototype only until architecture conflict is resolved';
    operations='Operator and capacity assumptions unresolved; no compliant operation asserted';
    traffic=siteOnly?'Do not transmit prompts, embeddings, logs, backups or diagnostics off-site':'No deployed data flow is authorized by this design';
  } else if(airgap){
    id='airgap';title='Air-gapped on-premises AI enclave';
    why='The workload requires physically disconnected operation. A locally hosted model, local storage, on-site staff and independently tested removable-media controls form a candidate design; hardware, artifacts and operations remain unverified.';
    steps=['Prepare a signed offline model and dependency inventory','Serve inference, retrieval, logs, backups and keys entirely inside the isolated premises','Validate physical access, media ingestion, patching and restore procedures without network access'];
    model='Air-gapped local model weights with offline patch and integrity verification';
    operations=LABELS.operator[v.operator]+'; physically on-site, no network-based administration';
    traffic='Zero network egress; physical removable media is a separately controlled transfer path';
    gates.push('Independent review of offline software provenance, removable-media policy and physical security is required.');
  } else if(siteOnly){
    id='onprem';title=v.location==='approved_sites'?'AI platform within explicitly approved enterprise sites':'Single-premises AI platform with no external connections';
    why='The data boundary is the approved physical premises, not merely the selected country. Host inference and all derived artifacts within that boundary. Hardware may be enterprise- or vendor-owned; its physical location, operating authority and service dependencies need verification.';
    steps=['Host model serving, retrieval, embeddings, storage and keys on verified on-site compute',networkStep,['disconnected','isolated'].includes(v.connectivity)?'Use controlled offline imports inspected and verified by approved on-site staff; test updates, backup, exports and failover within the declared premises boundary':'Test on-site support, updates, backup targets, exports and failover against the explicit approved-site boundary'];
    model='Self-hosted local model, no off-prem inference or embeddings';
    operations=v.operator==='onsite_partner'?'Approved on-site contractors with supervised sessions; no remote privileged access':'Enterprise-only on-site administrative plane';
    traffic=v.connectivity==='disconnected'?'No network connections; physical transfers require separate controls':v.location==='premises'||v.connectivity==='isolated'?'Internal network only; no external connections or remote service endpoints':v.connectivity==='private_links'?'Private links between explicitly approved enterprise sites only; no protected data outside those sites':'Restricted outbound destinations with explicit no-protected-data-egress policy and testing';
    gates.push('Do not assume encrypted traffic, remote management, off-site DR or vendor telemetry satisfies a no-data-leaves-the-premises rule.');
  } else if(v.connectivity==='disconnected'){
    id='localoffline';title='Locally operated disconnected AI stack';
    why='Network disconnection excludes remote inference. With local compute this is a candidate offline architecture, but the accepted physical boundary and transfer procedures still need review.';
    steps=['Install model and dependencies from verified offline artifacts','Operate inference and evidence generation without network services','Test offline update, backups and removable-media transfer process'];
    model='Locally served model without network access'; operations=LABELS.operator[v.operator]+'; physically on-site';traffic='No network egress; physical access and media remain separate risks';
  } else if(onsiteCompute){
    id='onprem';title='On-site model endpoint with verified administrator boundaries';
    why=v.connectivity==='isolated'?'The selected local-only network requires local inference, identity, licensing and support without external connections. Compute ownership alone does not establish those controls; verify the actual boundary and dependencies.':'Compute is physically on premises, but this alone does not prohibit remote support, external backups or vendor access. Verify the actual boundary for this workload.';
    steps=['Run local model inference and artifact storage on the selected site',networkStep,v.connectivity==='isolated'?'Test inspected offline update imports, local licensing and identity, cold restart and recovery with external connections denied':'Test remote support, logging, update checks, cloud fallbacks and disaster recovery against the declared boundary'];
    model='On-site model endpoint, no implicit cloud failover';operations=LABELS.operator[v.operator]+'; verify privileged identities, keys and support paths';traffic=v.connectivity==='isolated'?'Internal network only; no external connections or remote service endpoints':'All external paths must match the declared geography and network rules';
  } else if(enterpriseCompute){
    id='private';title=owned?'Enterprise-operated private serving':'Private serving with the selected operating authority';
    why='The selected compute remains enterprise-controlled private infrastructure. Its precise site, chosen administrator authority, licenses, maintenance and telemetry paths still need evidence review; no managed endpoint or different operator is substituted.';
    steps=['Deploy a private model endpoint on the selected enterprise-controlled compute',`Enforce the selected operating authority: ${LABELS.operator[v.operator]}; inspect identities, key custody and audit trails`,networkStep,'Test support, diagnostics, model updates and disaster recovery'];
    model='Private model endpoint with reviewed license and provenance';operations=LABELS.operator[v.operator]+'; verify privileged identities, keys and support paths';traffic='Restricted network routing with destination inventory';
  } else if(strictCountry||v.operator==='local'||sensitive||v.capacity==='hybrid'){
    id='managed';title='Managed serving with explicit boundary controls';
    why='A managed service can reduce operating work, but only a specific deployment and contract can establish processing, operations and failover boundaries. No service is assumed eligible without verification.';
    steps=['Confirm eligible deployment region, SLA, access and data-flow policy','Use identity and data-minimizing policies at the application/model gateway','Verify telemetry, support, backups, failover, subprocessors and deletion'];
    model='Managed inference endpoint subject to SKU and region review'; operations='Provider/approved support roles with documented access';traffic='Route and audit only approved processing destinations';
    if(strictCountry)gates.push('Verify all inference, logging and disaster recovery paths against the selected geographic set.');
  } else if(v.portability==='essential'||v.portability==='owned'||v.location==='approved'){
    id='hybrid';title='Portable model gateway and controlled data tier';
    why='Replaceable inference services and a separate data tier help meet exit objectives, though migration and data-boundary claims remain unverified.';
    steps=['Use gateway adapters and partitioned retrieval with policy checks','Set deployment destinations and artifact/license requirements','Run an end-to-end migration and negative egress test'];
    model='Replaceable provider endpoints and tested model adapters';operations='Enterprise governance with contracted platform operations';traffic='Explicit routing and model destination audit trails';
  } else {
    id='api';title='Scoped managed API exploration';
    why='Flexible geography and permissive operating constraints can support a low-risk API experiment with approved data. Service location, retention and dependency claims still need evidence.';
    steps=['Minimize and classify prompt content before invoking the service','Record telemetry, retention, provider roles and subprocessors','Plan review/exit triggers before expanding real workloads'];
    model='Documented external inference dependency';operations='Provider administrators subject to approved terms';traffic='Recorded destinations and bounded telemetry';
  }
  if(critical&&['laptop','onsite_cpu'].includes(v.capacity))gates.push('Production performance, model suitability and failover must be tested; a laptop or CPU appliance alone does not establish an SLA.');
  if(critical&&!enterpriseCompute&&id!=='gated')gates.push('Production SLA, capacity, multitenancy and incident readiness must be validated.');
  if(sensitive)gates.push('Restricted data requires explicit owners, authorized access, retention and qualified privacy/security review.');
  if(v.workload==='imaging'&&v.capacity==='onsite_cpu')gates.push('Validate imaging model size, clinical suitability and pilot latency on the actual CPU appliance before any real-case use.');
  if(v.data==='classified'||['defense','industrial'].includes(v.workload))gates.push('High-impact or classified use requires specialist security, safety and procurement review; this tool does not authorize it.');
  if(v.workload==='platform')gates.push('Multi-tenant platforms need tenant isolation, per-workload policy, chargeback and tenant-aware audit validation.');
  if(['healthcare','imaging'].includes(v.workload))gates.push('Clinical suitability, authorization and human oversight require specialist review before patient-facing use.');
  if(v.stage==='sunset')gates.push('Document model/data disposal, backups, retention exceptions, account revocation and proof of deletion.');
  if(v.portability==='lockin')gates.push('Proprietary lock-in is an explicit, owned risk acceptance, not a sovereignty guarantee.');
  if(v.connectivity==='private_links')gates.push('Verify private links end at approved destinations and are not a path for prohibited data transfers.');
  if(siteOnly)gates.push('Equipment may be enterprise- or vendor-owned; verify physical placement and the selected on-site operator authority independently. Vendor ownership never authorizes remote access.');
  if(['premises','airgap'].includes(v.location))gates.push('Approved on-site staff must inspect and verify signed software, model and security update packages before controlled offline import. Test local activation, identity, licence renewal and cold restart with external connections denied.');
  gates.push(`Recovery selection: ${LABELS.recovery[v.recovery]}. Inventory exact backup, replica and failover targets; test that every target remains within this use case’s declared data boundary.`);
  if(v.recovery==='within_boundary')gates.push('Exact recovery targets are unspecified and unverified. Name the destinations and accountable recovery owner before restricted-data activation.');
  if(['premises','airgap'].includes(v.location)||v.recovery==='same_site')gates.push('A same-site backup cannot establish recovery from loss of the entire site. Record any site-loss recovery objective as unmet unless it is feasible within the unchanged boundary.');
  if(v.evidence==='adverse')gates.push('Evidence status remains nonconforming until corrective action and accepted retest.');
  else if(v.evidence==='tested'||v.evidence==='independent')gates.push('Review the actual outcomes, test scope, provenance and dates; their mere existence does not prove a passing control.');
  else gates.push('No inspected passing runtime test is available. All controls remain unverified.');
  gates.push('A capacity dropdown is not a benchmark: budget weights, context/KV and runtime memory, then inspect candidate-build load, error and replica-loss evidence.');
  gates.push('Record separate RTO and RPO criteria, failure scope and candidate-build recovery evidence. Inventory IaC state, remote operators and normal/degraded/update/recovery paths; a score cannot clear forbidden placement or connectivity.');
  const territory=siteOnly?'No protected information, prompts, embeddings, telemetry, backups or diagnostics may leave the approved physical premises':'Declared destinations for inference, storage, processing and derivatives are enforced';
  const territorialTest=siteOnly?'Conduct isolated-network, DNS/proxy, update, failover, remote support, removable-media and backup-destination tests':'Trace prompts, logs, embeddings, support and failover destinations';
  const evidenceState=v.evidence==='adverse'?'NONCONFORMANCE_REPORTED':conflicts.length?'CONFLICT':(v.evidence==='tested'||v.evidence==='independent'?'REVIEW_REQUIRED':'UNVERIFIED');
  const controls=[
    control('TERR-01','Territorial',territory,siteOnly?'Local services; deny-by-default outbound and explicit media controls':'Destination allow-list, data-flow inventory and egress logs',territorialTest,evidenceState),
    control('OPS-01','Operational','Only permitted administrative paths may control the system',siteOnly?'On-site identities, key custody, access logging, no unapproved remote support':'Roles, key custody and privileged access review','Attempt denied privileged access and review support-path audit',evidenceState),
    control('TECH-01','Technological','Exit dependencies and model artifacts are understood',airgap?'Offline model artifact signing, SBOM, licensed weights and rebuild path':'Model/license inventory and a repeatable exit path','Reconstruct model, tokenizer, chat template and runtime from reviewed artifacts; repeat task/language tests with denominators and cold restart without prohibited external fallback',evidenceState),
    control('LEGAL-01','Legal/contractual','Relevant contractual and legal boundaries receive qualified review','Counsel-reviewed scope, terms, entity and transfer map','Document the responsible entity, regulations, authorizations and exceptions','REVIEW_REQUIRED')
  ];
  const traces={
    workload:'Defines the workload, stakeholders, inference and lifecycle surfaces.',
    data:sensitive?'Requires restricted input, output, retention and access controls.':'Still requires a documented classification and data lifecycle.',
    location:siteOnly?'Hard physical boundary forbids external processing and derivative exports.':'Actual processing and storage destinations must be measured.',
    connectivity:airgap?'Must be disconnected, including diagnostics.':'Network egress and support links must match the data boundary.',
    operator:siteOnly?'Remote provider or shared administrators are not implicitly permitted.':'Privileged operations and key custody require approval.',
    portability:'Licensing and data/model migration evidence are separate from network isolation.',
    capacity:siteOnly?'Only physically verified on-site compute can satisfy this workload boundary.':'Production capabilities and facility location need confirmation.',
    recovery:'Backup, replicas and failover remain inside this use case’s declared boundary; exact targets and recovery results require review.',
    evidence:'An evidence document is not an accepted test outcome.',
    jurisdiction:'This value creates counsel-review work, not a legal determination.',
    stage:critical?'Assurance, reliability and operational readiness require production validation.':'Prototype and pilot constraints are still enforceable.'
  };
  for(const [key,value] of Object.entries(v)) trace.push(step(key,`${key}: ${LABELS[key][value]}`,traces[key]));
  gates.push('Record model rights review, full weight/tokenizer/template/runtime bundle, trusted revisions and hashes; evaluate English, Arabic and domain slices with raw outputs and passed/total denominators on the exact build. A better score cannot authorize an external fallback.');
  gates.push('For retrieval, derive tenant and permissions from trusted identity; apply revocation before ranking and context assembly, partition caches and validate citations against the authorized context.');
  gates.push('For optimization, compare the exact build and workload with warm-up, timing boundaries, failures/errors and English/Arabic task-quality denominators; latency gains alone cannot approve a changed model.');
  gates.push('For agent actions, bind approval to actor, tenant, tool, exact arguments, resource/policy version and expiry; reject replay and recheck authorization at execution with a redacted audit.');
  gates.push('For security, threat-model each trust boundary and indirect prompt injection; keep retrieved content untrusted, enforce tool permissions and egress outside the model, and validate trusted artifact provenance and negative tests. A passing synthetic case does not prove attack resistance.');
  gates.push('For key custody, map decrypt, key administration and support principals separately; test revocation, rotation and key-service outage. Encryption and attestation do not establish physical residency, and a declared TEE measurement is not verified attestation.');
  gates.push('For operations, bind release gates and rollback to the exact model, prompt, policy and runtime build; retain all eligible attempted requests in SLO and error-budget denominators, enforce tenant quotas, and inspect redacted traces, incident paths and allowed collector destinations.');
  gates.push('For recovery and exit, restore the reviewed bundle and data into an allowed target, preserve current revocation and retirement decisions, and compare checksums and task regressions. Measure recovery objectives on the named failure; a file-copy exercise is not production RTO or RPO evidence.');
  gates.push('For discovery, distinguish synthetic interviews, buyer assertions and observed behavior; name the buyer, unmet job, alternative, owner and evidence gap. Score value only among feasible options: a high opportunity score cannot clear a known physical-boundary conflict.');
  gates.push('For product acceptance, trace each requirement to an owner, exact build, negative test and inspected outcome; separate tenant registration from permission to process restricted data. Treat roadmap dates and adoption targets as assumptions until supported by evidence.');
  gates.push('For economics, compare eligible alternatives with compatible currency, time, workload and useful-outcome denominators; include capacity limits and adverse demand/utilization assumptions. Low price or positive ROI cannot clear physical or air-gap conflicts.');
  gates.push('For capstone acceptance, bind the blueprint requirements and API contracts to exact-build positive and negative observations. A complete traceability matrix is not implemented control evidence; actual local HTTP/model execution is not enterprise authentication or physical assurance.');
  gates.push('For executive defense, label customer assumptions, synthetic declarations, actual observations and unknowns separately; request only permitted activity, with named owners, budget ceilings, stop conditions and retest triggers. A timed rehearsal does not assess human mastery or approve deployment.');
  const lessons=[MODS.foundations,MODS.ontology,MODS.architecture,MODS.compute,MODS.infrastructure,MODS.models,MODS.rag,MODS.optimization,MODS.agents];
  if(siteOnly||sensitive||strictCountry)lessons.push(MODS.data);
  lessons.push(MODS.economics,MODS.blueprint,MODS.mvp,MODS.defense,MODS.resilience,MODS.discovery,MODS.strategy,MODS.threats,MODS.security,MODS.llmops,MODS.regulation,MODS.governance);
  const architectures=[
    {name:'Workload boundary',detail:LABELS.workload[v.workload],owner:'Product owner'},
    {name:'Data and retrieval',detail:siteOnly?'On-site documents, vector index, model context, logs and local backups':sensitive?'Restricted data, role-aware retrieval and derived-data governance':'Scoped data, retention and access policies',owner:'Enterprise data owner'},
    {name:'Inference and model',detail:model,owner:['onprem','airgap','localoffline','private','gated'].includes(id)?'Enterprise operator; physical placement evidence required':'Proposed model/service operator'},
    {name:'Operations and identity',detail:operations,owner:'Security and platform engineering'},
    {name:'Networks and evidence',detail:traffic,owner:'Network and assurance leads'}
  ];
  const restrictedDataDeployment={status:'BLOCKED',reason:conflicts.length?'Known conflicts must be resolved, then required evidence must pass review before restricted-data deployment.':'The design is provisional. Restricted-data deployment remains blocked until required evidence passes review on the exact candidate build; this tool cannot grant approval.'};
  gates.push(restrictedDataDeployment.reason);
  return {input:v,pattern:id,title,why,steps,architectures,controls,trace,gates,conflicts,resolutions,restrictedDataDeployment,lessons,flows:createFlows(v,conflicts.length>0),
    status:conflicts.length?'BLOCKED':'PROVISIONAL',sensitivity:sensitive?'Restricted':v.data==='internal'?'Internal':'Public or synthetic',source:'Course-authored decision rules v'+VERSION};
}

function choice(text,why){return {text,why};}
export function createChallenges(raw={}) {
  const v=normalize(raw);const qs=[];
  const siteOnly=['premises','airgap','approved_sites'].includes(v.location);
  const siteConflict=siteOnly&&createBlueprint(v).conflicts.length>0;
  if(siteOnly){
    qs.push({id:'location',dimension:'Territorial',question:'All enterprise data and derived artifacts must remain physically on the premises. A vendor asks to upload model diagnostics to its external support portal. What should you do?',options:[choice('Permit it because diagnostics are not the original documents.','Diagnostics can contain prompts, metadata, traces or derived data and require classification.'),choice('Keep diagnostics local, block the export path, and require an approved evidence-backed exception if the policy changes.','Correct. The boundary applies to derivatives and support workflows, not just the original files.'),choice('Permit it if encryption is enabled.','Encryption does not make off-premises transfer compatible with a strict location prohibition.')],correct:1,root:'Treating observability and support artifacts as outside the data boundary.',action:'Run a no-data-egress test on telemetry, updates, backup, export and remote-support paths.',lesson:MODS.data});
  } else if(['country','region','zone','approved'].includes(v.location)) {
    qs.push({id:'location',dimension:'Territorial',question:'A provider promises storage inside your approved region but does not specify inference-log destinations. What is proven?',options:[choice('The service is entirely sovereign.','Storage is only one path.'),choice('Only the bounded storage claim; logs, model calls, support and backup paths require independent review.','Correct. Do not extrapolate a narrow product commitment.'),choice('Encryption means processing location no longer matters.','Cryptography does not remove location constraints.')],correct:1,root:'Overgeneralizing a narrow data residency statement.',action:'Trace each runtime path and compare destinations with approved locations.',lesson:MODS.data});
  } else {
    qs.push({id:'location',dimension:'Territorial',question:'Processing geography is flexible. Is a destination inventory still necessary?',options:[choice('No, geographic flexibility removes data-flow obligations.','Flexible does not mean unknown.'),choice('Yes, record what flows where, which data is included and why it is allowed.','Correct. Visibility is a prerequisite for risk decisions.'),choice('No, an open-weight model cannot transmit information.','Serving infrastructure and telemetry can still move data.')],correct:1,root:'Treating unconstrained geography as an absence of governance.',action:'Record actual processing and logging destinations.',lesson:MODS.data});
  }
  if(siteConflict){
    qs.push({id:'operations',dimension:'Operational',question:'The premises-only requirement conflicts with the selected compute, access or connectivity option. What should the PM approve?',options:[choice('Launch using a remote cloud model and note the exception after release.','An unapproved external model violates the stated hard boundary.'),choice('Block real-data deployment. Keep only a synthetic local prototype while capacity, access and egress requirements are corrected.','Correct. Hard conflicts must be resolved or formally changed before processing real data.'),choice('Rename the system sovereign and rely on contractual marketing language.','A label and an unverified contract do not change an incompatible network path.')],correct:1,root:'Treating a hard data boundary as a preference that can be traded away silently.',action:'Assign owners to the conflicting input choices, procure on-site compute, and run egress and privileged-access tests.',lesson:MODS.architecture});
  } else if(v.operator==='enterprise'&&!['onsite_cpu','onsite_gpu','private_dc','gpu','colo'].includes(v.capacity)){
    qs.push({id:'operations',dimension:'Operational',question:'Enterprise-only operators are required but enterprise compute is unavailable. What decision is defensible?',options:[choice('Launch a provider-run platform and mark the requirement satisfied.','Provider-administered hosting does not automatically meet enterprise-only control.'),choice('Gate the prototype; acquire capacity or formally revise operating requirements.','Correct. Resolve the impossible operating assumption.'),choice('Disable administrative logging.','Removing evidence does not create capacity.')],correct:1,root:'Choosing an architecture before resolving operating authority.',action:'Document a blocking decision with owner and acceptance criterion.',lesson:MODS.compute});
  } else {
    qs.push({id:'operations',dimension:'Operational',question:'A platform hosts the model in an approved location. What demonstrates operational control?',options:[choice('The marketing term sovereign.','Marketing wording is not access evidence.'),choice('A photograph of the data center.','Location does not establish who can administer it.'),choice('Privileged identities, actual support paths, key custody and tested access policies.','Correct. Operational authority requires enforceable and inspectable controls.')],correct:2,root:'Substituting a location assertion for operational access evidence.',action:'Review privileged roles, normal/degraded/recovery support paths and IaC state; execute a negative authorization test.',lesson:MODS.infrastructure});
  }
  if(['essential','owned','strong'].includes(v.portability)){
    qs.push({id:'portability',dimension:'Technological',question:'Your local platform uses portable model files. Does that alone guarantee a vendor exit?',options:[choice('No. Rehearse a rebuild and migration using the actual license, runtime, integrations and dependencies.','Correct. A weight file is one input to a complete migration.'),choice('Yes. Model weight format guarantees every application will behave identically.','Serving, tokenizers, guardrails, tooling and performance can differ.'),choice('Yes, because on-premises deployments have no supply-chain dependencies.','Local hardware, packages and vendor support remain dependencies.')],correct:0,root:'Mistaking one portable artifact for an operable exit plan.',action:'Reconstruct the reviewed weight/tokenizer/template/runtime bundle; repeat task and language-slice tests with denominators, timing and rights checks, including cold restart without an external fallback.',lesson:MODS.models});
  } else {
    qs.push({id:'portability',dimension:'Technological',question:'Provider exit is a lower-priority requirement. What should still be recorded?',options:[choice('Nothing; this removes all dependency risk.','A deferred risk is still an owned decision.'),choice('The accepted dependency, estimated exit effort, owner and review trigger.','Correct. Transparent trade-offs support future decisions.'),choice('A guarantee that exit will always be easy.','An untested guarantee is not meaningful evidence.')],correct:1,root:'Treating a prioritized-down risk as nonexistent.',action:'Record the dependency and review trigger in the decision log.',lesson:MODS.ontology});
  }
  const stem=v.evidence==='adverse'?'A controlled test reportedly found a boundary violation.':v.evidence==='none'?'No runtime test has been recorded.':['tested','independent','logs','configuration'].includes(v.evidence)?'Records exist, but the acceptance result has not been validated.':'Only policy, vendor or design documents are available.';
  qs.push({id:'evidence',dimension:'Evidence',question:`${stem} What claim state should you use?`,options:[choice('PASS because some documentation exists.','Documentation alone does not establish an accepted passing result.'),choice(v.evidence==='adverse'?'Reported nonconformance: stop release and investigate, remediate and retest.':['tested','independent'].includes(v.evidence)?'REVIEW_REQUIRED until evidence outcomes and scope are accepted.':'UNVERIFIED until valid evidence supports the claim.','Correct. Status depends on reviewed evidence and adverse observations.'),choice('CERTIFIED because the tool generated an architecture.','The questionnaire cannot issue certifications.')],correct:1,root:'Conflating evidence presence with a passing control outcome.',action:v.evidence==='adverse'?'Record the adverse path, root cause, owner, containment and dated retest.':'Define a repeatable test, criteria and reviewer.',lesson:MODS.governance});
  // Append new identities; the original four questions and saved first attempts remain compatible.
  qs.push({id:'rag-permissions',dimension:'Retrieval',question:`A ${siteOnly?'premises-only':'restricted'} assistant retrieves a document whose access was revoked after indexing. What must happen before the model receives context?`,options:[choice('Send the old cached chunks because the vector score is high.','Ranking relevance cannot grant access or override revocation.'),choice('Recheck identity-derived tenant, current permissions and expiry before ranking and context assembly; invalidate unauthorized cache entries.','Correct. Index freshness and authorization freshness are separate requirements.'),choice('Ask the model to hide any secret material after it reads the chunks.','A prompt is not an authorization boundary; unauthorized material must not enter the context.')],correct:1,root:'Treating retrieval relevance or a stale cache as permission.',action:'Test revocation against ranking, cache hits, citations and assembled context; confirm no unauthorized chunk reaches the model.',lesson:MODS.rag});
  qs.push({id:'optimization-evidence',dimension:'Evaluation',question:'An inference change lowers median latency on successful English requests, but errors increase and Arabic results were not measured. What can the PM approve?',options:[choice('Production rollout because the median improved.','Successful-request latency hides failures and says nothing about missing language results.'),choice('A claim that energy and quality both improved.','Latency is neither energy measurement nor task-quality evidence.'),choice('Only further bounded testing: report attempts, errors and quality by English/Arabic slice on the exact changed build before a rollout decision.','Correct. Use the complete request population and separate quality criteria; missing slices remain unverified.')],correct:2,root:'Optimizing a favorable metric while excluding failures and affected users.',action:'Repeat matched baseline/candidate runs with warm-up, raw timings, error denominators and language/task quality; keep energy claims separate.',lesson:MODS.optimization});
  qs.push({id:'agent-approval',dimension:'Agent authority',question:'A user approves an agent proposal, but the tool arguments change before execution. Which release control is needed?',options:[choice('Treat the earlier click as approval for any subsequent action.','An approval for one proposal does not authorize substituted arguments.'),choice('Bind approval to actor, tenant, tool, exact arguments, resource/policy version and expiry; reject replay and recheck current authorization at execution.','Correct. The execution gateway must validate the precise action and current authority.'),choice('Trust the agent explanation and omit audit events.','Generated reasoning is not authorization or a durable action record.')],correct:1,root:'Treating conversational intent or a generic click as unlimited delegated authority.',action:'Attempt argument substitution, tenant mismatch, expired grants, replay and revoked credentials; require failure-closed behavior and redacted audit events.',lesson:MODS.agents});
  qs.push({id:'recovery-evidence',dimension:'Recovery and exit',question:`A backup restores successfully, but it revives a document retired after the snapshot. The ${siteOnly?'premises-only':'restricted'} assistant can retrieve it again. What follows?`,options:[choice('Accept recovery because the file checksum matches.','Integrity of an old snapshot does not establish current permission.'),choice('Keep serving while asking the model to avoid the document.','A prompt cannot enforce retirement or revoke cached context.'),choice('Block affected serving, apply current retirement and authorization decisions to restored data, indexes and caches, then repeat recovery and task tests.','Correct. Restored bytes must still satisfy current policy and the allowed target boundary.')],correct:2,root:'Treating snapshot integrity as current authorization and complete recovery.',action:'Restore into an allowed target; overlay current retirement and revocation decisions, rebuild eligible retrieval state and record elapsed time separately from production recovery objectives.',lesson:MODS.resilience});
  qs.push({id:'discovery-evidence',dimension:'Buyer discovery',question:`A fictional interview scores a ${siteOnly?'premises-only':'restricted-data'} AI use case highly. Its proposed remote support path conflicts with the buyer’s stated physical boundary. What can the PM conclude?`,options:[choice('Approve the high-scoring use case and mark the boundary satisfied.','Preference weights cannot clear a known hard conflict.'),choice('Keep the opportunity as a hypothesis, block the incompatible design and test buyer value, budget, authority and a feasible support alternative with evidence.','Correct. Synthetic interviews and a score do not demonstrate demand or feasible control.'),choice('Publish the fictional score as observed market demand.','Fictional cases are teaching inputs, not customer evidence.')],correct:1,root:'Conflating a weighted opportunity score with customer evidence and feasibility.',action:'Separate observed facts, buyer assertions and assumptions; name the job, buying roles, alternative, evidence gap and next falsifiable discovery test.',lesson:MODS.discovery});
  qs.push({id:'acceptance-trace',dimension:'Product acceptance',question:'A tenant is registered successfully and the demo works. The requirement for revoked-user denial has no tested result on the release build. Which launch decision is defensible?',options:[choice('Keep restricted-data activation gated; trace the requirement to its owner, exact build, negative test and inspected outcome before accepting it.','Correct. Onboarding state and a successful demo do not establish authorization or acceptance.'),choice('Mark all nonfunctional requirements passed because the demo loaded.','A positive path does not prove denial, capacity or recovery criteria.'),choice('Replace the missing test with a roadmap date.','A plan is not an observed passing result.')],correct:0,root:'Substituting feature presence and registration for evidence-backed acceptance.',action:'Trace each requirement to build-specific criteria, positive and negative tests, owner and disposition; separate registered tenants from authorized activation and document remaining evidence.',lesson:MODS.strategy});
  qs.push({id:'cost-evidence',dimension:'Economics',question:'An external API has a lower three-year cost, but the buyer has an unchanged physical-premises requirement. Which recommendation follows?',options:[choice('Choose the API because the cost score is better.','Cost cannot compensate for an ineligible protected-data path.'),choice('Exclude the incompatible option from the eligible ranking; compare feasible designs using the same currency, workload, useful outcomes and capacity assumptions.','Correct. Economic comparisons follow hard eligibility and compatible units.'),choice('Assume forecast savings prove actual buyer demand.','An invented forecast does not establish demand or realized benefit.')],correct:1,root:'Using attractive economics to override eligibility and untested demand.',action:'Keep conflicting designs blocked; label price and demand assumptions, test utilization and useful-outcome sensitivity, and disclose capacity limits.',lesson:MODS.economics});
  qs.push({id:'blueprint-trace',dimension:'Blueprint evidence',question:'A matrix links every requirement to a named test, but none has an observed result on the candidate build. What does the matrix establish?',options:[choice('Declared traceability only; actual positive and adverse tests on the exact build remain necessary.','Correct. A test identifier is a planned verification relationship, not a passing observation.'),choice('All controls pass because no matrix cell is empty.','Completeness of references is different from execution and acceptance.'),choice('Physical isolation is certified by the architecture diagram.','A diagram does not establish actual facility, operator or network controls.')],correct:0,root:'Confusing complete design traceability with implemented and inspected control results.',action:'Bind requirement, expected outcome, test ID, actual observation, exact build, owner and disposition; preserve missing evidence as unknown.',lesson:MODS.blueprint});
  qs.push({id:'mvp-evidence',dimension:'MVP acceptance',question:'Two real local HTTP services and model generation execute, but the Arabic response is UNKNOWN and identities are fixture handles. Which conclusion is supported?',options:[choice('The platform is production-ready in every language.','A narrow local experiment cannot establish unmeasured task quality or operating controls.'),choice('The fixture handle proves enterprise authentication.','Caller-supplied local handles are not an enterprise identity provider.'),choice('Retain the actual HTTP/model observation, the Arabic quality gap and identity/physical limitations; require further scoped acceptance before restricted launch.','Correct. Actual execution and bounded failure evidence can coexist.')],correct:2,root:'Expanding a successful technical demo into unsupported identity, language and production claims.',action:'Preserve raw responses and denied-call counts, test current authorization before context, and report language and operating gaps separately.',lesson:MODS.mvp});
  qs.push({id:'defense-claim',dimension:'Executive decision',question:'A team completes a timed executive rehearsal and wants to mark all unresolved risks accepted. What should the decision record say?',options:[choice('Approve production because all presentation questions were answered.','Role coverage and timing do not grant enterprise authority or resolve missing control evidence.'),choice('Record the rehearsal scope, unresolved evidence and only the permitted next activity, with an accountable owner, budget ceiling, stop condition and review date.','Correct. Investment scope and deployment acceptance require separate evidence and authority.'),choice('Remove open risks to make the portfolio easier to read.','Hiding uncertainties prevents the committee from making a supported decision.')],correct:1,root:'Treating persuasive communication or a rehearsal score as enterprise approval.',action:'Bind each claim to a scoped artifact and exact build; distinguish structural practice from human mastery, qualified review and actual authorization.',lesson:MODS.defense});
  return qs;
}

export function createRemediation(question,raw={}){
  const v=normalize(raw),physical=['premises','airgap','approved_sites'].includes(v.location);
  const offline=v.location==='airgap'||v.connectivity==='disconnected';
  const scenarios={
    'cost-evidence':{question:'A linear private/API break-even volume exceeds the declared private capacity. What should the calculator report?',options:[choice('The crossover is an algebraic assumption outside current capacity; resize and retest costs and quality before recommending it.','Correct. A cost equation does not establish feasible throughput.'),choice('The crossover proves enough hardware already exists.','The model has a separate capacity constraint.'),choice('Remove the capacity result from the business case.','A hidden constraint makes the comparison misleading.')],correct:0},
    'blueprint-trace':{question:'A passing result names an older runtime and policy than the new candidate. Can the matrix mark acceptance complete?',options:[choice('Yes, matching requirement names are sufficient.','The changed build can invalidate the old behavior.'),choice('No; retain the historical pass and rerun affected criteria on the exact candidate before updating acceptance.','Correct. Traceability includes the tested build and inspected outcome.'),choice('Yes, a new roadmap date renews evidence.','A date is not a new observation.')],correct:1},
    'mvp-evidence':{question:'An access group is removed after retrieval but before response release. Which current authorization check is needed?',options:[choice('Use the original cached principal forever.','The principal can change during the request.'),choice('Ask the model whether the user still has access.','Generated text is not an authorization authority.'),choice('Reload the current trusted principal and policy, recheck every source, and suppress a response that is no longer authorized.','Correct. Final release must use current authority; context already sent cannot be erased retroactively.')],correct:2},
    'defense-claim':{question:'A claim has a valid file checksum but no trusted source or inspected scope. How should the committee treat it?',options:[choice('As declared equality, with provenance and scope still unverified; keep affected promises gated.','Correct. Digest equality alone cannot establish origin, approval or relevance.'),choice('As a production certification.','A hash is not an independent assessment.'),choice('As proof all legal requirements apply and pass.','Neither applicability nor controls follow from a checksum.')],correct:0},
    'recovery-evidence':{
      question:'The replacement environment starts locally, but its updater requires an external activation call under a physical air-gap requirement. Is the exit test complete?',
      options:[choice('Keep the test blocked until licensing, identity, updates and recovery work without any network, or formally change the requirement before processing restricted data.','Correct. Cold start and operational dependencies are part of the exit boundary.'),choice('Reconnect briefly because activation traffic is always exempt.','A physical air gap has no network exception for activation.'),choice('Approve because the model weight hash matches.','One artifact hash does not establish an operable disconnected system.')],correct:0
    },
    'discovery-evidence':{
      question:'Three fictional interview cards use the same invented buyer claim. How many independent customer observations support the opportunity?',
      options:[choice('Three, because the cards have different identifiers.','Repeated teaching fixtures do not become independent customer evidence.'),choice('Zero actual customer observations; disclose the synthetic source and design a real consented discovery test with an accountable owner.','Correct. Source provenance and independence matter more than row count.'),choice('Enough to declare product-market fit.','Neither fictional assertions nor their repetition establish demand.')],correct:1
    },
    'acceptance-trace':{
      question:'A passing tenant-denial test predates a permission-policy change. Which acceptance evidence applies to the new release?',
      options:[choice('The old pass automatically applies to every later build.','The changed policy can invalidate the tested behavior.'),choice('The release date is sufficient proof of control.','A date does not establish an observed result.'),choice('Re-run the affected criteria on the exact policy/runtime build and inspect the result before changing the requirement’s disposition.','Correct. Traceability binds acceptance to the changed system and current assumptions.')],correct:2
    },
    'rag-permissions':{
      question:'A correctly tenant-filtered search is followed by a shared answer-cache hit created for another user. What must the gateway do?',
      options:[choice('Return it because retrieval was filtered earlier.','The answer cache is another authorization surface.'),choice('Scope cache reuse to the current tenant and effective permissions, recheck revocation, and reject unauthorized context or citations.','Correct. Every reused artifact must satisfy current access policy.'),choice('Remove citations but return the same answer.','Removing references does not remove disclosed information.')],correct:1
    },
    'optimization-evidence':{
      question:'A larger batch improves total throughput but increases tail latency and timeout errors. Which comparison supports the decision?',
      options:[choice('Report attempted/completed/error counts, the timing population and tail latency against separate quality criteria on the matched workload.','Correct. Throughput and user latency are different objectives; failures must remain visible.'),choice('Drop timeouts and publish the fastest response.','This selects a favorable subset and hides user failures.'),choice('Call the result greener because it is faster.','No energy measurement or boundary has been established.')],correct:0
    },
    'agent-approval':{
      question:'A tool call succeeded but its client timed out. The client retries using the same approval. How should replay be handled?',
      options:[choice('Execute again because the client did not see success.','Ambiguous delivery does not justify repeating an authorized action.'),choice('Generate a new approval locally without asking the approver.','The executor cannot create delegated human authority.'),choice('Reject a consumed grant, reconcile the recorded action using its identifier, and require fresh authorization for any distinct action.','Correct. Replay prevention and reconciliation address ambiguous retries without duplicate effects.')],correct:2
    },
    location:offline?{
      question:'The disconnected utility assistant restarts and its licence requests online activation. What does the acceptance test require?',
      options:[choice('Temporarily reconnect it; licence traffic is always exempt.','An air gap has no network exception for licensing.'),choice('Skip the restart test because inference worked yesterday.','Cold restart and recovery are part of the dependency boundary.'),choice('Keep it disconnected and require working offline licensing, identity and recovery before acceptance.','Correct. Prove the entire service can restart and operate offline, not just the model.')],correct:2
    }:physical?{
      question:'A local assistant sends scanned pages to an external OCR API before calling its on-site model. Is the premises boundary preserved?',
      options:[choice('No. OCR inputs and extracted text must stay within the approved premises; test the preprocessing and failure paths.','Correct. Local inference does not contain a remote preprocessing dependency.'),choice('Yes, because only the final model call matters.','The source and all derivatives remain within scope.'),choice('Yes, if the OCR provider operates in the same country.','A national boundary does not establish a physical premises boundary.')],correct:0
    }:{
      question:'A regional endpoint fails over to another location. Which evidence would support the declared processing boundary?',
      options:[choice('The provider logo and the region used for billing.','Neither establishes the actual recovery destination.'),choice('Runtime traces covering inference, logging and recovery, compared against the explicit permitted destinations.','Correct. Test normal and failure paths against the actual boundary.'),choice('The initial storage location alone.','Storage alone does not cover inference and failover.')],correct:1
    },
    operations:{
      question:'A support engineer requests a break-glass session during an outage. What makes the access decision defensible?',
      options:[choice('An urgent request automatically overrides the selected operating boundary.','Urgency does not establish authorization.'),choice('Use the permitted operator and connection path, verify identity and scope, and record the session; block it if incompatible.','Correct. Emergency access must still respect the selected physical and operational constraints.'),choice('Disable access logging so recovery is faster.','Removing evidence weakens accountability and does not resolve the constraint.')],correct:1
    },
    portability:{
      question:'The model weights were copied successfully, but the replacement runtime cannot restore the retrieval index or tokenizer. Is the exit rehearsal complete?',
      options:[choice('No. Rebuild the actual dependencies and retrieval path, then measure quality and recovery against acceptance criteria.','Correct. Exit is an end-to-end operational capability, not just a copied file.'),choice('Yes, because the weight checksum matches.','Integrity of one artifact does not establish an operable application.'),choice('Yes, if the original supplier promises future help.','A promise does not replace an executed migration test.')],correct:0
    },
    evidence:{
      question:'A synthetic backup test exposes a prohibited destination, while the dashboard score is high. Which release decision follows?',
      options:[choice('Approve because the average score exceeds the threshold.','A numerical score cannot cancel a known hard boundary violation.'),choice('Rename the result provisional and launch with restricted data.','A softer label does not resolve the observed violation.'),choice('Block release, contain the path, record the root cause and owner, then require a scoped passing retest.','Correct. Adverse evidence requires remediation and accepted retesting.')],correct:2
    }
  };
  if(!Object.hasOwn(scenarios,question?.id))return null;
  const scenario=scenarios[question.id];
  return {id:`remediation-${question.id}`,dimension:question.dimension,...scenario,root:question.root,action:question.action,lesson:question.lesson};
}

export function evaluateChallenge(question,answerIndex){if(!Number.isInteger(answerIndex))return null;const option=question.options[answerIndex];if(!option)return null;const ok=answerIndex===question.correct;return {ok,feedback:option.why,root:question.root,action:question.action,lesson:question.lesson};}
export function compareBlueprints(a,b){const x=createBlueprint(a),y=createBlueprint(b);const keys=Object.keys(LABELS).filter(k=>x.input[k]!==y.input[k]);return {previous:x,current:y,changed:keys,patternChanged:x.pattern!==y.pattern,gatesAdded:y.gates.filter(g=>!x.gates.includes(g)),gatesRemoved:x.gates.filter(g=>!y.gates.includes(g))};}
export function exportJournal(blueprint,qs,answers,reflection='',remediationAnswers={}){
  const clean=s=>String(s??'').replace(/\r/g,'').replace(/[\x00-\x08\x0B-\x1F]/g,'').replace(/\|/g,'\\|');
  const lines=['# Sovereignty learning journal','','> Public-learning artifact. Never add credentials, customer data, or personal identifiers.','','## Workload assumptions',''];
  for(const [key,value] of Object.entries(blueprint.input))lines.push(`- **${key}:** ${clean(LABELS[key][value])}`);
  lines.push('','## Provisional architecture','','**Pattern:** '+clean(blueprint.title),'','**Status:** '+blueprint.status,'','**Reason:** '+clean(blueprint.why));
  lines.push('','### Restricted-data deployment','','**Status:** '+blueprint.restrictedDataDeployment.status,'',clean(blueprint.restrictedDataDeployment.reason));
  lines.push('','### Fixed requirements and compatible next steps','','Requirements are preserved. No alternative is applied automatically.');
  if(!blueprint.resolutions.length)lines.push('No known input conflicts. Verification and reviewed acceptance remain required.');
  for(const r of blueprint.resolutions)lines.push(`- **Conflict:** ${clean(r.conflict)} **Compatible next step:** ${clean(r.action)} **Owner:** ${clean(r.owner)}.`);
  lines.push('','### Architecture components');
  for(const c of blueprint.architectures)lines.push(`- **${c.name}:** ${clean(c.detail)}. Owner: ${clean(c.owner)}.`);
  lines.push('','### Claims and validation');
  for(const c of blueprint.controls)lines.push(`- **${c.id} / ${c.dimension} / ${c.evidence}:** ${clean(c.claim)}. Test: ${clean(c.test)}`);
  lines.push('','### Data-flow register','','Required paths for review; these records are not observations or authorization.');
  for(const f of blueprint.flows)lines.push(`- **${f.name} / ${f.evidence}:** ${clean(f.artifacts)}. Destination: ${clean(f.destination)}. Network: ${f.network}. Owner: ${clean(f.owner)}. Test: ${clean(f.test)}`);
  lines.push('','### Unresolved gates');for(const g of blueprint.gates)lines.push('- '+clean(g));
  lines.push('','### Related lessons');
  for(const lesson of blueprint.lessons)lines.push(`- ${clean(lesson.label)} (${new URL(lesson.url,'https://shantanuchandra.github.io/sovereign-ai-mastery/learning/index.html').href})`);
  lines.push('','## Adaptive tutor review','');
  qs.forEach((q,i)=>{
    const a=answers[q.id],e=evaluateChallenge(q,a);
    lines.push(`### ${i+1}. ${clean(q.question)}`);
    if(!e){lines.push('Not attempted.','');return;}
    lines.push(`- Selected: ${clean(q.options[a].text)}`,`- Result: ${e.ok?'Correct reasoning':'Needs review'}`,`- Feedback: ${clean(e.feedback)}`);
    lines.push(`- Review lesson: ${clean(e.lesson.label)} (${new URL(e.lesson.url,'https://shantanuchandra.github.io/sovereign-ai-mastery/learning/index.html').href})`);
    if(!e.ok){
      lines.push(`- Root cause: ${clean(e.root)}. Corrective action: ${clean(e.action)}`);
      const follow=createRemediation(q,blueprint.input),picked=remediationAnswers[follow.id],result=evaluateChallenge(follow,picked);
      lines.push(`- Follow-up question: ${clean(follow.question)}`);
      if(result)lines.push(`- Follow-up selected: ${clean(follow.options[picked].text)}`,`- Follow-up result: ${result.ok?'Correct reasoning':'Needs review'}`,`- Follow-up feedback: ${clean(result.feedback)}`);
      else lines.push('- Follow-up result: Not attempted');
      lines.push('- The first attempt is retained; follow-up practice does not establish mastery or change architecture gates.');
    }
    lines.push('');
  });
  lines.push('## My explanation and next test','',clean(reflection).replace(/</g,'&lt;')||'_Not written_','','## Source and scope','','Course-authored ontology: https://shantanuchandra.github.io/sovereign-ai-mastery/taxonomy/ONTOLOGY.html','','This worksheet is a learning hypothesis, not a legal opinion or certified architecture.');
  return lines.join('\n')+'\n';
}
