// Rebuild from the canonical inputs. No model, network, or repository writes.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {deriveGapQueue} from './check-global-preview.mjs';
const read=p=>readFileSync(new URL('../'+p,import.meta.url),'utf8');
const json=p=>JSON.parse(read(p));
const roster=json('data/wealth-validation-queue.json');
const ledger=json('project/global-preview-coverage.json');
const q=deriveGapQueue(json('project/global-cities-queue.json'),ledger);
const names={...roster.cities,...roster.states};
const matrix=read('project/ATLAS_MATRIX.md').split(/\r?\n/);
assert.deepEqual(matrix.find(x=>x.startsWith('|ID|')).split('|').slice(5,-1).map(Number),roster.years);
const seen=new Set(), gaps=new Set(q.remainingKeys), positions=[];
for(const line of matrix.filter(x=>/^\|\d+\|/.test(x))){
 const [id,name,sources,images,...cells]=line.split('|').slice(1,-1);
 assert.equal(names[id],name);
 assert(!seen.has(id)); seen.add(id);
 assert.equal(cells.length,23);
 assert.equal(cells.filter(x=>x==='I').length,+images);
 assert.equal(cells.filter(x=>x!=='·').length,+sources);
 cells.forEach((cell,i)=>{
  assert(['I','S','·'].includes(cell));
  const key=id+':'+roster.years[i],city=Object.hasOwn(roster.cities,id);
  positions.push({key,name,city,fileSource:cell!=='·',fileImage:cell==='I',hostedDraft:city?!gaps.has(key):null});
 });
}
assert.equal(seen.size,75);
const cities=positions.filter(x=>x.city), states=positions.filter(x=>!x.city);
assert.equal(cities.length,575);
const stage=cities.filter(x=>x.fileSource&&!x.hostedDraft);
const research=cities.filter(x=>!x.fileSource&&!x.hostedDraft);
const reconcile=cities.filter(x=>!x.fileSource&&x.hostedDraft);
assert.equal(stage.length+research.length,q.remaining);
const count=a=>a.filter(x=>x.fileSource).length;
const report={version:q.latestVersion,hostedDraft:q.viewable,citySources:count(cities),stateSources:count(states),
 images:positions.filter(x=>x.fileImage).length,unhosted:q.remaining,fileOnly:stage.length,hostedOnly:reconcile.length,
 noCitySourceEither:research.length,missingStateSources:states.length-count(states),
 inspectFileFirst:stage.slice(0,5).map(x=>x.key),scope:'Inventory only. Check receipts, rights and independent review before use.'};
const mode=process.argv[2]||'summary';
const out={summary:report,registry:positions,stage,research,reconcile,states:states.filter(x=>!x.fileSource)}[mode];
assert(out,'Unknown packet');
console.log(JSON.stringify(out));
