"""Direction and size tests for each group, on years the fit has not seen."""
import sys; sys.path[:0]=['/mnt/project-files/gbpinr/wider-drivers/code']
from wd_features import *
S=pd.DataFrame(100*s,index=dts,columns=['gbpusd','usdinr','gbpinr']); LEG=dict(gbpinr='pound-rupee',gbpusd='pound-dollar',usdinr='dollar-rupee')
def ridge(Z,y,lam): m=y.mean(); return m,np.linalg.solve(Z.T@Z+lam*len(y)*np.eye(Z.shape[1]),Z.T@(y-m))
def cvfit(Z,y,Hz,grid=(.1,.3,1,3,10,30)):
    n=len(y); bl=np.array_split(np.arange(n),5); L=[]
    for lam in grid:
        e=0
        for k in bl: tr=np.r_[0:max(k[0]-Hz,0),min(k[-1]+Hz,n):n]; m,w=ridge(Z[tr],y[tr],lam); e+=np.sum((y[k]-m-Z[k]@w)**2)
        L.append(e)
    return ridge(Z,y,grid[int(np.argmin(L))])
def std(X,tr): m=np.nanmean(X[tr],0); sd=np.nanstd(X[tr],0)+1e-9; return np.clip(np.nan_to_num((X-m)/sd),-3,3)
def direction(X,leg,Hz,first=2012,start='2008-01-01',mean0=False):
    y=np.r_[S[leg].values[Hz:]-S[leg].values[:-Hz],np.full(Hz,np.nan)]; p=np.full(len(y),np.nan); st=np.searchsorted(dts,pd.Timestamp(start))
    for yr in range(first,2027):
        te=np.where(dts.year==yr)[0]; tr=np.arange(st,te[0]-Hz); Z=std(X,tr); m,w=cvfit(Z[tr],y[tr],Hz); p[te]=(0 if mean0 else m)+Z[te]@w
    return y,p
def period(a,b): return (dts>=a)&(dts<=b)
PER={'2012-2019':period('2012','2019-12-31'),'2020-2026':period('2020','2026-12-31')}
def bp(d,L,B=4000):
    m,lo,hi=block_ci(d,L,B); g=np.random.default_rng(2); n=len(d); nb=-(-n//L); ix=(g.integers(0,n,(B,nb))[:,:,None]+np.arange(L)).reshape(B,-1)[:,:n]%n; bs=d[ix].mean(1); return m,lo,hi,(1+np.sum(bs-m>=m))/(B+1)     # one-sided p: is the gain above zero
def dirtable(GR,legs=('gbpinr','gbpusd','usdinr'),hz=(1,4,13)):
    out=[]
    for leg in legs:
        for Hz in hz:
            for g,X in GR.items():
                y,p=direction(X.values if hasattr(X,'values') else X,leg,Hz)
                for nm,sel in PER.items():
                    ok=sel&np.isfinite(y)&np.isfinite(p); d=y[ok]**2-(y[ok]-p[ok])**2; q=np.mean(y[ok]**2); m,lo,hi,pv=bp(d,26 if Hz==13 else 13)
                    out.append(dict(leg=LEG[leg],weeks=Hz,group=g,period=nm,skill=100*m/q,lo=100*lo/q,hi=100*hi/q,p=pv,right_way=100*np.mean(np.sign(p[ok])==np.sign(y[ok])),n=int(ok.sum())))
    return pd.DataFrame(out)
def holm(p): p=np.asarray(p); o=np.argsort(p); a=np.empty(len(p)); a[o]=np.minimum(1,np.maximum.accumulate(p[o]*(len(p)-np.arange(len(p))))); return a
