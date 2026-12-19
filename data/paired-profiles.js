// Adapter for the existing museum carousel. Research material never enters the release registry.
window.mountProfiles = async function ({q, dates, places, cache, C, status, esc, params, getYear, update}) {
  const load = async path => {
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
    if(/held|blocked/i.test(r.status||'') || !validUrl(r.url||r.source)) continue;
    const key=r.key || r.workId?.slice(4).replace('-',':') || bySlug[r.route]+':'+r.checkpoint;
    index.set(key,{label:r.title,area:r.geography||r.place,date:r.actualDate||r.date,credit:r.credit||r.institution,url:r.url||r.source});
  }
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
  const obs=(id,y)=>census.rows[id]?.[y];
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
    if(query&&validUrl(query.url)){
      cards.push(card('catalog-'+id+'-'+y,[query.label,'Source index',query.date||'Check date in catalog',query.credit,'index',query.area||name(id),'This draft reference does not establish household circumstances. Check the item date, boundary and population before use.',query.url]));
    }
    if(rec){
      cards.push(card('census-'+id+'-'+y,[state(id)&&rec[2]!=null?fmt(rec[2])+' households':fmt(rec[0])+' residents','U.S. Census · '+(state(id)?'Tables 1, 2 and 14':'Table 4'),y,census.title,'draft',rec[3]!=null?fmt(rec[3])+' households consisted of one person. Who might have helped them cover an unexpected expense?':'The count describes the area covered by this census.',census.scope,census.url]));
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
  let a=parse(params.get('left'))||'01',b=parse(params.get('right'))||'02';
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
      add(cache[id+':'+y][0].length?'Source listed':'Open');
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
    if(id==='06'&&y===2025)out+=proofLink(C['phila-order'][7],'Read the City of Philadelphia housing executive order, page 3 (PDF)');
    if(anchor.length)out+='<details><summary>Related evidence · other measures and dates</summary>'+anchor.map(([title,val,detail,url])=>'<p>'+esc(title)+' · '+esc(val)+'<br>'+esc(detail)+' '+proofLink(url,'Source')+'</p>').join('')+'</details>';
    if(rec){
      out+='<h3>'+y+' · Area totals</h3>';
      if(rec[5]!=null)out+='<div class="mt-share" aria-hidden="true"><div style="width:'+rec[5]+'%"></div></div><small>One-person share of all households</small>';
      out+=census.columns.map((t,i)=>row(t,rec[i]==null?'Unavailable':fmt(rec[i])+(i===5?'%':''))).join('')+proofLink(census.url,'Census appendix · '+(state(id)?'A-1, A-2, A-45–48':'A-6'));
    }
    return out+'<details><summary>Household evidence gaps</summary><p>'+fieldLabels.join(' · ')+'. No matched household series for this lens. Area totals and individual objects cannot identify a family’s position.</p></details></section>';
  };
  q('pair-controls').hidden=false;q('pair-all').hidden=false;
  if(files.some(f=>f.status==='rejected'))q('pair-error').textContent='Some source indexes failed to load. Coverage is incomplete.';
  return {pair,align,draw,name:(id,y)=>state(id)?name(id)+' area':sourceAt(id,y)?.area||name(id)};
};
