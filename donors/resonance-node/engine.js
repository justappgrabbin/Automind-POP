'use strict';
// Additive relational bridge. The original Klein graph implementation is copied unchanged.
const { SemanticNetwork, SemanticNode, SemanticRelation } = require('./vendor/semantic-network-core.js');
const YIJING = require('./vendor/yijing_lexicon.json');
const STOP = new Set('the a an to of and or is are in for on at with as i my your this that it from by we our be can will need want people person project help have into about who what why when where how something through their they them'.split(' '));
function terms(s){return [...new Set(String(s||'').toLowerCase().match(/[\p{L}\p{N}][\p{L}\p{N}_'-]{1,}/gu)||[])].filter(x=>!STOP.has(x)).slice(0,160)}
function set(s){return new Set(terms(Array.isArray(s)?s.join(' '):s))}
function intersection(a,b){return [...a].filter(x=>b.has(x)).sort()}
function profileText(p){return [p.dream,p.challenge,p.currentState,...p.skills,...p.needs,...p.interests,...p.goals].join(' ')}
function normalizeList(a){return Array.isArray(a)?a.map(x=>String(x).trim().slice(0,120)).filter(Boolean).slice(0,30):String(a||'').split(/[,\n]/).map(x=>x.trim().slice(0,120)).filter(Boolean).slice(0,30)}
function matchProfiles(a,b){
  const ab=intersection(set(a.needs),set(b.skills)); const ba=intersection(set(b.needs),set(a.skills));
  const shared=intersection(set([...a.goals,...a.interests,...(a.dream?[a.dream]:[])]),set([...b.goals,...b.interests,...(b.dream?[b.dream]:[])]));
  const design=[];
  // Only compare genuinely supplied/computed chart centers. Never fabricate centers.
  if(a.design?.centers && b.design?.centers){
    for(const [c,s] of Object.entries(a.design.centers)){
      const t=b.design.centers[c];
      if((s==='Defined'&&['Undefined','Open'].includes(t))||(t==='Defined'&&['Undefined','Open'].includes(s)))design.push(c);
    }
  }
  const reasons=[]; if(ab.length)reasons.push(`${b.name||'Peer'} offers what ${a.name||'you'} need: ${ab.join(', ')}`);if(ba.length)reasons.push(`${a.name||'You'} offer what ${b.name||'peer'} need: ${ba.join(', ')}`);if(shared.length)reasons.push(`Shared interests/goals: ${shared.join(', ')}`);if(design.length)reasons.push(`Different center states (from provided chart data): ${design.join(', ')}`);
  return {peerId:b.id,peerName:b.name,overlap:{theirSkillsForMyNeeds:ab,mySkillsForTheirNeeds:ba,shared,designCenters:design},reasons,weight:ab.length*4+ba.length*4+shared.length*2+design.length};
}
const TYPES = ['person','project','idea','need','offer','resource','research','art','code','media','note','other'];
function detectType(input){
  if(TYPES.includes(input.kind))return {kind:input.kind,explanation:'You selected this content type'};
  const filename=String(input.filename||'').toLowerCase(); const mime=String(input.mime||'');
  if(/\.(js|ts|tsx|py|html|css|json|go|rs|java|kt|md)$/.test(filename))return{kind:'code',explanation:'Recognized source/text file extension'};
  if(/^image\//.test(mime)||/^audio\//.test(mime)||/^video\//.test(mime))return{kind:'media',explanation:'Recognized supplied media MIME type'};
  return{kind:'other',explanation:'No stated category; retained without guessing its purpose'};
}
function place(input,profiles,items){
 const kind=detectType(input);const needle=set([input.title,input.description,input.text, ...(input.tags||[])].join(' '));
 const candidates=[];
 for(const p of profiles){const overlap=intersection(needle,set(profileText(p)));if(overlap.length)candidates.push({id:p.id,label:p.name||'Person',kind:'person',terms:overlap,weight:overlap.length});}
 for(const it of items){if(it.id===input.id)continue;const overlap=intersection(needle,set([it.title,it.description,it.text,...(it.tags||[])].join(' ')));if(overlap.length)candidates.push({id:it.id,label:it.title,kind:it.kind,terms:overlap,weight:overlap.length});}
 candidates.sort((a,b)=>b.weight-a.weight||a.label.localeCompare(b.label));
 return {kind:kind.kind,domain:kind.kind,reason:kind.explanation,anchors:candidates.slice(0,12),status:candidates.length?'related':'retained-unmapped',address:input.address||null};
}
function buildGraph(state){
 const graph=new SemanticNetwork();let seq=0; const findNode=(id,type)=>{if(!graph.nodes.has(id))graph.nodes.set(id,new SemanticNode(id,type));return graph.nodes.get(id)};
 const relation=(name)=>{if(!graph.relations.has(name))graph.relations.set(name,new SemanticRelation(name,'source-explicit'));return graph.relations.get(name)};
 const triple=(a,r,b)=>{graph.tick();graph.assert(findNode(a,'object'),relation(r),findNode(b,'object'));seq++};
 for(const p of Object.values(state.profiles)){findNode(p.id,'person');for(const skill of p.skills)triple(p.id,'offers-skill',`term:${skill.toLowerCase()}`);for(const need of p.needs)triple(p.id,'needs',`term:${need.toLowerCase()}`);for(const goal of p.goals)triple(p.id,'seeks',`term:${goal.toLowerCase()}`)}
 for(const p of Object.values(state.remoteProfiles)){findNode(p.id,'person');for(const skill of p.skills)triple(p.id,'offers-skill',`term:${skill.toLowerCase()}`);for(const need of p.needs)triple(p.id,'needs',`term:${need.toLowerCase()}`)}
 for(const it of Object.values(state.items)){findNode(it.id,it.kind);triple(it.id,'has-type',`type:${it.kind}`); if(it.ownerId)triple(it.id,'authored-by',it.ownerId);if(it.address)triple(it.id,'holds-address',`address:${it.address}`);for(const anchor of it.placement?.anchors||[])triple(it.id,'related-to',anchor.id)}
 return {nodes: [...graph.nodes.values()].map(n=>({id:n.id,type:n.type})),edges:[...graph.triples.values()].map(t=>({id:t.id,from:t.subject.id,relation:t.relation.id,to:t.object.id})),engine:'Klein semantic-network-core.js (original unmodified)',eventCount:seq};
}
function conceptsFor(text){const corpus=terms(text);const known=new Set(Object.keys(YIJING.obj||{}).map(x=>x.toLowerCase()));return corpus.filter(t=>known.has(t));}
module.exports={terms,normalizeList,matchProfiles,place,buildGraph,conceptsFor,TYPES};
