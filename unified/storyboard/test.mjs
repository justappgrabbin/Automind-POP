import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { basename } from 'node:path';
import { classify,moveShot,validateTimeline,safeMediaRef } from './editor.mjs';

const manifest=JSON.parse(readFileSync(new URL('./upstream/PROVENANCE.json',import.meta.url)));
for(const file of manifest.files){
  const data=readFileSync(new URL('./upstream/'+basename(file.path),import.meta.url));
  assert.equal(data.byteLength,file.size);
  assert.equal(createHash('sha1').update('blob '+data.byteLength+'\0').update(data).digest('hex'),file.sha);
}
const raw={episodeId:23,resolution:'HD',segments:[
  {storyboardId:1,metadata:{preserved:'yes'},video:{url:'shots/first.mp4',durationSeconds:4,volume:50},subtitle:{cues:[
    {startSeconds:1,endSeconds:5,speaker:'Lena',text:'Cue'}, {startSeconds:2,endSeconds:1,text:'invalid cue'}]}},
  {storyboardId:2,video:{url:'shots/second.mp4',durationSeconds:3},voice:{url:'voice.wav',durationSeconds:1.25}}
],bgm:{url:'music.wav'}};
const clean=validateTimeline(raw), result=classify(clean);
assert.deepEqual(result.ui.videoClips.map(x=>[x.id,x.start,x.duration]),[['sb-1',0,4],['sb-2',4,3]]);
assert.equal(result.ui.subtitleItems[0].text,'Lena：Cue');
assert.equal(result.ui.subtitleItems[0].duration,3);
assert.deepEqual(result.plan.groups[0].subtitleCues.map(s=>s.text),['Cue']);
assert.equal(result.plan.globalBgmUrl,'music.wav');
assert.equal(result.plan.groups[1].audioDurations[0],1.25);
const moved=moveShot(clean,1,0);
assert.equal(moved.segments[1].metadata.preserved,'yes');
assert.deepEqual(classify(moved).plan.groups.map(group=>group.storyboardId),[2,1]);
assert.equal(classify(moved).ui.subtitleItems[0].start,4);
assert.equal(clean.segments[0].storyboardId,1);
assert.throws(()=>validateTimeline({segments:[raw.segments[0],raw.segments[0]]}),/different positive/);
assert.throws(()=>validateTimeline({segments:[{...raw.segments[0],subtitle:{cues:[null]}}]}),/malformed/);
assert.throws(()=>safeMediaRef('data:text/html,not-a-reference'),/media reference/);
assert.throws(()=>safeMediaRef('../parent.txt'),/parent directory/);
console.log('Storyboard passed: exact original source hashes, clip/caption timing, imported metadata, voice groups, rebuild after reorder, and bounded input.');
