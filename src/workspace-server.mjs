// Local-only, additive HTTP bridge for the real AutoMind POP runtime and personal workspace.
// No cloud authentication is implied. External hosting requires an authenticated reverse proxy.
import {createServer} from 'node:http';
import {readFile,realpath} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {resolve,dirname,extname,sep} from 'node:path';
import {openRuntime} from './runtime.mjs';
import {VAULT_DOCUMENTS, COACH_TRACKS} from './personal-core.mjs';
import {findPlace} from './place-lookup.mjs';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const assets=new Map([['/',{file:'web/index.html',type:'text/html; charset=utf-8'}],['/web/index.html',{file:'web/index.html',type:'text/html; charset=utf-8'}],['/web/portable.html',{file:'web/portable.html',type:'text/html; charset=utf-8'}],['/src/personal-core.mjs',{file:'src/personal-core.mjs',type:'text/javascript; charset=utf-8'}],
 // Four-chart sign-up (glued from the Nov 26 automind-glue copy): page, its modules and the v64 chart code it runs in the browser.
 ['/web/signup.html',{file:'web/signup.html',type:'text/html; charset=utf-8'}],
 // Drive cultivation: phone check-in on Resonance's cultivation service (packed into the APK by build-automind-apk.sh).
 ['/web/drive-cultivation.html',{file:'web/drive-cultivation.html',type:'text/html; charset=utf-8'}],
 ['/src/signup-core.mjs',{file:'src/signup-core.mjs',type:'text/javascript; charset=utf-8'}],
 ['/src/four-charts.mjs',{file:'src/four-charts.mjs',type:'text/javascript; charset=utf-8'}],
 ['/src/place-lookup.mjs',{file:'src/place-lookup.mjs',type:'text/javascript; charset=utf-8'}],
 ['/vendor/v64-charts/charts.js',{file:'vendor/v64-charts/charts.js',type:'text/javascript; charset=utf-8'}],
 ['/vendor/v64-charts/address.js',{file:'vendor/v64-charts/address.js',type:'text/javascript; charset=utf-8'}],
 ['/vendor/v64-charts/vendor/astronomy-engine/astronomy.js',{file:'vendor/v64-charts/vendor/astronomy-engine/astronomy.js',type:'text/javascript; charset=utf-8'}]]);
const swarmPrefix='/vendor/synthia-swarm/';
const swarmRoot=resolve(root,'vendor/synthia-swarm');
const swarmTypes=new Map(Object.entries({
 '.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8',
 '.mjs':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8',
 '.json':'application/json','.txt':'text/plain; charset=utf-8',
 '.wasm':'application/wasm','.gz':'application/gzip',
 '.png':'image/png','.svg':'image/svg+xml','.mp3':'audio/mpeg',
}));
const workspacePolicy="default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'";
const swarmPolicy="default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' 'unsafe-eval' blob: https://cdn.jsdelivr.net; connect-src 'self' https: http://localhost:* http://127.0.0.1:*; worker-src 'self' blob:; img-src 'self' blob: data:; media-src 'self' blob:; object-src 'none'; base-uri 'none'";
const actions=Object.freeze({'resolve-address':'resolve','locate-perspective':'perspective','compare-position':'comparePosition','four-charts':'fourCharts'});
const errorBody=error=>JSON.stringify({ok:false,error:error.message});
export function createWorkspaceServer({statePath=resolve(root,'.automind-pop.local-state.json'),runtimeFactory=openRuntime}={}){
 let runtimePromise;
 const getRuntime=()=>runtimePromise??=runtimeFactory(statePath);
 return createServer(async(req,res)=>{
  const respond=(code,body,type='application/json; charset=utf-8',policy=workspacePolicy)=>{res.writeHead(code,{'content-type':type,'cache-control':'no-store','x-content-type-options':'nosniff','content-security-policy':policy});res.end(body);};
  try{
   const path=new URL(req.url,'http://localhost').pathname;
   if(req.method==='GET'&&assets.has(path)){const a=assets.get(path);const data=await readFile(resolve(root,a.file));respond(200,data,a.type);return;}
   if(req.method==='GET'&&path.startsWith(swarmPrefix)){
    const relative=decodeURIComponent(path.slice(swarmPrefix.length));
    const type=swarmTypes.get(extname(relative));
    if(type&&relative.split('/').every(part=>part&&!part.startsWith('.')&&!part.includes('\\'))){
     const file=await realpath(resolve(swarmRoot,relative)).catch(()=>null);
     if(file?.startsWith(swarmRoot+sep)){
      const data=await readFile(file);
      respond(200,data,type,swarmPolicy);
      return;
     }
    }
   }
   if(req.method==='GET'&&path==='/api/place'){const q=new URL(req.url,'http://localhost').searchParams.get('q')??'';if(q.length>80){respond(400,errorBody(new RangeError('Place name too long')));return;}respond(200,JSON.stringify({ok:true,places:findPlace(q)}));return;}
   if(req.method==='GET'&&path==='/api/capabilities'){respond(200,JSON.stringify({ok:true,capabilities:Object.keys(actions),personal:['mimo','mylife','pocket-sage','sage-coach'],mode:'local-only'}));return;}
   if(req.method==='GET'&&path==='/api/personal-source'){
    const url=new URL(req.url,'http://localhost'),group=url.searchParams.get('group'),name=url.searchParams.get('name');
    let file;
    if(group==='vault'&&VAULT_DOCUMENTS.includes(name))file=`vendor/personal/mylife/templates/${name}.md`;
    else if(group==='coach'&&Object.hasOwn(COACH_TRACKS,name))file=`vendor/personal/sage-coach/skills/${name}/SKILL.md`;
    else if(group==='mimo'&&name==='playbook')file='vendor/personal/mimo/references/interview-playbook.md';
    if(!file){respond(400,errorBody(new TypeError('Unknown personal source')));return;}
    respond(200,await readFile(resolve(root,file)),'text/plain; charset=utf-8');return;
   }
   if(req.method==='POST'&&path==='/api/mission'){
    const origin=req.headers.origin;
    const localHost=/^(?:localhost|127\.0\.0\.1|\[::1\])(?::\d+)?$/.test(req.headers.host??'');
    if(origin&&(!localHost||origin!==`http://${req.headers.host}`)){respond(403,errorBody(new Error('Cross-origin requests are disabled')));return;}
    let body='',size=0;
    for await(const part of req){size+=part.length;if(size>32768){respond(413,errorBody(new Error('Request too large')));return;}body+=part.toString('utf8');}
    const payload=JSON.parse(body);
    if(!payload||typeof payload!=='object'||Array.isArray(payload)||!Object.hasOwn(actions,payload.capability)||!payload.input||typeof payload.input!=='object'||Array.isArray(payload.input)){respond(400,errorBody(new TypeError('Expected {capability, input}')));return;}
    const runtime=await getRuntime(),result=await runtime[actions[payload.capability]](payload.input);
    respond(200,JSON.stringify({ok:true,result}));return;
   }
   respond(404,errorBody(new Error('Not found')));
  }catch(error){respond(error instanceof SyntaxError||error instanceof TypeError||error instanceof RangeError?400:500,errorBody(error));}
 });
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const port=Number(process.env.PORT||8787),server=createWorkspaceServer({statePath:process.env.AUTOMIND_STATE_PATH||undefined});
 if(!Number.isInteger(port)||port<0||port>65535)throw new RangeError('PORT must be 0-65535');
 const host=process.env.AUTOMIND_HOST||'127.0.0.1';
 server.listen(port,host,()=>{console.log('AutoMind POP personal workspace: http://'+host+':'+server.address().port);});
}
