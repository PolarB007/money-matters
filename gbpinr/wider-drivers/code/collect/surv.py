import sys,json,re
sys.path.insert(0,'/tmp/rbiwork/code');from pall import rows
d=json.load(open('/tmp/rbiwork/html/issues.json'))
for k in sys.argv[1:]:
    for i,n in d[k]:
        R=rows(f'/tmp/rbiwork/html/p{i}.html');print('##',k,i,n)
        on=False
        for r in R:
            if len(r)==1 and r[0].startswith('Date :'): on=True
            if on: print('  ',[c[:22] for c in r])
