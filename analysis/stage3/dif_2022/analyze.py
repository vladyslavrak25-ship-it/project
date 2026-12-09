import argparse, struct, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
def read_sav(path, expected):
    # Narrow reader for this specific little-endian numeric byte-compressed SAV.
    with open(path,'rb') as f:
        h=f.read(176)
        assert h[:4]==b'$FL2' and struct.unpack_from('<i',h,72)[0]==1
        width,compression,weight,n=struct.unpack_from('<4i',h,68)
        assert (width,compression,weight,n)==expected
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
    p=argparse.ArgumentParser(); p.add_argument('sav22'); p.add_argument('sav23'); p.add_argument('out'); a=p.parse_args(); out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    a22=read_sav(a.sav22,(116,1,0,600)); a23=read_sav(a.sav23,(97,1,0,1202))
    assert a22.V59.is_unique and a23.V43.is_unique
    x=a22; x['city']=x.V50.map({1:'Kyiv',2:'Lviv',3:'Dnipro'})
    x['plan']=x.V43.map({1:'stay',2:'return_soon',3:'return_after_liberation',4:'return_after_war',5:'onward_internal',6:'abroad',7:'undecided'})
    x['y']=x.V43.map({1:0,2:0,3:0,4:0,5:1,6:1});x['y_all']=x.V43.map({1:0,2:0,3:0,4:0,5:1,6:1,7:0})
    x['age60plus']=x.V47.map({1:0,2:0,3:0,4:0,5:1});x['poverty']=x.V53.map({1:1,2:0,3:0,4:0,5:0});x['weak_belonging']=x.V33.map({1:0,2:0,3:1,4:1});x['employed']=x.V54.map({1:1,2:0});x['unsafe']=x.V36.map({1:1,2:1,3:0,4:0});x['anxiety']=x.V34.map({1:0,2:0,3:0,4:1});x['no_local_friends']=x.V15.map({1:0,2:0,3:1});x['sheltered']=x.V41_2.map({0:0,1:1})
    t=a23; t['city']=t.V37.map({1:'Dnipro',2:'Kyiv',3:'Lviv'});t=t[t.city.notna()].copy();t['plan']=t.V33.map({1:'return_soon',2:'return_after_war',3:'stay',4:'onward_internal',5:'abroad',6:'undecided'});t['y']=t.V33.map({1:0,2:0,3:0,4:1,5:1});t['y_all']=t.V33.map({1:0,2:0,3:0,4:1,5:1,6:0});t['age60plus']=t.V36.map({1:0,2:0,3:0,4:0,5:1});t['poverty']=t.V40.map({1:1,2:0,3:0,4:0,5:0});t['weak_belonging']=t.V28.map({1:0,2:0,3:1,4:1});t['employed']=t.V41.map({1:1,2:0,3:0});t['anxiety']=t.V2.map({1:0,2:0,3:0,4:1});t['sheltered']=t.V32_2.map({0:0,1:1})
    rows=[]; fits=[]; estimates=[]; groups=[]
    core=['age60plus','poverty','weak_belonging','employed']; common=core+['anxiety','sheltered']
    for yr,d in [(2022,x),(2023,t)]:
        for city,g in [('all',d),*list(d.groupby('city'))]:
            for plan,k in g.plan.value_counts().items(): rows.append([yr,city,plan,int(k),len(g)])
        for scope,g in [('all',d),('Kyiv',d[d.city=='Kyiv'])]:
            for v in common+(['unsafe','no_local_friends'] if yr==2022 else []):
                for level,gg in g.dropna(subset=['y',v]).groupby(v): groups.append([yr,scope,v,int(level),len(gg),int(gg.y.sum())])
        for y in ['y','y_all']:
            specs=[('core',core)]+[(v,[v,'age60plus'] if v!='age60plus' else [v]) for v in ['anxiety','sheltered']+(['unsafe','no_local_friends'] if yr==2022 else [])]
            for name,vs in specs:
                g=d.dropna(subset=[y,'city']+vs);fit=smf.logit(y+' ~ '+' + '.join(vs)+' + C(city)',g).fit(disp=False,maxiter=100);assert fit.mle_retvals['converged'] and np.isfinite(fit.params).all(); ci=fit.conf_int();fits.append([yr,y,name,len(g),int(g[y].sum()),len(fit.params),fit.prsquared]);
                for v in vs: estimates.append([yr,y,name,v,float(np.exp(fit.params[v])),float(np.exp(ci.loc[v,0])),float(np.exp(ci.loc[v,1])),fit.pvalues[v]])
    pd.DataFrame(rows,columns=['year','city','plan','count','n']).to_csv(out/'outcomes.csv',index=False)
    pd.DataFrame(groups,columns=['year','scope','predictor','level','n','events']).to_csv(out/'descriptive.csv',index=False)
    pd.DataFrame(fits,columns=['year','outcome','model','n','events','parameters','pseudo_R2']).to_csv(out/'model_audit.csv',index=False,float_format='%.6f')
    pd.DataFrame(estimates,columns=['year','outcome','model','term','OR','CI_low','CI_high','p']).to_csv(out/'estimates.csv',index=False,float_format='%.6f')
    (out/'input_audit.json').write_text(json.dumps({'2022_sha256':hashlib.sha256(Path(a.sav22).read_bytes()).hexdigest(),'2023_sha256':hashlib.sha256(Path(a.sav23).read_bytes()).hexdigest(),'2022_n':len(a22),'2023_three_city_n':len(t),'2022_weight_index':0,'2023_weight_index':0},indent=2)+'\n')
if __name__=='__main__':main()
