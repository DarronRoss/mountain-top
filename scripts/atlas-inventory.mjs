import fs from 'node:fs';
import assert from 'node:assert/strict';
const read=p=>JSON.parse(fs.readFileSync(p));
const q=read('data/wealth-validation-queue.json'),dates=q.years;
const priv=read('project/global-preview-coverage.json');
const known=new Set([priv.baseline,...priv.batches].flatMap(b=>b.viewableKeys));
const hist=read('data/profile-history.json');
const add=new Set(Object.keys(read('project/global-1825-candidate-ledger.json').rows));
for(const x of ['06:1750','07:1750','09:1750','07:1800','07:1850'])add.add(x);
const image=new Set(['15:1925','16:1850','21:1925','23:1875']);
const names={...q.cities,...q.states};
let city=0,state=0,art=0;
const body=Object.keys(names).sort().map(id=>{
 const counted=dates.map(y=>{
  const k=id+':'+y;
  const series=[...Object.keys(hist.early[id]||{}),...Object.keys(hist.series[id]||{})].map(Number);
  const src=known.has(k)||add.has(k)||series.some(t=>Math.abs(y-t)<=12)||(+id>25&&y>=1900);
  const photo=+id<=5||image.has(k);
  if(photo){assert(src);art++}
  if(src){if(+id<=25)city++;else state++}
  return photo?'I':src?'S':'·';
 });
 return '|'+id+'|'+names[id]+'|'+counted.filter(x=>x!=='·').length+'|'+counted.filter(x=>x==='I').length+'|'+counted.join('|')+'|';
});
console.log({city,state,art});
assert.deepEqual([city,state,art],[326,385,119]);
assert.equal(body.length,75);
const report=['# Combined private atlas · December 19, 2026','',
'Each column is one stop. I means packaged image and source, S indicates a listed source, and · marks an open position. Nearby observations and withheld estimates are context. Symbols say nothing about historical acceptance or a complete family record. The matrix is calculated for the combined file, separate from the [hosted version](PROFILE_COVERAGE.md).','',
'326 city and 385 state positions list sources. 119 have packaged images. 249 city and 765 state positions have no listed source. 456 city and 1,150 state positions lack packaged imagery.','',
'|ID|Route or area|Sources at stops|Images at stops|'+dates.join('|')+'|','|---|---|---:|---:|'+dates.map(()=>'---').join('|')+'|',...body,''].join('\n');
if(process.argv.includes('--write'))fs.writeFileSync('project/ATLAS_MATRIX.md',report);
else assert.equal(fs.readFileSync('project/ATLAS_MATRIX.md','utf8'),report);
