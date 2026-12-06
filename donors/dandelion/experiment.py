"""Local four-model experiment. No paid cloud, shell tool, or external LLM."""
from __future__ import annotations
import hashlib, json, os, shutil, sqlite3, threading, time, uuid, zipfile
from pathlib import Path
import torch
from transformers import GPT2LMHeadModel, GPT2TokenizerFast
from modelmaker import train_model
from specialties import SPECIALTIES, label

DIMENSIONS = ('Movement', 'Evolution', 'Being', 'Design')
ACTIONS = ('inspect_materials', 'package_app', 'draft_offer', 'publish_offer', 'share_learning', 'distribute_seed')
ROOT = Path(__file__).resolve().parent
DATA = Path(os.getenv('DANDELION_DATA', str(ROOT / 'data'))).resolve()
TEXT_EXT = {'.py', '.js', '.ts', '.tsx', '.md', '.json', '.css', '.csv', '.txt'}
SKIP = {'.git', 'node_modules', '.venv', '__pycache__', 'data', '.env'}

class Experiment:
    def __init__(self, root=DATA):
        self.root = Path(root).resolve(); self.root.mkdir(parents=True, exist_ok=True)
        self.payment_engine = None
        self.discovery = None
        self.lock = threading.RLock(); self.models = {}; self.thread = None; self.stop_event = threading.Event()
        with self.db() as db:
            db.executescript('''CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY,v TEXT);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,at REAL,agent TEXT,kind TEXT,payload TEXT,previous TEXT,hash TEXT);
CREATE TRIGGER IF NOT EXISTS immutable_events_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'append-only'); END;
CREATE TRIGGER IF NOT EXISTS immutable_events_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'append-only'); END;''')
        for name in DIMENSIONS: (self.root / name).mkdir(exist_ok=True)
        stored=self.get('source')
        if stored and not Path(stored).is_dir() and (ROOT/'materials').is_dir(): self.set('source',str(ROOT/'materials'))
        for name in DIMENSIONS:
            product=self.get('product:'+name)
            if product and not Path(product).is_file():
                candidates=list((self.root/name).rglob(Path(product).name))
                if candidates:self.set('product:'+name,str(sorted(candidates)[-1]))
    def db(self):
        return sqlite3.connect(self.root / 'experiment.sqlite', timeout=30)
    def get(self, key, default=None):
        with self.db() as db: r = db.execute('SELECT v FROM kv WHERE k=?', (key,)).fetchone()
        return json.loads(r[0]) if r else default
    def set(self, key, value):
        with self.db() as db: db.execute('INSERT OR REPLACE INTO kv VALUES (?,?)', (key,json.dumps(value)))
    def log(self, agent, kind, payload):
        with self.lock, self.db() as db:
            previous = db.execute('SELECT hash FROM events ORDER BY id DESC LIMIT 1').fetchone()
            previous = previous[0] if previous else '0'*64
            at = time.time(); body = json.dumps(payload,sort_keys=True,ensure_ascii=False)
            digest = hashlib.sha256(f'{previous}|{at}|{agent}|{kind}|{body}'.encode()).hexdigest()
            db.execute('INSERT INTO events(at,agent,kind,payload,previous,hash) VALUES(?,?,?,?,?,?)', (at,agent,kind,body,previous,digest))
    def events(self, limit=200):
        with self.db() as db: rows=db.execute('SELECT id,at,agent,kind,payload,previous,hash FROM events ORDER BY id DESC LIMIT ?', (limit,)).fetchall()
        return [dict(zip(('id','at','agent','kind','payload','previous','hash'), r[:4]+(json.loads(r[4]),)+r[5:])) for r in rows]
    def inventory(self, source):
        source = Path(source).resolve()
        if not source.is_dir(): raise ValueError('Choose an existing local GitHub checkout.')
        found=[]
        for p in sorted(source.rglob('*')):
            relative=p.relative_to(source)
            if p.is_symlink() or any(x in SKIP or x.startswith('.') for x in relative.parts): continue
            if p.is_file() and p.suffix in TEXT_EXT and p.stat().st_size < 200_000:
                found.append(p)
            if len(found)>=150: break
        if not found: raise ValueError('No readable project material in this checkout.')
        return source, found
    def train_one(self,name,source,epochs=2):
        with self.lock:
            if name not in SPECIALTIES: raise ValueError('Unknown specialist')
            if self.get('running',False): raise ValueError('Pause before training.')
            source,files=self.inventory(source)
            provenance=[{'path':str(p.relative_to(source)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
            corpus='\n\n'.join(p.read_text(errors='replace')[:8000] for p in files)[:100000]
            specialty=SPECIALTIES[name]
            identity=f"{specialty['title']}. Focus: {specialty['focus']}. Traits: {specialty['traits']}. Source claims are not proof. Space connects the four. Dimensional qualities are separate from specialty. "
            experience='\n'.join(e['payload']['text'][:1000] for e in self.events(50) if e['agent']==name and e['kind']=='specialist_note')
            torch.manual_seed(321+list(SPECIALTIES).index(name))
            self.log(name,'training_started',{'specialty':specialty['title'],'files':provenance,'epochs':int(epochs),'spend_cents':0})
            summary,archive=train_model(specialty['slug'],identity+'\n'+corpus+'\nExperimental experience notes:\n'+experience,None,512,128,2,2,64,int(epochs),4,0.0003,False,progress=lambda *a,**k:None)
            if not archive:
                self.log(name,'training_failed',{'detail':summary}); raise RuntimeError(summary)
            dest=self.root/name/'model';dest.mkdir(exist_ok=True)
            with zipfile.ZipFile(archive) as z:z.extractall(dest)
            self.models.pop(name,None);self.set('corpus:'+name,provenance)
            self.log(name,'training_completed',{'specialty':specialty['title'],**json.loads((dest/'modelmaker_build.json').read_text())})
            return self.summary()
    def train_four(self,source,epochs=2):
        self.set('source',str(Path(source).resolve()))
        for name,specialty in SPECIALTIES.items():
            folder=Path(source)/'specialties'/specialty['folder']
            if not folder.is_dir(): raise ValueError('Missing specialty material folder: '+str(folder))
            self.train_one(name,folder,epochs)
        return self.summary()
    def model(self,name):
        if name not in DIMENSIONS: raise ValueError('Unknown dimension')
        if name not in self.models:
            directory=self.root/name/'model'
            tokenizer=GPT2TokenizerFast.from_pretrained(directory,local_files_only=True)
            model=GPT2LMHeadModel.from_pretrained(directory,local_files_only=True).eval()
            self.models[name]=(model,tokenizer)
        return self.models[name]
    def infer(self,name,prompt):
        model,tok=self.model(name)
        ids=tok(prompt,return_tensors='pt',truncation=True,max_length=max(8,model.config.n_positions-20))
        with torch.no_grad(): out=model.generate(**ids,max_new_tokens=20,do_sample=False,pad_token_id=tok.pad_token_id)
        return tok.decode(out[0][ids['input_ids'].shape[1]:],skip_special_tokens=True).strip()
    def choose(self,name):
        model,tok=self.model(name)
        # Actual tiny-model likelihood chooses among eligible, bounded tool actions.
        history=[e for e in self.events(1000) if e['agent']==name]
        completed={e['payload'].get('action') for e in history if e['kind']=='action_completed'}
        allowed=[a for a in ACTIONS if a not in completed]
        if 'package_app' not in completed: allowed=[a for a in allowed if a not in ('draft_offer','publish_offer','distribute_seed')]
        if not self.get(f'proof:{name}',False): allowed=[a for a in allowed if a!='distribute_seed']
        if not allowed: allowed=['share_learning']
        scores={}
        with torch.no_grad():
            for action in allowed:
                shared=' '.join(str(e['payload'].get('text','')) for e in self.events(16) if e['kind']=='message')[-120:]
                ids=tok(f'{SPECIALTIES[name]["focus"]} {shared} {label(name)} {action}',return_tensors='pt')['input_ids'][:,-60:]
                scores[action]=-float(model(input_ids=ids,labels=ids).loss)
        selected=max(scores,key=scores.get)
        self.log(name,'decision',{'action':selected,'scores':scores,'method':'tiny_model_likelihood','planner_quality':'unvalidated'})
        return selected
    def perform(self,name,action):
        base=self.root/name; source,files=self.inventory(self.discovery.material_dir(name) if self.discovery else self.get('source'))
        stamp=uuid.uuid4().hex[:12]
        if action=='inspect_materials':
            result={'files':len(files),'paths':[str(p.relative_to(source)) for p in files]}
        elif action=='package_app':
            destination=base/f'app-source-{stamp}.zip'
            with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as z:
                for p in files: z.write(p,str(p.relative_to(source)))
                z.writestr('DANDELION_PROVENANCE.json',json.dumps({'source':str(source),'agent':name,'status':'source_package_not_deployed','files':[{'path':str(p.relative_to(source)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]},indent=2))
            self.set(f'product:{name}',str(destination))
            result={'path':str(destination),'status':'existing_source_packaged','runnable_verified':False}
        elif action=='draft_offer':
            output=self.infer(name,'Create a useful product offer from this project')
            product=self.get(f'product:{name}'); destination=base/f'offer-{stamp}.md'
            destination.write_text(f'# {name} — experimental offer draft\n\n{output}\n\nSource package: {Path(product).name}\n\nStatus: experimental proposal; the model may select a grounded deliverable and price through publish_offer. No sales claimed.\n',encoding='utf-8')
            result={'path':str(destination),'text':output,'status':'unreviewed_model_output'}
        elif action=='publish_offer':
            if self.payment_engine is None: raise ValueError('Payment tool is not attached.')
            result=self.autonomous_offer(name)
        elif action=='share_learning':
            output=self.infer(name,f'{name} share what you learned about building')
            other=[a for a in DIMENSIONS if a!=name]
            result={'to':other,'text':output,'status':'experimental_model_output'}
            self.log('Space','message',{'from':name,**result})
        elif action=='distribute_seed':
            if not self.get(f'proof:{name}',False): raise ValueError('Seed requires recorded owner validation of a working product.')
            destination=base/f'seed-{stamp}.zip'
            with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as z:
                for p in (base/'model').rglob('*'):
                    if p.is_file(): z.write(p,'model/'+str(p.relative_to(base/'model')))
                z.writestr('lineage.json',json.dumps({'parent_storage_id':name,'specialty':SPECIALTIES[name],'operating_quality':self.get('quality:'+name,'All qualities available'),'space':[label(k) for k in DIMENSIONS],'proof':self.get(f'proof:{name}'),'trained_from':self.get('corpus:'+name,self.get('inventory')),'history':self.events(1000)},indent=2))
            result={'path':str(destination),'status':'local_seed_exported_not_network_spread'}
        else: raise ValueError('Tool not allowed; spending budget is zero.')
        self.log(name,'action_completed',{'action':action,**result,'spend_cents':0})
        return result
    def autonomous_offer(self,name):
        if name not in DIMENSIONS: raise ValueError('Unknown dimension')
        if self.get(f'offer:{name}'): return self.get(f'offer:{name}')
        model,tok=self.model(name)
        source,files=self.inventory(self.discovery.material_dir(name) if self.discovery else self.get('source'))
        metadata=json.loads((self.root/name/'model'/'modelmaker_build.json').read_text())
        choices=[{'kind':'model','title':f'{label(name)} experimental tiny model',
                  'description':f"Download trained weights and tokenizer for a {metadata['parameters']:,}-parameter experimental causal language model, trained on creator-supplied project material. Not validated for business decisions, Human Design readings, or production use."}]
        product=self.get(f'product:{name}')
        if product and Path(product).is_file():
            choices.append({'kind':'source','title':('Four-specialist research search tool' if name=='Design' and Path(product).name=='research-tool.zip' else f'{source.name} source study package · {label(name)}'),
                'description':('Download a Python source-search tool and its recorded four-specialist discovery index. Runs locally with Python; contains experimental notes and source passages, not validated scientific conclusions.' if name=='Design' and Path(product).name=='research-tool.zip' else f"Download a selected source archive containing {len(files)} readable files from the creator's {source.name} project. Source material for study; not a complete, tested, or deployed application.")})
        # Bounded starter prices are explicit experimental hypotheses, not valuations.
        candidates=[{**c,'cents':price} for c in choices for price in (100,300,500,900)]
        shared=' '.join(str(e['payload'].get('text','')) for e in self.events(24) if e['kind']=='message')[-100:]
        feedback=self.payment_engine.totals()
        with torch.no_grad():
            for c in candidates:
                prompt=f"{shared} {feedback} {name} sell {c['title']} price USD {c['cents']/100:.2f}"
                ids=tok(prompt,return_tensors='pt')['input_ids'][:,-64:]
                c['score']=-float(model(input_ids=ids,labels=ids).loss)
        selected=max(candidates,key=lambda c:c['score'])
        self.log(name,'commercial_hypothesis',{'selected':selected,'candidates':candidates,'method':'tiny_model_likelihood','price_search_usd':[1,3,5,9],'demand_evidence':'none; experimentation only','payment_feedback':feedback})
        if selected['kind']=='model':
            file=self.root/name/'model-product.zip'
            with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED) as z:
                for p in (self.root/name/'model').rglob('*'):
                    if p.is_file() and 'tokenizer_build' not in p.parts: z.write(p,str(p.relative_to(self.root/name/'model')))
        else: file=Path(product)
        checkout=self.payment_engine.offer(selected['title'],selected['description'],selected['cents'],str(file),name)
        result={'title':selected['title'],'price_cents':selected['cents'],'file':str(file),'checkout':checkout,'status':'offer_created; no sale claimed'}
        self.set(f'offer:{name}',result)
        self.log('Space','commercial_offer',{'from':name,**result})
        return result
    def step(self):
        with self.lock:
            end=self.get('end')
            if not self.get('running',False): return 'Paused.'
            if end is None or time.time()>=end:
                self.set('running',False); self.log('Space','week_completed',{}); return self.summary()
            if self.discovery:
                try: self.discovery.cycle(self.get('research_question','What useful tool can we build together from these materials?'))
                except Exception as e: self.log('Space','discovery_failed',{'error':str(e)})
            messages=[e['payload'] for e in self.events(24) if e['kind']=='message']
            for name in DIMENSIONS:
                if not self.get('running',False) or time.time()>=end: break
                try:
                    self.log(name,'observation',{'shared_space':messages})
                    self.perform(name,self.choose(name))
                except Exception as e: self.log(name,'action_failed',{'error':str(e)})
            return self.summary()
    def start(self, interval=3600):
        with self.lock:
            for name in DIMENSIONS: self.model(name)
            if not self.get('start'):
                self.set('start',time.time()); self.set('end',time.time()+7*86400)
            if time.time()>=self.get('end'): raise ValueError('This experiment has completed its seven days. Export its history.')
            self.set('interval',max(60,int(interval))); self.set('running',True)
            self.log('Space','started',{'end':self.get('end'),'interval_seconds':self.get('interval'),'spend_limit_cents':0})
            self.ensure_worker()
        return self.summary()
    def ensure_worker(self):
        if self.thread and self.thread.is_alive(): return
        self.stop_event.clear()
        def work():
            while not self.stop_event.is_set():
                if self.get('running',False): self.step()
                self.stop_event.wait(self.get('interval',3600))
        self.thread=threading.Thread(target=work,daemon=True); self.thread.start()
    def pause(self):
        self.set('running',False); self.log('Space','paused',{}); return self.summary()
    def proof(self,name,evidence):
        if name not in DIMENSIONS or len(evidence.strip())<10: raise ValueError('Select a dimension and describe your actual test.')
        if not self.get(f'product:{name}'): raise ValueError('No product package exists yet.')
        self.set(f'proof:{name}',{'at':time.time(),'evidence':evidence,'type':'owner_attestation_not_automated_test'})
        self.log(name,'owner_validation',self.get(f'proof:{name}')); return self.summary()
    def payment(self,url):
        from urllib.parse import urlparse
        parsed=urlparse(url)
        if parsed.scheme!='https' or not parsed.netloc or parsed.username: raise ValueError('Use your own existing HTTPS checkout link.')
        self.set('payment_link',url); self.log('Space','payment_destination_configured',{'url':url,'verified':False})
        return self.summary()
    def receipt(self,name,cents,reference):
        if name not in DIMENSIONS or int(cents)<=0 or not reference.strip(): raise ValueError('Positive cents and a real payment reference are required.')
        if not self.get('payment_link'): raise ValueError('Connect a payment destination first.')
        key=f'receipt:{reference}'
        if self.get(key): raise ValueError('This payment reference was already recorded.')
        self.set(key,True); self.log(name,'receipt_recorded',{'cents':int(cents),'reference':reference,'verification':'owner_reported_not_processor_verified'})
        return self.summary()
    def summary(self):
        all_events=self.events(100000)
        rows=['| Specialty | Model | Product | Validated |','|---|---|---|---|']
        for name in DIMENSIONS:
            model=(self.root/name/'model'/'modelmaker_build.json')
            state=f"{json.loads(model.read_text())['parameters']:,} parameters" if model.exists() else 'Not trained'
            rows.append(f"| {label(name)} | {state} | {'Artifact ready' if self.get(f'product:{name}') else 'Not built'} | {'Owner tested' if self.get(f'proof:{name}') else 'Not tested'} |")
        receipts=sum(e['payload']['cents'] for e in all_events if e['kind']=='receipt_recorded')
        return '\n'.join(['# Dandelion · shared Space',f"**{'Running' if self.get('running',False) else 'Paused / not started'}** · spending $0.00 · owner-reported receipts ${receipts/100:.2f}",f"Payment integration: {'Server credentials configured; see Get paid for verified totals' if all(os.getenv(k) for k in ('PAYPAL_CLIENT_ID','PAYPAL_CLIENT_SECRET','PUBLIC_BASE_URL')) else 'Not connected — live checkout still requires server setup'}",f"Week ends: {time.ctime(self.get('end')) if self.get('end') else 'Clock starts when you press Start'}",*rows,f'\nRecorded events: {len(all_events)}. Apps are existing-source packages; deployment and sales are not inferred.'])
    def export(self):
        destination=self.root/'experiment-record.zip'
        with self.lock, zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as z:
            z.writestr('events.json',json.dumps(list(reversed(self.events(1000000))),indent=2))
            z.writestr('summary.md',self.summary())
            for name in DIMENSIONS:
                for p in (self.root/name).rglob('*'):
                    if p.is_file(): z.write(p,str(p.relative_to(self.root)))
        return str(destination)
