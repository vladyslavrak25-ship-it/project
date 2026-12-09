// Stage 5 scenario feature adapter, NOT a migration response model.
export function mapScenario(c,s,a){
  if(c.catalog_version!=="2.0.0-handoff")throw Error("catalog");
  const has=(o,k)=>Object.prototype.hasOwnProperty.call(o,k), required=["initial_share","alert_duration","scheduled_outage","rent_change","real_purchasing_power_change","education_access","social_support_availability","backup_hours","budget_mode"];
  if(!s||required.some(k=>!has(s,k)))throw Error("explicit scenario required");
  for(const id of required.slice(0,5)){const v=s[id],p=c.scenarios.find(x=>x.id===id);if(!Number.isFinite(v)||v<p.low||v>p.high)throw Error("scenario bounds "+id)}
  const ordinal=["improved","unchanged","worsened"];for(const k of ["education_access","social_support_availability"])if(!ordinal.includes(s[k]))throw Error(k);
  if(!Number.isFinite(s.backup_hours)||s.backup_hours<0||s.backup_hours>24)throw Error("backup_hours");
  if(!["aggregate_purchasing_power","rent_only"].includes(s.budget_mode))throw Error("budget_mode");
  if(!a?.housing_context)throw Error("agent context");
  const h=a.housing_context;
  if(!["owned_property","rented","hosted_for_free","not_applicable_or_blank","do_not_know"].includes(h.tenure)||!["yes","no","unknown"].includes(h.alternative_energy)||!["yes","no"].includes(h.minors_present)||!["yes","no","unknown"].includes(h.private_support))throw Error("agent categories");
  const renter=h.tenure==="rented"?true:["owned_property","hosted_for_free"].includes(h.tenure)?false:null;
  const ref=c.evidence_registry.find(r=>r.category==="housing"&&r.parameter_id==="one_room_rent");
  if(!ref||!Number.isFinite(ref.value))throw Error("rent context");
  const reserve=h.alternative_energy==="yes"?s.backup_hours:h.alternative_energy==="no"?0:null;
  return {agent_id:a.id,reference_initial_share:s.initial_share,initial_intent:null,migration_probability:null,
    safety:{alert_hours_per_day:s.alert_duration,scope:"city context not personal exposure"},
    economy:{purchasing_power_change_pct:s.budget_mode==="aggregate_purchasing_power"?s.real_purchasing_power_change:null,active:s.budget_mode==="aggregate_purchasing_power",welfare:a.welfare},
    housing:{tenure:h.tenure,rent_shock_pct:s.budget_mode==="rent_only"?(renter===true?s.rent_change:renter===false?0:null):null,active:s.budget_mode==="rent_only",one_room_market_reference_uah_month:ref.value*(1+s.rent_change/100),market_context_only:true,eviction_risk:h.eviction_risk,dwelling_damage:h.dwelling_damage},
    infrastructure:{scheduled_outage_hours_day:s.scheduled_outage,alternative_energy:h.alternative_energy,assumed_reserve_hours:reserve,illustrative_uncovered_hours:reserve===null?null:Math.max(0,s.scheduled_outage-reserve)},
    education:{children_present:h.minors_present,child_related_access_change:h.minors_present==="yes"?s.education_access:"not_applicable",adult_education_relevance:null},
    social:{private_support_receipt:h.private_support,scenario_availability:s.social_support_availability,social_threat:h.social_threat,actual_available_support:null},
    assumption_flags:["no migration probability or behavior coefficient","reference initial share not allocated here","only one economic/rent shock active; market rent is context","backup duration hypothetical and fully covers that many scheduled hours","ordinal education and support changes are proposed, not measured","adult education relevance not inferred from broad activity","no social cascade or household clusters"]};
}
export function testScenario(c){
  const s={initial_share:.15,alert_duration:1.503226,scheduled_outage:9.58,rent_change:30,real_purchasing_power_change:-10.603448,education_access:"worsened",social_support_availability:"unchanged",backup_hours:4,budget_mode:"rent_only"};
  const a={id:1,welfare:"low",housing_context:{tenure:"rented",minors_present:"yes",alternative_energy:"yes",private_support:"no",social_threat:"no",eviction_risk:"unknown",dwelling_damage:"no"}};
  const tests=[];function ok(name,condition){if(!condition)throw Error(name);tests.push({name,passed:true})}
  const m=mapScenario(c,s,a);ok("renter +30% context and shock",m.housing.rent_shock_pct===30&&Math.abs(m.housing.one_room_market_reference_uah_month-13615.875)<1e-7);
  ok("no duplicate economic shock",m.economy.purchasing_power_change_pct===null);
  ok("reserve arithmetic",Math.abs(m.infrastructure.illustrative_uncovered_hours-5.58)<1e-9);
  ok("no behavioral output",m.initial_intent===null&&m.migration_probability===null);
  const other=(h)=>({...a,housing_context:{...a.housing_context,...h}});
  ok("owner zero rent shock",mapScenario(c,s,other({tenure:"owned_property"})).housing.rent_shock_pct===0);
  ok("unknown tenure remains unknown",mapScenario(c,s,other({tenure:"do_not_know"})).housing.rent_shock_pct===null);
  ok("unknown reserve remains unknown",mapScenario(c,s,other({alternative_energy:"unknown"})).infrastructure.illustrative_uncovered_hours===null);
  ok("no children no child effect",mapScenario(c,s,other({minors_present:"no"})).education.child_related_access_change==="not_applicable");
  const agg=mapScenario(c,{...s,budget_mode:"aggregate_purchasing_power"},a);ok("aggregate mode excludes separate rent shock",agg.housing.rent_shock_pct===null&&agg.economy.purchasing_power_change_pct===s.real_purchasing_power_change);
  for(const [name,bad] of [["reject null input",{...s,backup_hours:null}],["reject out of bounds",{...s,scheduled_outage:24}],["reject unknown ordinal",{...s,education_access:"2"}],["reject absent budget mode",Object.fromEntries(Object.entries(s).filter(([k])=>k!=="budget_mode"))]]){let rejected=false;try{mapScenario(c,bad,a)}catch{rejected=true}ok(name,rejected)}
  return {tests,example:m};
}
