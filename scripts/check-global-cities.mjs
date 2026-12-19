#!/usr/bin/env node
// Mountaintop coverage is derived from durable receipts, never from task activity.
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

export function assess(q, receipts) {
  const years = Array.from({length:23}, (_, i) => 1475 + i * 25);
  assert.deepEqual(q.timeline, years, '23 exact shared checkpoints');
  assert.deepEqual([...q.firstPassOrder].sort((a,b) => a-b), years, 'complete first-pass ordering');
  const ids = Object.keys(q.cities).sort();
  assert.deepEqual(ids, Array.from({length:25}, (_, i) => String(i+1).padStart(2,'0')), '25 exact workbook IDs');
  assert.equal(new Set(Object.values(q.cities)).size, 25, 'distinct route labels');
  assert.deepEqual(q.priority.expansionCityIDs, ids.slice(5), '20 growth routes');
  assert.deepEqual(q.priority.matureCityIDs, ids.slice(0,5), 'five Wave 1 routes');
  assert.deepEqual(q.slots.map(x=>x[0]), ids, 'one entry per route');
  for(const [id, routeYears, state] of q.slots) {
    assert.deepEqual(routeYears, years, 'timeline at '+id);
    assert.equal(state, id<='05'?'draft_preview':'queued', 'baseline marker at '+id);
  }
  const progress=new Map(), flags=[];
  for (const file of Object.keys(receipts).sort()) {
    const m = /^G25-(\d{2})-(\d{4})-([RCQI])(?:-recheck-(\d{2}))?\.md$/.exec(file);
    if (!m) continue; // Bootstrap, blocked leads and old Wave 1 receipts are separate.
    const [,id,year,role,recheck] = m, text=receipts[file];
    assert.ok(ids.includes(id)&&years.includes(+year),'receipt outside approved scope: '+file);
    assert.ok(!recheck||role==='Q','only independent review can create numbered rechecks');
    assert.ok(text.split(/\r?\n/).slice(0,5).join('\n').includes('G25-'+id+'-'+year+'-'+role),
      'receipt must name its own work ID: '+file);
    const at=id+':'+year;
    if (!progress.has(at)) progress.set(at,{});
    const stage=progress.get(at);
    const rank=+(recheck||0);if(stage[role]?.rank>rank)continue;
    stage[role]={file,rank,ok:role==='Q'?/^Verdict:\s*PASS(?:[ \t].*)?$/mi.test(text):
      !/^(?:Status|Verdict):[ \t]*(?:BLOCKED|FAIL)\b/mi.test(text)};
  }
  const totals={planned:ids.length*years.length,wave1Draft:0,expansionQueued:0,research:0,creative:0,review:0,integrated:0};
  const routes=ids.map(id=>({id,city:q.cities[id],wave1:id<='05',research:0,creative:0,review:0,integrated:0,eligible:{}}));
  for(const year of q.firstPassOrder)for(const route of routes){
    const {id,wave1}=route, stage=progress.get(id+':'+year)||{}, system=wave1?'wave1':'expansion';
    if(wave1)totals.wave1Draft++;
    const r=!!stage.R?.ok,c=r&&!!stage.C?.ok,v=c&&!!stage.Q?.ok,i=v&&!!stage.I?.ok;
    if(!wave1&&!r)totals.expansionQueued++;
    for(const [key,done] of [['research',r],['creative',c],['review',v],['integrated',i]])
      if(done){totals[key]++;route[key]++;}
    for(const [key,seen,prereq] of [['C',stage.C,r],['Q',stage.Q,c],['I',stage.I,v]])
      if(seen&&!prereq)flags.push(seen.file+' does not advance: prerequisite missing');
    const next=!r?'R':!c?'C':!v?'Q':!i?'I':null;
    if(next&&!route.eligible[next])route.eligible[next]={id:'G25-'+id+'-'+year+'-'+next,year,system,blocked:next==='Q'&&!!stage.Q&&!stage.Q.ok};
  }
  return {totals,routes,flags,note:'Registered drafts, source checks, integration receipts and approval to release are different things.'};
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  const path=process.argv[2]||'project/global-cities-queue.json';
  const dir=process.argv[3]||'project/handoffs';
  const q=JSON.parse(readFileSync(path,'utf8'));
  const receipts=Object.fromEntries(readdirSync(dir).filter(name=>/^G25-.*\.md$/.test(name))
    .map(name=>[name,readFileSync(join(dir,name),'utf8')]));
  const result=assess(q,receipts);
  console.log(JSON.stringify(result,null,2));
  if(result.flags.length)process.exitCode=1;
}
