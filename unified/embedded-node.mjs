import "./node-compat.mjs";
// Loopback-only bridge for embedding Node in the Android app process.
// No host shell, dynamic method names, paths supplied by requests, remote
// destination, or CLI launch. Python retains the owner and UI permission gates.
import { createServer } from 'node:http';
import { timingSafeEqual } from 'node:crypto';
import { join } from 'node:path';
import { mkdir } from 'node:fs/promises';
import { openRuntime } from '../pop/src/runtime.mjs';
import { sourceLab } from './source-lab-worker.mjs';
import { verifiedEvidence } from '../resonance2/automind/resonance/evidence-core.mjs';
import baziEngine from '../resonance2/sources/bazi-profile/engine/bazi-engineering/scripts/calc_bazi.cjs';
import baziComparisons from '../resonance2/sources/bazi-profile/scripts/compare_signatures.cjs';
import baziProfile from '../resonance2/sources/bazi-profile/scripts/lib/profile_core.cjs';
import exchange from './exchange-worker.cjs';
const home=process.env.AUTOMIND_HOME;
const state=process.env.AUTOMIND_EMBEDDED_SOURCE_STATE;
const token=process.env.AUTOMIND_EMBEDDED_TOKEN;
const port=Number(process.env.AUTOMIND_EMBEDDED_PORT||0);
if(!home||!state||!token||!(/^[a-zA-Z0-9_-]{40,128}$/).test(token)||!Number.isInteger(port)||port<0||port>65535)throw new Error('Private embedded runtime settings required');
await Promise.all([mkdir(home,{recursive:true,mode:0o700}),mkdir(state,{recursive:true,mode:0o700})]);
process.env.AUTOMIND_EXECUTION_MODE='mobile-quickjs';
const auth=Buffer.from(token);
const actions=new Set(['list','import','recall','search','run','open','revise','workspace-save','workspace-list','workspace-files','workspace-open','workspace-copy-edit','journal-write','journal-list','archive-workspace']);
let tail=Promise.resolve();
async function route(path,x){
  if(path==='/source'){
    if(!actions.has(x?.action))throw new TypeError('Unknown source action.');
    return sourceLab(x,state);
  }
  if(path==='/exchange'){
    if(!Array.isArray(x?.peers)||x.peers.length>150||(x.localItems&&(!Array.isArray(x.localItems)||x.localItems.length>100)))throw new TypeError('Invalid exchange graph input.');
    return exchange.compare(x);
  }
  if(path==='/bazi-compare'){
    if(!x?.first?.structural_signature||!x?.second?.structural_signature)throw new TypeError('Two real BaZi signatures are required.');
    return baziComparisons.compare(x.first,x.second);
  }
  if(path==='/bazi'){
    if(typeof x?.date!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(x.date)||
       typeof x.time!=='string'||!/^\d{2}:\d{2}$/.test(x.time)||
       !['male','female'].includes(x.gender)||![1,2].includes(x.sect))throw new TypeError('Invalid local BaZi input.');
    return baziProfile.buildSignature(await baziEngine.calculateBazi(
      {solar:x.date+' '+x.time+':00',sect:x.sect,gender:x.gender}));
  }
  if(path==='/evidence') return verifiedEvidence(x);
  if(path==='/field'){
    const known={'resolve-address':'resolve','locate-perspective':'perspective','compare-position':'comparePosition'};
    if(!Object.hasOwn(known,x?.capability))throw new TypeError('Unknown field routine.');
    const evaluator=async()=>{
      if(!x.providerResult?.observed?.proportions)throw new TypeError('The in-process Biverse result is required.');
      return x.providerResult;
    };
    const runtime=await openRuntime(join(home,'field-state.json'),{perspectiveEvaluator:evaluator});
    return runtime[known[x.capability]](x.input);
  }
  throw new TypeError('Unknown embedded route.');
}
const server=createServer(async(req,res)=>{
  const send=(code,payload)=>{res.writeHead(code,{'content-type':'application/json','cache-control':'no-store'});res.end(JSON.stringify(payload));};
  const supplied=Buffer.from(String(req.headers['x-automind-embedded-token']||''));
  if(req.method!=='POST'||supplied.length!==auth.length||!timingSafeEqual(supplied,auth)){send(403,{ok:false,error:'Private runtime'});return;}
  try{
    const chunks=[];let size=0;
    for await(const data of req){size+=data.length;if(size>1500000)throw new RangeError('Embedded input too large.');chunks.push(data);}
    const x=JSON.parse(Buffer.concat(chunks));
    const next=tail.then(()=>route(req.url,x));tail=next.catch(()=>{});
    const result=await next;
    send(200,{ok:true,result});
  }catch(e){send(422,{ok:false,error:e instanceof TypeError||e instanceof RangeError?e.message:'The original embedded routine could not complete.'});}
});
server.requestTimeout=20000;
server.listen(port,'127.0.0.1',()=>console.log(JSON.stringify({port:server.address().port})));
