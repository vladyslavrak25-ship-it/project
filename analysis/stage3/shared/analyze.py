"""Replicate shared public aggregates. pip install pyreadstat pandas
Usage: python analyze.py CES_wave5.sav KIIS_Dec2025.sav Kyiv_Digital.zip
Output is aggregate only. Original files stay local.
"""
import sys, csv, json, zipfile, collections
import pandas as pd
import pyreadstat
ces, cm=pyreadstat.read_sav(sys.argv[1], apply_value_formats=False, user_missing=True)
assert len(ces)==1173 and ces.ID.is_unique
assert ces.Weight_2.gt(0).all()
for scope,d in [('all',ces),('former_kyiv',ces[ces.Z1.eq(11)])]:
    w=d.Weight_2
    for code in range(1,6):
        s=d.J2.eq(code)
        print('CES',scope,'J2',code,int(s.sum()),len(d),100*w[s].sum()/w.sum())
    for col in ['J4.0_01','J4.0_04','J4.0_06','J4.0_07','J4.0_08','J4.0_09','J4.0_10','J4.0_11','J4.0_13','J4_03','J4_06','J4_07','J4_08']:
        s=d[col].eq(1)
        print('CES',scope,col,int(s.sum()),len(d),100*w[s].sum()/w.sum())
k,km=pyreadstat.read_sav(sys.argv[2],apply_value_formats=False,user_missing=True)
assert len(k)==2001 and k.V1.is_unique
k=k[k.V28.eq(2)];assert len(k)==287
w=k.weights2000;assert w.gt(0).all()
for col,codes in [('V445',[1,2]),('V220_5',[1]),('V220_7',[1]),('V220_8',[1]),('V220_11',[1]),('V220_12',[1]),('V439',[4,5]),('V441',[9])]:
    s=k[col].isin(codes)
    print('KIIS',col,int(s.sum()),len(k),100*w[s].sum()/w.sum())
with zipfile.ZipFile(sys.argv[3]) as z:
    assert z.testzip() is None
    rows=[r for r in json.loads(z.read('resources/pollCurrent.json')) if int(r['pollId'])==316]
    assert len(rows)==len({(r['questionId'],r['answerId'],r['votingDate']) for r in rows})==5477
    for q in ['393','394','399']:
        c=collections.Counter()
        for r in rows:
            if str(r['questionId'])==q:c[r['answerText']]+=int(r['dailyVotes'])
        n=sum(c.values())
        for label,v in c.items():print('Digital',q,label,v,n,100*v/n)
