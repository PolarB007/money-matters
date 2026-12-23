import csv, glob, os
here = os.path.dirname(os.path.abspath(__file__))
rows=[]; cols=None
for f in sorted(glob.glob(here+'/parts/causes_*.csv')):
    with open(f, newline='') as fh:
        r=csv.DictReader(fh); cols=cols or r.fieldnames; rows+=list(r)
rows.sort(key=lambda r:(r['move_start'], r['move_id'], r['date_public']))
with open(here+'/causes.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,cols,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
moves=list(csv.DictReader(open(here+'/trace_moves.csv')))
have={r['move_id'] for r in rows}
named={r['move_id'] for r in rows if r['category']!='unexplained'}
L=[m['move_id'] for m in moves if m['move_id'].startswith('L')]
print('rows',len(rows),'L with rows',len(have&set(L)),'of',len(L),'L with a named cause',len(named&set(L)))
print('L missing:',[x for x in L if x not in have])
import collections; print(collections.Counter(r['confidence'] for r in rows), collections.Counter(r['category'] for r in rows))
