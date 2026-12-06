import { createHash, randomUUID } from 'node:crypto';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { ComputerRuntime } from '../donors/codex2/computer/ComputerRuntime.mjs';
import { JsonFilePersistence } from '../donors/codex2/computer/runtime/json-file-persistence.mjs';
import { ConversationExecution } from '../donors/codex2/computer/services/conversation-execution.mjs';
import { FileAdmission } from '../donors/codex2/computer/services/file-admission.mjs';
import { LearningWorkspace } from '../donors/codex2/computer/services/learning-workspace.mjs';
import { openActivityJournal } from '../donors/codex2/computer/services/activity-journal.mjs';
import { saveNamedWorkspace } from '../donors/codex2/computer/services/workspace-remember.mjs';

const prefix='/home/user/Imports/';
export async function sourceLab(x,state){
  if(!state)throw new Error('Source Lab requires a private state directory');
  const runtime=await new ComputerRuntime({persistence:new JsonFilePersistence(join(state,'source-lab.json'))}).boot();
  const semantic=new ConversationExecution(runtime);
  const files=new FileAdmission(runtime,semantic.execution);
  const summarize=({path,meta})=>({path,address:meta.address,addressKey:meta.addressKey,bytes:meta.size,digest:meta.digest,encoding:meta.encoding});
  const pick=async()=>{
    if(typeof x.path!=='string'||!x.path.startsWith(prefix)||x.path.slice(prefix.length).includes('/')||typeof x.addressKey!=='string'||x.addressKey.length>512)throw new TypeError('Select an indexed source file.');
    return files.activate(x.addressKey,x.path);
  };
  const parentFor=record=>runtime.state.get("automind.source-revisions",{})[record.path]??null;
  let result;
  if(x.action==='list')result={files:runtime.vfs.list(prefix).filter(f=>f.meta?.addressKey).slice(-200).map(record=>({...summarize(record),parent:parentFor(record)}))};
  else if(x.action==='import'){
    const name=String(x.name??'').normalize('NFC');
    if(!name||name.length>120||/[\\/\x00-\x1f\x7f]/u.test(name)||name.includes('..'))throw new TypeError('Choose a filename without path separators or parent paths.');
    if(typeof x.base64!=='string'||x.base64.length>1000000||!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(x.base64))throw new RangeError('Expected a file of 750 KB or less.');
    const bytes=Buffer.from(x.base64,'base64');
    const sha=createHash('sha256').update(bytes).digest('hex');
    const path=prefix+randomUUID().slice(0,12)+'_'+name;
    let content=x.base64,encoding='base64';
    if(/\.(?:[cm]?js|tsx?|txt|md|json|csv|html|css|py|yaml|yml)$/i.test(name)){
      try{const decoded=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes);if(Buffer.from(decoded).equals(bytes)){content=decoded;encoding='utf8';}}catch{}
    }
    const record=await files.write(path,content,'automind-source-lab',encoding);
    if(record.meta.digest!==sha)throw new Error('Source integrity check failed.');
    result={file:summarize(record)};
  }else if(x.action==='recall'){
    const record=await pick();
    result={file:summarize(record),base64:record.meta.encoding==='base64'?record.content:Buffer.from(record.content).toString('base64'),automaton:record.activation.automatonId};
  }else if(x.action==='open'||x.action==='revise'||x.action==='workspace-save'){
    const record=await pick();
    if(record.meta.encoding!=='utf8'||record.meta.size>500000)throw new TypeError('Select a stored text source of 500 KB or less.');
    if(x.action==='open') result={file:summarize(record),text:record.content,parent:parentFor(record)};
    else if(x.action==='workspace-save'){
      if(typeof x.name!=='string'||!x.name.trim()||x.name.length>160)throw new TypeError('Name the workspace.');
      const body=record.path.split('/').at(-1);
      // Exact recalled bytes and source address are kept in the owner's original named project store.
      const path=body.replace(/[^a-zA-Z0-9._-]/g,'_');
      const workspace=await saveNamedWorkspace(runtime,{name:x.name.trim(),description:'Source Lab project',files:[{path,content:record.content}]});
      result={workspace:{id:workspace.id,name:workspace.name,path},source:summarize(record)};
    }else{
      if(x.expectedDigest!==record.meta.digest)throw new TypeError('The source fingerprint changed. Reopen the original before saving a revision.');
      if(typeof x.text!=='string'||Buffer.byteLength(x.text)>500000)throw new TypeError('Keep this revision within 500 KB.');
      if(x.text===record.content)throw new TypeError('Make a change before saving a new revision.');
      const path=prefix+randomUUID().slice(0,12)+'_'+record.path.split('/').at(-1).replace(/^[0-9a-f-]{12}_/,'');
      const updated=await files.write(path,x.text,'automind-source-lab-revision','utf8');
      const parent=summarize(record),map=runtime.state.get("automind.source-revisions",{});
      await runtime.state.set("automind.source-revisions",{...map,[path]:parent},{source:"source-editor"});
      result={file:summarize(updated),parent};
    }
  }else if(x.action==='archive-workspace'){
    if(runtime.projects.list().some(p=>p.name.normalize('NFKC').toLowerCase()===x.name.normalize('NFKC').toLowerCase()))
      throw new TypeError('A workspace already has that name. Choose a new name.');
    const workspace=await saveNamedWorkspace(runtime,{name:x.name,description:'Reviewed source project ZIP',files:x.files});
    result={workspace:{id:workspace.id,name:workspace.name,paths:x.files.map(f=>f.path)}};
  }else if(x.action==='workspace-files'||x.action==='workspace-open'||x.action==='workspace-copy-edit'){
    if(typeof x.id!=='string'||!/^project-[a-zA-Z0-9-]{1,80}$/.test(x.id))throw new TypeError('Choose a saved workspace.');
    const current=runtime.projects.get(x.id);
    if(!current)throw new TypeError('That workspace is no longer available.');
    if(x.action==='workspace-files'){
      result={files:Object.keys(current.files||{}).slice(0,200).sort(),name:current.name};
    }else{
      if(typeof x.path!=='string'||!Object.hasOwn(current.files||{},x.path))throw new TypeError('Select an existing file from this workspace.');
      const item=runtime.projects.readFile(x.id,x.path);
      if(!item||typeof item.content!=='string'||Buffer.byteLength(item.content)>210000)throw new TypeError('Choose a workspace text file within 210 KB.');
      const digest=createHash('sha256').update(item.content).digest('hex');
      if(x.action==='workspace-open'){
        result={path:item.path,text:item.content,digest};
      }else{
        if(x.expectedDigest!==digest)throw new TypeError('This source changed. Open the file again before copying it.');
        if(typeof x.name!=='string'||!x.name.trim()||x.name.length>160)throw new TypeError('Give the edited copy a new workspace name.');
        if(typeof x.text!=='string'||x.text===item.content||Buffer.byteLength(x.text)>210000)throw new TypeError('Edit this file before saving a copy. The file limit is 210 KB.');
        const name=x.name.trim();
        if(runtime.projects.list().some(p=>p.name.normalize('NFKC').toLowerCase()===name.normalize('NFKC').toLowerCase()))
          throw new TypeError('This workspace name already exists. Choose another.');
        const files=runtime.projects.snapshot(x.id).files.map(f=>f.path===x.path?{...f,content:x.text}:f);
        if(files.length>150||files.some(f=>typeof f.content!=='string')||
          files.reduce((sum,f)=>sum+Buffer.byteLength(f.content),0)>300000)
          throw new RangeError('The edited copy must fit in a 300 KB text workspace.');
        const next=await saveNamedWorkspace(runtime,{name,description:'Edited copy of '+current.name,files});
        result={workspace:{id:next.id,name:next.name,paths:files.map(f=>f.path)}};
      }
    }
  }else if(x.action==='journal-list'||x.action==='journal-write'||x.action==='workspace-list'){
    if(x.action==='workspace-list'){
      result={workspaces:runtime.projects.list().slice(-200).map(p=>({id:p.id,name:p.name,description:p.description}))};
    }else{
      const journal=openActivityJournal(runtime);
      if(x.action==='journal-list') result={entries:journal.list().slice(-50),routes:journal.rank().slice(0,20)};
      else{
        if(typeof x.text!=='string'||!x.text.trim()||x.text.length>4000)throw new TypeError('Enter a journal note up to 4,000 characters.');
        const record=await journal.write({text:x.text.trim(),toolPath:['source-lab','journal'],metadata:{source:'owner-note'}});
        result={entry:record};
      }
    }
  }else if(x.action==='search'){
    if(typeof x.query!=='string'||!x.query.trim()||x.query.length>300)throw new TypeError('Enter a short source search.');
    const learning=new LearningWorkspace(runtime);
    await learning.indexFiles();
    result={matches:learning.search(x.query,8).map(({path,startLine,endLine,text})=>({path,startLine,endLine,text:String(text).slice(0,1600)}))};
  }else if(x.action==='run'){
    const record=await pick();
    if(record.meta.encoding!=='utf8'||!/\.(?:c?js)$/i.test(record.path)||record.meta.size>500000)throw new TypeError('Run a stored plain JavaScript file of 500 KB or less. Host commands and module imports are not supported.');
    // No file runs on import or recall. Only the explicit, owner-gated run action invokes the existing spine.
    const receipt=await semantic.executeArtifact({name:record.path.split('/').at(-1),type:'javascript',content:record.content});
    result={ok:receipt.ok,receipt:{id:receipt.id,stdout:receipt.stdout,stages:receipt.stages?.length??0,path:receipt.path,address:receipt.address}};
  }else throw new TypeError('Unknown Source Lab action.');
  return result;
}
if(process.argv[1]===fileURLToPath(import.meta.url)){
  try{
    let raw=''; process.stdin.setEncoding('utf8');
    for await (const part of process.stdin){raw+=part;if(raw.length>1500000)throw new RangeError('Request is too large.');}
    if(Buffer.byteLength(raw)>1500000)throw new RangeError('Request is too large.');
    const result=await sourceLab(JSON.parse(raw),process.argv[2]);
    process.stdout.write(JSON.stringify({ok:true,result}));
  }catch(e){
    process.stdout.write(JSON.stringify({ok:false,error:e instanceof TypeError||e instanceof RangeError?e.message:'The Source Lab could not finish this operation.'}));
    process.exitCode=1;
  }
}
