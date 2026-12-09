"""Reproduction script for exploratory KIIS September 2025 analysis.
Run: python analyze.py path/to/Data_Omn_Sept2025_KIIS.csv output_dir
Dependencies: pandas, numpy, statsmodels.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm

def run(path,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    x=pd.read_csv(path,encoding='utf-8-sig',dtype=str,keep_default_na=False).apply(lambda c:c.str.strip())
    assert len(x)==2012 and x.V1.is_unique
    x['weight']=pd.to_numeric(x.weights1000,errors='coerce')
    x['y']=x.k9.map({'1':1,'2':1,'3':0,'4':0})
    risk={'1':'expect_attack','2':'expect_attack','3':'half_half','4':'not_expect_attack','5':'not_expect_attack','6':'unknown','7':'unknown'}
    for v in ['k2v','k3v']: x[v+'_risk']=x[v].map(risk)
    a=x[x.k9.ne('')].copy()
    assert len(a)==1023 and a.weight.gt(0).all()
    assert ((a.k2v.ne('')).astype(int)+(a.k3v.ne('')).astype(int)).eq(1).all()
    assert a.k2v.ne('').sum()==510 and a.k3v.ne('').sum()==513
    def measures(d):
        v=d[d.y.notna()]; pos=d[d.y.eq(1)]
        return [len(d),len(v),len(pos),100*pos.weight.sum()/d.weight.sum(),100*pos.weight.sum()/v.weight.sum()]
    summary=[];groups=[]
    for scope,d0 in [('all',x),('kyiv',x[x.oblast.eq('2')])]:
        d=d0[d0.k9.ne('')];m=measures(d)
        summary.append([scope,len(d0),*m[:3],100*m[2]/m[0],*m[3:]])
    for col in ['age_4gr','sex','k2v_risk','k3v_risk']:
        for level,d in a.groupby(col,dropna=True):
            groups.append(['all',col.replace('_risk',''),level,*measures(d)])
    pd.DataFrame(summary,columns=['scope','n_all','n_asked','n_valid','n_yes','unweighted_yes_pct_all','weighted_yes_pct_all','weighted_yes_pct_valid']).to_csv(out/'baseline.csv',index=False,float_format='%.6f')
    pd.DataFrame(groups,columns=['scope','variable','level','n_asked','n_valid','n_yes','weighted_yes_pct_all','weighted_yes_pct_valid']).to_csv(out/'descriptive_groups.csv',index=False,float_format='%.6f')
    rows=[];aud=[]
    for name in ['demography','k2v','k3v']:
        d=a[a.y.notna()].copy()
        if name!='demography':d=d[d[name+'_risk'].isin(['expect_attack','half_half','not_expect_attack'])]
        X=pd.DataFrame({'intercept':1.,'sex_2':d.sex.eq('2').astype(float),'age_1':d.age_4gr.eq('1').astype(float),'age_2':d.age_4gr.eq('2').astype(float),'age_3':d.age_4gr.eq('3').astype(float)},index=d.index)
        if name!='demography':
            X['expect_attack']=d[name+'_risk'].eq('expect_attack').astype(float)
            X['half_half']=d[name+'_risk'].eq('half_half').astype(float)
        for wt in [False,True]:
            w=d.weight if wt else np.ones(len(d))
            fit=sm.GLM(d.y,X,family=sm.families.Binomial(),freq_weights=w).fit()
            assert fit.converged
            label=name+('_weighted' if wt else '_unweighted')
            ybar=np.average(d.y,weights=w)
            null=np.sum(w*(d.y*np.log(ybar)+(1-d.y)*np.log(1-ybar)))
            aud.append([label,len(d),int(d.y.sum()),len(X.columns),int(wt),1-fit.llf/null])
            for k,b in fit.params.items():
                se=fit.bse[k]
                rows.append([label,k,b,np.exp(b),None if wt else se,None if wt else np.exp(b-1.96*se),None if wt else np.exp(b+1.96*se)])
    pd.DataFrame(rows,columns=['model','term','beta','OR','SE','CI_low','CI_high']).to_csv(out/'logit_results.csv',index=False,float_format='%.6f')
    pd.DataFrame(aud,columns=['model','n','events','parameters','weighted','McFadden_R2']).to_csv(out/'model_audit.csv',index=False,float_format='%.6f')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('csv');p.add_argument('out');a=p.parse_args();run(a.csv,a.out)
