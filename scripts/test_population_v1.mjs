import {readFileSync} from 'node:fs';
import {generatePopulation,runTests} from './population_v1.mjs';
const c=JSON.parse(readFileSync(new URL('../config/parameter_catalog_v2.json',import.meta.url),'utf8'));
const counts=Object.fromEntries(readFileSync(new URL('../analysis/stage3/infrastructure/reach_utility_profiles.csv',import.meta.url),'utf8').trim().split('\n').slice(1).map(l=>{let r=l.split(',');return [r[0],+r[4]]}));
console.log(JSON.stringify(runTests(c,counts),null,2));
