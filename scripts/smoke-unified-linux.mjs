import assert from 'node:assert/strict';
const base = process.env.AUTOMIND_SMOKE_URL || 'http://127.0.0.1:8787';
const rooms = ['resonance','computer','synthia','autoassembler','r65'];
let state;
for(let i=0;i<120;i++){
  try {
    const r=await fetch(base+'/api/automind/parts',{signal:AbortSignal.timeout(5000)});
    state=await r.json();
    if(r.ok&&state.ok&&rooms.every(k=>state.parts?.[k]===true))break;
  } catch {}
  await new Promise(r=>setTimeout(r,2000));
}
assert.ok(state?.ok&&rooms.every(k=>state.parts?.[k]===true),JSON.stringify(state));
for(const path of ['/',...rooms.map(r=>'/rooms/'+r+'/')]){
  const r=await fetch(base+path,{signal:AbortSignal.timeout(20000)});
  assert.ok(r.ok,path+' HTTP '+r.status);
  assert.match(r.headers.get('content-type')||'',/text\/html/i,path);
  const html=await r.text();
  assert.match(html,/<(?:html|!doctype)/i,path);
  console.log('PASS',path,r.status);
}
for(const room of ['resonance','synthia']){
  const r=await fetch(base+'/rooms/'+room+'/api/status',{signal:AbortSignal.timeout(10000)});
  assert.ok(r.ok,room+' status '+r.status);
  await r.json();
}
const health=await fetch(base+'/rooms/computer/api/v1/health');
assert.ok(health.ok,'Computer health');
await health.json();
console.log('PASS full-app HTTP smoke; no model required for these checks');
