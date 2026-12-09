import {readFileSync} from 'node:fs';
import {testScenario} from './scenario_features_v1.mjs';
const c=JSON.parse(readFileSync(new URL('../config/parameter_catalog_v2.json',import.meta.url),'utf8'));
console.log(JSON.stringify(testScenario(c),null,2));
