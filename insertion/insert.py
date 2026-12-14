"""Insert into user-supplied private PDFs; never exports source text or name indexes."""
import argparse, csv, hashlib, hmac, json, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(Path(__file__).parent)]
import fitz
from rwaudit.leak import prior_table
from rw_04_insert_synthetic import place

def main():
    p=argparse.ArgumentParser()
    p.add_argument('pdf',type=Path);p.add_argument('--slots',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--salt-file',type=Path,required=True)
    p.add_argument('--unrestricted',action='store_true');a=p.parse_args()
    if a.out.exists():raise SystemExit('Output exists: refusing to redraw assignments')
    salt=a.salt_file.read_bytes()
    if len(salt)<32:raise SystemExit('Use at least 32 private random bytes')
    names,prior=prior_table()
    with a.slots.open(newline='') as f:slots=list(csv.DictReader(f))
    records=[]
    with fitz.open(a.pdf) as doc:
        for i,row in enumerate(slots):
            status,info=place(doc[int(row['page'])],row,names,prior,fit_rule=not a.unrestricted,seed_offset=1000000000 if a.unrestricted else 0,safe_remove=True)
            record={'slot':i,'status':status}
            if info is not None:
                record.update({k:v for k,v in info.items() if k!='name_index'})
                record['name_hash']=hmac.new(salt,names[info['name_index']].encode(),hashlib.sha256).hexdigest()
            records.append(record)
        a.out.parent.mkdir(parents=True,exist_ok=True);doc.save(a.out,garbage=1,deflate=True)
    a.out.with_suffix('.records.json').write_text(json.dumps(records,indent=2)+'\n')
    print('slots',len(records),'inserted',sum(r['status']=='ok' for r in records))
if __name__=='__main__':main()
