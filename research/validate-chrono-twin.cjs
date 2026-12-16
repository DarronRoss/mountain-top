// Planning-registry tests; not historical-data or application acceptance.
// Run: node research/validate-chrono-twin.cjs
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const expected=[1425,1453,1492,1517,1543,1603,1648,1687,1750,1776,1789,1815,1848,1854,1869,1889,1903,1914,1929,1945,1957,1969,1989,2001,2008,2020,2025,2027];
function validate(registry) {
  const fail=m=>{throw Error(m)};
  if(registry.schema_version!=="0.1")fail("Unexpected schema version; review migration");
  const global=registry.preserved_timelines?.global_production,us=registry.preserved_timelines?.american;
  if(global?.start!==1475||global?.end!==2025||global?.step!==25)fail("Locked city timeline changed");
  if(us?.start!==1400||us?.end!==2025||us?.step!==25||us?.epilogue!==2026)fail("American timeline changed");
  const rows=registry.timeline_waypoints;
  if(!Array.isArray(rows)||rows.length!==expected.length)fail("Expected exactly 28 milestone waypoints");
  if(registry.status!=="planning_only")fail("Planning registry cannot represent release acceptance");
  const ids=new Set();
  rows.forEach((w,i)=>{
    if(w.year!==expected[i]||w.waypoint_id!==`CT-${w.year}`||ids.has(w.waypoint_id))fail("Date/order/ID mismatch at "+i);
    ids.add(w.waypoint_id);
    if(typeof w.proposed_era_title!=="string"||!w.proposed_era_title.trim()||w.era_id!==`ct-era-${w.year}`)fail("Invalid era metadata");
    if(w.theme_verification_status!=="pending"||!Array.isArray(w.source_ids)||w.source_ids.length!==0)fail("Review required before promoting theme");
    if(w.evidence_type!==(w.year===2027?"future_scenario":"research_prompt"))fail("Incorrect evidence classification");
    if(!w.cities||Array.isArray(w.cities)||typeof w.cities!=="object"||Object.keys(w.cities).length!==0)fail("Do not populate unreviewed city data in v0.1 planning registry; use canonical evidence and reviewed schema migration");
  });
  return {waypoints:rows.length,unique_ids:ids.size,planning_only:true};
}
function test(registry){
 const result=validate(registry);
 const cases=[
 ["missing date",r=>r.timeline_waypoints.pop()],
 ["duplicate date",r=>r.timeline_waypoints[1].year=1425],
 ["wrong sequence",r=>r.timeline_waypoints.reverse()],
 ["future misclassified",r=>r.timeline_waypoints[27].evidence_type="research_prompt"],
 ["unsupported verification",r=>r.timeline_waypoints[0].theme_verification_status="verified"],
 ["unsupported city",r=>r.timeline_waypoints[0].cities.london={population:1000}],
 ["changed production timeline",r=>r.preserved_timelines.global_production.start=1425],
 ["changed American epilogue",r=>r.preserved_timelines.american.epilogue=2027],
 ["false release status",r=>r.status="released"]
 ];
 for(const [name,mutate] of cases){const bad=JSON.parse(JSON.stringify(registry));mutate(bad);let rejected=false;try{validate(bad)}catch(e){rejected=true}if(!rejected)throw Error("Negative test not rejected: "+name)}
 return {...result,negative_tests_passed:cases.length};
}
const registry=JSON.parse(fs.readFileSync(path.join(__dirname,'../data/chrono-twin-waypoints.json'),'utf8'));
console.log(JSON.stringify(test(registry),null,2));
