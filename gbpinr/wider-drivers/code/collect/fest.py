import sys; sys.path.insert(0,'/tmp/hol')
import holidays,csv
out=[]
for y in range(2005,2029):
    for d,n in holidays.India(years=y,language='en_IN' if False else None,categories=('public','optional')).items():
        out.append((d,'IN',n))
    for d,n in holidays.UnitedKingdom(subdiv='ENG',years=y).items(): out.append((d,'UK',n))
w=csv.writer(open('/mnt/project-files/gbpinr/wider-drivers/data/holidays_raw.csv','w')); w.writerow(['date','country','name']); w.writerows(sorted(out))
print(sorted({n for d,c,n in out if c=='IN'}))
print([(str(d),n) for d,c,n in out if c=='IN' and 'Diwali' in n or 'Deepavali' in n])
