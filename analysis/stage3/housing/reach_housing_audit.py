"""Reproduce aggregate MSNA housing audit from local original XLSX.
Usage: python reach_housing_audit.py MSNA2025.xlsx MSNA2026.xlsx
Python 3 standard library; outputs only aggregate counts/summary, no identifiers.
Do not publish restricted originals. Worksheet mapping verified in these exact versions.
"""
import sys, zipfile, xml.etree.ElementTree as ET, re, collections, statistics
NS='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
class Xlsx:
    def __init__(self,path):
        self.z=zipfile.ZipFile(path)
        self.ss=[''.join(t.text or '' for t in x.iter(NS+'t')) for x in ET.fromstring(self.z.read('xl/sharedStrings.xml'))]
    def rows(self,i,keep=None):
        with self.z.open(f'xl/worksheets/sheet{i}.xml') as f:
            for _,r in ET.iterparse(f,events=('end',)):
                if r.tag!=NS+'row': continue
                a={}
                for c in r:
                    k=re.sub(r'\\d+','',c.get('r',''))
                    if keep is not None and k not in keep: continue
                    v=c.find(NS+'v')
                    if v is not None and v.text is not None:
                        a[k]=self.ss[int(v.text)] if c.get('t')=='s' else v.text
                yield a
                r.clear()
    def select(self,i,cols):
        inv={v:k for k,v in next(self.rows(i)).items()}
        for r in self.rows(i,{inv[c] for c in cols}):
            yield {c:r.get(inv[c]) for c in cols}
x=Xlsx(sys.argv[1])
v=['K_6_occupancy_arrang','K_7_evict_risk','K_10_shelter_damage']
cols=['uuid','stratum','oblast','hh_size','weight','H_1_short_exp_types/rent_for_shelter_and_or_land','H_5_exp_rent','total_income','total_expenditure']+v
allhh=[r for r in x.select(2,cols) if r['uuid'] and r['uuid']!='uuid']
hh=[r for r in allhh if r['stratum']=='kyiv']
ids={r['uuid']:r for r in hh}
assert len(allhh)==2813 and len(ids)==len(hh)==129 and all(r['oblast']=='UA80' for r in hh)
assert len({r['weight'] for r in hh})==1
m=[r for r in x.select(3,['uuid','ind_age','person_id','weight']) if r['uuid'] in ids]
assert len(m)==326==sum(int(r['hh_size']) for r in hh) and len({r['person_id'] for r in m})==326
adult=[r for r in m if r['ind_age'] and float(r['ind_age'])>=18]
assert len(adult)==264 and len({r['weight'] for r in adult})==1
for k in v:
    print(k,'households',collections.Counter(r[k] for r in hh),'adults',collections.Counter(ids[r['uuid']][k] for r in adult))
print('rent or land expense reported',collections.Counter(r['H_1_short_exp_types/rent_for_shelter_and_or_land'] for r in hh))
renters=[r for r in hh if r[v[0]]=='rented']
for label,sub in [('all',hh),('rented',renters)]:
    vals=[float(r['H_5_exp_rent']) for r in sub if r['H_5_exp_rent']]
    print(label,'rent',len(vals),statistics.median(vals),statistics.mean(vals))
    for den in ('total_income','total_expenditure'):
        ratios=[float(r['H_5_exp_rent'])/float(r[den]) for r in sub if r['H_5_exp_rent'] and r[den] and float(r[den])>0]
        print(label,den,len(ratios),statistics.median(ratios),sum(a>=.3 for a in ratios))
for label in ('owned_property','rented'):
    sub=[r for r in hh if r[v[0]]==label]
    print(label,len(sub),collections.Counter(r[v[1]] for r in sub),collections.Counter(r[v[2]] for r in sub))
y=Xlsx(sys.argv[2]); all26=[r for r in y.select(2,['uuid','admin1_pcode','admin1']) if r['uuid'] and r['uuid']!='uuid']
assert len(all26)==len({r['uuid'] for r in all26})==3867
print('2026 geographic audit',collections.Counter((r['admin1_pcode'],r['admin1']) for r in all26))
assert not any(r['admin1_pcode']=='UA80' or r['admin1']=='Kyiv' for r in all26)
