import type { AppKind } from './compiler'

function escapeHtml(value: string): string {
  return value.replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char] || char)
}

const COMMON_CSS = `
:root{color-scheme:dark;--bg:#101c25;--panel:#172833;--panel2:#1d303d;--text:#e3f0f1;--muted:#a9c0c4;--line:#34505d;--cyan:#4ed3fb;--violet:#c187ed;--pink:#ff6fae;--ok:#7ce3b1;--danger:#ff9b9b;--shadow:0 24px 70px rgba(2,10,16,.28)}
:root.light{color-scheme:light;--bg:#edf4f5;--panel:#f8fbfc;--panel2:#e3edef;--text:#18313a;--muted:#4b6870;--line:#b7ccd2;--cyan:#006f91;--violet:#77459c;--pink:#a62d62;--ok:#16724a;--danger:#a02d35;--shadow:0 24px 70px rgba(23,52,62,.12)}
*{box-sizing:border-box}html{min-height:100%;scroll-behavior:smooth}body{margin:0;min-height:100dvh;background:var(--bg);color:var(--text);font-family:Figtree,"Avenir Next",sans-serif;font-size:16px;line-height:1.55;background-image:radial-gradient(circle at 12% 0%,rgba(170,81,212,.16),transparent 34%),radial-gradient(circle at 90% 14%,rgba(78,211,251,.11),transparent 32%)}
button,input,textarea,select{font:inherit}button,a,input,textarea,select{-webkit-tap-highlight-color:transparent}button{cursor:pointer}button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible,select:focus-visible{outline:3px solid var(--cyan);outline-offset:3px}button:disabled{cursor:not-allowed;opacity:.5}button:active:not(:disabled){transform:scale(.97)}
.appbar{min-height:72px;padding:12px clamp(16px,4vw,48px);display:flex;align-items:center;justify-content:space-between;gap:12px;border-bottom:1px solid var(--line);background:color-mix(in srgb,var(--bg) 88%,transparent);position:relative;top:0;z-index:5;backdrop-filter:blur(16px)}.brand{display:flex;align-items:center;gap:10px;color:var(--text);text-decoration:none;font-weight:700;min-width:0}.brand span:last-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.mark{display:grid;place-items:center;width:38px;height:38px;flex:0 0 auto;border:1px solid var(--cyan);color:var(--cyan);font-family:"JetBrains Mono",monospace;font-size:12px;transform:rotate(45deg)}.mark i{font-style:normal;transform:rotate(-45deg)}.actions{display:flex;gap:8px;align-items:center}.btn,.iconbtn{min-height:44px;border:1px solid var(--line);background:var(--panel);color:var(--text);padding:10px 15px;border-radius:5px;transition:background-color .2s,border-color .2s,transform .08s}.btn:hover,.iconbtn:hover{border-color:var(--cyan);background:var(--panel2)}.primary{background:var(--cyan);border-color:var(--cyan);color:#102630;font-weight:750}.primary:hover{background:#83e2fc;color:#102630}.danger{color:var(--danger)}
.shell{width:min(1040px,100%);margin:0 auto;padding:40px 16px 64px}.hero{display:grid;grid-template-columns:1fr;gap:12px;margin-bottom:32px}.kicker{margin:0;color:var(--cyan);font:700 12px/1.4 "JetBrains Mono",monospace;letter-spacing:.12em;text-transform:uppercase}.hero h1{font-size:clamp(34px,8vw,64px);line-height:1.02;letter-spacing:-.045em;margin:0;max-width:15ch}.hero p:last-child{margin:0;color:var(--muted);max-width:62ch}.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:20px;box-shadow:var(--shadow)}.panel+.panel{margin-top:16px}.row{display:flex;flex-wrap:wrap;gap:10px}.row>*{min-width:0}label{display:block;font-weight:650;margin-bottom:7px}input,textarea,select{width:100%;min-height:46px;border:1px solid var(--line);background:var(--bg);color:var(--text);border-radius:5px;padding:11px 12px}textarea{min-height:110px;resize:vertical}.field{flex:1 1 180px}.grow{flex:1 1 220px}.toolbar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin:20px 0 12px}.segmented{display:flex;gap:6px;flex-wrap:wrap}.segmented .btn[aria-pressed="true"]{border-color:var(--violet);color:var(--violet);background:var(--panel2)}.summary{color:var(--muted);margin:0}.list{display:grid;gap:8px}.item{display:flex;align-items:center;gap:12px;padding:13px 0;border-top:1px solid var(--line)}.item:first-child{border-top:0}.item .content{flex:1;min-width:0}.item h3,.item p{margin:0}.item .meta{color:var(--muted);font-size:13px;margin-top:4px}.done{text-decoration:line-through;color:var(--muted)}input[type="checkbox"]{width:24px;height:24px;min-height:24px;accent-color:var(--cyan);flex:0 0 auto}.empty{padding:32px 12px;text-align:center;color:var(--muted);border:1px dashed var(--line);border-radius:6px}.statline{display:flex;gap:20px;flex-wrap:wrap;margin:16px 0}.stat{min-width:100px}.stat strong{display:block;font:700 30px/1.1 "JetBrains Mono",monospace;color:var(--cyan)}.stat span{color:var(--muted);font-size:13px}.footer{padding:24px 16px calc(24px + env(safe-area-inset-bottom));text-align:center;color:var(--muted);font-size:13px;border-top:1px solid var(--line)}
.habit{padding:16px 0;border-top:1px solid var(--line)}.habit:first-child{border-top:0}.habit-head{display:flex;justify-content:space-between;gap:12px;align-items:start;margin-bottom:12px}.habit-head h3{margin:0}.streak{color:var(--cyan);font:600 12px "JetBrains Mono",monospace}.week{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px}.day{min-height:52px;padding:4px 1px;border:1px solid var(--line);background:var(--bg);color:var(--muted);border-radius:5px;font-size:11px}.day span{display:block;font:700 14px "JetBrains Mono",monospace;color:var(--text)}.day[aria-pressed="true"]{background:var(--violet);border-color:var(--violet);color:#fff}.day[aria-pressed="true"] span{color:#fff}
.timer{text-align:center;padding:28px 12px}.dial{width:min(270px,78vw);aspect-ratio:1;margin:20px auto;display:grid;place-items:center;border-radius:50%;background:conic-gradient(var(--cyan) var(--progress,0%),var(--panel2) 0);position:relative}.dial:before{content:"";position:absolute;inset:10px;border-radius:50%;background:var(--panel)}.time{position:relative;font:700 clamp(42px,12vw,64px)/1 "JetBrains Mono",monospace;letter-spacing:-.06em}.timer-controls{display:flex;justify-content:center;gap:10px;flex-wrap:wrap}.quiz-question{font-size:24px;line-height:1.25;margin:8px 0 22px}.answers{display:grid;gap:10px}.answer{text-align:left;min-height:52px}.answer.correct{border-color:var(--ok);color:var(--ok)}.answer.incorrect{border-color:var(--danger);color:var(--danger)}.feedback{min-height:28px;color:var(--muted);margin:16px 0}.amount{font:700 22px "JetBrains Mono",monospace;white-space:nowrap}
@media(min-width:760px){.appbar{position:sticky}.shell{padding-top:64px}.hero{grid-template-columns:1.2fr .8fr;align-items:end}.hero .kicker{grid-column:1/-1}.panel{padding:28px}.appbar .btn{min-height:40px}.mark{width:34px;height:34px}}
@media(max-width:520px){.appbar{align-items:center}.appbar .actions{flex-direction:row;align-items:center;flex-shrink:0}.appbar .btn{font-size:11px;padding:6px 8px;min-height:38px}.brand{margin-top:0;flex:1}.shell{padding-top:24px}.hero{margin-bottom:24px}.hero h1{font-size:36px}.row>.primary{width:100%}.item{align-items:flex-start}.item .btn{padding:8px 10px}.week{gap:3px}.day{font-size:10px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}
`

const COMMON_SCRIPT = `
const KEY = 'instruction-foundry-${'kind'}-v1';
function load(){try{return JSON.parse(localStorage.getItem(KEY))}catch(error){return null}}
function save(){localStorage.setItem(KEY,JSON.stringify(state))}
function esc(value){return String(value).replace(/[&<>"']/g,function(char){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]})}
function exportData(){const blob=new Blob([JSON.stringify(state,null,2)],{type:'application/json'});const url=URL.createObjectURL(blob);const link=document.createElement('a');link.href=url;link.download=document.title.toLowerCase().replace(/[^a-z0-9]+/g,'-')+'-data.json';link.click();setTimeout(function(){URL.revokeObjectURL(url)},1000)}
document.getElementById('export').addEventListener('click',exportData);
const savedTheme=localStorage.getItem(KEY+'-theme');
if(savedTheme==='light'){document.documentElement.classList.add('light')}
function updateThemeLabel(){document.getElementById('theme').textContent=document.documentElement.classList.contains('light')?'Dark theme':'Light theme'}
updateThemeLabel();
document.getElementById('theme').addEventListener('click',function(){const light=document.documentElement.classList.toggle('light');localStorage.setItem(KEY+'-theme',light?'light':'dark');updateThemeLabel()});
`

function taskBlueprint(): { body: string; script: string } {
  return {
    body: `
<section class="hero"><p class="kicker">Local task console</p><h1>Make the next move visible.</h1><p>A focused task list with honest local persistence. Nothing leaves this browser.</p></section>
<section class="panel"><form id="task-form"><label for="task-input">New task</label><div class="row"><input class="grow" id="task-input" maxlength="120" required placeholder="What needs doing?"><button class="btn primary" type="submit">Add task</button></div></form><div class="toolbar"><div class="segmented" aria-label="Task filters"><button class="btn" data-filter="all" aria-pressed="true">All</button><button class="btn" data-filter="open" aria-pressed="false">Open</button><button class="btn" data-filter="done" aria-pressed="false">Done</button></div><p class="summary" id="task-summary"></p></div><div class="list" id="task-list"></div></section>`,
    script: `
let state=load()||{tasks:[],filter:'all'};
function render(){const visible=state.tasks.filter(function(task){return state.filter==='all'||(state.filter==='done'?task.done:!task.done)});document.getElementById('task-list').innerHTML=visible.length?visible.map(function(task){return '<article class="item"><input type="checkbox" data-toggle="'+task.id+'" '+(task.done?'checked':'')+' aria-label="Complete '+esc(task.text)+'"><div class="content"><p class="'+(task.done?'done':'')+'">'+esc(task.text)+'</p><p class="meta">'+new Date(task.created).toLocaleDateString()+'</p></div><button class="btn danger" data-delete="'+task.id+'">Delete</button></article>'}).join(''):'<div class="empty">No tasks in this view. Add one above.</div>';const open=state.tasks.filter(function(task){return !task.done}).length;document.getElementById('task-summary').textContent=open+' open · '+state.tasks.length+' total';document.querySelectorAll('[data-filter]').forEach(function(button){button.setAttribute('aria-pressed',String(button.dataset.filter===state.filter))})}
document.getElementById('task-form').addEventListener('submit',function(event){event.preventDefault();const input=document.getElementById('task-input');const text=input.value.trim();if(!text)return;state.tasks.unshift({id:Date.now().toString(36),text:text,done:false,created:Date.now()});input.value='';save();render()});
document.querySelector('.segmented').addEventListener('click',function(event){const button=event.target.closest('[data-filter]');if(!button)return;state.filter=button.dataset.filter;save();render()});
document.getElementById('task-list').addEventListener('change',function(event){const id=event.target.dataset.toggle;if(!id)return;const task=state.tasks.find(function(item){return item.id===id});if(task){task.done=event.target.checked;save();render()}});
document.getElementById('task-list').addEventListener('click',function(event){const button=event.target.closest('[data-delete]');if(!button)return;state.tasks=state.tasks.filter(function(task){return task.id!==button.dataset.delete});save();render()});render();`,
  }
}

function habitBlueprint(): { body: string; script: string } {
  return {
    body: `
<section class="hero"><p class="kicker">Seven-day practice field</p><h1>Small signals become a rhythm.</h1><p>Create practices and tap a day to record a check-in. Dates cover today and the previous six days.</p></section>
<section class="panel"><form id="habit-form"><label for="habit-input">New habit</label><div class="row"><input class="grow" id="habit-input" maxlength="60" required placeholder="Read for twenty minutes"><button class="btn primary" type="submit">Add habit</button></div></form><div class="statline"><div class="stat"><strong id="today-count">0</strong><span>check-ins today</span></div><div class="stat"><strong id="habit-count">0</strong><span>active habits</span></div></div><div id="habit-list"></div></section>`,
    script: `
let state=load()||{habits:[{id:'move',name:'Move',checks:{}},{id:'read',name:'Read',checks:{}}]};
function dateAt(offset){const date=new Date();date.setHours(12,0,0,0);date.setDate(date.getDate()-offset);return date}
function keyAt(offset){const date=dateAt(offset);return date.getFullYear()+'-'+String(date.getMonth()+1).padStart(2,'0')+'-'+String(date.getDate()).padStart(2,'0')}
function streak(habit){let count=0;for(let index=0;index<365;index++){if(habit.checks[keyAt(index)]){count++}else if(index>0){break}else if(!habit.checks[keyAt(0)]){continue}}return count}
function render(){document.getElementById('habit-count').textContent=state.habits.length;document.getElementById('today-count').textContent=state.habits.filter(function(habit){return habit.checks[keyAt(0)]}).length;document.getElementById('habit-list').innerHTML=state.habits.length?state.habits.map(function(habit){let days='';for(let index=6;index>=0;index--){const key=keyAt(index);const date=dateAt(index);const active=Boolean(habit.checks[key]);days+='<button class="day" data-habit="'+habit.id+'" data-date="'+key+'" aria-pressed="'+active+'" aria-label="'+esc(habit.name)+' '+date.toLocaleDateString()+'">'+date.toLocaleDateString(undefined,{weekday:'narrow'})+'<span>'+date.getDate()+'</span></button>'}return '<article class="habit"><div class="habit-head"><div><h3>'+esc(habit.name)+'</h3><span class="streak">'+streak(habit)+' day streak</span></div><button class="btn danger" data-delete="'+habit.id+'">Delete</button></div><div class="week">'+days+'</div></article>'}).join(''):'<div class="empty">No habits yet. Add your first practice above.</div>'}
document.getElementById('habit-form').addEventListener('submit',function(event){event.preventDefault();const input=document.getElementById('habit-input');const name=input.value.trim();if(!name)return;state.habits.push({id:Date.now().toString(36),name:name,checks:{}});input.value='';save();render()});
document.getElementById('habit-list').addEventListener('click',function(event){const day=event.target.closest('[data-habit]');if(day){const habit=state.habits.find(function(item){return item.id===day.dataset.habit});if(habit){if(habit.checks[day.dataset.date]){delete habit.checks[day.dataset.date]}else{habit.checks[day.dataset.date]=true}save();render()}return}const del=event.target.closest('[data-delete]');if(del){state.habits=state.habits.filter(function(habit){return habit.id!==del.dataset.delete});save();render()}});render();`,
  }
}

function notesBlueprint(): { body: string; script: string } {
  return {
    body: `
<section class="hero"><p class="kicker">Local field journal</p><h1>Keep the thought. Find it later.</h1><p>Timestamped notes with instant search and portable data.</p></section>
<section class="panel"><form id="note-form"><div class="row"><div class="field"><label for="note-title">Title</label><input id="note-title" maxlength="80" required placeholder="Observation"></div></div><label for="note-body" style="margin-top:14px">Entry</label><textarea id="note-body" maxlength="3000" required placeholder="Write what matters…"></textarea><div class="row" style="margin-top:12px"><button class="btn primary" type="submit">Save note</button></div></form></section>
<section class="panel"><label for="note-search">Search notes</label><input id="note-search" type="search" placeholder="Title or entry text"><div class="toolbar"><p class="summary" id="note-summary"></p></div><div class="list" id="note-list"></div></section>`,
    script: `
let state=load()||{notes:[],query:''};
function render(){const query=state.query.toLowerCase();const visible=state.notes.filter(function(note){return !query||(note.title+' '+note.body).toLowerCase().includes(query)});document.getElementById('note-summary').textContent=visible.length+' shown · '+state.notes.length+' saved';document.getElementById('note-list').innerHTML=visible.length?visible.map(function(note){return '<article class="item"><div class="content"><h3>'+esc(note.title)+'</h3><p class="meta">'+new Date(note.created).toLocaleString()+'</p><p style="white-space:pre-wrap;margin-top:10px">'+esc(note.body)+'</p></div><button class="btn danger" data-delete="'+note.id+'">Delete</button></article>'}).join(''):'<div class="empty">No matching notes. Write a new entry above.</div>'}
document.getElementById('note-form').addEventListener('submit',function(event){event.preventDefault();const title=document.getElementById('note-title');const body=document.getElementById('note-body');if(!title.value.trim()||!body.value.trim())return;state.notes.unshift({id:Date.now().toString(36),title:title.value.trim(),body:body.value.trim(),created:Date.now()});title.value='';body.value='';save();render()});
document.getElementById('note-search').addEventListener('input',function(event){state.query=event.target.value;save();render()});
document.getElementById('note-list').addEventListener('click',function(event){const button=event.target.closest('[data-delete]');if(!button)return;state.notes=state.notes.filter(function(note){return note.id!==button.dataset.delete});save();render()});
document.getElementById('note-search').value=state.query;render();`,
  }
}

function focusBlueprint(): { body: string; script: string } {
  return {
    body: `
<section class="hero"><p class="kicker">Attention timer</p><h1>Give one thing a clear field.</h1><p>The timer uses an end timestamp, so switching tabs does not slow it down.</p></section>
<section class="panel timer"><label for="duration">Session length</label><select id="duration"><option value="15">15 minutes</option><option value="25" selected>25 minutes</option><option value="45">45 minutes</option></select><div class="dial" id="dial"><div class="time" id="time" aria-live="polite">25:00</div></div><div class="timer-controls"><button class="btn primary" id="start">Start</button><button class="btn" id="reset">Reset</button></div><div class="statline" style="justify-content:center"><div class="stat"><strong id="sessions">0</strong><span>sessions completed</span></div></div><p class="summary" id="timer-status" aria-live="polite">Ready when you are.</p></section>`,
    script: `
let state=load()||{minutes:25,remaining:1500,running:false,endAt:null,sessions:0};
let interval=null;
function render(){const remaining=Math.max(0,Math.ceil(state.remaining));const mins=Math.floor(remaining/60);const secs=remaining%60;document.getElementById('time').textContent=String(mins).padStart(2,'0')+':'+String(secs).padStart(2,'0');document.getElementById('sessions').textContent=state.sessions;document.getElementById('duration').value=String(state.minutes);document.getElementById('duration').disabled=state.running;document.getElementById('start').textContent=state.running?'Pause':(state.remaining<state.minutes*60&&state.remaining>0?'Resume':'Start');document.getElementById('dial').style.setProperty('--progress',(100*(1-state.remaining/(state.minutes*60)))+'%');document.getElementById('timer-status').textContent=state.running?'Session in progress.':(state.remaining===0?'Session complete.':'Ready when you are.')}
function tick(){if(!state.running)return;state.remaining=Math.max(0,(state.endAt-Date.now())/1000);if(state.remaining<=0){state.running=false;state.endAt=null;state.remaining=0;state.sessions++;clearInterval(interval);interval=null}save();render()}
function start(){if(state.running){tick();state.running=false;state.endAt=null;clearInterval(interval);interval=null}else{if(state.remaining<=0){state.remaining=state.minutes*60}state.running=true;state.endAt=Date.now()+state.remaining*1000;interval=setInterval(tick,250)}save();render()}
document.getElementById('start').addEventListener('click',start);
document.getElementById('reset').addEventListener('click',function(){state.running=false;state.endAt=null;state.remaining=state.minutes*60;clearInterval(interval);interval=null;save();render()});
document.getElementById('duration').addEventListener('change',function(event){if(state.running)return;state.minutes=Number(event.target.value);state.remaining=state.minutes*60;save();render()});
if(state.running&&state.endAt){state.remaining=Math.max(0,(state.endAt-Date.now())/1000);interval=setInterval(tick,250)}render();`,
  }
}

function quizBlueprint(): { body: string; script: string } {
  return {
    body: `
<section class="hero"><p class="kicker">Four-question signal test</p><h1>Answer. Read the signal. Try again.</h1><p>Starter science content is embedded in the source so every question remains editable.</p></section>
<section class="panel" id="quiz-panel"><p class="kicker" id="progress">Question 1 of 4</p><h2 class="quiz-question" id="question"></h2><div class="answers" id="answers"></div><p class="feedback" id="feedback" aria-live="polite"></p><div class="row"><button class="btn primary" id="next" disabled>Next question</button><button class="btn" id="restart">Restart</button></div></section>
<section class="panel"><div class="statline"><div class="stat"><strong id="best">0</strong><span>best score</span></div></div></section>`,
    script: `
const questions=[{q:'Which planet has the shortest day?',a:['Jupiter','Mars','Venus','Mercury'],correct:0,why:'Jupiter rotates in just under ten hours.'},{q:'What does DNA store?',a:['Only energy','Biological information','Light','Minerals'],correct:1,why:'DNA encodes biological information in nucleotide sequences.'},{q:'What is the SI unit of electric current?',a:['Volt','Watt','Ampere','Ohm'],correct:2,why:'The ampere is the SI base unit of electric current.'},{q:'Which process turns light into chemical energy in plants?',a:['Fermentation','Photosynthesis','Condensation','Diffusion'],correct:1,why:'Photosynthesis stores captured light energy in chemical bonds.'}];
let state=load()||{index:0,score:0,best:0,answered:false,selected:null,finished:false};
function render(){document.getElementById('best').textContent=state.best;const next=document.getElementById('next');if(state.finished){document.getElementById('progress').textContent='Run complete';document.getElementById('question').textContent='You scored '+state.score+' out of '+questions.length+'.';document.getElementById('answers').innerHTML='';document.getElementById('feedback').textContent=state.score===questions.length?'A clean signal. Every answer is correct.':'Review the explanations and run it again.';next.disabled=true;return}const item=questions[state.index];document.getElementById('progress').textContent='Question '+(state.index+1)+' of '+questions.length+' · Score '+state.score;document.getElementById('question').textContent=item.q;document.getElementById('answers').innerHTML=item.a.map(function(answer,index){let cls='btn answer';if(state.answered&&index===item.correct)cls+=' correct';if(state.answered&&index===state.selected&&index!==item.correct)cls+=' incorrect';return '<button class="'+cls+'" data-answer="'+index+'" '+(state.answered?'disabled':'')+'>'+esc(answer)+'</button>'}).join('');document.getElementById('feedback').textContent=state.answered?(state.selected===item.correct?'Correct. '+item.why:'Not this time. '+item.why):'Choose one answer.';next.disabled=!state.answered;next.textContent=state.index===questions.length-1?'See result':'Next question'}
document.getElementById('answers').addEventListener('click',function(event){const button=event.target.closest('[data-answer]');if(!button||state.answered)return;state.selected=Number(button.dataset.answer);state.answered=true;if(state.selected===questions[state.index].correct)state.score++;save();render()});
document.getElementById('next').addEventListener('click',function(){if(!state.answered)return;if(state.index===questions.length-1){state.finished=true;state.best=Math.max(state.best,state.score)}else{state.index++;state.answered=false;state.selected=null}save();render()});
document.getElementById('restart').addEventListener('click',function(){const best=state.best||0;state={index:0,score:0,best:best,answered:false,selected:null,finished:false};save();render()});render();`,
  }
}

function expensesBlueprint(): { body: string; script: string } {
  return {
    body: `
<section class="hero"><p class="kicker">Local spending ledger</p><h1>See where the value went.</h1><p>Log expenses, inspect the running total, and keep a portable record.</p></section>
<section class="panel"><form id="expense-form"><div class="row"><div class="field grow"><label for="expense-name">Description</label><input id="expense-name" required maxlength="90" placeholder="Train ticket"></div><div class="field"><label for="expense-amount">Amount</label><input id="expense-amount" required type="number" min="0.01" step="0.01" placeholder="24.50"></div><div class="field"><label for="expense-category">Category</label><select id="expense-category"><option>General</option><option>Food</option><option>Transport</option><option>Housing</option><option>Learning</option></select></div></div><div class="row" style="margin-top:14px"><button class="btn primary" type="submit">Add expense</button></div></form></section>
<section class="panel"><div class="statline"><div class="stat"><strong id="total">0.00</strong><span>total spending</span></div><div class="stat"><strong id="count">0</strong><span>entries</span></div></div><label for="expense-search">Search ledger</label><input id="expense-search" type="search" placeholder="Description or category"><div class="list" id="expense-list" style="margin-top:16px"></div></section>`,
    script: `
let state=load()||{expenses:[],query:''};
function money(value){return Number(value).toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2})}
function render(){const query=state.query.toLowerCase();const visible=state.expenses.filter(function(item){return !query||(item.name+' '+item.category).toLowerCase().includes(query)});const total=state.expenses.reduce(function(sum,item){return sum+Number(item.amount)},0);document.getElementById('total').textContent=money(total);document.getElementById('count').textContent=state.expenses.length;document.getElementById('expense-list').innerHTML=visible.length?visible.map(function(item){return '<article class="item"><div class="content"><h3>'+esc(item.name)+'</h3><p class="meta">'+esc(item.category)+' · '+new Date(item.created).toLocaleDateString()+'</p></div><span class="amount">'+money(item.amount)+'</span><button class="btn danger" data-delete="'+item.id+'">Delete</button></article>'}).join(''):'<div class="empty">No matching expenses. Add an entry above.</div>'}
document.getElementById('expense-form').addEventListener('submit',function(event){event.preventDefault();const name=document.getElementById('expense-name');const amount=document.getElementById('expense-amount');const category=document.getElementById('expense-category');const value=Number(amount.value);if(!name.value.trim()||!Number.isFinite(value)||value<=0)return;state.expenses.unshift({id:Date.now().toString(36),name:name.value.trim(),amount:value,category:category.value,created:Date.now()});name.value='';amount.value='';save();render()});
document.getElementById('expense-search').addEventListener('input',function(event){state.query=event.target.value;save();render()});
document.getElementById('expense-list').addEventListener('click',function(event){const button=event.target.closest('[data-delete]');if(!button)return;state.expenses=state.expenses.filter(function(item){return item.id!==button.dataset.delete});save();render()});
document.getElementById('expense-search').value=state.query;render();`,
  }
}

function commonScript(kind: AppKind): string {
  return COMMON_SCRIPT.replace("instruction-foundry-kind-v1", `instruction-foundry-${kind}-v1`)
}

export function createAppCode(kind: AppKind, title: string): string {
  const factories: Record<AppKind, () => { body: string; script: string }> = {
    tasks: taskBlueprint,
    habits: habitBlueprint,
    notes: notesBlueprint,
    focus: focusBlueprint,
    quiz: quizBlueprint,
    expenses: expensesBlueprint,
  }
  const blueprint = factories[kind]()
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#101c25">
<title>${escapeHtml(title)}</title>
<style>${COMMON_CSS}</style>
</head>
<body id="top">
<header class="appbar"><a class="brand" href="#top"><span class="mark"><i>IF</i></span><span>${escapeHtml(title)}</span></a><div class="actions"><button class="btn" id="theme" type="button">Light theme</button><button class="btn" id="export" type="button">Export JSON</button></div></header>
<main class="shell" id="${kind}-app">${blueprint.body}</main>
<footer class="footer">Generated by Instruction Foundry · Local-first · No remote assets</footer>
<script>${commonScript(kind)}${blueprint.script}</script>
</body>
</html>`
}
