"""Recompute cross-domain aggregate pairs from the original REACH 2025 XLSX.
Usage: python reach_cross_domain.py REACH2025.xlsx
Only known-case broad pairs with >=5 households in each displayed cell are printed.
No individual records, addresses or identifiers output.
"""
import zipfile,xml.etree.ElementTree as E,re,collections,sys
N='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
def read(z,s,i,cols):
    with z.open(f'xl/worksheets/sheet{i}.xml') as f:
        hdr=None
        for _,r in E.iterparse(f,events=('end',)):
            if r.tag!=N+'row':continue
            a={}
            for c in r:
                k=re.sub(r'\d+','',c.get('r',''))
                if hdr is not None and k not in hdr:continue
                v=c.find(N+'v')
                if v is not None and v.text is not None:a[k]=s[int(v.text)] if c.get('t')=='s' else v.text
            if hdr is None:
                hdr={k:v for k,v in a.items() if v in cols};assert len(hdr)==len(cols)
            else:yield {v:a.get(k) for k,v in hdr.items()}
            r.clear()
with zipfile.ZipFile(sys.argv[1]) as z:
    s=[''.join(t.text or '' for t in x.iter(N+'t')) for x in E.fromstring(z.read('xl/sharedStrings.xml'))]
    cols=['uuid','stratum','oblast','K_6_occupancy_arrang','K_21_alt_energy','H_29_income_sources']
    hh={r['uuid']:r for r in read(z,s,2,cols) if r['stratum']=='kyiv' and r['oblast']=='UA80'}
    ages=collections.defaultdict(list)
    for r in read(z,s,3,['uuid','ind_age']):
        if r['uuid'] in hh:ages[r['uuid']].append(int(float(r['ind_age'])))
assert len(hh)==129 and sum(map(len,ages.values()))==326 and sum(t>=18 for a in ages.values() for t in a)==264
def rent(r,a):return 'rented' if r['K_6_occupancy_arrang']=='rented' else 'owned_or_hosted' if r['K_6_occupancy_arrang'] in ('owned_property','hosted_for_free') else 'unknown'
def alt(r,a):return r['K_21_alt_energy'] if r['K_21_alt_energy'] in ('yes','no') else 'unknown'
def minors(r,a):return 'yes' if any(t<18 for t in a) else 'no'
def sup(r,a):
    v=set((r['H_29_income_sources'] or '').split())
    return 'yes' if v & {'loans_or_support_from_family_and_friends_in_ukraine','remittances','loans_support_or_charitable_donations_from_community_members'} else 'no' if v and not v & {'do_not_know','prefer_not_to_answer'} else 'unknown'
for label,f,g,event in [('tenure_x_backup',rent,alt,'no'),('children_x_backup',minors,alt,'no'),('children_x_support',minors,sup,'yes'),('tenure_x_children',rent,minors,'yes')]:
    h=collections.Counter();a=collections.Counter()
    for i,r in hh.items():
        k=(f(r,ages[i]),g(r,ages[i]))
        if 'unknown' in k:continue
        h[k]+=1;a[k]+=sum(t>=18 for t in ages[i])
    for group in sorted({k[0] for k in h}):
        other='no' if event=='yes' else 'yes'
        c,d=h[group,event],h[group,other]
        if min(c,d)<5:continue
        e,f=a[group,event],a[group,other]
        print(label,group,event,c,d,round(100*c/(c+d),6),e,f,round(100*e/(e+f),6))
