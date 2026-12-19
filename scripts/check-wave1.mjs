import { readFileSync, existsSync } from 'node:fs';
const routes = ['london','massachusetts','virginia','amsterdam','paris'];
const years = Array.from({length:23},(_,i)=>String(1475+25*i));
const exact = (a,b) => a.length===b.length && b.every(k=>a.includes(k));
const obj = v => v!==null && typeof v==='object' && !Array.isArray(v);
const present = v => typeof v==='string' && v.trim().length>0;
const requireThat=(ok,msg)=>{if(!ok)throw new Error(msg)};
const sourceOK = ({name,url}={}) => {
 if(!present(name)||!present(url))return false;
 try {
  const u=new URL(url);
  return u.protocol==='https:' && !u.username && !u.password && u.hostname.includes('.') &&
    !/(?:^|\.)(?:local|localhost|chatgpt\.site)$/i.test(u.hostname) && !/^(?:127\.|10\.|172\.|192\.168\.)/.test(u.hostname);
 } catch{return false}
};
function checkIndex(index) {
 requireThat(obj(index)&&exact(Object.keys(index),routes),'expected five exact Wave 1 routes');
 for(const route of routes){
  const stops=index[route];
  requireThat(obj(stops)&&exact(Object.keys(stops),years),route+': expected exactly 23 regular dates');
  for(const yr of years){
   const a=stops[yr],at=route+'/'+yr;
   requireThat(obj(a)&&exact(Object.keys(a),['place','title','sources','status'])&&present(a.place)&&present(a.title)&&a.status==='draft',at+': expected a share-safe draft row');
   requireThat(Array.isArray(a.sources)&&a.sources.length&&a.sources.every(s=>obj(s)&&exact(Object.keys(s),['name','url'])&&sourceOK(s)),at+': source requires a name and public HTTPS locator');
  }
 }
}
function checkQueue(q){
 const roles=['progress','research','creative','review'], states=['ready','in_progress','blocked','done','queued'];
 requireThat(obj(q)&&q.writer==='progress'&&Array.isArray(q.items)&&q.items.length,'expected exactly one build writer');
 const byId=new Map();
 for(const x of q.items) {
  requireThat(obj(x)&&typeof x.id==='string'&&/^[A-Z0-9][A-Z0-9-]*$/.test(x.id)&&!byId.has(x.id),'invalid or duplicate work ID');
  requireThat(roles.includes(x.role)&&states.includes(x.status),x.id+': invalid role or status');
  requireThat(Array.isArray(x.dependsOn)&&new Set(x.dependsOn).size===x.dependsOn.length,x.id+': invalid dependencies');
  requireThat(present(x.title)&&present(x.verify)&&/^project\/(?!.*\.\.\/)[\w/.-]+\.md$/.test(x.artifact),x.id+': title, artifact and verification required');
  if(x.status==='done')requireThat(existsSync(x.artifact),x.id+': done requires a durable receipt');
  byId.set(x.id,x);
 }
 requireThat(q.items.filter(x=>x.role==='progress'&&x.status==='in_progress').length<=1,'Progress may have one item in flight');
 const visiting=new Set(),visited=new Set();
 function visit(x){
  if(visited.has(x.id))return;
  requireThat(!visiting.has(x.id),x.id+': dependency cycle');
  visiting.add(x.id);
  for(const k of x.dependsOn){
   requireThat(byId.has(k),x.id+': dependency does not exist');
   const dep=byId.get(k);
   requireThat(!['ready','in_progress','done'].includes(x.status)||dep.status==='done',x.id+': unsatisfied dependency');
   visit(dep);
  }
  visiting.delete(x.id);visited.add(x.id);
 }
 for(const x of byId.values())visit(x);
}
const load=p=>JSON.parse(readFileSync(p,'utf8'));
try{
 const index=load(process.argv[2]||'data/wave1-review-index.json');
 const q=load(process.argv[3]||'project/wave1-queue.json');
 checkIndex(index); checkQueue(q);
 const cases=[
  [checkIndex,index,x=>delete x.london['1475']],
  [checkIndex,index,x=>x.paris['2025'].status='accepted'],
  [checkIndex,index,x=>x.virginia['1700'].sources=[]],
  [checkIndex,index,x=>x.london['1500'].sources[0].url='https://owner.chatgpt.site/a'],
  [checkIndex,index,x=>x.london['1500'].story='private narrative'],
  [checkQueue,q,x=>x.writer='creative'],
  [checkQueue,q,x=>x.items[0].id=123],
  [checkQueue,q,x=>{x.items[0].status='done';x.items[0].artifact='project/no-false-done-receipt.md'}],
  [checkQueue,q,x=>x.items[0].dependsOn=['UNKNOWN']],
  [checkQueue,q,x=>x.items.push({...x.items[0]})],
  [checkQueue,q,x=>{x.items[0].status='queued';x.items[0].dependsOn=[x.items[0].id]}]
 ];
 for(const [fn,base,mutate] of cases){const x=structuredClone(base);mutate(x);let caught=false;try{fn(x)}catch{caught=true}requireThat(caught,'negative test did not fail');}
 console.log('PASS: '+routes.length+' routes × '+years.length+' draft catalog entries; '+q.items.length+' actionable/queued work items; '+cases.length+' negative checks.');
 console.log('Structure and provenance links only; no historical, image-rights, release or browser acceptance implied.');
}catch(e){console.error('FAIL: '+e.message);process.exitCode=1}
