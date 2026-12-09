"""Reproduce housing summaries from the two aggregate CSV inputs in this repo.
Run from repository root: python analysis/stage3/housing/analyze.py
No person-level input or third-party dependency.
"""
import csv, math
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
def read(path):
    with (ROOT/path).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def write(name,header,rows):
    with (OUT/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n"); w.writerow(header); w.writerows(rows)
def f(x): return f"{x:.6f}"
rent=read("data/03_housing/kyiv_rent_1room_2023_2026.csv")
r={x["month"]:float(x["monthly_rent_uah"]) for x in rent}
assert len(r)==len(rent)==42
assert sorted(r)==[f"{y}-{m:02}" for y in range(2023,2027) for m in range(1,7 if y==2026 else 13)]
assert all(v>0 for v in r.values())
years=defaultdict(list)
for m,v in sorted(r.items()): years[m[:4]].append(v)
write("rent_yearly.csv",["year","months","mean_uah","min_uah","max_uah","first_uah","last_uah"],[[y,len(v),*[f(x) for x in [sum(v)/len(v),min(v),max(v),v[0],v[-1]]]] for y,v in years.items()])
base=r["2026-06"]
write("rent_changes.csv",["comparison","start_month","end_month","start_uah","end_uah","change_pct"],[[name,m,"2026-06",f(r[m]),f(base),f(100*(base/r[m]-1))] for name,m in [("full_period","2023-01"),("year_on_year","2025-06"),("since_2025_dec","2025-12")]])
write("rent_scenarios.csv",["change_pct","nominal_monthly_uah","status"],[[p,f(base*(1+p/100)),"observed_reference" if p==0 else "scenario_assumption"] for p in [-20,-10,0,10,20,30]])
raw=read("analysis/housing/dif_2023_kyiv_housing_intentions.csv")
keys=["housing_access_n","return_days","return_after_war","stay","move_other","abroad","uncertain"]
for row in raw: assert int(row[keys[0]])==sum(int(row[k]) for k in keys[1:])
assert sorted(int(x["housing_access_code"]) for x in raw)==list(range(1,7))
def group(codes):
    return [sum(int(x[k]) for x in raw if int(x["housing_access_code"]) in codes) for k in keys]
groups=[("risk",group([1,2,3,4])),("secure",group([5])),("unknown",group([6])),("all_valid_housing",group(list(range(1,7))))]
assert groups[-1][1][0]==199
rows=[]
for name,(n,days,war,stay,move,abroad,u) in groups:
    e=move+abroad
    rows.append([name,n,days,war,stay,move,abroad,u,e,n-u,f(100*e/n),f(100*e/(n-u)),f(100*e/(stay+e))])
write("dif_housing_groups.csv",["group","n","return_days","return_after_war","stay","move_other","abroad","uncertain","events","defined_n","all_pct","defined_pct","nonreturn_pct"],rows)
def fisher(a,b,c,d):
    n=a+b+c+d; k=a+c; m=a+b
    def pr(x): return math.comb(k,x)*math.comb(n-k,m-x)/math.comb(n,m)
    p=pr(a)
    return min(1.,sum(pr(i) for i in range(max(0,m-(n-k)),min(m,k)+1) if pr(i)<=p+1e-12))
_,(n1,_,_,s1,m1,e1,u1)=groups[0]
_,(n0,_,_,s0,m0,e0,u0)=groups[1]
a=m1+e1;c=m0+e0
out=[]
for name,b,d in [("defined",n1-u1-a,n0-u0-c),("all",n1-a,n0-c),("nonreturn",s1,s0)]:
    odds=a*d/(b*c); se=math.sqrt(sum(1/x for x in [a,b,c,d]))
    out.append([name,a,b,c,d,*[f(x) for x in [odds,math.exp(math.log(odds)-1.96*se),math.exp(math.log(odds)+1.96*se),fisher(a,b,c,d)]]])
write("dif_housing_effects.csv",["outcome","risk_events","risk_other","secure_events","secure_other","OR","wald_ci_low","wald_ci_high","fisher_p_two_sided"],out)
