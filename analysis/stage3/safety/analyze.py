"""Reproduce stage 3.7 tables; run from any directory with Python 3.
Outputs to analysis/stage3/safety. No third-party packages.
"""
import csv, json, math, collections, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
def read(p):
    with (ROOT/p).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def write(name, rows):
    with (OUT/name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in r.items()})
raw=json.loads((ROOT/"data/01_safety/kyiv_air_alerts/air_alerts_2022-2026.json").read_text(encoding="utf-8-sig"))
events=sorted((dt.datetime.fromisoformat(r["dateTimeStart"]),dt.datetime.fromisoformat(r["dateTimeEnd"])) for r in raw)
assert len(raw)==2966==len({r["uid"] for r in raw})
assert all(r["CATUTTC"]=="UA80000000000093317" for r in raw)
assert all(e>s and (not i or s>=events[i-1][1]) for i,(s,e) in enumerate(events))
D=dt.timedelta(days=1)
days={}
d=events[0][0].date()
while d<=events[-1][1].date():
    days[d]=[0,0.]
    d+=D
for s,e in events:
    days[s.date()][0]+=1
    while s<e:
        t=min(e,dt.datetime.combine(s.date()+D,dt.time()))
        days[s.date()][1]+=(t-s).total_seconds()/3600
        s=t
months={}
for d,(n,h) in days.items():
    m=d.strftime("%Y-%m")
    a=months.setdefault(m,dict(month=m,days=0,starts=0,h=0.,alertdays=0))
    a["days"]+=1; a["starts"]+=n; a["h"]+=h; a["alertdays"]+=int(h>0)
old=read("data/01_safety/kyiv_air_alerts/alerts_monthly_2022_2026.csv")
assert len(old)==len(months)
for r in old:
    a=months[r["month"]]
    assert int(r["alert_starts"])==a["starts"] and int(r["days_with_alert"])==a["alertdays"]
    assert abs(float(r["alert_hours_in_calendar_month"])-a["h"])<=.001
rows=[dict(a,rate=a["h"]/a["days"],freq=a["starts"]/a["days"]) for m,a in months.items() if "2022-03"<=m<="2026-10"]
ordered=sorted(rows,key=lambda r:r["rate"])
sc=[]
for name,p in zip(("low","central","high"),(.1,.5,.9)):
    i=(len(ordered)-1)*p;k=math.floor(i)
    q=ordered[k]["rate"]+(i-k)*(ordered[math.ceil(i)]["rate"]-ordered[k]["rate"])
    a=min(ordered,key=lambda r:abs(r["rate"]-q))
    sc.append(dict(scenario=name,quantile=p,target=q,**a))
write("alert_scenarios.csv",sc)
tot=[]
for y in (2025,2026):
    a=[r for r in rows if r["month"][:4]==str(y) and r["month"][5:]<="10"]
    d=sum(r["days"] for r in a);h=sum(r["h"] for r in a);n=sum(r["starts"] for r in a)
    tot.append(dict(year=y,days=d,hours=h,starts=n,hours_day=h/d,starts_day=n/d))
write("alert_comparable_periods.csv",tot)
l=read("analysis/safety/liws/adult_panel_movement.csv")
by=collections.defaultdict(dict)
for r in l:
    by[r["variable"]][r["group"]]=(int(r["n"]),int(r["moved"]))
assoc=[]
for v,g in by.items():
    n,a=g["Marked"];m,c=g["Not marked"];b=n-a;d=m-c
    OR=a*d/(b*c);se=math.sqrt(1/a+1/b+1/c+1/d)
    assoc.append(dict(variable=v,n_marked=n,moved_marked=a,n_not_marked=m,moved_not_marked=c,marked_pct=100*a/n,not_marked_pct=100*c/m,diff_pp=100*(a/n-c/m),OR=OR,CI_low=math.exp(math.log(OR)-1.96*se),CI_high=math.exp(math.log(OR)+1.96*se)))
write("liws_associations.csv",assoc)
r=read("data/01_safety/kiis_2025_09/Data_Omn_Sept2025_KIIS.csv")
assert len(r)==2012
r=[{k:v.strip() for k,v in x.items()} for x in r]
out=[]
for k in ("k2v","k3v"):
    a=[x for x in r if x[k] and x["k9"]]
    sw=sum(float(x["weights1000"]) for x in a)
    for group,codes in (("expect_attack",("1","2")),("half_half",("3",)),("not_expect_attack",("4","5")),("unknown",("6","7"))):
        b=[x for x in a if x[k] in codes]
        out.append(dict(question=k,group=group,n_asked=len(a),n=len(b),weighted_pct=100*sum(float(x["weights1000"]) for x in b)/sw))
write("kiis_expectations.csv",out)
