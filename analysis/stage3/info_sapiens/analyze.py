"""Reproduce the Info Sapiens profile tables. Python: pandas, numpy, pyreadstat.
python analyze.py input.sav.gz output_dir
"""
import argparse, gzip, tempfile, shutil
from pathlib import Path
import pandas as pd
import numpy as np
import pyreadstat

def run(path,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'input.sav'
        with gzip.open(path,'rb') as f,target.open('wb') as g:shutil.copyfileobj(f,g)
        x,meta=pyreadstat.read_sav(str(target),user_missing=True)
    x.columns=x.columns.str.upper()
    assert len(x)==50832 and len(x.columns)==59
    ky=x[x.V83.eq(10)&x.V11.between(18,110)].copy()
    assert len(ky)==4767 and ky.V51.gt(0).all() and ky.V70.eq(1).all()
    audit=[];profiles=[];joint=[]
    for code in range(1,6):
        y=2021+code;d=ky[ky.V53.eq(code)];a=x[x.V53.eq(code)]
        audit.append([y,len(a),len(d),int(d.V51.gt(0).sum()),d.V51.sum(),d.V52.nunique(),int(d.V69.eq(1).sum()),int(d.V69.eq(2).sum())])
        if y>=2025:
            for v in ['V10','V54','V55','V56','V46','V69','V5']:
                for k,g in d.groupby(d[v].fillna(-99)):
                    profiles.append([y,v,int(k),len(g),len(d),g.V51.sum(),d.V51.sum(),100*g.V51.sum()/d.V51.sum()])
        if y==2025:
            d=d.assign(age=pd.cut(d.V11,[17,29,44,59,110],labels=['18_29','30_44','45_59','60_plus']))
            for age,g in d.groupby('age',observed=True):
                k=g[g.V56.isin([1,2,3,4])];e=k[k.V56.eq(1)]
                joint.append([age,len(g),g.V51.sum(),len(k),k.V51.sum(),len(e),e.V51.sum(),100*g.V51.sum()/d.V51.sum(),100*e.V51.sum()/k.V51.sum()])
    pd.DataFrame(audit,columns=['year','all_records','kyiv_adults','positive_weight_n','sum_weights','months_kyiv','idp_code1','idp_code2']).to_csv(out/'year_audit.csv',index=False,float_format='%.6f')
    pd.DataFrame(profiles,columns=['year','variable','code','n','n_total','weight_sum','weight_total','weighted_percent_all']).to_csv(out/'profiles.csv',index=False,float_format='%.6f')
    pd.DataFrame(joint,columns=['age','n','weight_sum','valid_job_n','valid_job_weight','employed_n','employed_weight','weighted_age_share','weighted_employed_valid_pct']).to_csv(out/'age_employment_2025.csv',index=False,float_format='%.6f')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('sav_gz');p.add_argument('out');a=p.parse_args();run(a.sav_gz,a.out)
