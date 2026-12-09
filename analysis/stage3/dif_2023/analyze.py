"""DIF 2023 IDP exploratory analysis. Usage: python analyze.py IDP0223.sav output_dir
Dependencies: pandas, numpy, statsmodels, scipy. Only aggregate outputs.
"""
import argparse, struct, hashlib, json
from pathlib import Path
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
from scipy.stats import fisher_exact

def read_sav(path):
    # Narrow reader for this specific little-endian numeric byte-compressed SAV.
    with open(path,'rb') as f:
        h=f.read(176)
        assert h[:4]==b'$FL2' and struct.unpack_from('<i',h,72)[0]==1
        width,compression,weight,n=struct.unpack_from('<4i',h,68)
        assert (width,compression,weight,n)==(97,1,0,1202)
        bias=struct.unpack_from('<d',h,84)[0]; names=[]
        def i(): return struct.unpack('<i',f.read(4))[0]
        while True:
            t=i()
            if t==2:
                typ,lab,miss,pf,wf=struct.unpack('<5i',f.read(20)); assert typ==0
                names.append(f.read(8).decode('ascii').strip())
                if lab:
                    length=i(); f.read((length+3)//4*4)
                f.read(abs(miss)*8)
            elif t==3:
                for _ in range(i()):
                    f.read(8); length=f.read(1)[0];f.read(((length+8)//8)*8-1)
            elif t==4: f.read(i()*4)
            elif t==6: f.read(i()*80)
            elif t==7:
                sub,size,count=struct.unpack('<3i',f.read(12));f.read(size*count)
            elif t==999: f.read(4);break
            else: raise ValueError(t)
        vals=[];done=False
        while not done:
            block=f.read(8)
            if not block: break
            for c in block:
                if c==0: continue
                if c==252: done=True;break
                if c==253: v=struct.unpack('<d',f.read(8))[0]
                elif c==255: v=np.nan
                elif c==254: raise ValueError('unexpected string')
                else: v=c-bias
                vals.append(v)
        assert len(vals)==n*width and len(names)==width
    return pd.DataFrame(np.array(vals).reshape(n,width),columns=names).replace(-99,np.nan)

def main():
    p=argparse.ArgumentParser();p.add_argument('sav');p.add_argument('out');a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    x=read_sav(a.sav); assert x.V43.is_unique and x.V37.eq(2).sum()==201
    assert x.V33.value_counts().sort_index().tolist()==[28,635,148,43,87,261]
    counts=pd.crosstab(x.V37,x.V33).reindex(columns=range(1,7),fill_value=0);counts.loc['all']=counts.sum();counts.columns=['return_soon','return_after_war','stay','onward_internal','abroad','undecided'];counts['n']=counts.sum(axis=1);counts.to_csv(out/'outcomes_by_city.csv')
    # Keep uncertainty in housing explicit (not equal to insecurity); other unknowns excluded.
    x['housing']=x.V7.map({1:'risk',2:'risk',3:'risk',4:'risk',5:'secure',6:'unknown'})
    x['poverty']=x.V40.map({1:1,2:0,3:0,4:0,5:0})
    x['weak_belonging']=x.V28.map({1:0,2:0,3:1,4:1})
    x['anxiety']=x.V2.map({1:0,2:0,3:0,4:1})
    x['employed']=x.V41.map({1:1,2:0,3:0})
    x['age60plus']=x.V36.map({1:0,2:0,3:0,4:0,5:1})
    x['woman']=x.V35.map({1:0,2:1})
    x['city']=x.V37.astype(int).astype(str)
    x['sheltered']=x.V32_2.map({0:0,1:1})
    # Outcome: onward move to new settlement or abroad, not return. Undecided omitted primary.
    x['y']=x.V33.map({1:0,2:0,3:0,4:1,5:1})
    x['y_all']=x.V33.map({1:0,2:0,3:0,4:1,5:1,6:0})
    x['y_nonreturn']=x.V33.map({3:0,4:1,5:1})
    predictors=['housing','poverty','weak_belonging','anxiety','employed','age60plus','woman','sheltered','city']
    formula='C(housing, Treatment(reference="secure")) + poverty + weak_belonging + anxiety + employed + age60plus + woman + sheltered + C(city)'
    estimates=[]; fits=[]; groups=[]
    for y in ['y','y_all','y_nonreturn']:
        d=x.dropna(subset=[y]+predictors).copy(); events=int(d[y].sum())
        fit=smf.logit(y+' ~ '+formula,data=d).fit(disp=False,maxiter=100)
        assert fit.mle_retvals['converged'] and np.isfinite(fit.params).all()
        ci=fit.conf_int(); fits.append([y,len(d),events,len(fit.params),fit.prsquared,fit.mle_retvals['converged'],int(d.city.eq('2').sum())])
        for term,b in fit.params.items(): estimates.append([y,term,b,float(np.exp(b)),float(np.exp(ci.loc[term,0])),float(np.exp(ci.loc[term,1])),fit.pvalues[term]])
    for scope,d in [('all',x),('kyiv',x[x.V37.eq(2)])]:
        for var in predictors[:-1]:
            for level,g in d.dropna(subset=['y',var]).groupby(var):
                groups.append([scope,var,level,len(g),int(g.y.sum()),g.y.mean()])
    pd.DataFrame(estimates,columns=['outcome','term','beta','OR','CI_low','CI_high','p']).to_csv(out/'logit_results.csv',index=False,float_format='%.6f')
    pd.DataFrame(fits,columns=['outcome','n','events','parameters','McFadden_R2','converged','kyiv_n']).to_csv(out/'model_audit.csv',index=False,float_format='%.6f')
    pd.DataFrame(groups,columns=['scope','variable','level','n','events','share']).to_csv(out/'descriptive_groups.csv',index=False,float_format='%.6f')
    # Input hash is provenance, no respondent identifiers exported.
    (out/'input_audit.json').write_text(json.dumps({'sha256':hashlib.sha256(Path(a.sav).read_bytes()).hexdigest(),'rows':len(x),'columns':97,'kyiv':int(x.V37.eq(2).sum()),'weight_index':0},indent=2)+'\n')
if __name__=='__main__':main()
