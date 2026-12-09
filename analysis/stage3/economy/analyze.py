"""Reproduce aggregate economy outputs; run from any directory.
Python 3 + pandas, pyreadstat for employment. No raw record exports.
"""
import csv, gzip, hashlib, tempfile
from pathlib import Path
from collections import defaultdict
from math import prod, isfinite
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
def write(name,header,rows):
    with (OUT/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n"); w.writerow(header); w.writerows(rows)
def f(v): return f"{v:.6f}"
base=ROOT/"data/02_economy/kiis_financial_1994_2025"
packed=b"".join(p.read_bytes() for p in sorted((base/"parts").glob("*.part*")))
assert hashlib.sha256(packed).hexdigest()=="0ee9d7087b04b7571886bf6a58d250355f3a294a7131bcd432f9d04218c6ca86"
raw=gzip.decompress(packed)
assert hashlib.sha256(raw).hexdigest()=="917bf67d9c45381ec7fbb417e29198bb17ccaf44506b455041eafa7178cfb61d"
groups=defaultdict(list)
reader=csv.DictReader(raw.decode("utf-8-sig").splitlines())
total=0
for x in reader:
    total+=1
    y=int(x["year"])
    if y not in range(2022,2026) or x["oblast_now"]!="2": continue
    try: age=float(x["age"]); w=float(x["weight"])
    except ValueError: continue
    if 18<=age<=110 and w>0 and isfinite(w): groups[y].append((x["month"],x["finsit"],w))
assert total==247981
rows=[]
for y,g in sorted(groups.items()):
    W=sum(x[2] for x in g); months=";".join(f"{int(m):02}" for m in sorted({x[0] for x in g},key=int))
    assert all(x[1] in {"1","2","3","4","5","9"} for x in g)
    for c in ("1","2","3","4","5","9"):
        sub=[x for x in g if x[1]==c]; w=sum(x[2] for x in sub)
        rows.append([y,months,c,len(sub),len(g),f(w),f(W),f(100*w/W)])
write("kiis_financial_profiles.csv",["year","months","code","n","n_total","weight_sum","weight_total","weighted_pct_all"],rows)
with (ROOT/"data/02_economy/kyiv_prices/kyiv_price_series_2021_2026.csv").open(encoding="utf-8-sig",newline="") as fh:
    data=list(csv.DictReader(fh))
items=["Індекс споживчих цін","Продукти харчування та безалкогольні напої","Житло, вода, електроенергія, газ та інші види палива","Фактична плата за житло (оренда житла)","Транспорт","Зв’язок","Освіта"]
rows=[]
for item in items:
    match=[x for x in data if x["Показник"]=="Індекс споживчих цін (ІСЦ)" and x["Базисний період"]=="До попереднього місяця" and x["Територіальний розріз"]=="Київ" and x["Тип товарів і послуг"]==item]
    assert len(match)==1
    for y in range(2022,2027):
        expected=10 if y==2026 else 12
        vals=[]
        for m in range(1,expected+1):
            try: v=float(match[0][f"{y}-M{m:02}"])
            except ValueError: continue
            if isfinite(v) and v>0: vals.append(v)
        rows.append([item,y,expected,len(vals),f(100*(prod(v/100 for v in vals)-1)) if len(vals)==expected else ""])
write("kyiv_cpi_selected.csv",["series","year","expected_months","valid_months","change_pct"],rows)
cpi26=float(rows[4][-1])
write("purchasing_power_scenarios.csv",["nominal_income_change_pct","price_change_pct","real_purchasing_power_change_pct","status"],[[a,f(b),f(100*((1+a/100)/(1+b/100)-1)),"observed_price_fixed_income_assumption" if i==0 else "scenario_assumption"] for i,(a,b) in enumerate([(0,cpi26),(0,10),(0,20),(10,20),(-10,10),(10,10),(-20,20)])])
import pyreadstat
p=ROOT/"data/02_economy/info_sapiens_employment_2020_2026/InfoSapiens_Employment_and_Wellbeing_2020-2026.sav.gz"
raw=gzip.decompress(p.read_bytes())
assert hashlib.sha256(raw).hexdigest()=="cbdcce254e4bbd3a2a640f8d8837c60fbb6da4853e048a5e52cda3d765b68e5c"
with tempfile.TemporaryDirectory() as tmp:
    q=Path(tmp)/"input.sav"; q.write_bytes(raw)
    df,meta=pyreadstat.read_sav(str(q),user_missing=True)
assert df.shape==(75432,39)
assert meta.variable_value_labels["V6"][25]=="м. Київ"
df=df[(df.V6==25)&df.V11.between(18,110)&(df.V51>0)]
rows=[]
for y,g in df.groupby("V53"):
    rows.append([int(y)+2019,len(g),*[int((g[v].isna()|(g[v]==-99)).sum()) for v in ["V47","V48","V46"]]])
write("info_sapiens_income_audit.csv",["year","geo25_adults_positive_weight_n","V47_system_or_minus99_n","V48_system_or_minus99_n","V46_minus99_n"],rows)
d=df[(df.V53==6)&df.V5.isin([1,2,3])]
assert len(d)==1197
rows=[]
for name,code in [("working",1),("not_working",2),("pensioner",3),("student",4),("unknown",None)]:
    g=d[d.V56==code] if code is not None else d[~d.V56.isin([1,2,3,4])]
    w=g.V51.sum()
    sub=[g[g.V54==c] for c in (1,2,3)]+[g[~g.V54.isin([1,2,3])]]
    rows.append([name,len(g),f(w),*[len(x) for x in sub],*[f(100*x.V51.sum()/w) for x in sub]])
write("info_sapiens_job_welfare_2025.csv",["job_group","n","weight_total","low_n","middle_n","high_n","unknown_n","low_pct","middle_pct","high_pct","unknown_pct"],rows)
