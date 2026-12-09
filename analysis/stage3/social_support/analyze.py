"""Stage 3.10 reproduction. Usage: python analyze.py REACH2025.xlsx
Requires scipy for DIF 2x2 Fisher tests; otherwise stdlib.
Reads original workbook locally; outputs aggregate summaries only.
"""
import csv, math, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from scipy.stats import fisher_exact
N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
ROOT=Path(__file__).resolve().parents[3]
class Xlsx:
    def __init__(self,path):
        self.z=zipfile.ZipFile(path)
        self.ss=[''.join(t.text or '' for t in x.iter(N+'t')) for x in ET.fromstring(self.z.read('xl/sharedStrings.xml'))]
    def rows(self,i,keys):
        with self.z.open(f'xl/worksheets/sheet{i}.xml') as f:
            hdr=None
            for _,r in ET.iterparse(f,events=('end',)):
                if r.tag!=N+'row': continue
                a={}
                for c in r.iter(N+'c'):
                    k=re.sub(r'\d+','',c.get('r',''))
                    if hdr is not None and k not in hdr: continue
                    v=c.find(N+'v')
                    if v is not None and v.text is not None:a[k]=self.ss[int(v.text)] if c.get('t')=='s' else v.text
                if hdr is None:
                    hdr={k:v for k,v in a.items() if v in keys};assert len(hdr)==len(keys)
                else:yield {v:a.get(k) for k,v in hdr.items()}
                r.clear()
x=Xlsx(sys.argv[1])
income='H_29_income_sources'; social='O_8_prot_needs_2_social'; barrier='N_6_aid_barriers'; aid='N_5_last_aid'
hh=[r for r in x.rows(2,['uuid','stratum','oblast','weight',income,'H_45_support_regular',social,barrier,aid]) if r['stratum']=='kyiv' and r['oblast']=='UA80']
ids={r['uuid']:r for r in hh}
m=[r for r in x.rows(3,['uuid','ind_age','person_id','weight']) if r['uuid'] in ids]
adult=[ids[r['uuid']] for r in m if float(r['ind_age'])>=18]
assert len(ids)==len(hh)==129 and len(m)==326 and len(adult)==264
assert len({r['person_id'] for r in m})==326
support_codes={'loans_or_support_from_family_and_friends_in_ukraine','remittances','loans_support_or_charitable_donations_from_community_members'}
def tokens(r,k):return set((r[k] or '').split())
def sup(r):
    s=tokens(r,income)
    return 'yes' if s&support_codes else 'unknown' if not s or s&{'do_not_know','prefer_not_to_answer'} else 'no'
def threat(r):
    s=tokens(r,social)
    return 'yes' if any(t.startswith('yes_') for t in s) else 'no' if 'no' in s else 'unknown'
def barr(r):
    s=tokens(r,barrier)
    return 'yes' if any(t.startswith('yes_') for t in s) else 'no' if 'no_no_barriers' in s else 'did_not_attempt' if 'did_not_attempt_to_receive_any_assistance_in_the_past_12_months' in s else 'unknown'
recent={'less_than_1_month_ago','more_than_one_but_less_than_3_months_ago','more_than_3_months_but_less_than_6_months_ago','more_than_6_months_but_less_than_12_months_ago'}
for label,d in [('households',hh),('adults',adult)]:
    print(label,len(d),'income sources',Counter(t for r in d for t in tokens(r,income)))
    print('support',Counter(sup(r) for r in d),'social threats',Counter(threat(r) for r in d),'barrier',Counter(barr(r) for r in d),'aid last 12m',sum(r[aid] in recent for r in d))
    print('joint',Counter((threat(r),sup(r)) for r in d))
    print('regularity among recipients',Counter(r['H_45_support_regular'] for r in d if sup(r)=='yes'))
for year,p,name in [(2022,'dif_2022_kyiv_idp_social_intentions.csv',('V33','V41_2')),(2023,'dif_2023_kyiv_social_intentions.csv',('V28','V32_2'))]:
    with (ROOT/'analysis/social_support'/p).open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    for predictor,exposed,reference in [(name[0],{3,4},{1,2}),(name[1],{1},{0})]:
        for outcome in ('defined','all_declared','stay_only'):
            table=[]
            for levels in (exposed,reference):
                g=[r for r in rows if r['predictor']==predictor and int(r['code']) in levels]
                move=sum(int(r['other_settlement'])+int(r['abroad']) for r in g)
                other=sum(int(r['stay']) if outcome=='stay_only' else int(r['n'])-int(r['other_settlement'])-int(r['abroad'])-(int(r['undecided']) if outcome=='defined' else 0) for r in g)
                table.append([move,other])
            OR,p=fisher_exact(table);ci=(None,None)
            if all(v>0 for row in table for v in row):
                se=math.sqrt(sum(1/v for row in table for v in row))
                ci=(math.exp(math.log(OR)-1.96*se),math.exp(math.log(OR)+1.96*se))
            print(year,predictor,outcome,table,OR,ci,p)
