"""Stage 3.9 aggregate replication. No individual records emitted.
Usage: python analyze.py original_youth_frequency.xlsx IDP0223.sav MSNA2025.xlsx
Requires numpy/pandas/scipy/statsmodels (for DIF), standard library for XLSX.
"""
import sys, zipfile, xml.etree.ElementTree as ET, re, math
from pathlib import Path
from collections import defaultdict
import importlib.util
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from statsmodels.formula.api import logit
N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
class Xlsx:
    def __init__(self,z):
        self.z=z
        self.ss=[''.join(t.text or '' for t in x.iter(N+'t')) for x in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        rel={x.attrib['Id']:x.attrib['Target'] for x in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        self.sheets={x.attrib['name']:rel[x.attrib[R+'id']].lstrip('/') for x in ET.fromstring(z.read('xl/workbook.xml')).iter(N+'sheet')}
    def rows(self,name,keys=None):
        p=self.sheets[name]
        if not p.startswith('xl/'): p='xl/'+p
        hdr=None
        with self.z.open(p) as f:
            for _,r in ET.iterparse(f,events=('end',)):
                if r.tag!=N+'row':continue
                a={}
                for c in r.iter(N+'c'):
                    k=re.sub(r'\d+','',c.attrib['r'])
                    if hdr is not None and k not in hdr:continue
                    v=c.find(N+'v')
                    if v is not None and v.text is not None:a[k]=self.ss[int(v.text)] if c.attrib.get('t')=='s' else v.text
                if keys is None:yield int(r.attrib['r']),a
                elif hdr is None:
                    hdr={k:v for k,v in a.items() if v in keys}
                    assert len(hdr)==len(keys)
                else:yield {v:a.get(k) for k,v in hdr.items()}
                r.clear()
with zipfile.ZipFile(sys.argv[1]) as z:
    x=Xlsx(z)
    for name in ['Регіони','Вік (4 групи)','Освіта','Зайнятість','Наявність дітей']:
        rows={i:a for i,a in x.rows(name) if i in (2,245,264,265,273)}
        assert rows[245]['A'].startswith('21.') and rows[264]['A'].startswith('24.')
        for k,v in rows[2].items():
            if k in ('A','B') or k not in rows[245]:continue
            print('youth',name,v,float(rows[245][k])*100,(float(rows[264][k])+float(rows[265][k]))*100,float(rows[273][k])*100)
# DIF reuse the source-specific reader from the stage 3.1 analysis.
spec=importlib.util.spec_from_file_location('dif_reader',Path(__file__).resolve().parent.parent/'dif_2023'/'analyze.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
x=mod.read_sav(sys.argv[2])
assert x.V43.is_unique and x.V37.eq(2).sum()==201
x['need']=x.V19.map({2:1,3:1,4:0,5:0})
x['y']=x.V33.map({1:0,2:0,3:0,4:1,5:1})
x['y_all']=x.V33.map({1:0,2:0,3:0,4:1,5:1,6:0})
x['y_nonreturn']=x.V33.map({3:0,4:1,5:1})
x['age60plus']=x.V36.map({1:0,2:0,3:0,4:0,5:1})
x['woman']=x.V35.map({1:0,2:1})
x['employed']=x.V41.map({1:1,2:0,3:0})
x['poverty']=x.V40.map({1:1,2:0,3:0,4:0,5:0})
x['city']=x.V37.astype(int).astype(str)
for scope,d in [('all',x),('kyiv',x[x.V37==2])]:
    for y in ['y','y_all','y_nonreturn']:
        t=pd.crosstab(d.need,d[y]).reindex(index=[1,0],columns=[1,0],fill_value=0)
        OR,p=fisher_exact(t);se=math.sqrt(sum(1/k for k in t.values.flatten()))
        print('dif',scope,y,t.values.tolist(),OR,math.exp(math.log(OR)-1.96*se),math.exp(math.log(OR)+1.96*se),p)
for y in ['y','y_all','y_nonreturn']:
    d=x.dropna(subset=[y,'need','woman','age60plus','employed','poverty','city'])
    fit=logit(y+'~need+C(city)+woman+employed+poverty',data=d).fit(disp=False)
    assert fit.mle_retvals['converged']
    print('adjusted',y,len(d),d[y].sum(),np.exp(fit.params['need']),np.exp(fit.conf_int().loc['need']).tolist(),fit.pvalues['need'])
with zipfile.ZipFile(sys.argv[3]) as z:
    x=Xlsx(z)
    hh={r['uuid'] for r in x.rows('Main',['uuid','stratum','oblast']) if r['stratum']=='kyiv' and r['oblast']=='UA80'}
    m=[r for r in x.rows('Household Members',['uuid','ind_age','person_id']) if r['uuid'] in hh]
    age=defaultdict(list)
    for r in m:age[r['uuid']].append(int(float(r['ind_age'])))
    assert len(hh)==129 and len(m)==326 and sum(t>=18 for a in age.values() for t in a)==264
    for label,lo,hi in [('any_0_17',0,17),('age_3_5',3,5),('age_6_17',6,17)]:
        group=[h for h,a in age.items() if any(lo<=t<=hi for t in a)]
        print('REACH',label,len(group),sum(sum(t>=18 for t in age[h]) for h in group),sum(sum(lo<=t<=hi for t in age[h]) for h in group))
