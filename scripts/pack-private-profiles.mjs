import {readFileSync as read, writeFileSync as write, appendFileSync as append, realpathSync} from 'node:fs';
import {resolve,sep} from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const root=realpathSync(process.argv[2]),out=resolve(process.argv[3]);
assert(!out.startsWith(realpathSync('.')+sep)&&!out.startsWith(root+sep),'Keep the private export outside both source trees');
const win={};
for(const f of ['wave1','global-starters'])vm.runInNewContext(read(root+'/evidence/'+f+'.js','utf8'),{window:win},{timeout:2000});
const {MT_WAVE1_EXHIBITS:wave,MT_GLOBAL_ARCHIVE_MEDIA:gallery,MT_GLOBAL_STARTERS:other}=win;
const images=new Set(),keys=new Set();
const collect=pic=>{
 assert(pic.credit&&pic.rights&&/^https:\/\//.test(pic.rightsURL||pic.source));
 assert(/^evidence\/[a-z0-9./_-]+\.(jpeg|jpg|png|webp)$/i.test(pic.local));
 assert(realpathSync(root+'/'+pic.local).startsWith(root+sep));
 images.add(pic.local);
};
for(const route of ['london','massachusetts','virginia','amsterdam','paris']){
 for(let yr=1475;yr<=2025;yr+=25){
 const w=wave[route][yr];assert(w.story&&w.sources[0].url&&w.images.length);w.images.forEach(i=>{assert(i.date);collect(i)});keys.add(route+':'+yr);
 }}
for(const r of other){
 const k=r[0]+':'+r[2];assert(!keys.has(k)&&r[5]&&r[6]&&r[7]&&r[8]&&r[9],k);keys.add(k);
}
for(const [k,v] of Object.entries(gallery)){assert(keys.has(k));collect(v)}
const data={};
for(const n of ['wealth-validation-queue','state-economic-evidence','wealth-profile-anchors','wave1-review-index','profile-history','legacy-us-context'].map(s=>'data/'+s).concat(['starter-source-ledger','1475-candidate-ledger','1825-candidate-ledger','1950-candidate-ledger','1975-candidate-ledger','2000-and-early-sources','1850-1875-1925-sources'].map(s=>'project/global-'+s))){
 const key=n+'.json';data[key]=JSON.parse(read(key));
}
const inject=x=>JSON.stringify(x).replaceAll('<','\\u003c');
const html=read('carousel.html','utf8').replace(/<script src="(data\/[\w-]+\.js)"><\/script>/g,(_,p)=>'<script>'+read(p,'utf8').replace(/<\/script/gi,'<\\/script')+'</script>');
const idx=html.indexOf('<body>')+6;assert(idx>5);
write(out,html.slice(0,idx),{flag:'wx'});
append(out,'<script>Object.assign(window,'+inject({...win,MT_BUNDLE:data})+');window.MT_LOCAL_ART={};</script>');
for(const path of images){
 const mime=path.split('.').pop().replace(/^jpg$/,'jpeg');
 append(out,'<script>MT_LOCAL_ART['+inject(path)+']=URL.createObjectURL(new Blob([Uint8Array.from(atob("'+read(root+'/'+path).toString('base64')+'"),c=>c.charCodeAt(0))],{type:"image/'+mime+'"}));document.currentScript.remove()</script>');
}
append(out,html.slice(idx));
console.log({keys:keys.size,images:images.size,sourceFiles:Object.keys(data).length});
