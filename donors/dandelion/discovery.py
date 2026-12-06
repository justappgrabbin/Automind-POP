"""Source-grounded specialist memory and a recorded four-way discovery cycle."""
import hashlib,json,math,re,time,uuid,zipfile
from collections import Counter
from pathlib import Path
from specialties import SPECIALTIES,label
from user_retrieval import ChunkStore

def features(text):
    vector=[0.0]*256
    for word,count in Counter(re.findall(r'[a-zA-Z][a-zA-Z_]{2,}',text.lower())).items():
        vector[int(hashlib.sha256(word.encode()).hexdigest()[:8],16)%256]+=count
    norm=math.sqrt(sum(v*v for v in vector)) or 1
    return [v/norm for v in vector]

class Discovery:
    def __init__(self,exp): self.exp=exp
    def material_dir(self,key):
        from experiment import ROOT
        source=Path(self.exp.get('source',str(ROOT/'materials')))
        candidate=source/'specialties'/SPECIALTIES[key]['folder']
        return candidate if candidate.is_dir() else source
    def store(self,key):
        store=ChunkStore(embed_fn=features)
        source,files=self.exp.inventory(self.material_dir(key))
        for p in files:
            lines=p.read_text(errors='replace').splitlines()
            for offset in range(0,len(lines),24):
                text='\n'.join(lines[offset:offset+24])
                if text.strip():store.add(text,source=str(p.relative_to(source))+f':{offset+1}',head_tag=key)
        for e in self.exp.events(300):
            if e['agent']==key and e['kind']=='specialist_note':
                store.add(e['payload']['text'],source='experience:event-'+str(e['id']),head_tag=key)
        return store
    def retrieve(self,key,query):
        return [{'source':c.source,'text':c.text} for c in self.store(key).search(features(query),top_k=3)]
    def note(self,key,text,kind='observation',cycle=None,evidence=None):
        if not text.strip():raise ValueError('A note needs actual content.')
        value={'text':text,'kind':kind,'cycle':cycle,'evidence':evidence or [],'status':'observation_or_hypothesis; not established scientific fact'}
        self.exp.log(key,'specialist_note',value)
        folder=self.exp.root/key/'notes';folder.mkdir(exist_ok=True)
        (folder/(uuid.uuid4().hex+'.json')).write_text(json.dumps(value,indent=2))
        return text
    def notebook(self,key):
        notes=[e for e in reversed(self.exp.events(500)) if e['agent']==key and e['kind']=='specialist_note']
        if not notes:return 'No observations recorded yet. Add material, ask a question, or run a discovery cycle.'
        return '\n\n'.join(f"### {e['payload']['kind']} · event {e['id']}\n{e['payload']['text']}" for e in notes)
    def chat(self,key,message,history):
        hits=self.retrieve(key,message)
        shared=[e['payload'] for e in self.exp.events(12) if e['agent']=='Space' and e['kind']=='discovery_exchange']
        prompt=f"Operating quality: {self.exp.get('quality:'+key,'All qualities available')}. {SPECIALTIES[key]['focus']}. {message}. {' '.join(h['text'][:140] for h in hits)}. {str(shared)[:150]}"
        generated=self.exp.infer(key,prompt)
        self.exp.log(key,'specialist_chat',{'question':message,'model_output':generated,'sources':[h['source'] for h in hits],'shared_context':shared,'output_quality':'unvalidated tiny-model output'})
        self.note(key,f'Question: {message}\nModel output (unvalidated): {generated}',kind='interaction',evidence=[h['source'] for h in hits])
        citations='\n\n'.join(f"**{h['source']}**\n```text\n{h['text'][:900]}\n```" for h in hits)
        return f'Experimental model response: {generated or "No usable response generated."}\n\nSource passages:\n\n{citations}'
    def ingest(self,key,files):
        folder=self.material_dir(key);folder.mkdir(parents=True,exist_ok=True)
        count=0
        for file in files or []:
            p=Path(str(file))
            if p.suffix.lower() not in {'.txt','.md','.json','.jsonl','.csv','.py','.ts','.tsx','.js'}: raise ValueError('Use supported text/source files; ZIP ingestion is not enabled.')
            if p.stat().st_size>200000: raise ValueError('Split files larger than 200 KB into readable source sections.')
            dest=folder/(uuid.uuid4().hex[:8]+'-'+p.name);dest.write_bytes(p.read_bytes());count+=1
            self.exp.log(key,'material_ingested',{'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
        return f'Added {count} files to {label(key)}. Retrieval sees them immediately; retraining updates its model weights.'
    def cycle(self,question):
        if not question.strip():raise ValueError('Give the four a real question or problem.')
        with self.exp.lock:
            cycle=uuid.uuid4().hex[:12];notes=[]
            for key in SPECIALTIES:
                hits=self.retrieve(key,question)
                peer_context=' '.join(n['specialist']+': '+n['proposal'] for n in notes)[-250:]
                text=self.exp.infer(key,f"{SPECIALTIES[key]['focus']}: {question} {' '.join(h['text'][:100] for h in hits)} Peers: {peer_context}")
                note={'specialist':label(key),'question':question,'proposal':text,'sources':hits,'status':'unvalidated proposal'}
                if key=='Evolution':
                    checks=[]
                    # Independent executable source consistency checks, not model agreement.
                    source,files=self.exp.inventory(self.material_dir('Movement'))
                    for p in files:
                        content=p.read_text(errors='replace')
                        for block in re.finditer(r'(\w+)\s*:[^=\n]*=\s*\{([\s\S]*?)\};',content):
                            values={}
                            for gate,value in re.findall(r"(\d+)\s*:\s*['\"]([^'\"]+)['\"]",block[2]):
                                if gate in values and values[gate]!=value:
                                    checks.append({'file':p.name,'map':block[1],'gate':gate,'values':[values[gate],value],'result':'contradictory_duplicate'})
                                values[gate]=value
                        if 'Archetypal pattern' in content:checks.append({'file':p.name,'result':'generic_generated_gate_entries_present'})
                    note['independent_checks']=checks
                    note['conclusion']='Source consistency checks only. Empirical predictions remain untested.'
                elif key=='Being':
                    edges=[]
                    for previous in notes:
                        tokens=set(re.findall(r'[a-z]{4,}',str(previous['sources']).lower()))
                        own=set(re.findall(r'[a-z]{4,}',str(hits).lower()));common=sorted(tokens & own)
                        edges.append({'from':previous['specialist'],'to':label(key),'shared_terms':common[:15],'method':'lexical overlap; not semantic proof'})
                    note['relationships']=edges;note['economics']='No demand or sales inferred from relationships.'
                elif key=='Design':
                    note['collaboration_inputs']=[n['specialist'] for n in notes]
                    note['artifact']=self.build_search_artifact(cycle,question,notes+[note])
                notes.append(note)
                self.note(key,self.describe(note),kind='discovery',cycle=cycle,evidence=[h['source'] for h in hits])
                self.exp.log('Space','discovery_exchange',{'cycle':cycle,'from':label(key),'note':note})
            self.exp.set('last_discovery',{'cycle':cycle,'question':question,'notes':notes})
            return '\n\n'.join('## '+n['specialist']+'\n'+self.describe(n) for n in notes)
    def describe(self,note):
        lines=['Question: '+note['question'],'Model proposal (unvalidated): '+(note['proposal'].strip() or 'No usable proposal generated; source-backed tool results follow.')]
        for check in note.get('independent_checks',[]):
            if check['result']=='contradictory_duplicate':
                lines.append(f"Source conflict: {check['file']}, gate {check['gate']} appears as both {' and '.join(check['values'])} in {check['map']}.")
            else: lines.append('Source gap: '+check['file']+' contains generic generated gate descriptions.')
        for edge in note.get('relationships',[]):
            lines.append('Possible connection with '+edge['from']+': shared terms '+', '.join(edge['shared_terms'])+'. Lexical overlap alone is not evidence of a meaningful relationship.')
        if note.get('artifact'):lines.append('Created a runnable source-search tool: '+Path(note['artifact']['file']).name+'. Inputs came from the other three specialists.')
        lines.append('Sources: '+', '.join(hit['source'] for hit in note['sources']))
        if note.get('conclusion'):lines.append(note['conclusion'])
        return '\n'.join(lines)

    def build_search_artifact(self,cycle,question,notes):
        folder=self.exp.root/'Design'/'products'/cycle;folder.mkdir(parents=True,exist_ok=True)
        index={'question':question,'notes':notes,'status':'source-grounded research index; hypotheses remain unvalidated'}
        (folder/'discovery-index.json').write_text(json.dumps(index,indent=2))
        code='''import json,sys\nfrom pathlib import Path\nrecords=json.loads((Path(__file__).parent/'discovery-index.json').read_text())\nquery=' '.join(sys.argv[1:]).lower()\nfor note in records['notes']:\n    if query in json.dumps(note).lower():\n        print(note['specialist'])\n        print(json.dumps(note,indent=2))\n'''
        compile(code,'search.py','exec');(folder/'search.py').write_text(code)
        archive=folder/'research-tool.zip'
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
            for name in ('search.py','discovery-index.json'):z.write(folder/name,name)
        self.exp.set('product:Design',str(archive))
        self.exp.log('Design','prototype_created',{'cycle':cycle,'path':str(archive),'validation':'Python syntax compiled; source search tested separately','inputs':[n['specialist'] for n in notes]})
        return {'file':str(archive),'purpose':'Search source passages contributed by the four specialists','status':'working narrow research tool; not scientific validation'}
    def search_space(self,query):
        results=[]
        for key in SPECIALTIES:
            for hit in self.retrieve(key,query):results.append({'specialist':label(key),**hit})
        return '\n\n'.join(f"### {r['specialist']} · {r['source']}\n{r['text'][:800]}" for r in results)
