import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const read=p=>readFileSync(new URL('../'+p,import.meta.url),'utf8');
const get=p=>JSON.parse(read(p));
const q=get('data/wealth-validation-queue.json'), econ=get('data/state-economic-evidence.json'), global=get('project/global-cities-queue.json');
const places={...q.cities,...q.states},ids=Object.keys(places).sort();
assert.deepEqual(q.cities,global.cities);
assert.deepEqual(q.years,Array.from({length:23},(_,i)=>1475+i*25));
assert.deepEqual(ids,Array.from({length:75},(_,i)=>String(i+1).padStart(2,'0')));
assert.deepEqual(Object.values(q.states).sort(),Object.keys(econ.data).sort());
assert.equal(new Set(Object.values(places)).size,75);
const hash=createHash('sha256').update(ids.map(id=>id+' '+places[id]).join('\n')).digest('hex');
assert.equal(hash,'7972ece1346eee695c0893e90b2397e2f493313461579bca04b7141ab6ee869f','roster changed since workbook reconciliation');
const all=new Set(ids.flatMap(id=>q.years.map(y=>id+':'+y)));
for(const [id,type,y] of q.slots){
 assert.equal(type,id<='25'?'city':'state');
 assert(all.delete(id+':'+y),'unknown or duplicate '+id+':'+y);
}
assert.equal(all.size,0);
const ctx={window:{}};
vm.runInNewContext(read('data/evidence.js'),ctx);
const r=ctx.window.MT_EVIDENCE.profileCensus.rows;
let facts=0, suppressed=0, poverty=0, compositions=0;
for(const [id,years] of Object.entries(r)){
 assert(places[id]);
 for(const [y,v] of Object.entries(years)){
  assert(['1900','1950','2000'].includes(y));assert.equal(v.length,6);
  assert(v.every(n=>n===null||Number.isFinite(n)&&n>=0));
  facts+=v.filter(Number.isFinite).length;
  if(v[2]!=null){
    assert.equal(v[2],v[3]+v[4]);assert(Math.abs(v[5]-100*v[3]/v[2])<=0.05001);compositions++;
  }
 }
}
for(const [id,state] of Object.entries(q.states)){
 assert.deepEqual(Object.keys(r[id]),['1900','1950','2000']);
 const {history,sipp2024:s}=econ.data[state];
 assert.equal(s.localWealthP10,null);
 if(s.shareNetWorthAtOrBelowZero===null){assert.equal(s.standardErrorPoints,null);suppressed++}
 for(const y of econ.povertyYears){
   const h=history[y];assert(Math.abs(h.percentage-100*h.personsBelowPoverty/h.populationWithKnownStatus)<0.00501);poverty++;
 }
}
assert.equal(facts,895);assert.equal(compositions,146);assert.equal(poverty,250);assert.equal(suppressed,7);
assert.equal(econ.data.Alaska.sipp2024.shareNetWorthAtOrBelowZero,null);
assert.equal(r['44'][1950][2],1790702);assert.equal(r['65'][1950][2],3333406);
assert.equal(r['02'][2000],undefined);
const anchors=get('data/wealth-profile-anchors.json');
assert.match(anchors.amsterdam[2025][0][1],/Below −€5,000/);
assert.match(anchors.london[1475][0][0],/Occupational/);
console.log({places:ids.length,dates:q.years.length,slots:q.slots.length,lensPositions:q.slots.length*3,facts,compositions,poverty,suppressed});
const ext=get('data/profile-history.json');
let historical=0,decennial=0,splits=0;
for(const [id,series] of Object.entries(ext.early)){
 assert(ids.includes(id));
 for(const [year,value] of Object.entries(series)){
  assert(+year>=1475&&+year<1900&&Number.isInteger(value)&&value>0);
  historical++;
 }
}
for(const id of ids){
 const rows=ext.series[id];
 if(+id>=26)assert.deepEqual(Object.keys(rows).map(Number),[1910,1920,1930,1940,1960,1970,1980,1990]);
 for(const [y,r] of Object.entries(rows||{})){
  assert.equal(r.length,6);
  assert(![1900,1950,2000].includes(+y));
  assert(r.every(x=>x===null||(Number.isFinite(x)&&x>=0)));
  decennial+=r.filter(Number.isFinite).length;
  if(r[3]!=null&&r[4]!=null){assert.equal(r[2],r[3]+r[4]);splits++}
  if(r[5]!=null)assert(Math.abs(100*r[3]/r[2]-r[5])<=.05001,id+y);
 }
}
assert.equal(ext.series['39'][1940][5],null);
assert.equal(ext.series[ids.find(id=>places[id]==='Mississippi')][1980][4],null);
assert.equal(decennial,1962);assert.equal(historical,210);
const london={window:{}};
vm.runInNewContext(read('data/london-chapters.js'),london);
const examples=london.window.MT_LONDON.chapters.flatMap(x=>x.profiles);
assert.equal(examples.length,69);
const blankFields=examples.flatMap(x=>Object.values(x.metrics)).filter(x=>x===null).length;
const ledger=get('project/global-1825-candidate-ledger.json');
for(const id of ids.slice(5,25)){
 const record=ledger.rows[id+':1825'];
 assert.equal(record[2],1825);assert.match(record[7],/^https:\/\//);assert(record[5]&&record[8]&&record[9]);
}
console.log({decennial,historical,splits,examples:examples.length,blankFields});
