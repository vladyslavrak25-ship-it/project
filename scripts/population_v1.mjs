// Stage 4 adult-only synthetic population candidate. No real people or household IDs.
export function generatePopulation(c,counts,N,seed){
  if(!Number.isInteger(N)||N<100||N>100000||!Number.isInteger(seed)||seed<0||seed>4294967295)throw Error("N integer 100..100000 and explicit uint32 seed required");
  if(c.catalog_version!=="2.0.0-handoff")throw Error("catalog version");
  let z=seed>>>0;function rng(){z=(z+0x6D2B79F5)>>>0;let t=z;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296}
  const prof=id=>{const p=c.profiles.find(p=>p.id===id);if(!p)throw Error(id);return p.cells};
  function quota(cells,n){const total=cells.reduce((s,x)=>s+x.probability,0);let q=cells.map((x,i)=>{let raw=x.probability/total*n;return {i,category:x.category,n:Math.floor(raw),remainder:raw-Math.floor(raw)}});let left=n-q.reduce((s,x)=>s+x.n,0);let order=[...q].sort((a,b)=>b.remainder-a.remainder||a.i-b.i);for(let j=0;j<left;j++)order[j].n++;return q}
  function shuffle(a){for(let i=a.length-1;i>0;i--){let j=Math.floor(rng()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
  function draws(cells,n){return shuffle(quota(cells,n).flatMap(x=>Array(x.n).fill(x.category)))}
  const tenure=prof("tenure_adult_member"),child=prof("children_any_0_17_adult_member"), social=prof("social_threat_support_joint_adult_member");
  const backups=[["yes",counts.alternate_energy_yes],["no",counts.alternate_energy_no],["unknown",counts.alternate_energy_unknown_or_missing]];
  const types=["yes","no","unknown"];const rows=[];
  for(const t of tenure)for(const ch of child)for(const [bk] of backups)for(const sp of social){const [th,sup]=sp.category.split("|");rows.push({tenure:t.category,minors:ch.category,backup:bk,support:sup,threat:th,w:1})}
  const grp=t=>t==="rented"?"rented":t==="owned_property"||t==="hosted_for_free"?"owned_or_hosted":"unknown";
  const constraints=[];
  function add(name,key,targets){const buckets=new Map();rows.forEach((r,i)=>{let k=key(r);if(!buckets.has(k))buckets.set(k,[]);buckets.get(k).push(i)});const entries=Object.entries(targets);if(entries.reduce((s,[k,v])=>s+v,0)!==264||entries.some(([k,v])=>v<0||!buckets.has(k))||[...buckets.keys()].some(k=>!(k in targets)))throw Error("invalid targets "+name);constraints.push({name,entries:entries.map(([k,n])=>({k,target:n/264,idx:buckets.get(k)}))})}
  const map=cells=>Object.fromEntries(cells.map(x=>[x.category,x.n]));
  add("tenure",r=>r.tenure,map(tenure));
  add("minors",r=>r.minors,map(child));
  add("backup",r=>r.backup,Object.fromEntries(backups));
  add("social_joint",r=>r.threat+"|"+r.support,map(social));
  const pair=(p,g)=>{const r=c.conditional_targets.find(x=>x.pair===p&&x.group===g);if(!r)throw Error(p+g);return r};
  const gTotals={rented:45,owned_or_hosted:209,unknown:10};for(const g of Object.keys(gTotals))if(tenure.filter(x=>grp(x.category)===g).reduce((s,x)=>s+x.n,0)!==gTotals[g])throw Error("tenure group changed");
  const tc={};for(const g of ["rented","owned_or_hosted"]){let r=pair("tenure_x_children",g);tc[g+"|yes"]=r.event_adults;tc[g+"|no"]=r.other_adults}
  for(const ch of ["yes","no"])tc["unknown|"+ch]=map(child)[ch]-tc["rented|"+ch]-tc["owned_or_hosted|"+ch];
  add("tenure_x_children",r=>grp(r.tenure)+"|"+r.minors,tc);
  const tb={};for(const g of ["rented","owned_or_hosted"]){let r=pair("tenure_x_backup",g);tb[g+"|no"]=r.event_adults;tb[g+"|yes"]=r.other_adults;tb[g+"|unknown"]=gTotals[g]-r.known_adults}
  for(const [k,n] of backups)tb["unknown|"+k]=n-tb["rented|"+k]-tb["owned_or_hosted|"+k];
  add("tenure_x_backup",r=>grp(r.tenure)+"|"+r.backup,tb);
  const cb={},cs={};for(const ch of ["yes","no"]){let g=ch==="yes"?"minors_present":"no_minors",r=pair("children_x_backup",g),s=pair("children_x_support",g);cb[ch+"|no"]=r.event_adults;cb[ch+"|yes"]=r.other_adults;cb[ch+"|unknown"]=map(child)[ch]-r.known_adults;cs[ch+"|yes"]=s.event_adults;cs[ch+"|no"]=s.other_adults;cs[ch+"|unknown"]=map(child)[ch]-s.known_adults}
  add("children_x_backup",r=>r.minors+"|"+r.backup,cb);add("children_x_support",r=>r.minors+"|"+r.support,cs);
  let iterations=0,error=Infinity;for(;iterations<2000;iterations++){for(const con of constraints)for(const e of con.entries){let current=e.idx.reduce((s,i)=>s+rows[i].w,0);if(e.target===0){for(const i of e.idx)rows[i].w=0}else{if(current<=0)throw Error("infeasible "+con.name+e.k);for(const i of e.idx)rows[i].w*=e.target/current}}
  error=Math.max(...constraints.flatMap(con=>con.entries.map(e=>Math.abs(e.idx.reduce((s,i)=>s+rows[i].w,0)-e.target))));if(error<1e-10)break}
  if(error>=1e-10)throw Error("IPF did not converge: "+error);
  const hh=draws(rows.map((r,i)=>({category:i,probability:r.w})),N).map(i=>rows[i]);
  const aa=draws(prof("age_activity_joint"),N),sex=draws(prof("sex"),N),welfare=draws(prof("welfare_info_sapiens"),N),edu=draws(prof("education"),N),idp=draws(prof("idp_source_defined"),N),ev=draws(prof("eviction_risk_adult_member"),N),damage=draws(prof("dwelling_damage_adult_member"),N);
  const agents=hh.map((r,i)=>{const [age,activity]=aa[i].split("|");return {id:i,age_group:age,activity_group:activity,sex:sex[i],welfare:welfare[i],education:edu[i],idp:idp[i],housing_context:{tenure:r.tenure,minors_present:r.minors,alternative_energy:r.backup,private_support:r.support,social_threat:r.threat,eviction_risk:ev[i],dwelling_damage:damage[i]},income_uah:null,initial_intent:null,network_threshold:null}});
  let fittedError=0;const q=quota(rows.map((r,i)=>({category:i,probability:r.w})),N);for(const con of constraints)for(const e of con.entries)fittedError=Math.max(fittedError,Math.abs(e.idx.reduce((s,i)=>s+q[i].n,0)/N-e.target));
  return {agents,audit:{N,seed,iterations:iterations+1,ipf_max_abs_error:error,rounded_max_abs_error:fittedError,active_cells:rows.filter(r=>r.w>0).length,constraints:constraints.length},assumption_flags:["adult agent household-context proxy; no simulated multi-adult households or household IDs","IPF maximum-entropy-style fit to published broad margins; higher-order joint unknown","cross-source demographic and household blocks shuffled independently; unknown correlation","sex, welfare, education, IDP, eviction and damage assigned independently of other blocks; no claim of measured association","student/pensioner split not assigned; broad activity retained; schooling age detail, power history and income not assigned","no migration response, network or thresholds assigned"]};
}
export function runTests(c,counts){const report=[];for(const n of [100,1000,10000])for(const seed of [1,42,20261209]){const a=generatePopulation(c,counts,n,seed),again=generatePopulation(c,counts,n,seed);if(JSON.stringify(a)!==JSON.stringify(again))throw Error("seed");if(a.agents.length!==n||new Set(a.agents.map(x=>x.id)).size!==n)throw Error("ids");if(a.agents.some(x=>x.initial_intent!==null||x.network_threshold!==null||x.income_uah!==null))throw Error("unassigned");if(a.audit.rounded_max_abs_error>Math.min(1,60/n))throw Error("rounding");report.push(a.audit)}return report}
