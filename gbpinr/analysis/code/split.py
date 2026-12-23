"""Exact split of each swing: daily factor moves times the pull estimated from the three years before that day."""
from drivers import *
Ld=np.log(p).ffill(); D=pd.DataFrame({'dev':Ld[DEV].mean(axis=1),'em':Ld[EM].mean(axis=1)}).reindex(fx.index).ffill()
D['gbpusd']=np.log(fx.gbpusd); D['usdinr']=np.log(fx.usdinr); d=D.diff().loc['2006':]
A=w.values; ix=np.array([np.searchsorted(w.index,x) for x in d.index]); L=156; B={}
def betas(i):
    if i not in B:
        Z=np.c_[np.ones(L),A[i-L:i,3:5]]; B[i]=(np.linalg.lstsq(Z,A[i-L:i,1],rcond=None)[0][1:],np.linalg.lstsq(Z,A[i-L:i,2],rcond=None)[0][1:])
    return B[i]
rows=[]
for x,i in zip(d.itertuples(),ix):
    b1,b2=betas(min(i,len(w)-1)); f=np.array([x.dev,x.em]); rows.append([f@b1,x.gbpusd-f@b1,f@b2,x.usdinr-f@b2])
ds=pd.DataFrame(rows,index=d.index,columns=['world_pound','uk','world_rupee','india']); ds['world']=ds.world_pound+ds.world_rupee
cs=ds.cumsum()
def split(a,b): v=100*(cs.asof(pd.Timestamp(b))-cs.asof(pd.Timestamp(a))); return v
if __name__=='__main__':
    t=pd.read_csv(C+'/swings.csv'); R=[]
    for x in t.itertuples():
        v=split(x.start,x.end); tot=v[['world','uk','india']].sum(); R.append(dict(id=x.id,start=x.start,end=x.end,from_rate=x.from_rate,to_rate=x.to_rate,change=x.change_pct,world=round(v.world,1),uk=round(v.uk,1),india=round(v.india,1),check=round(tot-100*np.log1p(x.change_pct/100),2),biggest=(v[['world','uk','india']]*np.sign(tot)).idxmax()))
    R=pd.DataFrame(R); R.to_csv(C+'/swing_split.csv',index=False); print(R.to_string()); print(R.biggest.value_counts()); sg=np.sign(R.change); print((R[['world','uk','india']].mul(sg,axis=0)).sum()/np.abs(np.log1p(R.change/100)*100).sum())
    y=ds.loc['2006':].groupby(ds.index.year).sum()*100; print(y.round(1).to_string())
    wd=ds.resample('W-WED').sum()
    for a,b in (('2006','2013'),('2014','2021'),('2022','2024'),('2025','2026'),('2006','2026')): q=wd.loc[a:b,['world','uk','india']]; T=q.sum(axis=1); print(a,b,{k:round(100*q[k].cov(T)/T.var()) for k in q})
