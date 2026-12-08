#!/usr/bin/env python3
"""Reproducible city-Kyiv air-alert archive aggregation using Python stdlib.

Input: JSON array from the Kyiv open-data portal.
No person-level data. Do not infer migration or actual strikes from this file.
Times are naive timestamp strings; the source JSON contains no UTC offset.
"""
import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import statistics
from pathlib import Path

SOURCE_URL = 'https://data.kyivcity.gov.ua/dataset/statystyka-povitrianykh-tryvoh-u-misti-kyievi'
CITY_CODE = 'UA80000000000093317'

def csv_write(path, records, fields):
    with path.open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(records)

def daterange(a,b):
    d=a
    while d<=b:
        yield d
        d+=dt.timedelta(days=1)

def analyze(source, out):
    out.mkdir(parents=True,exist_ok=True)
    raw=source.read_bytes()
    records=json.loads(raw.decode('utf-8-sig'))
    if not isinstance(records,list):
        raise ValueError('Expected a top-level JSON array')
    valid=[]; invalid=[]; city_mismatch=[]; original_ids=[]
    for rownum,item in enumerate(records,1):
        original_ids.append(str(item.get('uid','')))
        if str(item.get('CATUTTC'))!=CITY_CODE or item.get('addressAdminUnitL2')!='місто Київ':
            city_mismatch.append(rownum)
        try:
            s=dt.datetime.fromisoformat(item['dateTimeStart'])
            e=dt.datetime.fromisoformat(item['dateTimeEnd'])
            if s.tzinfo or e.tzinfo:
                raise ValueError('Unexpected mix of timezone-bearing datetimes')
            if e<=s:
                raise ValueError('End is not after start')
        except (ValueError,TypeError,KeyError) as exc:
            invalid.append({'row':rownum,'reason':str(exc)})
            continue
        valid.append({'uid':str(item['uid']),'start':s,'end':e,
                      'minutes':(e-s).total_seconds()/60,'cause':item.get('cause'),
                      'level':item.get('level'),'type':item.get('type')})
    valid.sort(key=lambda r:(r['start'],r['end'],r['uid']))
    if not valid:
        raise ValueError('No valid records')
    duplicate_ids=len(original_ids)-len(set(original_ids))
    duplicate_intervals=len(valid)-len({(r['start'],r['end']) for r in valid})
    overlaps=[]
    latest_end=valid[0]['end']
    for r in valid[1:]:
        if r['start']<latest_end:
            overlaps.append(r['uid'])
        latest_end=max(latest_end,r['end'])
    starts_by_day=collections.Counter()
    starts_by_month=collections.defaultdict(list)
    starts_by_year=collections.defaultdict(list)
    daily_seconds=collections.defaultdict(float)
    for r in valid:
        starts_by_day[r['start'].date()]+=1
        starts_by_month[r['start'].strftime('%Y-%m')].append(r['minutes'])
        starts_by_year[r['start'].year].append(r['minutes'])
        current=r['start']
        while current<r['end']:
            midnight=dt.datetime.combine(current.date()+dt.timedelta(days=1),dt.time())
            nxt=min(midnight,r['end'])
            daily_seconds[current.date()]+=(nxt-current).total_seconds()
            current=nxt
    first=valid[0]['start'].date(); last=max(r['end'] for r in valid).date()
    by_month_daily=collections.defaultdict(list)
    by_year_daily=collections.defaultdict(list)
    day_rows=[]
    for date in daterange(first,last):
        seconds=daily_seconds[date]
        entry={'date':date.isoformat(), 'month':date.strftime('%Y-%m'), 'year':date.year,
               'alert_starts':starts_by_day[date], 'alert_hours_in_day':round(seconds/3600,6),
               'day_with_alert':int(seconds>0)}
        day_rows.append(entry)
        by_month_daily[entry['month']].append(entry)
        by_year_daily[entry['year']].append(entry)
    month_rows=[]
    for month in sorted(by_month_daily):
        days=by_month_daily[month]
        smins=starts_by_month[month]
        hrs=sum(d['alert_hours_in_day'] for d in days)
        month_rows.append({
            'month':month,'year':int(month[:4]),'recorded_calendar_days':len(days),
            'alert_starts':len(smins),
            'event_hours_by_start_month':round(sum(smins)/60,3),
            'alert_hours_in_calendar_month':round(hrs,3),
            'days_with_alert':sum(d['day_with_alert'] for d in days),
            'pct_recorded_days_with_alert':round(100*sum(d['day_with_alert'] for d in days)/len(days),2),
            'median_event_minutes_started_month':round(statistics.median(smins),2) if smins else None,
            'alert_starts_per_recorded_day':round(len(smins)/len(days),3),
        })
    annual_rows=[]
    for y in sorted(by_year_daily):
        days=by_year_daily[y]
        starts=starts_by_year[y]
        annual_rows.append({
            'year':y,'recorded_calendar_days':len(days),
            'alert_starts':len(starts),
            'event_hours_by_start_year':round(sum(starts)/60,3),
            'alert_hours_in_calendar_year':round(sum(d['alert_hours_in_day'] for d in days),3),
            'days_with_alert':sum(d['day_with_alert'] for d in days),
            'pct_recorded_days_with_alert':round(100*sum(d['day_with_alert'] for d in days)/len(days),2),
            'median_event_minutes_started_year':round(statistics.median(starts),2) if starts else None
        })
    cleaned=[]
    for r in valid:
        cleaned.append({'uid':r['uid'],'territory_code':CITY_CODE,'territory':'місто Київ',
             'dateTimeStart':r['start'].isoformat(),'dateTimeEnd':r['end'].isoformat(),
             'start_month':r['start'].strftime('%Y-%m'),'duration_minutes':round(r['minutes'],5),
             'level': '' if r['level'] in (None,'null') else r['level'],
             'cause': '' if r['cause'] in (None,'null') else r['cause']})
    qa=[
        ('original_rows',len(records)), ('valid_positive_duration_events',len(valid)),
        ('invalid_date_or_duration_rows',len(invalid)), ('city_mismatch_rows',len(city_mismatch)),
        ('duplicate_uid_count',duplicate_ids),('duplicate_start_end_pairs',duplicate_intervals),
        ('overlapping_event_starts',len(overlaps)),
        ('events_shorter_than_one_minute',sum(r['minutes']<1 for r in valid)),
        ('events_longer_than_twelve_hours',sum(r['minutes']>720 for r in valid)),
        ('cause_missing_or_literal_null',sum(r['cause'] in (None,'null') for r in valid)),
        ('level_missing_or_literal_null',sum(r['level'] in (None,'null') for r in valid)),
        ('first_event_start',valid[0]['start'].isoformat()),
        ('last_event_end',max(r['end'] for r in valid).isoformat()),
        ('archive_sha256',hashlib.sha256(raw).hexdigest()),
        ('source_url',SOURCE_URL),
        ('timezone', 'Not specified in timestamp strings; no timezone conversion'),
        ('count_definition','Events grouped by start date/month/year'),
        ('hours_definition','Calendar month/year hours clipped at midnight boundaries'),
        ('last_day_caveat','Source snapshot may have been published before 2026-11-30 ended')]
    csv_write(out/'events_clean.csv',cleaned,list(cleaned[0]))
    csv_write(out/'daily.csv',day_rows,list(day_rows[0]))
    csv_write(out/'monthly.csv',month_rows,list(month_rows[0]))
    csv_write(out/'annual.csv',annual_rows,list(annual_rows[0]))
    csv_write(out/'quality_audit.csv',[{'check':k,'value':v} for k,v in qa],['check','value'])
    (out/'provenance.json').write_text(json.dumps({
      'source_file':source.name,'source_url':SOURCE_URL,
      'sha256':hashlib.sha256(raw).hexdigest(),
      'rows':len(records),'events_used':len(valid),
      'methodology':'Event counts by start, durations split by calendar day. No timezone correction; source datetimes have no offset.',
      'limitations':['Alert does not mean strike or civilian harm','No respondent-level migration variables',
        'Alarm reason/level absent for most of file','Partial first period, latest snapshot may omit later 2026-11-30 events'],
      'invalid_examples':invalid[:10], 'overlapping_ids_examples':overlaps[:10]
    },ensure_ascii=False,indent=2),encoding='utf-8')
    print('rows',len(records),'valid',len(valid),'monthly',len(month_rows),'annual',len(annual_rows))
    print('qa',qa[:11])
    print('annual',annual_rows)
    print('2026_8_11',[m for m in month_rows if m['month']>='2026-08'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    analyze(args.input,args.out)
