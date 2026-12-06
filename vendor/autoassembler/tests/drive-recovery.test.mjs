import test from 'node:test';
import assert from 'node:assert/strict';
import { locateAutomatonAndAutoMindFiles, listAllDriveFiles } from '../src/services/googleDrive.ts';
const row = (id, name=id) => ({id,name,mimeType:'text/plain'});
test('all keyword batches and pages, including empty page, retain same-name distinct IDs',async()=>{
  const calls=[];
  const old=globalThis.fetch;
  globalThis.fetch=async input=>{
    const p=new URL(input).searchParams;calls.push(p);
    if(p.get('pageToken')==='next')return Response.json({files:[row('b','same.zip'),row('a','same.zip')]});
    if(p.get('q').includes('seventh'))return Response.json({files:[row('c')]});
    return Response.json({files:[row('a','same.zip')],nextPageToken:'next'});
  };
  try{
    const result=await locateAutomatonAndAutoMindFiles('fake',['one','two','three','four','five','six','seventh']);
    assert.deepEqual(result.map(x=>x.id).sort(),['a','b','c']);
    assert.ok(calls.some(p=>p.get('q').includes("fullText contains 'six'")));
    assert.ok(calls.some(p=>p.get('q').includes("fullText contains 'seventh'")));
  }finally{globalThis.fetch=old;}
});
test('scoped folder listing follows empty intermediate pages and refuses incomplete searches',async()=>{
  const old=globalThis.fetch;
  globalThis.fetch=async input=>{
    const p=new URL(input).searchParams;
    assert.match(p.get('q'),/'folder' in parents/);
    if(p.get('pageToken')==='last')return Response.json({files:[row('z')]});
    return Response.json({files:[],nextPageToken:'last'});
  };
  try{assert.equal((await listAllDriveFiles('fake',{folderId:'folder'}))[0].id,'z');
    globalThis.fetch=async()=>Response.json({files:[],incompleteSearch:true});
    await assert.rejects(listAllDriveFiles('fake',{folderId:'folder'}),/incomplete/);
  }finally{globalThis.fetch=old;}
});
