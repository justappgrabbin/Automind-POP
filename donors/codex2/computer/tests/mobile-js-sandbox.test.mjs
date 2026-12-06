import test from 'node:test';
import assert from 'node:assert/strict';
import { MobileJavaScriptSandbox } from '../services/mobile-js-sandbox.mjs';
test('mobile JavaScript preserves UTF-8 VFS, awaits promises, and has no host APIs',async()=>{
  const sandbox=new MobileJavaScriptSandbox();
  const r=await sandbox.executeJavaScript('console.log(await Promise.resolve(payload.n*7), typeof process,typeof require,typeof fetch); vfs.write("/a", "A ñ 🧩");return vfs.readText("/a");',{payload:{n:6}});
  assert.deepEqual(r.stdout,['42 undefined undefined undefined']);
  assert.equal(r.returnValue,'A ñ 🧩');
  assert.equal(sandbox.vfs.text('/a'),'A ñ 🧩');
  await assert.rejects(sandbox.executeJavaScript('vfs.write("../out","bad")'),/Parent paths/);
  await assert.rejects(sandbox.executeJavaScript('vfs.write("/a","overwritten");while(true){}'),/interrupt|limits/i);
  assert.equal(sandbox.vfs.text('/a'),'A ñ 🧩');
  await assert.rejects(sandbox.executeJavaScript('return await import("node:fs")'));
});
