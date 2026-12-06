import { mapServerTimelineToUi, mapTimelineToExportGroups } from './episodeTimelineMap.mjs';

export const maxBytes=500_000;
const maxShots=120;
const empty=()=>({resolution:'FHD',segments:[]});
let timeline=empty();

const record=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
export function safeMediaRef(input){
  const s=String(input??'').trim();
  if(!s) return null;
  if(s.length>1800||/[\\\x00-\x1f\x7f]/.test(s)||/^\/\//.test(s)) throw new Error('Use a local file name or an HTTP(S) media reference.');
  if(/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(s)){
    const url=new URL(s);
    if(!['http:','https:'].includes(url.protocol)||url.username||url.password)
      throw new Error('Use a local file name or an HTTP(S) media reference.');
  }else if(s.split('/').some(part=>part==='..')) throw new Error('Use a file name rather than a parent directory path.');
  return s;
}
export function validateTimeline(input){
  if(!record(input)||!Array.isArray(input.segments)||input.segments.length>maxShots)
    throw new Error('Choose an AID timeline JSON file with up to 120 shots.');
  const t=structuredClone(input),ids=new Set();
  for(const shot of t.segments){
    if(!record(shot)||!Number.isSafeInteger(Number(shot.storyboardId))||Number(shot.storyboardId)<=0||ids.has(Number(shot.storyboardId)))
      throw new Error('Every shot needs a different positive storyboard ID.');
    shot.storyboardId=Number(shot.storyboardId);ids.add(shot.storyboardId);
    for(const field of ['video','voice','subtitle']){
      if(shot[field]!=null&&!record(shot[field])) throw new Error('A timeline track is malformed.');
    }
    for(const field of ['video','voice']){
      const item=shot[field];
      if(item) item.url=safeMediaRef(item.url);
    }
    const seconds=shot.video?.durationSeconds;
    if(seconds!=null&&(!Number.isFinite(Number(seconds))||Number(seconds)<0||Number(seconds)>14400))
      throw new Error('A shot duration must be between 0 and four hours.');
    if(shot.subtitle?.cues!=null&&(!Array.isArray(shot.subtitle.cues)||shot.subtitle.cues.length>200||shot.subtitle.cues.some(c=>!record(c))))
      throw new Error('A subtitle track is malformed or has more than 200 cues.');
  }
  if(t.bgm){
    if(!record(t.bgm))throw new Error('The music track is malformed.');
    t.bgm.url=safeMediaRef(t.bgm.url);
  }
  return t;
}
export function classify(t){
  const ui=mapServerTimelineToUi(t), plan=mapTimelineToExportGroups(t);
  return {ui,plan,total:ui.videoClips.reduce((n,v)=>n+v.duration,0)};
}
export function moveShot(t,from,to){
  if(!Number.isInteger(from)||!Number.isInteger(to)||from<0||to<0||from>=t.segments.length||to>=t.segments.length) return t;
  const next=structuredClone(t);
  const [shot]=next.segments.splice(from,1);
  next.segments.splice(to,0,shot);
  for(const [i,s] of next.segments.entries())s.sortOrder=i+1;
  return next;
}

function downloadJson(name,data){
  const href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json'}));
  const link=document.createElement('a');
  link.download=name;link.href=href;link.click();setTimeout(()=>URL.revokeObjectURL(href),5000);
}
function init(){
  const $=id=>document.getElementById(id);
  const element=(tag,body)=>{const n=document.createElement(tag);n.textContent=body;return n;};
  const status=s=>{$('board-status').textContent=s;};
  function render(){
    const {ui,plan,total}=classify(timeline);
    $('board-summary').textContent=ui.videoClips.length+' shots · '+total.toFixed(2)+' seconds · '+ui.subtitleItems.length+' caption cues · '+plan.groups.length+' media groups';
    $('save-timeline').disabled=!timeline.segments.length;$('save-plan').disabled=!plan.groups.length;
    $('rows').replaceChildren();
    if(!ui.videoClips.length)$('rows').append(element('p','No shots yet. Add one or open an AID timeline.'));
    ui.videoClips.forEach((clip,i)=>{
      const card=element('article','');
      card.append(element('h3','Shot '+(i+1)+' · ID '+clip.storyboardId),
        element('p',clip.start.toFixed(2)+'s → '+(clip.start+clip.duration).toFixed(2)+'s · '+(clip.url||'No media reference')),
      );
      for(const sub of ui.subtitleItems.filter(x=>x.videoClipId===clip.id))
        card.append(element('p',sub.start.toFixed(2)+'s: '+sub.text));
      const track=ui.voiceItems.find(x=>x.videoClipId===clip.id);
      if(track)card.append(element('p','Voice · '+track.url));
      const row=element('div','');row.className='row';
      for(const [delta,label] of [[-1,'Move earlier'],[1,'Move later']]){
        const button=element('button',label);button.type='button';button.disabled=i+delta<0||i+delta>=ui.videoClips.length;
        button.onclick=()=>{timeline=moveShot(timeline,i,i+delta);render();status('Shot moved in the draft.');};
        row.append(button);
      }
      const edit=element('button','Edit shot');edit.type='button';row.append(edit);
      edit.onclick=()=>{
        const shot=timeline.segments[i];
        $('shot-index').value=shot.storyboardId;$('shot-video').value=shot.video?.url||'';$('shot-voice').value=shot.voice?.url||'';
        $('shot-seconds').value=clip.duration;$('shot-caption').value=shot.subtitle?.text||'';
        $('keep-shot').textContent='Save shot edit';$('shot-video').focus();
      };
      card.append(row);$('rows').append(card);
    });
  }
  $('read-timeline').onsubmit=async e=>{
    e.preventDefault();
    const file=$('timeline-file').files[0];
    try{
      if(!file||file.size>maxBytes)throw new Error('Choose a timeline JSON file under 500 KB.');
      const next=validateTimeline(JSON.parse(await file.text()));
      if(timeline.segments.length&&!$('replace-timeline').checked)throw new Error('Confirm replacing the open draft, or export it first.');
      timeline=next;$('replace-timeline').checked=false;
      $('shot-form').reset();$('keep-shot').textContent='Add shot';
      render();status('Timeline opened locally. The original file is unchanged.');
    }catch(error){status(error.message);}
  };
  $('shot-form').onsubmit=e=>{
    e.preventDefault();
    try{
      const idInput=$('shot-index').value;
      const index=idInput===''?timeline.segments.length:timeline.segments.findIndex(s=>s.storyboardId===Number(idInput));
      if(index<0)throw new Error('That shot is no longer in the draft. Clear the form and choose a shot.');
      if(index>=maxShots)throw new Error('The timeline can hold at most 120 shots.');
      const existing=timeline.segments[index];
      const id=existing?.storyboardId??Math.max(0,...timeline.segments.map(s=>s.storyboardId))+1;
      const draft=structuredClone(timeline);
      draft.segments[index]={...existing,storyboardId:id,sortOrder:index+1,
        video:{...existing?.video,url:safeMediaRef($('shot-video').value),durationSeconds:Number($('shot-seconds').value)},
        voice:{...existing?.voice,url:safeMediaRef($('shot-voice').value)},
        subtitle:{...existing?.subtitle,text:$('shot-caption').value||null}};
      timeline=validateTimeline(draft);
      $('shot-form').reset();$('keep-shot').textContent='Add shot';
      render();status('Shot saved in this draft. Export a copy to keep it.');
    }catch(error){status(error.message);}
  };
  $('cancel-edit').onclick=()=>{$('shot-form').reset();$('keep-shot').textContent='Add shot';};
  $('save-timeline').onclick=()=>downloadJson('automind-storyboard.timeline.json',timeline);
  $('save-plan').onclick=()=>downloadJson('automind-storyboard.compose.json',classify(timeline).plan);
  render();
}
if(typeof document!=='undefined')init();
