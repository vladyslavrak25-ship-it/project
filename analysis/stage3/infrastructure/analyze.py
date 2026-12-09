"""Reproduce stage 3.8 summaries; no individual records emitted.
Usage: python analyze.py REACH2025.xlsx original_outage.csv [KSE_original.zip]
Run from anywhere. Stdlib only. Original inputs stay outside public repository.
"""
import csv, json, statistics as st, sys, zipfile, re
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[3]
def read(path):
    with open(path, encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
m=read(ROOT/"data/04_infrastructure/1551/monthly_infrastructure.csv")
a=read(ROOT/"data/04_infrastructure/1551/annual_audit.csv")
cats=("heating","hot_water","electricity","cold_water","all_rows","core_utility_rows")
assert len(m)==60
assert all(sum(int(x[k]) for k in cats[:4])==int(x["core_utility_rows"]) for x in m)
assert all(sum(int(x["all_rows"]) for x in m if x["month"].startswith(r["year"]))==int(r["rows"]) for r in a)
print("1551 totals", {k:sum(int(x[k]) for x in m) for k in cats})
for year in range(2022,2027):
    d=[x for x in m if x["month"][:4]==str(year) and x["month"][5:]<="11"]
    print("jan-nov",year,{k:sum(int(x[k]) for x in d) for k in cats})
for x in m:
    if x["month"].startswith("2026") and x["month"][5:]<="11":
        prev=[y for y in m if y["month"][5:]==x["month"][5:] and not y["month"].startswith("2026")]
        print("seasonal",x["month"],{k:(int(x[k]),st.median(int(y[k]) for y in prev),int(x[k])/st.median(int(y[k]) for y in prev)) for k in cats[:4]})
out=[r for r in read(sys.argv[2]) if r["region"]=="kyiv"]
assert len(out)==len({r["date"] for r in out})==16
v=sorted(float(r["avg_hours_off"]) for r in out if r["status"]=="scheduled")
assert len(v)==15
q=st.quantiles(v,n=10,method="inclusive")
print("outages",dict(minimum=min(v),maximum=max(v),mean=st.mean(v),p10=q[0],p50=st.median(v),p90=q[-1]))
for label,predicate in [("Nov",lambda x:x["date"]<"2026-12-01"),("Dec",lambda x:x["date"]>"2026-12-01")]:
    print(label,st.mean(float(x["avg_hours_off"]) for x in out if x["status"]=="scheduled" and predicate(x)))
NS="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
class Xlsx:
    def __init__(self,z):
        self.z=z
        self.ss=["".join(t.text or "" for t in x.iter(NS+"t")) for x in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    def rows(self,i,keys=None):
        with self.z.open(f"xl/worksheets/sheet{i}.xml") as f:
            hdr=None
            for _,r in ET.iterparse(f,events=("end",)):
                if r.tag!=NS+"row":continue
                a={}
                for c in r:
                    k=re.sub(r"\\d+","",c.get("r",""))
                    if hdr is not None and k not in hdr:continue
                    v=c.find(NS+"v")
                    if v is not None and v.text is not None:
                        a[k]=self.ss[int(v.text)] if c.get("t")=="s" else v.text
                    elif c.get("t")=="inlineStr":
                        a[k]="".join(t.text or "" for t in c.iter(NS+"t"))
                if keys is None:yield a
                elif hdr is None:
                    hdr={k:v for k,v in a.items() if v in keys}
                    assert len(hdr)==len(keys)
                else:yield {v:a.get(k) for k,v in hdr.items()}
                r.clear()
with zipfile.ZipFile(sys.argv[1]) as z:
    x=Xlsx(z)
    ekey="K_19_electricity_issues"; wkey="K_20_utility_interrupt"; akey="K_21_alt_energy"
    utilities=[wkey+"/"+k for k in ("heating","hot_water_supply","cold_water_supply")]
    cols=["uuid","stratum","oblast","K_17_heating_type",ekey,wkey,akey,"weight"]+utilities
    hh=[r for r in x.rows(2,cols) if r["stratum"]=="kyiv"]
    ids={r["uuid"]:r for r in hh}
    assert len(ids)==len(hh)==129 and all(r["oblast"]=="UA80" for r in hh)
    mem=[r for r in x.rows(3,["uuid","ind_age","person_id","weight"]) if r["uuid"] in ids]
    assert len(mem)==326
    adult=[ids[r["uuid"]] for r in mem if r["ind_age"] and float(r["ind_age"])>=18]
    assert len(adult)==264
    def e(r):
        return "no" if r[ekey]=="no_issues" else "yes" if r[ekey] in ("issues_with_the_supply_and_or_strength_of_electricity","no_electricity_)") else "unknown"
    def w(r):
        return "unknown" if not r[wkey] else "no" if r[wkey]=="no_other_interruptions_experienced" else "yes"
    def alt(r):
        return r[akey] if r[akey] in ("yes","no") else "unknown"
    def joint(r,second):
        a,b=e(r),second(r)
        return "unknown" if "unknown" in (a,b) else a+"_"+b
    def num(r):
        if e(r)=="unknown" or not r[wkey]:return "unknown"
        n=int(e(r)=="yes")+sum(r[k]=="1" for k in utilities)
        return "3_or_4" if n>=3 else str(n)
    for label,d in (("households",hh),("adult_members",adult)):
        print(label,len(d))
        for k in cols[3:]:print(k,Counter(r[k] for r in d))
        print("electricity x other",Counter(joint(r,w) for r in d))
        print("electricity x alternative",Counter(joint(r,alt) for r in d))
        print("number services",Counter(num(r) for r in d))
