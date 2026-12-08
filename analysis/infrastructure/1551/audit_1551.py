"""Aggregate annual 1551 ZIPs (2022–2026). Python 3.11+, orjson.
Usage: python audit_1551.py INPUT_DIR OUTPUT_DIR
Never emits addresses, IDs or free text. Row counts, not unique incidents.
"""
import csv, hashlib, sys, zipfile
from collections import Counter
from datetime import date
from pathlib import Path
import orjson
SEP=b'},{"Id":'
LABELS={"Опалення":"heating","Гаряче водопостачання":"hot_water",
        "Електропостачання":"electricity","Холодне водопостачання":"cold_water",
        "Ліфт":"lift","Обслуговування зовнішніх та внутрішньобудинкових систем":"engineering_systems"}
def batches(stream):
    pending=b''; first=True
    while True:
        chunk=stream.read(4*1024*1024)
        if first:
            chunk=chunk.removeprefix(b'\xef\xbb\xbf').lstrip()
            if not chunk.startswith(b'['): raise ValueError('Expected array')
            chunk=chunk[1:]; first=False
        pending+=chunk
        if not chunk:
            tail=pending.rstrip()
            if not tail.endswith(b']'): raise ValueError('Missing terminator')
            if tail[:-1].strip(): yield orjson.loads(b'['+tail[:-1]+b']')
            break
        pos=pending.rfind(SEP)
        if pos<0:
            if len(pending)>64*1024*1024: raise ValueError('No boundary')
            continue
        yield orjson.loads(b'['+pending[:pos+1]+b']')
        pending=pending[pos+2:]
def main(src,out):
    out.mkdir(parents=True,exist_ok=True)
    summary=[]; monthly=Counter(); km=Counter()
    for y in range(2022,2027):
        p=src/f'{y}-.zip'; n=bad=outside=0; low='9999'; high=''; local=Counter(); fields=set()
        with zipfile.ZipFile(p) as z:
            item=z.getinfo(f'{y}-.json')
            with z.open(item) as stream:
                for rows in batches(stream):
                    for row in rows:
                        n+=1; fields.update(row)
                        kind=row.get('kind') or ''; d=row.get('receivedDateTime')
                        local[kind]+=1
                        try: ds=date.fromisoformat(d[:10]).isoformat()
                        except (ValueError,TypeError,AttributeError): bad+=1; continue
                        if ds[:4]!=str(y): outside+=1; continue
                        low=min(low,ds); high=max(high,ds); m=ds[:7]; monthly[m]+=1
                        if kind in LABELS: km[m,kind]+=1
        with p.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
        summary.append(dict(year=y,archive_bytes=p.stat().st_size,json_bytes=item.file_size,sha256=digest,rows=n,invalid_date=bad,other_year=outside,first_date=low,last_date=high,distinct_kinds=len(local),field_count=len(fields)))
    def write(name,header,rows):
        with (out/name).open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f); w.writerow(header); w.writerows(rows)
    write('annual_audit.csv',list(summary[0]),[list(s.values()) for s in summary])
    def monthly_rows():
        for m,n in sorted(monthly.items()):
            counts=[km[m,k] for k in LABELS]
            yield [m,*counts,n,sum(counts[:4])]
    write('monthly_infrastructure.csv',['month',*LABELS.values(),'all_rows','core_utility_rows'],monthly_rows())
if __name__=='__main__': main(Path(sys.argv[1]),Path(sys.argv[2]))
