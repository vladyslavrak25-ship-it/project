#!/usr/bin/env python3
"""Reproducible descriptive audit of public KIIS Omnibus 2025/09 microdata.

No person-level records are exported. Requires ONLY the original KIIS CSV file.
All percentage calculations are descriptive; survey-weighted standard errors are
NOT estimated. Two peace-plan experimental branches are kept separate.
"""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

CODE_KYIV_CITY = '2'  # KIIS codebook: oblast==2 city Kyiv, 3 Kyiv oblast
VALID_EMIGRATION_YES = {'1', '2'}
VALID_EMIGRATION_NO = {'3', '4'}
# k2v / k3v future attack expectation under distinct hypothetical peace scenarios:
RISK_GROUPS = {
    '1': '01_впевнений_що_знову_нападе',
    '2': '01_впевнений_що_знову_нападе',
    '3': '02_50_на_50',
    '4': '03_вважає_що_не_нападе',
    '5': '03_вважає_що_не_нападе',
}
BRANCHES = [('k2v','Умовний план Європи й України'),('k3v','Умовний план Росії')]

def emigration(v):
    if v in VALID_EMIGRATION_YES: return 1
    if v in VALID_EMIGRATION_NO: return 0
    return None

def weight(v):
    try:
        f=float(v)
        return f if f > 0 else None
    except (TypeError,ValueError):
        return None

def pct(subset, denom_all):
    arr=[r for r in subset if weight(r['weights1000']) is not None]
    if not denom_all:
        arr=[r for r in arr if emigration(r['k9']) is not None]
    if not arr:return None
    numerator=sum(weight(r['weights1000']) for r in arr if emigration(r['k9']) == 1)
    denominator=sum(weight(r['weights1000']) for r in arr)
    return round(100*numerator/denominator, 4)

def dump_csv(path, header, data):
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f);wr.writerow(header);wr.writerows(data)

def run(src, output):
    with open(src,'r',encoding='utf-8-sig',newline='') as f:
        data=list(csv.DictReader(f))
    required=['oblast','k9','k2v','k3v','weights1000']
    missing=[c for c in required if c not in data[0]]
    if missing:raise ValueError('Missing variables: '+', '.join(missing))
    out=Path(output);out.mkdir(parents=True,exist_ok=True)
    data_hash=hashlib.sha256(Path(src).read_bytes()).hexdigest()

    summary=[]
    for geo,items in [
        ('Україна, опитаний масив',data),
        ('Місто Київ, код oblast=2',[r for r in data if r['oblast']==CODE_KYIV_CITY]),
    ]:
        asked=[r for r in items if r['k9'].strip()]
        valid=[r for r in asked if emigration(r['k9']) is not None]
        positive=[r for r in asked if emigration(r['k9'])==1]
        summary.append([
            geo,len(items),len(asked),len(valid),len(positive),
            len(asked)-len(valid),
            round(100*len(positive)/len(asked),4) if asked else None,
            pct(asked,True),pct(asked,False),
            'Так = 1/2; Ні = 3/4; DK/refusal = 5/6. Ваги weights1000; '
            'два знаменники: усі, кому поставили k9, та лише визначені відповіді.'
        ])
    dump_csv(out/'kiis_k9_baseline.csv',
        ['географія','всі_записи','n_запитали_k9','n_визначених_k9','n_так','n_не_визначених_k9',
        'так_незважена_%_від_всіх','так_зважена_%_від_всіх',
        'так_зважена_%_серед_визначених','примітка'],summary)

    ctab=[]
    for col,branch in BRANCHES:
        for geo,subset in [
            ('Україна, опитаний масив',data),
            ('Місто Київ, код oblast=2',[r for r in data if r['oblast']==CODE_KYIV_CITY]),
        ]:
            asked=[r for r in subset if r[col].strip() and r['k9'].strip()]
            for grp in sorted(set(RISK_GROUPS.values())):
                members=[r for r in asked if RISK_GROUPS.get(r[col])==grp]
                eligible=[r for r in members if emigration(r['k9']) is not None]
                n_yes=sum(1 for r in eligible if emigration(r['k9'])==1)
                # don't present unstable small group estimates
                weighted=pct(eligible,False) if len(eligible)>=30 and geo.startswith('Україна') else ''
                ctab.append([
                    geo, col, branch,grp,len(asked),len(members),len(eligible),n_yes,weighted,
                    'Відсоток приховано: n групи <30 або мала київська підвибірка' if (len(eligible)<30 or geo.startswith('Місто Київ')) else
                    'Описова асоціація, НЕ причинний ефект; неврахований дизайн вибірки; п.зн. немає'
                ])
            no_risk=sum(r[col] not in RISK_GROUPS for r in asked)
            ctab.append([geo,col,branch,'99_невизначено_ризик',len(asked),no_risk,'','','',
                         'Категорії 6–7 ризику вилучені з перехресних груп'])
    dump_csv(out/'kiis_peace_scenario_x_emigration.csv',
        ['географія','змінна_очікування','умовний_сценарій_миру','група_сприйняття_ризику',
        'n_всім_у_гілці','n_групи_ризику','n_визначених_відповідей_k9','n_еміграція_так',
        'зважене_так_%_серед_визначених','обмеження'],ctab)

    audit=[
        ['k9','гіпотетична готовність переїхати в США/ЄС за умови громадянства','міграційний результат','Так','Ставили 1023/2012, а не всім; не 12-міс. план'],
        ['k2v','очікування нового нападу після УМОВНОГО плану Європи й України','сценарне сприйняття майбутнього ризику','Так','Зміст лише для відповідної гілки; не вимір нинішніх обстрілів'],
        ['k3v','очікування нового нападу після УМОВНОГО плану Росії','сценарне сприйняття майбутнього ризику','Так','Інша гілка, не зливати без коригування на сценарій'],
        ['oblast','місце проживання: 2 місто Київ, 3 Київська область','географія','Так','Не плутати місто й область'],
        ['weights1000','ваги до підвибірки ~1000 для запитань, крім К16','ваги','Так','Відсутні у 989 анкет, які не отримували K9'],
        ['поточні обстріли/тривоги','суб’єктивний особистий досвід небезпеки зараз','експозиція','Ні','У наявному KIIS CSV не виміряний напряму'],
        ['оренда/дохід × k9','мікроекономічний фактор разом із міграційним бажанням','пояснювальна змінна','Ні','Не підміняти політичними установками']
    ]
    dump_csv(out/'kiis_safety_variable_audit.csv',
             ['змінна','зміст','роль','є_в_масиві','застереження'],audit)
    with open(out/'data_sha256.txt','w',encoding='utf-8') as f:
        f.write(f'{data_hash}  {Path(src).name}\n')
    print(f'Observed records {len(data)}; output files {len(list(out.glob("*.csv")))}; sha256 {data_hash}')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',required=True,help='Local lawfully obtained KIIS CSV')
    parser.add_argument('--output',default='results/tables')
    args=parser.parse_args();run(args.data,args.output)
