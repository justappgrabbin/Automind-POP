import { getQuickJS } from 'quickjs-emscripten';
import { PaperRuntimeSandbox } from '../engines/unified-execution-spine/src/pure-synthia/integration/paper-runtime-sandbox.js';

const LIMIT = 2 * 1024 * 1024;
const encoder = new TextEncoder();

/** Executes a realization in a separate, bounded Wasm QuickJS VM. The only
 * inputs and outputs are JSON copies and in-memory workspace files. No host
 * callbacks, module loader, filesystem, networking or subprocess APIs. */
export class MobileJavaScriptSandbox extends PaperRuntimeSandbox {
  constructor() { super({ allowHostFallback: false }); }

  async executeJavaScript(source, { payload = {}, context = {}, files = [] } = {}) {
    if (typeof source !== 'string' || source.length > 500000) throw new RangeError('Unsupported script size');
    if (files.length) await this.mount(files);
    const input = JSON.stringify({source,payload,context,files:this.vfs.snapshot().map(({path,bytes})=>[path,Array.from(bytes)])});
    if (encoder.encode(input).length > LIMIT) throw new RangeError('Mobile JavaScript workspace input exceeds 2 MiB');
    const quickjs = await getQuickJS();
    const runtime = quickjs.newRuntime();
    const deadline = performance.now() + (process.env.AUTOMIND_QEMU_TIMING === '1' ? 2400 : 400);
    runtime.setMemoryLimit(24 * 1024 * 1024);
    runtime.setMaxStackSize(256 * 1024);
    runtime.setInterruptHandler(() => performance.now() >= deadline);
    const vm = runtime.newContext();
    try {
      const statement = `((input)=>{
        const nativeStringify=JSON.stringify;
        const stdout=[], map=new Map(input.files.map(([k,v])=>[k,Uint8Array.from(v)]));
        const norm=p=>{
          const parts=String(p??'').replaceAll(String.fromCharCode(92),'/').split('/');
          if(parts.includes('..'))throw new Error('Parent paths are not allowed');
          return '/'+parts.filter(i=>i&&i!=='.').join('/');
        };
        const utf8=s=>{
          const out=[];
          for(const unit of String(s)){
            let n=unit.codePointAt(0);
            if(n>=0xd800&&n<=0xdfff)n=0xfffd;
            if(n<128)out.push(n);
            else if(n<2048)out.push(192|(n>>6),128|(n&63));
            else if(n<65536)out.push(224|(n>>12),128|((n>>6)&63),128|(n&63));
            else out.push(240|(n>>18),128|((n>>12)&63),128|((n>>6)&63),128|(n&63));
          }
          return Uint8Array.from(out);
        };
        const text=bytes=>{
          if(!bytes)return null;
          let uri='';for(const b of bytes)uri+='%'+b.toString(16).padStart(2,'0');
          return decodeURIComponent(uri);
        };
        const vfs=Object.freeze({
          exists:p=>map.has(norm(p)),
          list:(p='/')=>[...map].filter(([k])=>k===norm(p)||k.startsWith(norm(p).replace(/\\/$/,'')+'/')).map(([path,b])=>({path,size:b.length})),
          readBytes:p=>map.has(norm(p))?map.get(norm(p)).slice():null,
          readText:p=>text(map.get(norm(p))),
          write:(p,x)=>{const path=norm(p), bytes=typeof x==='string'?utf8(x):Uint8Array.from(x??[]);if(bytes.length>262144)throw new RangeError('Virtual file too large');map.set(path,bytes);return {path,size:bytes.length};},
          remove:p=>map.delete(norm(p))
        });
        const log=(...args)=>{if(stdout.length<200)stdout.push(args.map(x=>typeof x==='string'?x:(nativeStringify(x)??String(x))).join(' ').slice(0,8192));};
        const asyncFn=Object.getPrototypeOf(async function(){}).constructor;
        let capture;
        const program=asyncFn('payload','vfs','console','context','"use strict";\\n'+input.source);
        program(input.payload,vfs,Object.freeze({log,info:log,warn:log,error:log}),input.context).then(value=>{
          capture=nativeStringify({ok:true,stdout,returnValue:value,files:[...map].map(([k,v])=>[k,Array.from(v)])});
        }).catch(err=>{capture=nativeStringify({ok:false,error:String(err?.message||err)});});
        return ()=>capture;
      })(JSON.parse(${JSON.stringify(input)}))`;
      const getter = vm.unwrapResult(vm.evalCode(statement, 'automind-mobile.js'));
      try {
        for(let ticks=0; ticks<512 && performance.now()<deadline; ticks++){
          const ran=runtime.executePendingJobs(16);
          if (ran.error) { const error=vm.dump(ran.error); ran.error.dispose(); throw new Error(String(error?.message??error)); }
          const data=vm.unwrapResult(vm.callFunction(getter,vm.undefined));
          try {
            if(vm.typeof(data)==='string'){
              const raw=vm.getString(data);
              if(encoder.encode(raw).length>LIMIT)throw new RangeError('Mobile JavaScript output exceeds 2 MiB');
              const out=JSON.parse(raw);
              if(!out.ok)throw new Error(out.error);
              // Validate the entire copied output before making any writes.
              if(!Array.isArray(out.files)||out.files.length>256)throw new RangeError('Virtual file count exceeds 256');
              const staged=new Map();
              for(const entry of out.files){
                if(!Array.isArray(entry)||entry.length!==2)throw new TypeError('Invalid virtual file');
                const [path,bytes]=entry;
                if(typeof path!=='string'||!path.startsWith('/')||path.length>1024||path.split('/').includes('..')||path.includes('\\')||path.includes('\0')||staged.has(path)||!Array.isArray(bytes)||bytes.some(b=>!Number.isInteger(b)||b<0||b>255))throw new TypeError('Invalid virtual file output');
                staged.set(path,Uint8Array.from(bytes));
              }
              for(const {path} of this.vfs.snapshot())if(!staged.has(path))this.vfs.delete(path);
              for(const [path,bytes] of staged)this.vfs.put(path,bytes);
              return {ok:true,engine:'mobile-quickjs-wasm',stdout:out.stdout,returnValue:out.returnValue,isolation:'Wasm virtual machine; no host API'};
            }
          } finally {data.dispose();}
          if(!ran.value) break;
        }
        throw new Error('Mobile JavaScript execution did not finish within its limits');
      } finally {getter.dispose();}
    } finally {vm.dispose();runtime.dispose();}
  }

  async executeWasm() { throw new Error('ISOLATED_WASM_UNAVAILABLE: runtime requires separate qualification'); }
}
