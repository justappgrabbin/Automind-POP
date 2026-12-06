const state = { status:null, residents:[], predictions:[], network:{nodes:[],edges:[]}, models:{}, sources:{}, view:'network', selectedResident:null, cultivationResident:null, cultivation:null, dailyResident:null, logs:[], dailyTags:['clarity','friction','creativity','connection','renewal','transformation','balance','insight','flow','resistance','breakthrough','harmony','challenge','growth','peace'], selectedDailyTags:new Set(), pods:[], selectedPodId:null, podMessages:[], play:null, chartResident:null, humanDesign:null, jyotishResident:null, jyotish:null, lifeResident:null, life:null, decideResident:null, decisions:{advisors:[],decisions:[]}, libraryResident:null, documents:[], coachResident:null, coachWorkflows:[], coachSkill:null, coachSessions:[], lifeDirty:false, lifeProfileResident:null, developmentResources:[], assistance:null, stellar:null, settingsResident:null, appsResident:null, settings:null, extensions:[], assessments:[], assessmentDraft:null, assessmentNoticeKey:null };
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const esc = (value) => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let toastTimer;
let nativeReportSequence=0;
let settingsSequence=0;
let extensionsSequence=0;
function toast(message){ const el=$('#toast'); el.textContent=message; el.classList.add('visible'); clearTimeout(toastTimer); toastTimer=setTimeout(()=>el.classList.remove('visible'),4200); }
async function api(path, options={}){
  const response=await fetch(path,{headers:{'Content-Type':'application/json'},...options});
  const data=await response.json().catch(()=>({detail:'The server returned no JSON response.'}));
  if(!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}
function post(path,body){return api(path,{method:'POST',body:JSON.stringify(body)});}
function switchView(name){
  state.view=name;
  for(const view of ['network','chart','jyotish','life','decide','library','coach','ideas','daily','cultivation','experiments','stellar','apps','settings','field']){
    const section=$(`#${view}View`); section.hidden=view!==name; section.classList.toggle('active',view===name);
  }
  $$('[data-view-target]').forEach(button=>button.classList.toggle('active',button.dataset.viewTarget===name));
  if(name==='cultivation')refreshCultivation().catch(error=>toast(error.message));
  if(name==='daily')refreshDaily().catch(error=>toast(error.message));
  if(name==='chart')refreshHumanDesign().catch(error=>toast(error.message));
  if(name==='jyotish')refreshJyotish().catch(error=>toast(error.message));
  if(name==='life')refreshLife().catch(error=>toast(error.message));
  if(name==='decide')refreshDecisions().catch(error=>toast(error.message));
  if(name==='library')refreshLibrary().catch(error=>toast(error.message));
  if(name==='coach')refreshCoach().catch(error=>toast(error.message));
  if(name==='stellar')refreshStellar().catch(error=>toast(error.message));
  if(name==='apps')refreshExtensions().catch(error=>toast(error.message));
  if(name==='settings')refreshSettings().catch(error=>toast(error.message));
  window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
}
async function refresh(){
  const [status,residents,predictions,network,modelData,sourceData,podData,resourceData]=await Promise.all([
    api('/api/status'),api('/api/residents'),api('/api/predictions'),api('/api/network'),api('/api/models'),api('/api/sources'),api('/api/pods'),api('/api/development-resources')
  ]);
  Object.assign(state,{status,residents:residents.residents,predictions:predictions.predictions,network,models:modelData.models,sources:sourceData.sources,pods:podData.pods,developmentResources:resourceData.resources});
  renderStatus();renderModels();renderSources();renderDevelopmentResources();renderResidents();renderNetwork();renderPredictions();renderExperiences();renderDaily();renderPods();
  await Promise.all([refreshCultivation(),refreshDaily(),refreshPods(),refreshStellar(),refreshSettingsApps()]);
}
function renderStatus(){
  const ideasReady=state.status.ideas_model_ready;
  $('#engineStatus').textContent=ideasReady?state.status.ideas_provider:'Native search ready · Qwen weights optional';
  const generation=ideasReady?`${state.status.ideas_provider} is available for local idea generation.`:'The optional local Qwen ideas model is not ready; invalid or unavailable generation produces no substitute draft.';
  const search='Adaptive search uses the original deterministic branches. It does not run model-generated Python.';
  $('#ideaMode').textContent=`${generation} ${search} Retrieval, data preview, and executable draft / improve / debug / HPO branches are available either way.`;
  $('#treeSearchButton').disabled=false;
  $('#treeSearchButton').title='Run the original AutoMind adaptive search without model-generated code';
  $('#sourceCommit').textContent=`Original AutoMind · ${state.status.source_commit}`;
  $('#experimentCount').textContent=state.predictions.length;
  $('#predictionCount').textContent=`${state.predictions.length} records`;
}
let modelTimer;
function renderModels(){
  const list=$('#modelList');list.replaceChildren();
  for(const [id,model] of Object.entries(state.models)){
    const row=document.createElement('div');row.className='model-row';
    const heading=document.createElement('div');heading.className='model-heading';
    const toggle=document.createElement('input');toggle.type='checkbox';toggle.checked=model.on;toggle.id=`model-${id}`;toggle.setAttribute('aria-label',`Enable ${model.name}`);
    toggle.disabled=model.download.state==='downloading';
    toggle.addEventListener('change',async()=>{toggle.disabled=true;try{await configureModel({id,on:toggle.checked});}catch(error){toast(error.message);await refreshModels();}});
    const label=document.createElement('label');label.htmlFor=toggle.id;label.textContent=model.name;
    heading.append(toggle,label);row.append(heading);
    const meta=document.createElement('p');meta.className='model-meta';meta.textContent=`${model.task} · ${model.size} · ${model.installed?'installed':model.download.state==='downloading'?'downloading…':model.download.state==='error'?'download failed':'not installed'}`;row.append(meta);
    const weightsLink=document.createElement('a');weightsLink.className='model-weights-link';weightsLink.href=model.weights_url;weightsLink.target='_blank';weightsLink.rel='noopener noreferrer';weightsLink.textContent='Official Qwen weights & license ↗';weightsLink.setAttribute('aria-label',`Official weights and license for ${model.name}`);row.append(weightsLink);
    if(model.download.error){const error=document.createElement('p');error.className='model-error';error.textContent=model.download.error;row.append(error);}
    const action=document.createElement('button');action.type='button';action.className='text-action';action.textContent=model.installed?'Uninstall weights':'Install now';action.disabled=model.download.state==='downloading';
    action.addEventListener('click',async()=>{action.disabled=true;try{await configureModel(model.installed?{id,uninstall:true}:{id,install:true});}catch(error){toast(error.message);await refreshModels();}});
    row.append(action);
    const exercise=document.createElement('button');exercise.type='button';exercise.className='text-action';exercise.textContent='Exercise exact local model';exercise.disabled=!model.installed;
    const output=document.createElement('pre');output.className='model-exercise-output';output.hidden=true;output.setAttribute('aria-live','polite');
    exercise.addEventListener('click',async()=>{exercise.disabled=true;exercise.textContent='Running real local inference…';output.hidden=false;output.textContent='Loading the selected checkpoint and generating up to 100 tokens. No code will be executed.';
      try{const result=await post(`/api/models/${id}/exercise`,{});output.textContent=`${result.repo} · ${result.device} · ${result.elapsed_seconds}s · ${result.output_tokens} output tokens

${result.output}

${result.boundary}`;toast(`Real local inference completed for ${model.name}.`);}
      catch(error){output.textContent=`Inference failed: ${error.message}`;toast(error.message);}finally{exercise.disabled=!model.installed;exercise.textContent='Exercise exact local model';}});
    row.append(exercise,output);list.append(row);
  }
  clearTimeout(modelTimer);
  if(Object.values(state.models).some(model=>model.download.state==='downloading'))modelTimer=setTimeout(refreshModels,3000);
}
async function refreshModels(){const data=await api('/api/models');state.models=data.models;renderModels();const status=await api('/api/status');state.status=status;renderStatus();}
async function configureModel(payload){const data=await post('/api/models',payload);state.models=data.models;renderModels();const status=await api('/api/status');state.status=status;renderStatus();toast(payload.uninstall?'Local weights removed.':payload.on===false?'Model switched off.':payload.install?'Download started. No prediction will be manufactured while weights are unavailable.':'Model enabled; download starts if needed.');}
function renderDevelopmentResources(){
  $('#developmentResources').innerHTML=state.developmentResources.map(resource=>`<details class="resource-row"><summary>${esc(resource.name)}</summary><p><strong>Native role:</strong> ${esc(resource.native_role)}</p><p><strong>Boundary:</strong> ${esc(resource.resonance_boundary)}</p><p class="prediction-meta">${esc(resource.status)} · inspected ${esc(resource.inspected)}</p><a href="${esc(resource.url)}" target="_blank" rel="noopener noreferrer" class="model-weights-link">Open source repository ↗</a></details>`).join('');
}
function renderSources(){
  const list=$('#sourceList');list.replaceChildren();
  for(const [id,source] of Object.entries(state.sources)){
    const row=document.createElement('div');row.className='source-row';
    const heading=document.createElement('div');heading.className='model-heading';
    const consent=document.createElement('input');consent.type='checkbox';consent.checked=source.external_allowed;consent.id=`source-${id}`;consent.setAttribute('aria-label',`Allow external refresh for ${id}`);
    consent.addEventListener('change',async()=>{consent.disabled=true;try{await post(`/api/sources/${id}/permission`,{external_allowed:consent.checked});await refreshSources();toast(consent.checked?`External refresh allowed for ${id}. Embedded originals remain unchanged.`:`External access denied for ${id}.`);}catch(error){toast(error.message);await refreshSources();}});
    const label=document.createElement('label');label.htmlFor=consent.id;label.textContent=id;heading.append(consent,label);row.append(heading);
    const meta=document.createElement('p');meta.className='model-meta';meta.textContent=`embedded · ${source.commit.slice(0,12)} · external ${source.external_allowed?'allowed by consent':'denied'}`;row.append(meta);
    const actions=document.createElement('div');actions.className='source-actions';
    const terms=document.createElement('button');terms.type='button';terms.className='text-action';terms.textContent='Read license & terms';terms.addEventListener('click',async()=>{try{await showSourceTerms(id);}catch(error){toast(error.message);}});actions.append(terms);
    const refreshButton=document.createElement('button');refreshButton.type='button';refreshButton.className='text-action';refreshButton.textContent='Refresh external snapshot';refreshButton.disabled=!source.external_allowed;refreshButton.addEventListener('click',async()=>{refreshButton.disabled=true;try{const result=await post(`/api/sources/${id}/refresh`,{});await refreshSources();toast(`External archive stored in container data · ${result.bytes} bytes. Original untouched.`);}catch(error){toast(error.message);await refreshSources();}});actions.append(refreshButton);
    row.append(actions);list.append(row);
  }
}
async function refreshSources(){const data=await api('/api/sources');state.sources=data.sources;renderSources();}
async function showSourceTerms(id){
  const data=await api(`/api/sources/${id}/terms`);const dialog=$('#termsDialog');$('#termsTitle').textContent=`${id} · bundled notices`;
  const content=$('#termsContent');content.replaceChildren();
  for(const doc of data.documents){const heading=document.createElement('h3');heading.textContent=doc.name;const pre=document.createElement('pre');pre.textContent=doc.text;content.append(heading,pre);}
  dialog.showModal();
}
function residentOptions(includeAll=false){
  const values=state.residents.map(r=>`<option value="${esc(r.id)}">${esc(r.name)} · ${esc(r.chart.location.resolved)}</option>`).join('');
  return (includeAll?'<option value="all">All residents</option>':'')+values;
}
function renderBaziOthers(){
  const el=$('#baziOther'),previous=el.value;
  el.innerHTML='<option value="">Choose a second resident</option>'+state.residents.filter(r=>r.id!==state.chartResident)
    .map(r=>`<option value="${esc(r.id)}">${esc(r.name)}</option>`).join('');
  if([...el.options].some(o=>o.value===previous))el.value=previous;
}
function renderResidents(){
  const previous=$('#ideaResident').value;
  $('#ideaResident').innerHTML=residentOptions()||'<option value="">Add a resident first</option>';
  $('#experimentResident').innerHTML=residentOptions(true)||'<option value="all">All residents</option>';
  $('#cultivationResident').innerHTML=residentOptions()||'<option value="">Add a resident first</option>';
  $('#dailyResident').innerHTML=residentOptions()||'<option value="">Add a resident first</option>';
  for(const id of ['chartResident','jyotishResident','lifeResident','decideResident','libraryResident','coachResident','settingsResident','appsResident'])$(`#${id}`).innerHTML=residentOptions()||'<option value="">Add a resident first</option>';
  $('#relationshipOther').innerHTML=residentOptions()||'<option value="">Add another resident</option>';
  if(state.residents.some(r=>r.id===previous)) $('#ideaResident').value=previous;
  const requested=state.cultivationResident||state.selectedResident||$('#cultivationResident').value;
  state.cultivationResident=state.residents.some(r=>r.id===requested)?requested:(state.residents[0]?.id||null);
  if(state.cultivationResident)$('#cultivationResident').value=state.cultivationResident;
  const dailyRequested=state.dailyResident||state.selectedResident||$('#dailyResident').value;
  state.dailyResident=state.residents.some(r=>r.id===dailyRequested)?dailyRequested:(state.residents[0]?.id||null);
  if(state.dailyResident)$('#dailyResident').value=state.dailyResident;
  for(const [key,id] of [['chartResident','chartResident'],['jyotishResident','jyotishResident'],['lifeResident','lifeResident'],['decideResident','decideResident'],['libraryResident','libraryResident'],['coachResident','coachResident'],['settingsResident','settingsResident'],['appsResident','appsResident']]){
    const requested=state[key]||state.selectedResident||$(`#${id}`).value;
    state[key]=state.residents.some(r=>r.id===requested)?requested:(state.residents[0]?.id||null);
    if(state[key])$(`#${id}`).value=state[key];
  }
  renderBaziOthers();
}
function svgElement(name,attributes={}){const el=document.createElementNS('http://www.w3.org/2000/svg',name);for(const [key,value] of Object.entries(attributes))el.setAttribute(key,value);return el;}
function renderNetwork(){
  const svg=$('#networkSvg');svg.replaceChildren();
  const mobile=window.innerWidth<768,width=mobile?400:900,centerX=width/2;
  svg.setAttribute('viewBox',`0 0 ${width} 520`);
  const nodes=state.network.nodes;$('#networkEmpty').hidden=nodes.length>0;
  const positions={};
  nodes.forEach((node,index)=>{
    if(nodes.length===1){positions[node.id]={x:centerX,y:260};return;}
    const angle=-Math.PI/2+index*2*Math.PI/nodes.length;
    const radiusX=mobile?Math.min(130,nodes.length<4?105:130):(nodes.length<4?210:320), radiusY=nodes.length<4?150:190;
    positions[node.id]={x:centerX+Math.cos(angle)*radiusX,y:260+Math.sin(angle)*radiusY};
  });
  for(const edge of state.network.edges){
    const a=positions[edge.source],b=positions[edge.target];
    const line=svgElement('line',{x1:a.x,y1:a.y,x2:b.x,y2:b.y,class:'network-edge'});
    const title=svgElement('title');title.textContent=`Shared gates: ${edge.shared_gates.join(', ')||'none'}; Jaccard overlap ${edge.overlap}`;line.append(title);svg.append(line);
  }
  for(const node of nodes){
    const p=positions[node.id],group=svgElement('g',{class:`network-node${state.selectedResident===node.id?' selected':''}`,transform:`translate(${p.x},${p.y})`,tabindex:'0',role:'button','aria-label':`Inspect ${node.name}`});
    group.append(svgElement('circle',{r:38}));
    const initial=svgElement('text',{y:8,class:'node-initial'});initial.textContent=node.name.slice(0,1).toUpperCase();group.append(initial);
    const label=svgElement('text',{y:62});label.textContent=node.name;group.append(label);
    const inspect=()=>{state.selectedResident=node.id;renderInspector(node.id);renderNetwork();};
    group.addEventListener('click',inspect);group.addEventListener('keydown',event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();inspect();}});
    svg.append(group);
  }
}
function renderInspector(id){
  const resident=state.residents.find(r=>r.id===id);if(!resident)return;
  const coordinates=['Sun','Earth','Moon'].map(planet=>{
    const c=resident.chart.personality[planet];return `<tr><td>${planet}</td><td>${c.gate}.${c.line}.${c.color}.${c.tone}.${c.base}</td><td>${esc(c.zodiac)}</td><td>${c.house}</td></tr>`;
  }).join('');
  const links=state.network.edges.filter(e=>e.source===id||e.target===id).map(e=>{
    const otherId=e.source===id?e.target:e.source;const other=state.network.nodes.find(n=>n.id===otherId);
    const collaborations=Object.entries(e.collaboration_opportunities||{}).flatMap(([name,items])=>items.map(item=>`<li>${esc(name)} → ${esc(item.endeavor_title)}: ${esc(item.matching_skill_terms.join(', '))}</li>`)).join('');
    return `<article class="relationship-row"><h3>${esc(other?.name||'Resident')}</h3><p>Shared gates ${e.shared_gates.join(', ')||'none'}.</p><p>Electromagnetic ${e.electromagnetic_channels.map(c=>c.join('–')).join(', ')||'none'} · new composite ${e.new_composite_channels.map(c=>c.join('–')).join(', ')||'none'}.</p><p>Combined defined centers: ${e.combined_defined_centers.join(', ')||'none'}.</p>${collaborations?`<p><strong>Resident-review collaboration prompts</strong></p><ul>${collaborations}</ul>`:''}<p class="form-note">${esc(e.interpretation_boundary)}</p></article>`;
  }).join('');
  $('#residentInspector').innerHTML=`<p class="index-label">COORDINATE INSPECTOR</p><h2>${esc(resident.name)}</h2><p>${esc(resident.chart.location.resolved)} · ${esc(resident.chart.location.timezone)}</p><table class="coordinate-table"><thead><tr><th>Planet</th><th>Gate.Line.Color.Tone.Base</th><th>Zodiac</th><th>House</th></tr></thead><tbody>${coordinates}</tbody></table>${links||'<p>No network links yet.</p>'}`;
}
function basisText(basis){
  if(basis.coordinate){const c=basis.coordinate;return `${esc(basis.layer)} ${esc(basis.planet)} · gate ${c.gate}.${c.line}.${c.color}.${c.tone}.${c.base}`;}
  return esc(basis.source||'idea-derived');
}
function renderPredictions(){
  const ledger=$('#predictionLedger');
  ledger.innerHTML=state.predictions.length?state.predictions.map(p=>{
    const status=p.outcome?`<span class="status ${p.outcome.status}">${esc(p.outcome.status)}</span>`:'<span class="status">Awaiting observation</span>';
    return `<article class="prediction-row"><div><p class="prediction-statement">${esc(p.statement)}</p><p class="prediction-meta">Recorded ${esc(p.created_at)} · SHA-256 ${esc(p.immutable_hash.slice(0,12))}</p></div><p class="prediction-meta prediction-basis">${basisText(p.basis)}</p><div>${status}${p.outcome?`<p class="prediction-meta">${esc(p.outcome.summary)}</p>`:''}</div></article>`;
  }).join(''):'<div class="empty-inline"><p>No predictions yet. Add a resident or submit an idea.</p></div>';
}
function renderExperiences(){
  const filter=$('#experimentResident').value||'all';
  const predictions=state.predictions.filter(p=>filter==='all'||p.resident_id===filter);
  $('#experienceList').innerHTML=predictions.length?predictions.map(p=>{
    const resident=state.residents.find(r=>r.id===p.resident_id);
    return `<article class="experience-row"><div><p class="index-label">${esc(resident?.name||'Resident')} / ${esc(p.experience.kind)}</p><h3>${esc(p.experience.title)}</h3><p>${esc(p.statement)}</p></div><div class="experience-actions"><button class="play-button" data-play="${esc(p.id)}">${p.outcome?'Run again':'Play experience'}</button>${p.outcome?`<span class="status ${p.outcome.status}">${esc(p.outcome.status)}</span>`:''}</div></article>`;
  }).join(''):'<p>No experiences match this filter.</p>';
  $$('[data-play]').forEach(button=>button.addEventListener('click',()=>startExperience(button.dataset.play)));
}
function renderSearchResult(result){
  const panel=$('#searchResult'),evaluation=result.best_evaluation||{},configuration=result.configuration||{},retrieval=result.retrieval||{};
  const quality=Number.isFinite(evaluation.quality)?evaluation.quality.toFixed(3):'not available';
  const checks=Object.entries(evaluation.checks||{}).map(([name,check])=>`<li><strong>${esc(name.replaceAll('_',' '))}</strong><span>${Number(check.score).toFixed(2)}</span><p>${esc((check.evidence||[]).join(' '))}</p></li>`).join('');
  const saved=Boolean(result.experience&&result.prediction);
  panel.innerHTML=`<p class="index-label">ACTUAL SEARCH RUN / ${esc(result.mode)}</p><h2 id="searchResultTitle">${result.mode==='native'?'Native adaptive search completed':'Local-Qwen adaptive search completed'}</h2><p>${esc(result.provider)}</p><dl class="search-metrics"><div><dt>Executed branches</dt><dd>${esc((result.actions||[]).join(' → ')||'none')}</dd></div><div><dt>Nodes / valid</dt><dd>${esc(result.nodes)} / ${esc(result.valid_solutions)}</dd></div><div><dt>Retrieval</dt><dd>${esc(retrieval.papers||0)} papers · ${esc(retrieval.techniques||0)} techniques</dd></div><div><dt>Data preview</dt><dd>${retrieval.data_analysis_completed?'completed':'not completed'}</dd></div><div><dt>Configuration</dt><dd>${esc(configuration.retriever||'none')} retrieval · ${esc(configuration.analyzer||'none')} analysis</dd></div><div><dt>Exploration</dt><dd>technique ${Math.round(Number(configuration.trick_prob||0)*100)}% · HPO ${Math.round(Number(configuration.hpo_prob||0)*100)}–${Math.round(Number(configuration.max_hpo_prob||0)*100)}%</dd></div><div><dt>Best artifact quality</dt><dd>${quality}</dd></div></dl>${checks?`<details class="search-evaluation" open><summary>Independent evaluation checks</summary><ul>${checks}</ul></details>`:'<p>No valid best-node evaluation was produced.</p>'}<p class="form-note">Qwen contribution: ${esc(result.qwen_contribution)} · Remote inference: ${esc(result.remote_inference)}</p>${saved?'<p class="search-save-state">A valid best artifact was sealed as a prediction and saved as a playable experience. Its target remains hidden until observation.</p><button class="play-button" id="searchPlayButton" type="button">Play the saved search experience</button>':'<p class="search-save-state">No valid best artifact was saved. The run remains inspectable; no prediction or experience was manufactured.</p>'}<p class="form-note">${esc(result.boundary)}</p>`;
  panel.hidden=false;
  if(saved)$('#searchPlayButton').addEventListener('click',()=>startExperience(result.prediction.id));
}
async function refreshCultivation(){
  if(!state.cultivationResident){state.cultivation=null;renderCultivation();return;}
  const residentId=state.cultivationResident;
  const data=await api(`/api/cultivation/${residentId}`);
  if(state.cultivationResident!==residentId)return;
  state.cultivation=data;renderCultivation();
}
function renderCultivation(){
  const data=state.cultivation,hasResident=Boolean(state.cultivationResident);
  $('#cultivationEmpty').hidden=hasResident;$('#cultivationContent').hidden=!data;$('#cultivationRoadmap').hidden=!data;
  if(!data)return;
  const profile=data.profile;
  $('#cultivationEnabled').checked=profile.enabled;$('#cultivationInitialLayer').value=String(profile.initial_layer);
  for(const [id,key] of [['cultivationNorthStar','north_star'],['cultivationQuarterGoal','quarter_goal'],['cultivationCurrentPattern','current_pattern'],['cultivationRiskSignal','risk_signal'],['cultivationSoundingBoard','sounding_board']])$(`#${id}`).value=profile[key]||'';
  const runtime=data.runtime,lastTick=runtime.last_tick?new Date(runtime.last_tick*1000).toLocaleString():'No review tick yet';
  const errors=Object.entries(runtime.errors||{});
  $('#cultivationRuntime').innerHTML=`<div class="runtime-state"><span class="status ${runtime.running?'supported':'contradicted'}">${runtime.running?'Worker running':'Worker stopped'}</span><span class="status ${profile.enabled?'supported':''}">${profile.enabled?'Resident opted in':'Resident opted out'}</span></div><p>Deterministic outcome-driven policy. No model call is claimed for cultivation decisions.</p><p class="prediction-meta">Review interval ${esc(runtime.interval_seconds)}s · last tick ${esc(lastTick)}</p>${errors.length?`<div class="runtime-errors">${errors.map(([id,error])=>`<p>${esc(id)}: ${esc(error)}</p>`).join('')}</div>`:''}`;
  const current=data.current_prediction;
  $('#cultivationCurrent').innerHTML=current?`<p class="index-label">LAYER ${current.basis.layer} · ${esc(current.basis.layer_name)} / DOSE ${current.basis.dose}</p><h3>${esc(current.experience.title)}</h3><p class="prediction-statement">${esc(current.statement)}</p><p class="prediction-meta">Recorded ${esc(current.created_at)} · immutable SHA-256 ${esc(current.immutable_hash.slice(0,12))}</p><p>${esc(current.experience.config.instructions)}</p><button class="play-button" id="playCultivationButton" type="button">Play current practice</button>`:`<p>${profile.enabled?'Run a review to prerecord the next practice. No observation will be created by the system.':'Enable autonomous follow-through and save the profile to prerecord the first practice.'}</p>`;
  if(current)$('#playCultivationButton').addEventListener('click',()=>startExperience(current.id));
  const activeLayer=current?.basis.layer||data.cycles[0]?.layer;
  $('#cultivationLayers').innerHTML=data.layers.map(layer=>`<article class="layer-row${layer.layer===activeLayer?' active':''}"><span class="layer-number">0${layer.layer}</span><div><h3>${esc(layer.name)}</h3><p>${esc(layer.title)}</p></div><span class="status">${layer.layer===activeLayer?'Current':'Available'}</span></article>`).join('');
  const latestDecision=data.cycles.find(cycle=>cycle.decision?.development_plan)?.decision;
  const development=latestDecision?.development_plan;
  $('#cultivationDevelopmentPlan').innerHTML=development?`<h3>${esc(development.objective)}</h3><div class="development-grid"><p><strong>Next accomplishment</strong>${esc(development.next_action)}</p><p><strong>Focus block</strong>${esc(development.focus_block)}</p><p><strong>Skills</strong>${esc(development.skills_to_contribute||'Add skills in MyLife')}</p><p><strong>Support</strong>${esc(development.support)}</p></div><p>${esc(development.observation)}</p><p class="form-note">Resident-chosen planning aid; the service never marks the attempt complete.</p>`:'<p>No development plan has been assembled yet. Add MyLife skills and an endeavor, then run a review.</p>';
  $('#cultivationCycles').innerHTML=data.cycles.length?data.cycles.map(cycle=>{const decision=cycle.decision||{};const provenance=decision.source_provenance;return `<article class="cycle-row"><div class="cycle-meta"><span class="status ${cycle.status==='experience_prerecorded'?'supported':''}">${esc(cycle.status.replaceAll('_',' '))}</span><p class="prediction-meta">${esc(cycle.trigger_source)} · ${esc(cycle.created_at)}</p></div><div><p>${esc(decision.reason||'Review recorded.')}</p><p class="prediction-meta">Layer ${esc(cycle.layer??'—')} · dose ${esc(cycle.dose??'—')}${provenance?` · evidence ${provenance.evidence_verified?'verified':'not verified'} · Cabinet ${esc((provenance.decision_cabinet_knowledge_ids||[]).length)} · Sage ${esc(provenance.sage_coach_skill||'none')}`:''}</p></div></article>`;}).join(''):'<div class="empty-inline"><p>No autonomous decisions yet. Saving an enabled profile starts the first review.</p></div>';
}
function localDateValue(){const now=new Date();now.setMinutes(now.getMinutes()-now.getTimezoneOffset());return now.toISOString().slice(0,10);}
function renderDailyTags(){
  $('#dailyTagList').innerHTML=state.dailyTags.map(tag=>`<button class="tag-button${state.selectedDailyTags.has(tag)?' selected':''}" type="button" data-daily-tag="${esc(tag)}" aria-pressed="${state.selectedDailyTags.has(tag)}">${esc(tag)}</button>`).join('');
  $$('[data-daily-tag]').forEach(button=>button.addEventListener('click',()=>{
    const tag=button.dataset.dailyTag;
    if(state.selectedDailyTags.has(tag))state.selectedDailyTags.delete(tag);else state.selectedDailyTags.add(tag);
    renderDailyTags();
  }));
}
function populateDailyForm(){
  if(!$('#dailyLogDate').value)$('#dailyLogDate').value=localDateValue();
  const log=state.logs.find(item=>item.log_date===$('#dailyLogDate').value);
  $('#resonanceScore').value=String(log?.resonance_score??2);$('#moodScore').value=String(log?.mood_score??2);
  $('#resonanceScoreValue').textContent=`${log?.resonance_score??2} / 4`;$('#moodScoreValue').textContent=`${log?.mood_score??2} / 4`;
  $('#dailyNote').value=log?.note||'';state.selectedDailyTags=new Set(log?.selected_tags||[]);
  $('#dailySaveState').textContent=log?'Saved record · editing':'New record';
  renderDailyTags();
}
function renderDaily(){
  const hasResident=Boolean(state.dailyResident);$('#dailyEmpty').hidden=hasResident;$('#dailyContent').hidden=!hasResident;
  if(!hasResident)return;
  $('#dailyLogCount').textContent=`${state.logs.length} record${state.logs.length===1?'':'s'}`;
  $('#dailyLogHistory').innerHTML=state.logs.length?state.logs.map(log=>`<article class="daily-log-row"><div class="daily-log-top"><div><p class="index-label">${esc(log.log_date)}</p><h3>Resonance ${esc(log.resonance_score)} / 4 · Mood ${esc(log.mood_score)} / 4</h3></div><button class="text-action" type="button" data-log-date="${esc(log.log_date)}">Edit</button></div>${log.note?`<p class="daily-log-note">${esc(log.note)}</p>`:'<p class="daily-log-note muted">No reflection note recorded.</p>'}${log.selected_tags.length?`<div class="log-tag-list">${log.selected_tags.map(tag=>`<span>${esc(tag)}</span>`).join('')}</div>`:''}<p class="prediction-meta">Created ${esc(log.created_at)} · updated ${esc(log.updated_at)}</p></article>`).join(''):'<div class="empty-inline"><p>No check-ins for this resident yet. The first saved record will appear here.</p></div>';
  $$('[data-log-date]').forEach(button=>button.addEventListener('click',()=>{$('#dailyLogDate').value=button.dataset.logDate;populateDailyForm();$('#dailyLogForm').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});}));
  renderDailyTags();
}
async function refreshDaily({syncForm=false}={}){
  if(!state.dailyResident){state.logs=[];renderDaily();return;}
  const residentId=state.dailyResident,data=await api(`/api/logs/${residentId}`);
  if(state.dailyResident!==residentId)return;
  state.logs=data.logs;state.dailyTags=data.tags;renderDaily();if(syncForm)populateDailyForm();
}
function currentDailyResident(){return state.residents.find(resident=>resident.id===state.dailyResident);}
function renderPods(){
  const list=$('#podList');
  if(state.selectedPodId&&!state.pods.some(pod=>pod.id===state.selectedPodId)){state.selectedPodId=null;state.podMessages=[];}
  list.innerHTML=state.pods.length?state.pods.map(pod=>{
    const member=pod.members.some(item=>item.resident_id===state.dailyResident);
    return `<article class="pod-row${pod.id===state.selectedPodId?' selected':''}"><p class="index-label">${esc(pod.resonance_theme)}</p><h3>${esc(pod.name)}</h3><p>${esc(pod.description)}</p>${pod.guidance?`<p class="pod-guidance">${esc(pod.guidance)}</p>`:''}<p class="prediction-meta">${esc(pod.member_count)} member${pod.member_count===1?'':'s'} · ${esc(pod.message_count)} stored message${pod.message_count===1?'':'s'}</p><div class="pod-actions"><button class="text-action" type="button" data-pod-open="${esc(pod.id)}">${pod.id===state.selectedPodId?'Conversation open':'Open conversation'}</button>${member?'<span class="status supported">Joined</span>':`<button class="play-button" type="button" data-pod-join="${esc(pod.id)}">Join as ${esc(currentDailyResident()?.name||'resident')}</button>`}</div></article>`;
  }).join(''):'<div class="empty-inline"><p>No pods exist yet. Create the first real local pod; no sample members or messages will be added.</p></div>';
  $$('[data-pod-open]').forEach(button=>button.addEventListener('click',async()=>{state.selectedPodId=button.dataset.podOpen;renderPods();try{await refreshSelectedPod();}catch(error){toast(error.message);}}));
  $$('[data-pod-join]').forEach(button=>button.addEventListener('click',async()=>{button.disabled=true;try{await post(`/api/pods/${button.dataset.podJoin}/members`,{resident_id:state.dailyResident});state.selectedPodId=button.dataset.podJoin;await refreshPods();toast('Membership stored. You can now send a real local message.');}catch(error){toast(error.message);}finally{button.disabled=false;}}));
  renderPodConversation();
}
function renderPodConversation(){
  const pod=state.pods.find(item=>item.id===state.selectedPodId),panel=$('#podConversation');panel.hidden=!pod;if(!pod)return;
  const member=pod.members.some(item=>item.resident_id===state.dailyResident),resident=currentDailyResident();
  $('#podConversationMeta').innerHTML=`<p class="index-label">LOCAL POD / ACTUAL RECORDS</p><h2 id="podConversationTitle">${esc(pod.name)}</h2><p>${esc(pod.guidance||pod.description)}</p><div class="pod-member-list"><span>Members</span>${pod.members.map(item=>`<span>${esc(item.name)}</span>`).join('')}</div>`;
  $('#podMessages').innerHTML=state.podMessages.length?state.podMessages.map(message=>`<article class="pod-message"><p>${esc(message.message)}</p><p class="prediction-meta">${esc(message.resident_name)} · ${esc(new Date(message.created_at).toLocaleString())}</p></article>`).join(''):'<div class="empty-inline"><p>No messages yet. This pod starts empty.</p></div>';
  $('#podMessageForm').hidden=!member;$('#podJoinPrompt').hidden=member;$('#podMessageResident').textContent=resident?.name||'resident';
}
async function refreshSelectedPod(){
  if(!state.selectedPodId){state.podMessages=[];renderPodConversation();return;}
  const podId=state.selectedPodId,data=await api(`/api/pods/${podId}/messages`);
  if(state.selectedPodId!==podId)return;state.podMessages=data.messages;renderPodConversation();
}
async function refreshPods(){
  const data=await api('/api/pods');state.pods=data.pods;renderPods();await refreshSelectedPod();
}
async function startExperience(predictionId){
  const prediction=state.predictions.find(p=>p.id===predictionId);if(!prediction)return;
  try{
    const session=await post('/api/sessions',{resident_id:prediction.resident_id,experience_id:prediction.experience.id});
    state.play={prediction,session,round:0,startedAt:performance.now(),completed:false};
    $('#playTitle').textContent=prediction.experience.title;
    $('#playPrediction').textContent=prediction.outcome?`Original prediction: ${prediction.statement}`:'Prediction sealed. Your responses will be recorded independently before it is revealed.';
    $('#playResult').hidden=true;$('#choiceButtons').hidden=false;$('#playDialog').showModal();renderRound();
  }catch(error){toast(error.message);}
}
function renderRound(){
  const play=state.play;if(!play)return;const config=play.prediction.experience.config;
  $('#roundLabel').textContent=`Round ${play.round+1} of ${config.rounds}`;
  $('#playPrompt').textContent=config.prompts[play.round]||config.instructions;
  $('#playProgress').style.width=`${play.round/config.rounds*100}%`;
  $('#choiceButtons').innerHTML=config.options.map(option=>`<button class="choice-button" data-choice="${esc(option)}">${esc(option)}</button>`).join('');
  $$('[data-choice]').forEach(button=>button.addEventListener('click',()=>recordChoice(button.dataset.choice)));
}
async function recordChoice(option){
  const play=state.play;if(!play)return;
  $$('[data-choice]').forEach(button=>button.disabled=true);
  const elapsed=Math.round(performance.now()-play.startedAt);
  try{
    await post(`/api/sessions/${play.session.id}/events`,{sequence:play.round,event_type:'choice',payload:{option,round:play.round+1,elapsed_ms:elapsed},client_time:new Date().toISOString()});
    play.round+=1;play.startedAt=performance.now();
    if(play.round<play.prediction.experience.config.rounds){renderRound();return;}
    const outcome=await post(`/api/sessions/${play.session.id}/complete`,{});play.completed=true;
    $('#choiceButtons').hidden=true;$('#playPrompt').textContent='Session complete. The observation is now attached to the original prediction.';
    $('#roundLabel').textContent='Observed result';$('#playProgress').style.width='100%';
    const cultivationNext=play.prediction.basis.source==='mylife-autonomous-cultivation';
    const result=$('#playResult');result.hidden=false;result.innerHTML=`<h3>${esc(outcome.status)}</h3><p>${esc(outcome.summary)}</p><div class="result-actions"><button class="text-action" id="resultLedgerButton">Open prediction ledger</button>${cultivationNext?'<button class="text-action" id="resultCultivationButton">See autonomous next step</button>':''}</div>`;
    $('#resultLedgerButton').addEventListener('click',()=>{$('#playDialog').close();switchView('ideas');});
    if(cultivationNext)$('#resultCultivationButton').addEventListener('click',()=>{$('#playDialog').close();switchView('cultivation');});
    await refresh();
  }catch(error){toast(error.message);$$('[data-choice]').forEach(button=>button.disabled=false);}
}
async function refreshHumanDesign(){
  nativeReportSequence+=1;
  if(!state.chartResident){state.humanDesign=null;renderHumanDesign();return;}
  const id=state.chartResident,data=await api(`/api/human-design/${id}`);if(state.chartResident!==id)return;
  state.humanDesign=data;renderHumanDesign();
}
function renderHumanDesign(){
  const data=state.humanDesign,empty=!data;
  $('#humanDesignContent').hidden=empty;$('#compareChartsButton').disabled=empty||state.residents.length<2;$('#calculateTransitButton').disabled=empty;
  $('#nativeHumanDesign').hidden=empty;$('#nativeReportButton').disabled=empty;$('#nativeReportButton').textContent='Read this report';$('#uncertaintyButton').disabled=empty;$('#nativeConsultButton').disabled=empty;
  $('#hdReadingButton').disabled=empty;
  if(empty){$('#perspectiveViews').innerHTML='';$('#canonicalAddresses').innerHTML='';$('#addressBoundary').textContent='';$('#chartSummary').innerHTML='';$('#bodygraph').innerHTML='<div class="empty-inline"><p>Add a resident to calculate a BodyGraph.</p></div>';$('#hdReading').textContent='Add a resident to receive a complete English structural reading.';return;}
  $('#hdReading').textContent=data.english_context;
  $('#hdReadingMeta').textContent='Native Human Design LLM supplies these facts. Stellar Proximology remains separate below. Local Qwen may narrate the native facts but never calculates them.';
  const s=data.structure,stellar=data.stellar_structure;
  $('#chartSummary').innerHTML=[['Type',s.type],['Authority',s.authority],['Profile',s.profile],['Definition',s.definition],['Defined centers',s.defined_centers.length],['Defined channels',s.channels.length]].map(([k,v])=>`<div><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join('');
  $('#chartCalculationBoundary').textContent=data.calculation_boundary.known_difference+' '+data.calculation_boundary.zodiac;
  if(data.native){
    $('#bodygraph').innerHTML=`${data.native.bodygraph_svg}<p class="form-note">Repository-native BodyGraph: black indicates personality, red indicates design, and gradients indicate both. Full English reports appear below.</p>`;
  }else{
    const positions=Object.fromEntries(data.bodygraph.centers.map(c=>[c.name,c]));
    const shapes={Head:'250,12 294,68 206,68',Ajna:'250,82 294,142 206,142',Throat:'206,172 294,172 294,232 206,232',G:'250,254 300,294 250,334 200,294',Heart:'316,332 372,332 344,384',Sacral:'206,390 294,390 294,462 206,462',Spleen:'70,332 154,356 70,384','Solar Plexus':'430,416 346,446 430,474',Root:'206,494 294,494 294,554 206,554'};
    const lines=data.bodygraph.channels.map(c=>{const a=positions[c.centers[0]],b=positions[c.centers[1]];return `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" class="body-channel${c.defined?' defined':''}"><title>Gates ${c.gates.join('–')} · ${c.defined?'defined':'open'}</title></line>`;}).join('');
    const centers=data.bodygraph.centers.map(c=>`<g class="body-center${c.defined?' defined':''}" tabindex="0" role="img" aria-label="${esc(c.name)}: ${c.defined?'defined':'undefined'}; active gates ${c.active_gates.join(', ')||'none'}"><polygon points="${shapes[c.name]}"/><text x="${c.x}" y="${c.y+5}">${esc(c.name)}</text><title>${esc(c.name)} · active gates ${c.active_gates.join(', ')||'none'}</title></g>`).join('');
    $('#bodygraph').innerHTML=`<svg viewBox="0 0 500 570" role="img" aria-label="BodyGraph with ${s.channels.length} defined channels"><g>${lines}</g><g>${centers}</g></svg><p class="form-note">Solid channels are defined; open channels remain visible. Select a center for its active gates.</p>`;
  }
  $('#activationTable').innerHTML=`<table class="data-table"><thead><tr><th>Layer / planet</th><th>Gate</th><th>Line</th><th>Color</th><th>Tone</th><th>Base</th><th>Zodiac / house</th></tr></thead><tbody>${stellar.activations.map(a=>`<tr><td>${esc(a.layer)} ${esc(a.planet)}</td><td>${a.gate}</td><td>${a.line}</td><td>${a.color}</td><td>${a.tone}</td><td>${a.base}</td><td>${esc(a.zodiac)} · ${a.house}</td></tr>`).join('')}</tbody></table>`;
  const perspectives=data.chart.proportion_of_perspective||{};
  $('#perspectiveViews').innerHTML=Object.entries(perspectives).map(([name,view])=>`<article><p class="index-label">${esc(view.question)}</p><h3>${esc(name)}</h3><p>${esc(view.role)}</p><p class="form-note">${esc(view.coordinate_scope)} · ${esc(view.implementation)}</p></article>`).join('');
  $('#addressBoundary').textContent=data.chart.address_contract?.boundary||'All fields remain individually addressable.';
  $('#canonicalAddresses').innerHTML=`<table class="data-table canonical-table"><thead><tr>${['Dimension','Planet','Zodiac','Gate','Line','Color','Tone','Base','Degree','Minute','Second','Arc-second','House'].map(label=>`<th>${label}</th>`).join('')}</tr></thead><tbody>${stellar.activations.map(a=>{const address=a.stellar_address;return `<tr>${['dimension','planet','zodiac','gate','line','color','tone','base','degree','minute','second','arc_second','house'].map(field=>`<td>${esc(address[field])}</td>`).join('')}</tr>`;}).join('')}</tbody></table>`;
  if(data.native){
    const p=data.native.provenance;$('#nativeHdProvenance').textContent=`Human Design LLM ${p.version} · ${p.commit.slice(0,12)} · MIT · native ${p.calculation_engine.name} calculation. English active reading layer; local Qwen consultation only.`;
    $('#nativeReportType').value=data.native.overview.map_type;
    renderNativeReport(data.native.overview);
    refreshNativeConsultations().catch(()=>{});
  }
}
function renderNativeReport(report){
  $('#nativeReport').innerHTML=`<article class="native-report-head"><p class="index-label">NATIVE MAP / ${esc(report.native_trace.native_map_type)}</p><h2>${esc(report.title)}</h2><p>${esc(report.description)}</p></article>${report.sections.map(section=>`<section class="native-reading-section"><h3>${esc(section.title)}</h3><p>${esc(section.summary)}</p><ul>${(section.bullets||[]).map(item=>`<li>${esc(item)}</li>`).join('')}</ul>${section.native_rule_id?`<p class="form-note">Native rule: ${esc(section.native_rule_id)}</p>`:''}</section>`).join('')}<details class="native-trace"><summary>Native execution trace</summary><p>Whole-chart sections: ${esc(report.native_whole_chart_section_keys.join(', '))}</p><p>Selected map sections: ${esc(report.native_trace.native_section_keys.join(', ')||'none')}</p><p>Selected rules: ${esc(report.native_trace.native_rule_ids.join(', ')||'none')}</p><p>${report.native_trace.native_knowledge_atom_count} native knowledge atoms · ${report.native_trace.native_sources.length} source cards</p><p>${esc(report.native_trace.reading_boundary)}</p></details>`;
}
async function loadNativeReport(){
  if(!state.chartResident)return;
  const request=++nativeReportSequence,residentId=state.chartResident,mapType=$('#nativeReportType').value;
  const button=$('#nativeReportButton');button.disabled=true;button.textContent='Calculating native report…';
  try{
    const report=await post(`/api/human-design/${residentId}/native-report`,{map_type:mapType,depth:'deep'});
    // A slower prior map or resident response must never replace the latest choice.
    if(request!==nativeReportSequence||state.chartResident!==residentId||$('#nativeReportType').value!==mapType)return;
    renderNativeReport(report);toast(`${report.title} calculated by Human Design LLM.`);
  }catch(error){if(request===nativeReportSequence)toast(error.message);}
  finally{if(request===nativeReportSequence){button.disabled=false;button.textContent='Read this report';}}
}
async function sampleNativeUncertainty(){
  if(!state.chartResident)return;const button=$('#uncertaintyButton');button.disabled=true;button.textContent='Sampling native charts…';
  try{const result=await post(`/api/human-design/${state.chartResident}/uncertainty`,{minutes_before:Number($('#uncertaintyBefore').value),minutes_after:Number($('#uncertaintyAfter').value),interval_minutes:Number($('#uncertaintyInterval').value)});$('#uncertaintyResult').innerHTML=`<h3>${result.sample_count} calculated samples</h3><p>${esc(result.range_start_local)} → ${esc(result.range_end_local)}</p><p><strong>Variable fields:</strong> ${esc(result.summary_facets.filter(f=>!f.stable).map(f=>`${f.key}: ${f.values.join(' / ')}`).join('; ')||'none in this range')}</p><p><strong>Variable centers:</strong> ${esc(result.variable_centers.join(', ')||'none')}<br><strong>Variable channels:</strong> ${esc(result.variable_channels.join(', ')||'none')}<br><strong>Variable gates:</strong> ${esc(result.variable_gates.join(', ')||'none')}</p><details><summary>Every calculated sample</summary>${result.samples.map(s=>`<article class="record-row"><div><h4>${esc(s.local)}</h4><p>${esc(s.type)} · ${esc(s.authority)} · ${esc(s.profile)} · ${esc(s.definition)}</p></div></article>`).join('')}</details><p class="form-note">${esc(result.boundary)}</p>`;toast('Native birth-time range sampled.');}catch(error){toast(error.message);}finally{button.disabled=false;button.textContent='Sample this birth-time range';}
}
async function askNativeConsult(){
  if(!state.chartResident)return;const question=$('#nativeConsultQuestion').value.trim();if(question.length<3){toast('Write a question first.');return;}const button=$('#nativeConsultButton');button.disabled=true;button.textContent='Local Qwen is thinking…';$('#nativeConsultResult').innerHTML='<p>Using native chart grounding and the enabled local model. No remote consultation is being called.</p>';
  try{const history=await api(`/api/human-design/${state.chartResident}/consultations`);const prior=history.consultations.slice(0,6).reverse().flatMap(r=>[{role:'user',content:r.question},{role:'assistant',content:r.answer}]);const result=await post(`/api/human-design/${state.chartResident}/consult`,{question,focus:$('#nativeConsultFocus').value,history:prior});if(result.status==='local-model-unavailable')throw new Error(result.message);$('#nativeConsultResult').innerHTML=`<article><p class="index-label">LOCAL QWEN / NATIVE HUMAN DESIGN GROUNDING</p><p>${esc(result.text)}</p><p class="form-note">${esc(result.model)} · ${esc(result.privacy)}</p></article>`;$('#nativeConsultQuestion').value='';await refreshNativeConsultations();toast('Local consultation stored in Evidence Memory continuity.');}catch(error){$('#nativeConsultResult').innerHTML=`<p class="error-text">${esc(error.message)}</p>`;}finally{button.disabled=false;button.textContent='Ask local Qwen with native chart grounding';}
}
async function refreshNativeConsultations(){
  if(!state.chartResident)return;const result=await api(`/api/human-design/${state.chartResident}/consultations`);$('#nativeConsultHistory').innerHTML=result.consultations.length?`<h3>Saved consultation continuity</h3>${result.consultations.map(r=>`<details><summary>${esc(r.question)}</summary><p>${esc(r.answer)}</p><p class="form-note">${esc(r.model)} · ${esc(r.created_at)}</p></details>`).join('')}`:'';
}
async function compareCharts(){
  if(!state.chartResident)return;const other=$('#relationshipOther').value;if(!other||other===state.chartResident){toast('Choose a different resident for the comparison.');return;}
  const result=await post(`/api/human-design/${state.chartResident}/relationship`,{other_resident_id:other});
  $('#relationshipResult').innerHTML=`<h3>${esc(result.left_resident.name)} × ${esc(result.right_resident.name)}</h3><p>${result.shared_gates.length} shared gates · ${result.electromagnetic_channels.length} electromagnetic channels · ${result.new_composite_channels.length} newly completed composite channels.</p><p>Shared: ${result.shared_gates.join(', ')||'none'}<br>Electromagnetic: ${result.electromagnetic_channels.map(c=>c.join('–')).join(', ')||'none'}<br>Composite: ${result.new_composite_channels.map(c=>c.join('–')).join(', ')||'none'}<br>Combined defined centers: ${result.combined_defined_centers.join(', ')||'none'}</p><p class="form-note">${esc(result.interpretation_boundary)}</p>${result.native?`<section class="native-relationship"><p class="index-label">HUMAN DESIGN LLM / NATIVE RELATIONSHIP READER</p>${result.native.sections.map(s=>`<article><h3>${esc(s.title)}</h3><p>${esc(s.summary)}</p><ul>${s.bullets.map(b=>`<li>${esc(b)}</li>`).join('')}</ul></article>`).join('')}</section>`:''}`;
}
async function calculateTransit(){
  const value=$('#transitDatetime').value,result=await post(`/api/human-design/${state.chartResident}/transit`,{local_datetime:value||null});
  $('#transitResult').innerHTML=`<h3>${esc(new Date(result.local_datetime).toLocaleString())}</h3><p>${result.activations.length} timed activations · ${result.temporarily_completed_channels.length} temporarily completed channels.</p><p>${result.temporarily_completed_channels.map(c=>c.join('–')).join(', ')||'No additional completed channels.'}</p><p class="form-note">${esc(result.interpretation_boundary)}</p>${result.native?`<section class="native-timing"><p class="index-label">HUMAN DESIGN LLM / NATIVE TIMING READER</p><ul>${result.native.quick_facts.map(f=>`<li>${esc(f)}</li>`).join('')}</ul>${result.native.sections.map(s=>`<article><h3>${esc(s.title)}</h3><p>${esc(s.summary)}</p><ul>${s.bullets.map(b=>`<li>${esc(b)}</li>`).join('')}</ul></article>`).join('')}</section>`:''}`;
}
async function refreshJyotish(){
  if(!state.jyotishResident){state.jyotish=null;renderJyotish();return;}const id=state.jyotishResident,data=await api(`/api/jyotish/${id}`);if(state.jyotishResident!==id)return;state.jyotish=data;renderJyotish();
}
function renderJyotish(){
  const j=state.jyotish;$('#jyotishReadingButton').disabled=!j;if(!j){$('#jyotishSummary').innerHTML='';$('#jyotishPositions').innerHTML='';$('#jyotishHouses').innerHTML='';$('#dashaTimeline').innerHTML='';$('#jyotishReading').textContent='Add a resident to receive a complete English Jyotish reading.';return;}
  $('#jyotishReading').textContent=j.english_context;
  $('#jyotishReadingMeta').textContent='Complete deterministic English context. Use the button for an actual local-Qwen narrative when weights are enabled.';
  $('#jyotishSummary').innerHTML=[['Ascendant',`${j.ascendant.sign} ${j.ascendant.degree.toFixed(3)}°`],['Moon',`${j.positions.Moon.sign} · ${j.positions.Moon.nakshatra}`],['Ayanamsha',`${j.calculation.ayanamsha_degrees.toFixed(5)}°`],['Current mahadasha',j.current_mahadasha?.lord||'Outside generated sequence']].map(([k,v])=>`<div><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join('');
  $('#jyotishPositions').innerHTML=`<table class="data-table"><thead><tr><th>Graha</th><th>Sidereal sign</th><th>Nakshatra / pada</th><th>House</th><th>Navamsha</th></tr></thead><tbody>${Object.values(j.positions).map(p=>`<tr><td>${esc(p.name)}${p.retrograde?' ℞':''}</td><td>${esc(p.sign)} ${p.degree.toFixed(3)}°</td><td>${esc(p.nakshatra)} · ${p.pada}</td><td>${p.house}</td><td>${esc(p.navamsha.sign)}</td></tr>`).join('')}</tbody></table>`;
  $('#jyotishHouses').innerHTML=j.houses.map(h=>`<article><span>${String(h.house).padStart(2,'0')}</span><div><h3>${esc(h.sign)}</h3><p>${esc(h.domain)}</p><p>${esc(h.grahas.join(', ')||'No listed grahas')}</p></div></article>`).join('');
  $('#dashaTimeline').innerHTML=j.vimshottari.map(d=>`<article class="${j.current_mahadasha===d?'current':''}"><h3>${esc(d.lord)}</h3><p>${esc(new Date(d.start).toLocaleDateString())} — ${esc(new Date(d.end).toLocaleDateString())}</p><span>${d.full_years} year full period${d.initial_balance?' · initial balance':''}</span></article>`).join('');
}
async function generateReading(focus){
  const human=focus==='human-design',residentId=human?state.chartResident:state.jyotishResident;if(!residentId)return;
  const button=human?$('#hdReadingButton'):$('#jyotishReadingButton'),output=human?$('#hdReading'):$('#jyotishReading'),meta=human?$('#hdReadingMeta'):$('#jyotishReadingMeta');
  button.disabled=true;button.textContent='Generating English reading…';meta.textContent='Contacting the local reader. The complete structured reading remains visible.';
  try{const result=await post(`/api/readings/${residentId}`,{focus});output.textContent=result.text;meta.textContent=`${result.provider} · ${result.notice}`;toast(result.mode==='local-qwen-english'?'Local Qwen narrative generated in English.':'Complete structured English reading refreshed.');}
  catch(error){toast(error.message);}
  finally{button.disabled=false;button.textContent='Generate English narrative with local Qwen';}
}
async function refreshLife(){
  state.assistance=null;$('#assistanceResult').replaceChildren();
  if(!state.lifeResident){state.life=null;renderLife();return;}const id=state.lifeResident;state.lifeProfileResident=id;const data=await api(`/api/mylife/${id}`);if(state.lifeResident!==id)return;state.life=data;
  if(!state.mylifeTemplates){state.mylifeTemplates=(await api('/api/mylife/templates')).templates;}renderLife();
}
function profileText(value){return Array.isArray(value)?value.join(', '):value||'';}
function renderLife(){
  const data=state.life||{profile:{},endeavors:[]},p=data.profile;
  if(!state.lifeDirty||state.lifeProfileResident!==state.lifeResident){
    for(const [id,key] of [['lifeCurrentState','current_state'],['lifeDream','dream'],['lifeChallenge','challenge'],['lifePhilosophy','philosophy'],['lifeIdentity','identity'],['lifeStrengths','skills'],['lifeNeeds','needs'],['lifeAvailability','availability'],['lifeCareer','career'],['lifeBurnout','burnout'],['lifeRelationships','relationships'],['lifeInvestment','investment_principles'],['lifeQuarter','quarter_goals'],['lifeRoadmap','roadmap']])$(`#${id}`).value=profileText(p[key]);
    state.lifeProfileResident=state.lifeResident;state.lifeDirty=false;
  }
  $('#endeavorCount').textContent=`${data.endeavors.length} records`;
  $('#endeavorList').innerHTML=data.endeavors.length?data.endeavors.map(e=>`<article class="record-row"><div><p class="index-label">${esc(e.domain)} / ${esc(e.status)}</p><h3>${esc(e.title)}</h3><p>${esc(e.purpose)}</p><p><strong>Next:</strong> ${esc(e.next_action||'Not set')}<br><strong>Milestone:</strong> ${esc(e.milestone||'Not set')}<br><strong>Review:</strong> ${esc(e.review_date||'Not set')}</p></div><div class="record-actions"><label for="status-${e.id}">Status</label><select id="status-${e.id}" data-endeavor-status="${e.id}">${['exploring','active','paused','complete'].map(s=>`<option ${s===e.status?'selected':''}>${s}</option>`).join('')}</select><button class="text-action" data-endeavor-save="${e.id}" type="button">Save status</button><button class="text-action" data-draft-computer="${esc(e.id)}" type="button">Draft in Computer</button></div></article>`).join(''):'<div class="empty-inline"><p>No endeavors yet. Create a real project, career direction, learning path, relationship intention, or contribution.</p></div>';
  $$('[data-draft-computer]').forEach(button=>button.addEventListener('click',()=>{
    const entry=data.endeavors.find(item=>String(item.id)===button.dataset.draftComputer);
    if(!entry)return;
    const goal=[entry.purpose,entry.next_action,entry.milestone].filter(Boolean).join('\n');
    try{
      sessionStorage.setItem('automind-computer-draft-v1',JSON.stringify({name:String(entry.title).slice(0,100),goal:String(goal||entry.title).slice(0,4000)}));
      location.assign('/computer/#/projects');
    }catch(error){toast('Could not prepare this project draft.');}
  }));

  $$('[data-endeavor-save]').forEach(button=>button.addEventListener('click',async()=>{const id=button.dataset.endeavorSave,status=$(`[data-endeavor-status="${id}"]`).value;try{await api(`/api/endeavors/${id}`,{method:'PATCH',body:JSON.stringify({status})});await refreshLife();toast('Endeavor status saved.');}catch(error){toast(error.message);}}));
  $('#mylifeTemplates').innerHTML=(state.mylifeTemplates||[]).map(t=>`<details><summary>${esc(t.name.replaceAll('_',' '))}</summary><p class="index-label">ACTIVE ENGLISH READER</p><p class="english-guide">${esc(t.english_guide)}</p><p class="form-note">${esc(t.reader_boundary)}</p>${t.text?`<details class="original-source"><summary>Original English source text (preserved)</summary><pre>${esc(t.text)}</pre></details>`:'<p class="form-note">The pristine non-English original remains in the bundled source snapshot and is not inserted into this English interface.</p>'}</details>`).join('');
}
async function buildAssistance(){
  if(!state.lifeResident){openResidentForm();return;}
  const button=$('#buildAssistanceButton');button.disabled=true;button.textContent='Assembling verified context…';
  try{state.assistance=await api(`/api/assistance/${state.lifeResident}`);renderAssistance();toast('Practical assistance assembled from resident records and exact evidence.');}
  catch(error){toast(error.message);}finally{button.disabled=false;button.textContent='Build practical assistance';}
}
function renderAssistance(){
  const data=state.assistance;if(!data)return;const plan=data.plan,brief=data.automind_brief,evidence=data.evidence_memory;
  $('#assistanceResult').innerHTML=`<article><p class="index-label">NATIVE PLANNING AID / NOT AN OBSERVATION</p><h3>${esc(plan.objective)}</h3><div class="development-grid"><p><strong>Next accomplishment</strong>${esc(plan.next_accomplishment)}</p><p><strong>Focus block</strong>${esc(plan.focus_block)}</p><p><strong>Skills</strong>${esc(plan.resident_resources.skills||'Not yet recorded')}</p><p><strong>Support</strong>${esc(plan.resident_resources.support)}</p></div><p><strong>Constraints:</strong> ${esc(plan.constraints_to_design_around.join('; ')||'None recorded')}</p><p>${esc(plan.resident_authority)}</p></article><article><h3>AutoMind solution-development brief</h3><p>${esc(brief.deliverable)}</p><ul>${brief.evaluation_requirements.map(item=>`<li>${esc(item)}</li>`).join('')}</ul><p class="form-note">${esc(brief.boundaries.join(' '))}</p></article><article><h3>Evidence Memory · ${evidence.evidence.length} exact records</h3>${evidence.evidence.length?evidence.evidence.map(item=>`<blockquote>${esc(item.quote||item.text)}</blockquote>`).join(''):'<p>No matching resident or library evidence yet.</p>'}<p class="form-note">Verified ${evidence.verified?'exact quote continuity':'not fully'}; exact continuity does not prove objective truth.</p></article><p class="form-note">${esc(data.implementation)} ${esc(data.provenance_boundary)}</p>`;
}
async function refreshDecisions(){const data=await api('/api/decisions');state.decisions=data;renderDecisions();}
function renderDecisions(){
  $('#advisorList').innerHTML=state.decisions.advisors.map((a,i)=>`<label><input type="checkbox" value="${esc(a.id)}" ${['analyst','munger','jung'].includes(a.id)?'checked':''}><span><strong>${esc(a.name)}</strong>${esc(a.core_insight)}</span></label>`).join('');
  $('#decisionJournal').innerHTML=state.decisions.decisions.length?state.decisions.decisions.map(d=>`<article class="record-row"><div><p class="index-label">${esc(d.status)}</p><h3>${esc(d.title)}</h3><p>${esc(d.context)}</p></div><form class="decision-review" data-decision-review="${d.id}"><label>Observed outcome<textarea name="outcome" rows="2" required>${esc(d.review_outcome||'')}</textarea></label><button class="text-action" type="submit">Save outcome review</button></form></article>`).join(''):'<div class="empty-inline"><p>No deliberations yet.</p></div>';
  $$('[data-decision-review]').forEach(form=>form.addEventListener('submit',async event=>{event.preventDefault();try{await post(`/api/decisions/${form.dataset.decisionReview}/review`,{outcome:new FormData(form).get('outcome')});await refreshDecisions();toast('Decision outcome recorded without rewriting the original deliberation.');}catch(error){toast(error.message);}}));
}
function renderDeliberation(result){
  const s=result.session,m=result.decision_map;
  $('#deliberationResult').innerHTML=`<section class="reader-panel"><p class="index-label">ENGLISH DECISION CONTEXT</p><p>${esc(result.english_context)}</p></section><p class="form-note">${esc(result.notice)}</p><div class="subsection-heading"><h2>Council record</h2><span>${esc(s.provider)}</span></div><div class="council-turns">${s.turns.map(t=>`<article><p class="index-label">${esc(t.lineage)}</p><h3>${esc(t.advisor_name)}</h3><p>${esc(t.content)}</p><span class="status">${esc(t.provider)}</span></article>`).join('')}</div><div class="synthesis"><h2>Five-layer synthesis</h2>${[['Facts and basis',s.synthesis.facts_basis],['Competing models',s.synthesis.multi_model],['Wider perspective',s.synthesis.dao_view],['Resident reflection',s.synthesis.founder_reflection],['Decision and next step',s.synthesis.decision_and_next]].map(([k,v])=>`<section><h3>${k}</h3><p>${esc(v)}</p></section>`).join('')}</div><div class="subsection-heading"><h2>Decision map</h2><span>${esc(m.decision_type)}</span></div><div class="option-map">${m.options.map(o=>`<article><h3>${esc(o.name)}</h3><p><strong>Gains:</strong> ${esc(o.gains.join('; '))}</p><p><strong>Costs:</strong> ${esc(o.direct_costs.join('; '))}</p><p><strong>Second-order:</strong> ${esc(o.second_order_effects.join('; '))}</p><p><strong>Reversibility:</strong> ${esc(o.reversibility)}</p></article>`).join('')}</div><div class="evolution-paths">${m.evolution_paths.map(p=>`<article><h3>${esc(p.name)}</h3><p>${esc(p.trigger)}</p><p>${esc(p.near_term)} → ${esc(p.medium_term)}</p><p><strong>Signals:</strong> ${esc(p.leading_signals.join('; '))}</p></article>`).join('')}</div>`;
}
async function refreshLibrary(){if(!state.libraryResident){state.documents=[];renderDocuments();return;}const id=state.libraryResident,data=await api(`/api/knowledge/${id}`);if(state.libraryResident!==id)return;state.documents=data.documents;renderDocuments();}
function renderDocuments(){
  $('#documentCount').textContent=`${state.documents.length} documents`;
  $('#documentList').innerHTML=state.documents.length?state.documents.map(d=>`<article class="record-row"><div><p class="index-label">${esc(d.media_type)} / ${d.chunk_count} chunks</p><h3>${esc(d.title)}</h3><p>${esc(d.extraction.summary||'No automatic summary available.')}</p><p class="prediction-meta">SHA-256 ${esc(d.sha256)} · ${esc(d.created_at)}</p><div class="keyword-list">${d.extraction.keywords.slice(0,8).map(k=>`<span>${esc(k.term)} ${k.count}</span>`).join('')}</div></div></article>`).join(''):'<div class="empty-inline"><p>No sources ingested for this resident.</p></div>';
}
async function refreshCoach(){
  if(!state.coachWorkflows.length)state.coachWorkflows=(await api('/api/coach')).workflows;
  if(!state.coachSkill&&state.coachWorkflows.length)state.coachSkill=state.coachWorkflows[0].skill;
  if(state.coachResident){const id=state.coachResident,data=await api(`/api/coach/${id}/sessions`);if(state.coachResident===id)state.coachSessions=data.sessions;}else state.coachSessions=[];
  renderCoach();
}
function renderCoach(){
  $('#coachWorkflowList').innerHTML=state.coachWorkflows.map(w=>`<button type="button" class="${w.skill===state.coachSkill?'active':''}" data-coach-skill="${w.skill}">${w.skill}<span>${w.characters.toLocaleString()} characters</span></button>`).join('');
  $$('[data-coach-skill]').forEach(button=>button.addEventListener('click',()=>{state.coachSkill=button.dataset.coachSkill;renderCoach();}));
  const workflow=state.coachWorkflows.find(w=>w.skill===state.coachSkill);$('#coachWorkflow').innerHTML=workflow?`<p class="index-label">ACTIVE ENGLISH READER</p><p class="english-guide">${esc(workflow.english_guide)}</p><p class="form-note">${esc(workflow.reader_boundary)}</p>${workflow.text?`<details class="original-source"><summary>Complete original English workflow</summary><p class="index-label">COMPLETE SOURCE WORKFLOW / ${workflow.characters} CHARACTERS</p><pre>${esc(workflow.text)}</pre></details>`:'<p class="form-note">The pristine non-English original remains in the bundled source snapshot and is not inserted into this English interface.</p>'}`:'';
  $('#coachSessions').innerHTML=state.coachSessions.length?state.coachSessions.map(s=>`<article class="record-row"><div><p class="index-label">${esc(s.skill)} / ${esc(s.created_at)}</p><p>${esc(s.answers.context)}</p><p>${esc(s.answers.response||'')}</p></div></article>`).join(''):'<div class="empty-inline"><p>No coaching sessions saved.</p></div>';
}
async function refreshStellar(){state.stellar=await api('/api/stellar/status');renderStellar();}
function renderStellar(){
  const data=state.stellar;if(!data)return;
  $('#stellarSource').textContent=`${data.source.integration}. ${data.source.execution_boundary} ${data.research_boundary}`;
  $('#stellarExperimentCount').textContent=`${data.experiments.length} experiment${data.experiments.length===1?'':'s'}`;
  $('#stellarFindingExperiment').innerHTML='<option value="">No linked experiment</option>'+data.experiments.map(item=>`<option value="${item.id}">${esc(item.title)}</option>`).join('');
  $('#stellarExperimentList').innerHTML=data.experiments.length?data.experiments.map(item=>{
    const observations=data.observations.filter(observation=>observation.experiment_id===item.id);
    return `<article class="record-row"><div><p class="index-label">${esc(item.program)} / ${esc(item.status)}</p><h3>${esc(item.title)}</h3><p>${esc(item.question)}</p><p><strong>Hypothesis:</strong> ${esc(item.hypothesis||'Not recorded')}</p><p class="prediction-meta">${esc(item.slug)} · ${esc(item.created_at)}</p>${observations.length?`<ul class="observation-list">${observations.map(observation=>`<li>${esc(observation.observation)}<br><span class="prediction-meta">${esc(observation.source)} · ${esc(observation.created_at)}</span></li>`).join('')}</ul>`:'<p class="form-note">No observations recorded for this experiment.</p>'}<form class="observation-form" data-stellar-observation="${item.id}"><label>Add an independent observation<textarea name="observation" rows="3" required maxlength="12000" placeholder="What was actually observed, and how?"></textarea></label><button class="text-action" type="submit">Store observation</button></form></div></article>`;
  }).join(''):'<div class="empty-inline"><p>No Stellar experiments yet. Register a real research question above.</p></div>';
  $$('[data-stellar-observation]').forEach(form=>form.addEventListener('submit',async event=>{event.preventDefault();if(!state.settingsResident){openResidentForm();return;}try{await post(`/api/stellar/experiments/${form.dataset.stellarObservation}/observations`,{resident_id:state.settingsResident,observation:new FormData(form).get('observation')});await refreshStellar();toast('Independent Stellar observation stored.');}catch(error){toast(error.message);}}));
  $('#stellarFindingList').innerHTML=data.findings.length?data.findings.map(item=>`<article class="record-row"><div><p class="index-label evidence-state">${esc(item.evidence_state)}${item.public?' / REVIEWED FOR PUBLIC EXPORT':''}</p><h3>${esc(item.title)}</h3><p>${esc(item.summary)}</p><p class="prediction-meta">${esc(item.experiment_title||'Unlinked finding')} · ${esc(item.created_at)}</p></div></article>`).join(''):'<div class="empty-inline"><p>No findings yet. A hypothesis or observation is not automatically promoted to a finding.</p></div>';
  $('#stellarSystemList').innerHTML=Object.values(data.systems).map(item=>`<article class="resource-row"><h3>${esc(item.id)}</h3><p>${esc(item.role)}</p><p class="prediction-meta">${esc(item.kind)} · ${esc(item.status)} · actions: ${esc((item.actions||[]).join(', '))}</p></article>`).join('');
}
async function refreshSettingsApps(){if(state.settingsResident)await Promise.all([refreshSettings(),refreshExtensions()]);else{state.extensions=[];state.assessments=[];renderExtensions();renderAssessmentHistory();}}
async function refreshSettings(){
  if(!state.settingsResident)return;
  const id=state.settingsResident,request=++settingsSequence,extensionRequest=++extensionsSequence;
  const [settings,extensions,assessments]=await Promise.all([api(`/api/settings/${id}`),api(`/api/extensions/${id}`),api(`/api/assessments/${id}`)]);
  if(state.settingsResident!==id||request!==settingsSequence)return;
  state.settings=settings;state.assessments=assessments.assessments;
  // Settings and Apps share this collection. Only the newest extension response
  // from either workflow may write it, or a pre-toggle list can restore "off".
  if(extensionRequest===extensionsSequence){state.extensions=extensions.extensions;renderExtensions();}
  $('#assessmentEnabled').checked=settings.assessment_enabled;$('#assessmentTime').value=settings.assessment_time;renderAssessmentAppOptions();renderAssessmentHistory();await checkAssessmentDue();
}
async function refreshExtensions(){
  if(!state.appsResident){extensionsSequence+=1;state.extensions=[];renderExtensions();return;}
  const id=state.appsResident,request=++extensionsSequence,data=await api(`/api/extensions/${id}`);
  if(state.appsResident!==id||request!==extensionsSequence)return;
  state.extensions=data.extensions;renderExtensions();renderAssessmentAppOptions();
}
function renderAssessmentAppOptions(){const select=$('#assessmentApp'),previous=state.settings?.assessment_app_id||select.value;select.innerHTML=state.extensions.map(item=>`<option value="${esc(item.id)}" ${item.enabled?'':'disabled'}>${esc(item.name)} · ${esc(item.kind)}${item.enabled?'':' · off'}</option>`).join('');if(state.extensions.some(item=>item.id===previous))select.value=previous;}
function renderExtensions(){
  $('#extensionCount').textContent=`${state.extensions.length} available`;
  $('#extensionList').innerHTML=state.extensions.length?state.extensions.map(item=>{
    const open=item.id==='stellar-lab'?'<button class="play-button" type="button" data-open-stellar>Open Stellar Lab</button>':item.launch_url?`<a class="play-button" href="${esc(item.launch_url)}" target="_blank" rel="noopener noreferrer">Open working ${esc(item.kind)} ↗</a>`:'';
    return `<article class="extension-card${item.enabled?'':' disabled'}"><p class="index-label">${esc(item.kind)}${item.builtin?' / BUILT-IN':''}</p><h3>${esc(item.name)}</h3><p>${esc(item.description)}</p><div class="extension-actions">${item.enabled?open:'<span class="status">Switched off</span>'}<button class="text-action" type="button" data-assess-extension="${esc(item.id)}">Assess</button></div>${item.builtin?'<p class="form-note">Use Settings to switch its timed assessment on or off.</p>':`<label class="check-row"><input type="checkbox" data-extension-toggle="${esc(item.id)}" ${item.enabled?'checked':''}><span>Enabled for this resident</span></label>`}</article>`;
  }).join(''):'<div class="empty-inline"><p>Add a resident to create an extension library.</p></div>';
  $$('[data-open-stellar]').forEach(button=>button.addEventListener('click',()=>switchView('stellar')));
  $$('[data-extension-toggle]').forEach(input=>input.addEventListener('change',async()=>{input.disabled=true;try{await api(`/api/extensions/${state.appsResident}/${input.dataset.extensionToggle}`,{method:'PATCH',body:JSON.stringify({enabled:input.checked})});await refreshExtensions();toast(input.checked?'Extension enabled.':'Extension disabled; its records remain intact.');}catch(error){toast(error.message);}finally{input.disabled=false;}}));
  $$('[data-assess-extension]').forEach(button=>button.addEventListener('click',()=>openManualAssessment(button.dataset.assessExtension)));
}
function localTimeValue(){const now=new Date();return `${String(now.getHours()).padStart(2,'0')}:${String(now.getMinutes()).padStart(2,'0')}`;}
function setAssessmentDraft(draft){const key=draft?`${draft.extension_id}:${draft.scheduled_date}:${draft.manual?'manual':'due'}`:'';const previous=state.assessmentDraft?`${state.assessmentDraft.extension_id}:${state.assessmentDraft.scheduled_date}:${state.assessmentDraft.manual?'manual':'due'}`:'';state.assessmentDraft=draft;if(key!==previous)$('#assessmentResponse').value='';renderAssessmentDraft();}
function renderAssessmentDraft(){const draft=state.assessmentDraft;$('#assessmentForm').hidden=!draft;if(draft)$('#assessmentPrompt').textContent=draft.prompt;}
function openManualAssessment(extensionId){const extension=state.extensions.find(item=>item.id===extensionId);if(!extension)return;state.settingsResident=state.appsResident;$('#settingsResident').value=state.settingsResident;setAssessmentDraft({extension_id:extension.id,scheduled_date:localDateValue(),prompt:extension.assessment_prompt,manual:true});state.assessmentReason='Manual resident-selected assessment; no schedule claim.';$('#assessmentDue').innerHTML=`<p>${esc(state.assessmentReason)}</p>`;switchView('settings');}
async function checkAssessmentDue(notify=false){
  if(!state.settingsResident||!state.settings||state.assessmentDraft?.manual)return;const result=await post(`/api/assessments/${state.settingsResident}/due`,{local_date:localDateValue(),local_time:localTimeValue()});state.assessmentReason=result.reason;
  $('#assessmentDue').innerHTML=`<p>${esc(result.reason)}</p><p class="form-note">Selected: ${esc(result.extension.name)} · ${esc(result.settings.assessment_time)} · ${result.settings.assessment_enabled?'on':'off'}</p>`;
  if(result.due){setAssessmentDraft({extension_id:result.extension.id,scheduled_date:result.scheduled_date,prompt:result.prompt,manual:false});const key=`${result.extension.id}:${result.scheduled_date}`;if(notify&&state.assessmentNoticeKey!==key){state.assessmentNoticeKey=key;toast(`Your ${result.extension.name} assessment is ready in Settings.`);}}else if(state.assessmentDraft&&!state.assessmentDraft.manual)setAssessmentDraft(null);
}
function renderAssessmentHistory(){
  $('#assessmentCount').textContent=`${state.assessments.length} record${state.assessments.length===1?'':'s'}`;
  $('#assessmentHistory').innerHTML=state.assessments.length?state.assessments.map(item=>{const extension=state.extensions.find(extension=>extension.id===item.extension_id);return `<article class="record-row"><div><p class="index-label">${esc(extension?.name||item.extension_id)} / ${esc(item.scheduled_date)}</p><p>${esc(item.response)}</p><p class="prediction-meta">Stored ${esc(item.created_at)}</p></div></article>`;}).join(''):'<div class="empty-inline"><p>No assessments recorded. The system never marks one complete for you.</p></div>';
}
function openResidentForm(){if(!$('#residentDialog').open)$('#residentForm').reset();$('#residentDialog').showModal();$('#residentName').focus();}
$$('[data-view-target]').forEach(button=>button.addEventListener('click',()=>switchView(button.dataset.viewTarget)));
$('#settingsResident').addEventListener('change',async event=>{state.settingsResident=event.target.value||null;state.settings=null;state.assessmentDraft=null;try{await refreshSettings();}catch(error){toast(error.message);}});
$('#appsResident').addEventListener('change',async event=>{state.appsResident=event.target.value||null;try{await refreshExtensions();}catch(error){toast(error.message);}});
$('#settingsForm').addEventListener('submit',async event=>{event.preventDefault();if(!state.settingsResident){openResidentForm();return;}try{state.settings=await api(`/api/settings/${state.settingsResident}`,{method:'PUT',body:JSON.stringify({assessment_enabled:$('#assessmentEnabled').checked,assessment_time:$('#assessmentTime').value,assessment_app_id:$('#assessmentApp').value})});$('#settingsSaveState').textContent=`Saved ${state.settings.assessment_enabled?'on':'off'} · ${state.settings.assessment_time} · ${state.settings.assessment_app_id}`;await checkAssessmentDue(true);toast('Assessment settings saved. Existing records remain intact.');}catch(error){toast(error.message);}});
$('#checkAssessmentButton').addEventListener('click',()=>checkAssessmentDue(true).catch(error=>toast(error.message)));
$('#assessmentForm').addEventListener('submit',async event=>{event.preventDefault();const draft=state.assessmentDraft;if(!draft)return;try{await post(`/api/assessments/${state.settingsResident}`,{extension_id:draft.extension_id,scheduled_date:draft.scheduled_date,response:$('#assessmentResponse').value});setAssessmentDraft(null);await refreshSettings();toast('Resident assessment stored; nothing was self-completed by the system.');}catch(error){toast(error.message);}});
$('#extensionForm').addEventListener('submit',async event=>{event.preventDefault();if(!state.appsResident){openResidentForm();return;}try{await post(`/api/extensions/${state.appsResident}`,{name:$('#extensionName').value,kind:$('#extensionKind').value,launch_url:$('#extensionUrl').value,description:$('#extensionDescription').value,assessment_prompt:$('#extensionPrompt').value});event.target.reset();await refreshExtensions();if(state.settingsResident===state.appsResident)await refreshSettings();toast('Extension added to the resident library.');}catch(error){toast(error.message);}});
$('#stellarExperimentForm').addEventListener('submit',async event=>{event.preventDefault();try{await post('/api/stellar/experiments',{title:$('#stellarExperimentTitle').value,question:$('#stellarQuestion').value,hypothesis:$('#stellarHypothesis').value,program:$('#stellarProgram').value});event.target.reset();$('#stellarProgram').value='Stellar Proximology';await refreshStellar();toast('Native Stellar experiment registered.');}catch(error){toast(error.message);}});
$('#stellarFindingForm').addEventListener('submit',async event=>{event.preventDefault();try{await post('/api/stellar/findings',{title:$('#stellarFindingTitle').value,summary:$('#stellarFindingSummary').value,evidence_state:$('#stellarEvidenceState').value,experiment_id:$('#stellarFindingExperiment').value?Number($('#stellarFindingExperiment').value):null,reviewed_public:$('#stellarReviewedPublic').checked});event.target.reset();await refreshStellar();toast('Finding stored with its selected evidence state.');}catch(error){toast(error.message);}});
$('#addResidentButton').addEventListener('click',openResidentForm);$('#emptyAddButton').addEventListener('click',openResidentForm);
$$('[data-close]').forEach(button=>button.addEventListener('click',()=>document.getElementById(button.dataset.close).close()));
$('#closePlayButton').addEventListener('click',()=>$('#playDialog').close());
$$('dialog').forEach(dialog=>dialog.addEventListener('click',event=>{if(event.target===dialog){const rect=dialog.getBoundingClientRect();if(event.clientX<rect.left||event.clientX>rect.right||event.clientY<rect.top||event.clientY>rect.bottom)dialog.close();}}));
for(const [id,key,refreshFn] of [['chartResident','chartResident',refreshHumanDesign],['jyotishResident','jyotishResident',refreshJyotish],['lifeResident','lifeResident',refreshLife],['decideResident','decideResident',refreshDecisions],['libraryResident','libraryResident',refreshLibrary],['coachResident','coachResident',refreshCoach]])$(`#${id}`).addEventListener('change',event=>{state[key]=event.target.value||null;if(key==='lifeResident')state.lifeDirty=false;refreshFn().catch(error=>toast(error.message));});
$('#compareChartsButton').addEventListener('click',()=>compareCharts().catch(error=>toast(error.message)));
$('#calculateTransitButton').addEventListener('click',()=>calculateTransit().catch(error=>toast(error.message)));
$('#nativeReportButton').addEventListener('click',loadNativeReport);
$('#nativeReportType').addEventListener('change',()=>{if(state.chartResident)loadNativeReport();});
$('#uncertaintyButton').addEventListener('click',sampleNativeUncertainty);
$('#nativeConsultButton').addEventListener('click',askNativeConsult);
$('#chartResident').addEventListener('change',()=>{
  $('#baziChartResult').replaceChildren();$('#baziChartGender').value='';
});
$('#chartResident').addEventListener('change',()=>{
  renderBaziOthers();$('#baziCompareResult').replaceChildren();$('#baziOtherGender').value='';
});
$('#baziOther').addEventListener('change',()=>{$('#baziCompareResult').replaceChildren();$('#baziOtherGender').value='';});
for(const field of ['baziChartGender','baziChartSect','baziOtherGender','baziOtherSect']){
  $('#'+field).addEventListener('change',()=>$('#baziCompareResult').replaceChildren());
}
$('#baziCompareForm').addEventListener('submit',async event=>{
  event.preventDefault();
  const id=state.chartResident,other=$('#baziOther').value,out=$('#baziCompareResult');
  const first={gender:$('#baziChartGender').value,sect:Number($('#baziChartSect').value)};
  if(!id||!first.gender){out.textContent="Select the first resident and their BaZi engine input above.";return;}
  const second={gender:$('#baziOtherGender').value,sect:Number($('#baziOtherSect').value)};
  const button=event.submitter;button.disabled=true;
  const current=()=>state.chartResident===id&&$('#baziOther').value===other&&
    $('#baziChartGender').value===first.gender&&Number($('#baziChartSect').value)===first.sect&&
    $('#baziOtherGender').value===second.gender&&Number($('#baziOtherSect').value)===second.sect;
  out.textContent='Comparing locally…';
  try{
    const {differences}=await post('/api/residents/'+encodeURIComponent(id)+'/bazi/compare',{other_resident_id:other,first,second});
    if(!current())return;
    const titles={'日主不同':'Different day masters','关系结构节奏不同':'Different relationship patterns','主导十神类别不同':'Different dominant roles','自我重复强化程度不同':'Different pillar repetition','独特点不重合':'Different distinguishing patterns'};
    const cards=differences.map(d=>{
      const card=document.createElement('article'),name=document.createElement('strong'),evidence=document.createElement('p');
      name.textContent=titles[d.label]||d.label;evidence.textContent=d.evidence.join(' · ');
      card.append(name,evidence);return card;
    });
    out.replaceChildren(...cards);if(!cards.length)out.textContent='The original engine reported no distinguishing patterns.';
  }catch(e){if(current())out.textContent=e.message;}finally{button.disabled=false;}
});
$('#baziForm').addEventListener('submit',async event=>{
  event.preventDefault();
  const id=state.chartResident,result=$('#baziChartResult'),button=event.submitter;
  if(!id){result.textContent='Add or select a resident first.';return;}
  const paragraph=(message)=>{const p=document.createElement('p');p.textContent=message;return p;};
  result.textContent='Calculating locally…';button.disabled=true;
  try{
    const data=await post('/api/residents/'+encodeURIComponent(id)+'/bazi',
      {gender:$('#baziChartGender').value,sect:Number($('#baziChartSect').value)});
    if(state.chartResident!==id)return;
    const sig=data.signature,source=sig.source;
    const values=String(source['八字']).split(/\s+/);
    const pillars=paragraph(['Year','Month','Day','Hour'].map((key,i)=>key+' '+values[i]).join(' · '));
    pillars.id='baziPillars';
    const structures=document.createElement('details'),title=document.createElement('summary');
    title.textContent='Original structural evidence';structures.append(title);
    for(const anchor of sig.structural_signature.unique_anchors || []){
      structures.append(paragraph(anchor.label+' · '+(anchor.evidence||[]).join(' · ')));
    }
    result.replaceChildren(pillars,paragraph('Day master: '+source['日主']+' · '+data.engine),structures);
  }catch(error){if(state.chartResident===id)result.textContent=error.message;}
  finally{button.disabled=false;}
});
$('#baziGuideYear').value=new Date().getFullYear();
let baziRevision=0;
const baziRequests = new Map();
function resetBaziFollowup(){
  baziRevision++;
  $('#baziGuideResult').replaceChildren();
  $('#baziReportResult').replaceChildren();
}
for(const id of ['chartResident','baziChartGender','baziChartSect','baziGuideYear','baziGuideTopic','baziDraft','baziEarlierDraft'])
  $('#'+id).addEventListener('input',resetBaziFollowup);
async function baziTool(event, output, operation, input, render){
  event.preventDefault();
  const id=state.chartResident, out=$('#'+output), button=event.submitter;
  const gender=$('#baziChartGender').value, sect=Number($('#baziChartSect').value);
  if(!id||!gender){out.textContent='Select a resident and choose the BaZi engine input above.';return;}
  const revision=baziRevision, request=Symbol();
  baziRequests.set(output,request);
  const current=()=>state.chartResident===id&&baziRevision===revision&&baziRequests.get(output)===request;
  out.textContent='Working locally…';button.disabled=true;
  try{
    const data=await post('/api/residents/'+encodeURIComponent(id)+'/bazi/'+operation,{gender,sect,...input});
    if(current())render(out,data);
  }catch(error){if(current())out.textContent=error.message;}
  finally{button.disabled=false;}
}
function baziText(tag, message, container){
  const element=document.createElement(tag);
  element.textContent=message;
  container.append(element);
  return element;
}
$('#baziGuideForm').addEventListener('submit',event=>baziTool(event,'baziGuideResult','followup',{
  year:Number($('#baziGuideYear').value),focus:$('#baziGuideTopic').value,
},(out, data)=>{
  out.replaceChildren();
  const overview=data.overview_round;
  const focus=$('#baziGuideTopic').value;
  if(focus==='overview'){
    baziText('h3',overview.title,out);
    baziText('p',overview.goal,out);
    const list=baziText('ul','',out);
    for(const section of overview.output_sections)baziText('li',section,list);
    if(overview.current_da_yun)baziText('p',Object.entries(overview.current_da_yun).map(([key,value])=>key+' '+value).join(' · '),out);
    for(const item of overview.recommended_next_tracks){
      const button=baziText('button',item.title,out);button.type='button';
      button.addEventListener('click',()=>{$('#baziGuideTopic').value=item.id;$('#baziGuideForm').requestSubmit($('#baziGuideForm button'));});
      baziText('p',item.reason,out);
    }
  }else{
    const track=data.domain_rounds[focus];
    baziText('h3',track.title,out);
    for(const [title, lines] of [['Chart evidence',track.evidence_to_recap],['Why this topic',track.why_now],['What to explore',track.must_cover],['Questions to continue',track.suggested_user_replies]]){
      baziText('h4',title,out);
      const list=baziText('ul','',out);
      for(const line of lines)baziText('li',line,list);
    }
    baziText('p',track.starter_prompt,out);
  }
}));
$('#baziReportForm').addEventListener('submit',event=>baziTool(event,'baziReportResult','report-check',{
  report:$('#baziDraft').value,previous:$('#baziEarlierDraft').value,
},(out, data)=>{
  out.replaceChildren();
  baziText('h3',(data.pass?'Passed':'Needs revision')+' · '+data.score+'/100',out);
  const labels={banned_generic_phrases:'Generic phrases',anchor_coverage:'Chart evidence',exclusion_layer:'What the reading rules out',confidence_markers:'Confidence markers',previous_report_overlap:'Overlap with earlier draft'};
  const list=baziText('ul','',out);
  for(const check of data.checks){
    const label=labels[check.name]||check.name;
    const detail=Array.isArray(check.detail)?check.detail.map(hit=>hit.phrase).join(' · '):
      check.detail.ratio!==undefined?Math.round(check.detail.ratio*100)+'%':(check.detail.hits||[]).join(' · ');
    baziText('li',label+': '+(check.pass?'pass':'review')+(detail?' · '+detail:''),list);
  }
}));
$('#hdReadingButton').addEventListener('click',()=>generateReading('human-design'));
$('#jyotishReadingButton').addEventListener('click',()=>generateReading('jyotish'));
$('#buildAssistanceButton').addEventListener('click',buildAssistance);
$('#lifeProfileForm').addEventListener('input',()=>{state.lifeDirty=true;});
$('#lifeProfileForm').addEventListener('submit',async event=>{event.preventDefault();if(!state.lifeResident)return;const button=$('#saveLifeProfileButton');button.disabled=true;try{const values=Object.fromEntries(new FormData(event.target).entries());await api(`/api/mylife/${state.lifeResident}`,{method:'PUT',body:JSON.stringify({values})});state.lifeDirty=false;await refreshLife();toast('Personal workspace saved locally.');}catch(error){toast(error.message);}finally{button.disabled=false;}});
$('#endeavorForm').addEventListener('submit',async event=>{event.preventDefault();if(!state.lifeResident)return;try{await post(`/api/mylife/${state.lifeResident}/endeavors`,Object.fromEntries(new FormData(event.target).entries()));event.target.reset();await refreshLife();toast('Endeavor created.');}catch(error){toast(error.message);}});
$('#deliberationForm').addEventListener('submit',async event=>{event.preventDefault();const button=$('#deliberateButton');button.disabled=true;button.textContent='Running native council workflow…';try{const advisor_ids=$$('#advisorList input:checked').map(input=>input.value);if(!advisor_ids.length)throw new Error('Select at least one advisor.');const result=await post('/api/decisions/deliberate',{resident_id:state.decideResident,question:$('#decisionQuestion').value,background:$('#decisionBackground').value,advisor_ids});renderDeliberation(result);await refreshDecisions();toast('Native deliberation and decision map saved.');}catch(error){toast(error.message);}finally{button.disabled=false;button.textContent='Convene council & map consequences';}});
$('#knowledgeTextForm').addEventListener('submit',async event=>{event.preventDefault();try{await post('/api/knowledge/text',{resident_id:state.libraryResident,title:$('#knowledgeTitle').value,text:$('#knowledgeText').value});event.target.reset();await refreshLibrary();toast('Text extracted, chunked, and stored.');}catch(error){toast(error.message);}});
$('#knowledgeFileForm').addEventListener('submit',async event=>{event.preventDefault();const file=$('#knowledgeFile').files[0];if(!file)return;try{const response=await fetch(`/api/knowledge/upload?resident_id=${encodeURIComponent(state.libraryResident)}&filename=${encodeURIComponent(file.name)}`,{method:'POST',headers:{'Content-Type':'application/octet-stream'},body:file});const data=await response.json();if(!response.ok)throw new Error(data.detail||'Upload failed');event.target.reset();await refreshLibrary();toast('File extracted, chunked, and stored locally.');}catch(error){toast(error.message);}});
$('#knowledgeSearchForm').addEventListener('submit',async event=>{event.preventDefault();try{const data=await post(`/api/knowledge/${state.libraryResident}/search`,{query:$('#knowledgeQuery').value});$('#knowledgeResults').innerHTML=`<p class="form-note">${data.results.length} passages across ${data.documents_searched} documents · ${esc(data.retrieval)}</p>${data.results.map(r=>`<article class="quote-result"><p class="index-label">${esc(r.document_title)} / CHUNK ${r.sequence+1}</p><blockquote>${esc(r.quote)}</blockquote><span class="status">Score ${r.score}${r.exact_phrase?' · exact phrase':''}</span></article>`).join('')}`;}catch(error){toast(error.message);}});
$('#coachSessionForm').addEventListener('submit',async event=>{event.preventDefault();if(!state.coachResident||!state.coachSkill)return;try{await post('/api/coach/sessions',{resident_id:state.coachResident,skill:state.coachSkill,answers:{context:$('#coachContext').value,intention:$('#coachIntention').value,response:$('#coachResponse').value}});event.target.reset();await refreshCoach();toast('Coaching session saved. No workflow was imposed elsewhere.');}catch(error){toast(error.message);}});
$('#experimentResident').addEventListener('change',renderExperiences);
$('#cultivationResident').addEventListener('change',async event=>{state.cultivationResident=event.target.value||null;state.cultivation=null;renderCultivation();try{await refreshCultivation();}catch(error){toast(error.message);}});
$('#cultivationAddButton').addEventListener('click',openResidentForm);
$('#cultivationForm').addEventListener('submit',async event=>{
  event.preventDefault();if(!state.cultivationResident){openResidentForm();return;}
  const button=$('#saveCultivationButton');button.disabled=true;button.textContent='Saving evidence & reviewing…';
  const values=Object.fromEntries(new FormData(event.target).entries());
  values.enabled=$('#cultivationEnabled').checked;values.initial_layer=Number(values.initial_layer);
  try{
    await api(`/api/cultivation/${state.cultivationResident}`,{method:'PUT',body:JSON.stringify(values)});
    await refresh();toast(values.enabled?'Profile saved. The current practice awaits your observation; nothing was self-completed.':'Profile saved. Autonomous follow-through is off; existing records remain intact.');
  }catch(error){toast(error.message);}finally{button.disabled=false;button.textContent='Save profile & review next practice';}
});
$('#runCultivationButton').addEventListener('click',async()=>{
  if(!state.cultivationResident)return;const button=$('#runCultivationButton');button.disabled=true;
  try{await post(`/api/cultivation/${state.cultivationResident}/cycle`,{});await refresh();toast(state.cultivation?.profile.enabled?'Review recorded. An open prediction was kept, or the next one was prerecorded.':'Review returned without acting because this resident is opted out.');}
  catch(error){toast(error.message);}finally{button.disabled=false;}
});
$('#dailyAddButton').addEventListener('click',openResidentForm);
$('#dailyResident').addEventListener('change',async event=>{state.dailyResident=event.target.value||null;state.logs=[];renderDaily();renderPods();try{await refreshDaily({syncForm:true});await refreshSelectedPod();}catch(error){toast(error.message);}});
$('#dailyLogDate').addEventListener('change',populateDailyForm);
for(const [inputId,outputId] of [['resonanceScore','resonanceScoreValue'],['moodScore','moodScoreValue']])$(`#${inputId}`).addEventListener('input',event=>{$(`#${outputId}`).textContent=`${event.target.value} / 4`;});
$('#dailyLogForm').addEventListener('submit',async event=>{
  event.preventDefault();if(!state.dailyResident){openResidentForm();return;}
  const button=$('#saveDailyLogButton');button.disabled=true;button.textContent='Storing observation & reviewing…';
  try{
    const result=await api(`/api/logs/${state.dailyResident}`,{method:'PUT',body:JSON.stringify({log_date:$('#dailyLogDate').value,resonance_score:Number($('#resonanceScore').value),mood_score:Number($('#moodScore').value),note:$('#dailyNote').value,selected_tags:[...state.selectedDailyTags]})});
    state.logs=result.logs;renderDaily();populateDailyForm();await refreshCultivation();toast('Daily check-in stored locally. Cultivation reviewed it without creating a human outcome.');
  }catch(error){toast(error.message);}finally{button.disabled=false;button.textContent='Save daily check-in';}
});
$('#togglePodComposer').addEventListener('click',()=>{const form=$('#podComposer'),open=form.hidden;form.hidden=!open;$('#togglePodComposer').setAttribute('aria-expanded',String(open));$('#togglePodComposer').textContent=open?'Close pod form':'Create a pod';if(open)$('#podName').focus();});
$('#podComposer').addEventListener('submit',async event=>{
  event.preventDefault();if(!state.dailyResident){openResidentForm();return;}const button=$('#createPodButton');button.disabled=true;button.textContent='Creating local pod…';
  try{const values=Object.fromEntries(new FormData(event.target).entries());const pod=await post('/api/pods',{...values,resident_id:state.dailyResident});state.selectedPodId=pod.id;event.target.reset();event.target.hidden=true;$('#togglePodComposer').setAttribute('aria-expanded','false');$('#togglePodComposer').textContent='Create a pod';await refreshPods();toast('Pod created with you as its only first member. No demo content added.');}catch(error){toast(error.message);}finally{button.disabled=false;button.textContent='Create local pod';}
});
$('#podMessageForm').addEventListener('submit',async event=>{
  event.preventDefault();if(!state.selectedPodId)return;const button=$('#sendPodMessageButton');button.disabled=true;button.textContent='Storing message…';
  try{await post(`/api/pods/${state.selectedPodId}/messages`,{resident_id:state.dailyResident,message:$('#podMessage').value});$('#podMessage').value='';await refreshPods();toast('Message stored in the local pod.');}catch(error){toast(error.message);}finally{button.disabled=false;button.textContent='Store message';}
});
$('#residentForm').addEventListener('submit',async event=>{
  event.preventDefault();const button=$('#createResidentButton');button.disabled=true;button.textContent='Calculating full coordinate record…';
  const form=new FormData(event.target);
  try{
    const result=await post('/api/residents',Object.fromEntries(form.entries()));
    await refresh();state.selectedResident=result.resident.id;renderInspector(result.resident.id);renderNetwork();
    $('#residentDialog').close();state.chartResident=result.resident.id;$('#chartResident').value=result.resident.id;toast(`Resident workspace created. ${result.research_generation.condition}`);switchView('chart');
  }catch(error){toast(error.message);}finally{button.disabled=false;button.textContent='Calculate chart and create workspace';}
});
$('#ideaForm').addEventListener('submit',async event=>{
  event.preventDefault();const button=$('#generateButton');const resident_id=$('#ideaResident').value,text=$('#ideaText').value.trim();
  if(!resident_id){openResidentForm();return;}button.disabled=true;button.textContent='Developing hypotheses…';
  try{const result=await post('/api/ideas',{resident_id,text});await refresh();$('#ideaText').value='';toast(`${result.designs.length} new prediction-first experiment${result.designs.length===1?'':'s'} added · ${result.idea.engine}`);}
  catch(error){toast(error.message);}finally{button.disabled=false;button.textContent='Generate experiments →';}
});
$('#treeSearchButton').addEventListener('click',async()=>{
  const resident_id=$('#ideaResident').value,idea=$('#ideaText').value.trim();if(!resident_id||idea.length<3){toast('Select a resident and enter an idea before running tree search.');return;}
  const button=$('#treeSearchButton'),panel=$('#searchResult');button.disabled=true;button.textContent='Executing retrieval and adaptive branches…';panel.hidden=false;panel.innerHTML='<p class="index-label">SEARCH RUNNING</p><h2 id="searchResultTitle">Retrieving references and executing candidates</h2><p>Native computation does not wait for Qwen. The run will report its actual branches, evaluation, and any error.</p>';
  try{const result=await post('/api/automind/search',{resident_id,idea,steps:3});await refresh();renderSearchResult(result);toast(`AutoMind ${result.mode} search completed: ${result.nodes} nodes, ${result.valid_solutions} valid solutions.`);}
  catch(error){panel.hidden=false;panel.innerHTML=`<p class="index-label">SEARCH ERROR</p><h2 id="searchResultTitle">Adaptive search did not complete</h2><p class="error-text">${esc(error.message)}</p><p>No successful run or saved experience is being claimed.</p>`;toast(error.message);}finally{button.disabled=false;button.textContent='Run adaptive tree search';}
});
let mobileLayout=window.innerWidth<768;
window.addEventListener('resize',()=>{const next=window.innerWidth<768;if(next!==mobileLayout){mobileLayout=next;renderNetwork();}});
$('#dailyLogDate').value=localDateValue();
setInterval(()=>{if(state.settingsResident&&state.settings?.assessment_enabled)checkAssessmentDue(true).catch(()=>{});},60000);
refresh().catch(error=>{$('#engineStatus').textContent='Backend unavailable';toast(`Could not connect to the AutoMind Resonance backend: ${error.message}`);});
