"""Writes the page's test tables from daily_check.py's results: page/data/agenttests.json and agenttrust.json. Run after daily_check.py."""
import os,json,pandas as pd
FA='/mnt/project-files/gbpinr/forecast-agent/'; PD='/mnt/project-files/gbpinr/page/data/'
meta=[dict(label='daily_check.py',value=open(FA+'code/daily_check.py').read(),type='code',lang='python')]
T=pd.read_csv(FA+'results/daily_check.csv'); T=T[T.days=='Every trading day']; B=pd.read_csv(FA+'results/daily_reliability.csv'); R=[]
for x in T.itertuples():
    for k,nm in (('same','Always the same odds'),('r5','Share in the last 5 years'),('r1','Share in the last year')):
        g,lo,hi=(float(getattr(x,k+s)) for s in ('','_lo','_hi')); R.append(dict(key=f'{x.h}-{k}',horizon=x.h,rule=nm,gain=g,lo=lo,hi=hi,clear='yes' if lo>0 else 'no',days=int(x.n)))
W=lambda k,r:json.dump(dict(rows=r,meta=meta),open(PD+k+'.json','w'),ensure_ascii=False)
W('agenttests',R); W('agenttrust',[dict(key=f'{x.h}-{x.band}',horizon=x.h,band=x.band,said=round(x.said,1),days=int(x.days),moves=int(x.moves),share=round(x.share,1)) for x in B.itertuples()])
for r in R: print(r)
