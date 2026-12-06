'use strict';
const {matchProfiles,buildGraph,place,conceptsFor}=require('../donors/resonance-node/engine.js');
function compare({mine,peers,localItems=[]}) {
  const profile=(p)=>({...p,skills:p.skills||[],needs:p.needs||[],goals:p.goals||[],interests:p.interests||[]});
  const entries=peers.map(profile);
  const matches=mine?entries.filter(p=>p.id!==mine.id).map(p=>matchProfiles(profile(mine),p)).filter(m=>m.weight>0)
    .sort((a,b)=>b.weight-a.weight||a.peerName.localeCompare(b.peerName)):[];
  // The original graph operates on typed human contributions, not classifications inferred by a model.
  const local=mine?profile(mine):null;
  const items=localItems.map(item=>{
    const placement=place(item,local?[local]:[],localItems);
    return {...item,kind:placement.kind,placement,
      concepts:conceptsFor([item.title,item.description,...item.tags].join(' '))};
  });
  const graph=buildGraph({profiles:mine?{[mine.id]:profile(mine)}:{},
    remoteProfiles:Object.fromEntries(entries.map(p=>[p.id,p])),items:Object.fromEntries(items.map(item=>[item.id,item]))});
  return {matches,graph,items};
}
module.exports={compare};
if(require.main===module)(async()=>{
  let input='';process.stdin.setEncoding('utf8');
  for await(const s of process.stdin){input+=s;if(input.length>1500000)throw new Error('Graph input too large');}
  console.log(JSON.stringify(compare(JSON.parse(input))));
})().catch(e=>{console.error(e.message);process.exitCode=1;});
