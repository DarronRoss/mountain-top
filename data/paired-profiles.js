// Adapter for the existing museum carousel. Research material never enters the release registry.
window.mountProfiles = async function ({q, dates, places, cache, C, status, esc, params, getYear, update}) {
  const load = async path => {
    if(window.MT_BUNDLE?.[path])return window.MT_BUNDLE[path];
    const response = await fetch(path);
    if (!response.ok) throw Error(path);
    return response.json();
  };
  const [registry,economy,anchors,wave] = await Promise.all(
    ['wealth-validation-queue','state-economic-evidence','wealth-profile-anchors','wave1-review-index'].map(n=>load('data/'+n+'.json')));
  const names = {...registry.cities,...registry.states};
  const ids = Object.keys(names).sort();
  if (ids.length!==75 || String(dates)!==String(registry.years)) throw Error('Roster or date mismatch');
  const census=window.MT_EVIDENCE.profileCensus;
  const slug='london massachusetts virginia amsterdam paris philadelphia new-york charleston new-orleans chicago rome berlin dublin istanbul stockholm tokyo shanghai mumbai manila seoul mexico-city lima sao-paulo lagos kinshasa'.split(' ');
  const bySlug = Object.fromEntries(slug.map((s,i)=>[s,ids[i]]));
  const state = id=>Number(id)>25;
  const fmt=n=>n.toLocaleString('en-US');
  const name=id=>id==='02'?'Patuxet / Plymouth / Boston':id==='03'?'Tidewater / Jamestown / Williamsburg':names[id];
  const yrKeys = new Set(dates);
  const validUrl=u=>typeof u==='string'&&/^https:\/\//.test(u);
  const index=new Map();
  for(const [key,years] of Object.entries(wave)) for(const [y,row] of Object.entries(years)){
    index.set(bySlug[key]+':'+y,{label:row.title,area:row.place,credit:row.sources[0].name,url:row.sources[0].url});
  }
  const ledgers=['starter-source-ledger','1475-candidate-ledger','1950-candidate-ledger','1975-candidate-ledger','2000-and-early-sources','1850-1875-1925-sources'];
  const files=await Promise.allSettled(ledgers.map(n=>load('project/global-'+n+'.json')));
  for(const file of files) if(file.status==='fulfilled') for(const r of file.value.records){
    if(/held|blocked|gap-not-ready/i.test(r.status||'') || !validUrl(r.url||r.source)) continue;
    const key=r.key || r.workId?.slice(4).replace('-',':') || bySlug[r.route]+':'+r.checkpoint;
    index.set(key,{label:r.title,area:r.geography||r.place,date:r.actualDate||r.date,credit:r.credit||r.institution,url:r.url||r.source});
  }
  const [historyData,archive,ny]=await Promise.all(['data/profile-history.json','project/global-1825-candidate-ledger.json','data/legacy-us-context.json'].map(load));
  const research={...archive.rows};
  for(const a of window.MT_GLOBAL_STARTERS||[]){
    const id=bySlug[a[0]];
    if(!id||!yrKeys.has(a[2]))throw Error('Invalid city entry');
    research[id+':'+a[2]]=a;
  }
  const maps=[
    ['06','Philadelphia region','1752','Landowners and the State House','98690000','Scull and Heap recorded named landowners. Who else might have lived and worked here?'],
    ['07','Colonial New York','c. 1755','A city divided into wards','73691802','The Maerschalck survey identifies wards and points of interest. Which people do the labels leave out?'],
    ['09','French colonial New Orleans','1759 publication, 1720 plan','A planned street grid','74692199','The Jefferys map refers to an earlier town plan. Where would a trader have landed goods?']
  ];
  for(const [id,area,date,title,item,story] of maps)research[id+':1750']=[slug[id-1],name(id),1750,area,title,date,'Library of Congress · Geography and Map Division','https://www.loc.gov/item/'+item+'/',story,'A map cannot establish actual household conditions in 1750. Link only.','home'];
  const topics=['work','cost','home','travel','rights'];
  const scope=(id,t)=>t>=1900?(id==='02'?'Boston':name(id)):(id==='06'?'Philadelphia including suburbs':id==='02'?'Boston':name(id)+(t<1790&&state(id)?' · colonial estimate':' · historical area'));
  const limit=(id,t)=>t>=1900?census.scope:t<1790?'Historical estimate. Boundaries and enumeration differ from modern areas. Indigenous communities are not comprehensively represented. '+({26:'Earlier estimates may include Maine.',34:'Earlier estimates may include Delaware.',30:'Earlier estimates may include Vermont.',27:'Historical Virginia has different borders.'}[id]||''):'Table 11 covers the area enumerated in 1790. Counts use historical geography and incomplete enumeration. Do not compare with modern boundaries.';
  const timeline={};
  for(const id of ids){
    const all={...historyData.series[id],...census.rows[id]};
    for(const [t,n] of Object.entries(historyData.early[id]||{}))all[t]=[n,null,null,null,null,null];
    timeline[id]=all;
  }
  const around=(id,y)=>Object.keys(timeline[id]).map(Number).filter(t=>Math.abs(t-y)<=12).sort((a,b)=>Math.abs(a-y)-Math.abs(b-y)||a-b);
  const media=new Map();
  const privateWave=window.MT_WAVE1_EXHIBITS;
  const imageFor=(key,pic)=>{
    if(!pic||!window.MT_LOCAL_ART?.[pic.local]||!pic.credit||!pic.rights||!validUrl(pic.rightsURL||pic.source))return '';
    media.set(key,pic);
    return window.MT_LOCAL_ART[pic.local];
  };
  status.index=['◇','Catalog reference'];
  status.draft=['◌','Research draft'];
  const card=(key,record)=>{
    C[key]=record.map(x=>esc(x));
    return key;
  };
  const subjects=['Bottom 10% by net wealth','Middle position','Wealthy households'];
  const questions=['What could a household fall back on if work stopped?','What could a family set aside after paying for essentials?','What could be passed on, and who had the right to inherit?'];
  let lens=0;
  const fieldLabels=['Work & pay','Housing','Food & costs','Schooling','Health','Rights & faith','Travel & safety','Mobility'];
  const obs=(id,y)=>timeline[id]?.[y];
  const proofLink=(url,label)=>validUrl(url)?'<a target="_blank" rel="noopener noreferrer" href="'+esc(url)+'">'+esc(label)+' ↗</a>':'';
  const sourceAt=(id,y)=>index.get(id+':'+y);
  const make=(id,y)=>{
    const key=id+':'+y,query=sourceAt(id,y),rec=obs(id,y),cards=[],rows={};
    const original=id==='02'?(y<1620?'patuxet':y===1625?'plymouth':null):id==='03'&&y===1625?'jamestown':(['01','04','05'].includes(id)?slug[id-1]:null);
    if(original&&cache[original+':'+y]){
      cards.push(...cache[original+':'+y][0]);Object.assign(rows,cache[original+':'+y][1]);
    }
    if(id==='06'&&y===2025){
      cards.push(card('phila-order',['A city puts housing on the agenda','Executive Order 3-25 · p. 3','19 February 2025','City of Philadelphia · Office of the Mayor','period','Philadelphia set a goal to create or preserve 30,000 homes.','The order does not establish completions, rent paid, eligibility or household wealth.','https://www.phila.gov/media/20250219130520/Executive-Order-2025-03.pdf#page=3']));
      rows[2]=['30,000 homes · policy goal','Create or preserve, not completed','phila-order'];
    }
    const w=privateWave?.[slug[id-1]]?.[y], alt=research[key];
    if(w){
      const group=[];
      for(const [i,pic] of w.images.entries()){
        const k='wave-'+id+'-'+y+'-'+i,src=w.sources[0];
        group.push(card(k,[w.title,src.name,pic.date,pic.credit+' · '+pic.rights,'draft',w.story,pic.limit||'Image and written evidence can have different dates. Neither defines a wealth group.',src.url,imageFor(k,pic),pic.rightsURL||pic.source]));
      }
      for(const [i,f] of (w.facts||[]).entries()){
        const k='fact-'+id+'-'+y+'-'+i,j=topics.indexOf(f.key);
        if(j<0||!validUrl(f.source))continue;
        group.push(card(k,[f.label,w.place,y,w.sources[0].name,'draft',f.value,f.note,f.source]));
        rows[j]=[esc(f.value),esc(f.label),k];
      }
      cards.unshift(...group);
    }
    if(alt&&validUrl(alt[7])){
      const k='study-'+id+'-'+y,pic=window.MT_GLOBAL_ARCHIVE_MEDIA?.[alt[0]+':'+y];
      const image=imageFor(k,pic&&{...pic,date:alt[5],name:alt[4]});
      cards.unshift(card(k,[alt[4],alt[3],alt[5],alt[6]+(pic?' · '+pic.credit+' · '+pic.rights:''),'draft',alt[8],alt[9],alt[7],image,pic?.rightsURL||'']));
      const j=topics.indexOf(alt[10]);
      if(j>=0)rows[j]=[esc(alt[4]),esc(alt[5])+' · context',k];
    }
    if(id==='07')for(const item of ny.records.filter(x=>x.chapter===y)){
      const k='ny-'+item.id;
      cards.push(card(k,[{rights:'Gradual emancipation',water:'Water supply',education:'African Free School',housing:'Shared homes',work:'Apprenticeships'}[item.metric],'Local history','Context for '+y,'New York · research file','context',item.context,item.population,item.url]));
    }
    if(!alt&&!w&&query&&validUrl(query.url)){
      cards.push(card('catalog-'+id+'-'+y,[query.label,'Source index',query.date||'Check date in catalog',query.credit,'index',query.area||name(id),'This draft reference does not establish household circumstances. Check the item date, boundary and population before use.',query.url]));
    }
    if(census.rows[id]?.[y]){
      cards.push(card('census-'+id+'-'+y,[state(id)&&rec[2]!=null?fmt(rec[2])+' households':fmt(rec[0])+' residents','U.S. Census · '+(state(id)?'Tables 1, 2 and 14':'Table 4'),y,census.title,'draft',rec[3]!=null?fmt(rec[3])+' households consisted of one person. Who might have helped them cover an unexpected expense?':'The count describes the area covered by this census.',census.scope,census.url]));
    }
    for(const t of around(id,y)){
      if(census.rows[id]?.[t])continue;
      const values=obs(id,t),n=values[0];
      const label=t>=1900?'Demographic Trends · '+(state(id)?'Tables 1, 2, 14':'Table 4'):'A Century of Population Growth · '+(!state(id)?'city estimates':t<1790?'Table 1':'Table 11');
      cards.push(card('series-'+id+'-'+t,[fmt(n)+' people'+(t<1790?' · estimate':''),scope(id,t),t,'US Census Bureau · '+label,t===y?'draft':'context',values[2]!=null?fmt(values[2])+' households were recorded in '+t+'.':'Population for '+t+'. Who was counted, and who was missed?',limit(id,t),t>=1900?census.url:historyData.source]));
    }
    if(state(id)){
      const eco=economy.data[names[id]];
      const near={1950:[1959],1975:[1969,1979],2000:[1989,1999]}[y]||[];
      for(const t of [...near].reverse()){
        const h=eco.history[t];
        cards.push(card('income-'+id+'-'+t,[h.percentage+'% below the poverty line','Census CPH-L-162 · income year',t,'U.S. Census Bureau · '+names[id],'context',fmt(h.personsBelowPoverty)+' of '+fmt(h.populationWithKnownStatus)+' people with known poverty status.','Person-level poverty. This cannot identify the least wealthy households or establish a rate for '+y+'.',economy.historySource]));
      }
      if(y===2025){
        const s=eco.sipp2024, v=s.shareNetWorthAtOrBelowZero;
        cards.push(card('sipp-'+id,[v==null?'Estimate withheld':v+'% with zero or negative net worth','Census SIPP · Tables 4 and 4A','2024 · interviewed 2025','U.S. Census Bureau · '+names[id],'context',v==null?'The state estimate is suppressed.': 'Household share. Standard error '+s.standardErrorPoints+' percentage points.','Neither a 2025 observation nor a local bottom-decile cutoff.',economy.wealthSource]));
      }
    }
    cache[key]=[cards,rows];
  };
  for(const id of ids){places[id]=name(id);for(const y of dates)make(id,y)}
  const selects=[q('pair-a'),q('pair-b')], tier=q('pair-lens');
  for(const el of selects) for(const [label,set] of [['City routes',registry.cities],['U.S. state areas',registry.states]]){
    const g=document.createElement('optgroup');g.label=label;
    for(const id of Object.keys(set).sort((a,b)=>name(a).localeCompare(name(b))))g.append(new Option(name(id),id));
    el.append(g);
  }
  subjects.forEach((s,i)=>tier.add(new Option(s,i)));
  const parse=x=>ids.includes(x)?x:bySlug[x];
  let a=parse(params.get('left'))||'01',b=parse(params.get('right'))||(privateWave?'15':'02');
  if(a===b)b=a==='01'?'02':'01';
  let pair=[a,b];
  if(['1','2'].includes(params.get('lens')))lens=Number(params.get('lens'));
  tier.value=lens;
  const align=(keys,y)=>{
    pair=keys.slice();
    selects.forEach((el,i)=>{el.value=keys[i];for(const opt of el.options)opt.disabled=opt.value===keys[1-i]});
    q('pair-question').textContent=questions[lens];
    const u=new URL(location.href);
    for(const [k,v] of Object.entries({year:y,left:keys[0],right:keys[1],lens}))u.searchParams.set(k,v);
    if(u.href!==location.href)try{history.replaceState(null,'',u)}catch{}
    const body=q('pair-table'),fragment=document.createDocumentFragment();
    const ordered=[keys[0],keys[1],...ids.filter(id=>!keys.includes(id))];
    for(const id of ordered){
      const tr=document.createElement('tr'),r=obs(id,y);
      const add=t=>{const c=document.createElement('td');c.textContent=t;tr.append(c);return c};
      const pick=document.createElement('button');pick.textContent=name(id);pick.disabled=keys.includes(id);
      pick.onclick=()=>update([keys[0],id]);add('').append(pick);
      add(state(id)?'State area':'City route');
      add(around(id,y).join(' / ')||'—');
      const samples=cache[id+':'+y][0];
      add(samples.some(k=>media.has(k))?'Image + source':samples.length?'Source listed':'Open');
      for(const n of [0,2,5])add(r?.[n]!=null?fmt(r[n])+(n===5?'%':''):'—');
      fragment.append(tr);
    }
    body.replaceChildren(fragment);q('pair-caption').textContent='Compare all 75 places · '+y;
  };
  selects.forEach((el,i)=>el.onchange=()=>{const next=pair.slice();if(el.value===pair[1-i])return;next[i]=el.value;update(next)});
  tier.onchange=()=>{lens=Number(tier.value);update(pair)};
  const draw=(id,y)=>{
    const rec=obs(id,y),anchor=anchors[slug[id-1]]?.[y]||[];
    const row=(title,val)=>'<div class="mt-line"><span>'+esc(title)+'</span><b>'+esc(val)+'</b></div>';
    let out='<section class="mt-house"><strong>'+subjects[lens]+'</strong><p>'+(lens===0&&id==='04'&&y===2025?'Provisional cutoff below −€5,000 · see CBS below':'Local '+(lens===0?'net-wealth cutoff':'wealth position')+' unavailable')+'</p>';
    if(id==='01'){
      const ch=window.MT_LONDON?.chapters.find(c=>c.year===y),model=ch?.profiles[lens];
      if(model){
        out+='<h3>Imagine a household · '+esc(model.label)+'</h3><p>Teaching scenario only. Occupation cannot establish wealth.</p>';
        for(const item of model.asset?.evidenceForObjects||[])out+='<p>'+proofLink(item.source,item.label)+' · '+esc(item.date)+'<br>'+esc(item.limitations)+'</p>';
      }
    }
    if(id==='06'&&y===2025)out+=proofLink(C['phila-order'][7],'Read the City of Philadelphia housing executive order, page 3 (PDF)');
    if(anchor.length)out+='<details><summary>Related evidence · other measures and dates</summary>'+anchor.map(([title,val,detail,url])=>'<p>'+esc(title)+' · '+esc(val)+'<br>'+esc(detail)+' '+proofLink(url,'Source')+'</p>').join('')+'</details>';
    if(rec&&y>=1900){
      out+='<h3>'+y+' · Area totals</h3>';
      if(rec[5]!=null)out+='<div class="mt-share" aria-hidden="true"><div style="width:'+rec[5]+'%"></div></div><small>One-person share of all households</small>';
      out+=census.columns.map((t,i)=>row(t,rec[i]==null?'Unavailable':fmt(rec[i])+(i===5?'%':''))).join('')+proofLink(census.url,'Census appendix · '+(state(id)?'A-1, A-2, A-45–48':'A-6'));
    }
    for(const t of around(id,y)){
      if(t===y&&t>=1900)continue;
      const v=obs(id,t);
      if(t!==y)out+='<details class="mt-neighbor"><summary>'+t+' · Nearby census evidence</summary>';
      out+='<h3>'+t+' · '+esc(scope(id,t))+'</h3>'+row(t<1790?'Estimated population':'Recorded population',fmt(v[0]))+v.slice(1).map((n,i)=>n==null?'':row(census.columns[i+1],fmt(n)+(i===4?'%':''))).join('')+proofLink(t>=1900?census.url:historyData.source,'Census source')+'<p>'+esc(limit(id,t))+'</p>';
      if(t!==y)out+='</details>';
    }
    if(state(id)){
      const e=economy.data[names[id]];
      for(const t of ({1950:[1959],1975:[1969,1979],2000:[1989,1999]}[y]||[])){
        out+=row(t+' · people below poverty line',e.history[t].percentage+'%').replace('mt-line','mt-context');
      }
      if(y===2025)out+=row('2024 · households at or below zero wealth',e.sipp2024.shareNetWorthAtOrBelowZero==null?'Suppressed':e.sipp2024.shareNetWorthAtOrBelowZero+'%');
    }
    return out+'<details><summary>Household evidence gaps</summary><p>'+fieldLabels.join(' · ')+'. No matched household series for this lens. Area totals and individual objects cannot identify a family’s position.</p></details></section>';
  };
  const grid=q('mt-matrix');
  const tr=grid.insertRow();
  const addHeading=(r,label)=>{const h=document.createElement('th');h.textContent=label;r.append(h)};
  addHeading(tr,'Place');dates.forEach(y=>addHeading(tr,y));
  let cities=0,states=0,pictures=0;
  for(const id of ids){
    const r=grid.insertRow();addHeading(r,name(id));
    for(const y of dates){
      const cards=cache[id+':'+y][0],image=cards.some(k=>media.has(k));
      if(cards.length){if(state(id))states++;else cities++}
      if(image)pictures++;
      const btn=document.createElement('button');
      btn.textContent=image?'▣':cards.length?'●':'·';
      btn.className=image?'art':cards.length?'listed':'empty';
      btn.title=name(id)+' · '+y+' · '+(image?'Image on file':cards.length?'Source listed':'No source');
      btn.setAttribute('aria-label',btn.title);
      btn.onclick=()=>{
        const next=pair.includes(id)?pair:[pair[0],id];
        update(next,y);q('pair-controls').scrollIntoView({block:'start'});q('pair-b').focus({preventScroll:true});
      };
      r.insertCell().append(btn);
    }
  }
  q('mt-count').textContent=cities+' city and '+states+' state stops list sources. '+pictures+' stops have packaged images. Nearby dates count as context. Independent approval is separate.';
  q('pair-controls').hidden=false;q('pair-all').hidden=false;
  if(files.some(f=>f.status==='rejected'))q('pair-error').textContent='Some source indexes failed to load. Coverage is incomplete.';
  const caption=k=>{
    const pic=media.get(k);
    return pic?'<div class="mt-credit">'+esc(pic.name)+' · '+esc(pic.date)+'<br>'+esc(pic.credit)+' · '+esc(pic.rights)+' '+proofLink(pic.rightsURL||pic.source,'Collection')+'</div>':'';
  };
  return {pair,align,draw,caption,name:(id,y)=>state(id)?name(id)+' area':privateWave?.[slug[id-1]]?.[y]?.place||research[id+':'+y]?.[3]||sourceAt(id,y)?.area||name(id)};
};
