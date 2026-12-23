"""How often should the live model be refitted? GBP/INR, 2020 to 2026, a forecast on every trading day. The tested recipe refits each January; the live agent refits on every run.
Compares January refits with refits at the start of every month (daily refits differ from monthly ones by at most a month of data). Writes results/refit_check.csv"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from panel import *
def fit_at(h,s0,step=5,lam=1e-4,shrink=20,start='2001-01-01'):
    """live.fit_now, using only outcomes finished before day s0."""
    I=np.arange(n); Xs,ys=[],[]; kt=None
    for p in PAIRS:
        g=np.isfinite(FP[p].values).all(1)&np.isfinite(YP[h][p])&(days>=start)&(I+h<s0); i=np.where(g)[0][::step]; Xs.append(FP[p].values[i]); ys.append(YP[h][p][i])
        if p==TARGET: kt=i
    X=np.concatenate(Xs); mu,sd=X.mean(0),X.std(0)+1e-9; a,b,nu=fit_scale(np.clip((X-mu)/sd,-5,5),np.concatenate(ys),lam); f=lambda k:a+np.clip((FP[TARGET].values[k]-mu)/sd,-5,5)@b
    a2,_,nu2=fit_scale(np.zeros((len(kt),0)),YP[h][TARGET][kt],0,off=f(kt)); ne=len(kt)*step/h; return f,a2*ne/(ne+shrink),nu2
rows=[]
for h in HZ:
    P={}
    for nm,starts in (('January',[f'{y}-01-01' for y in range(2020,2027)]),('Every month',[f'{y}-{m:02d}-01' for y in range(2020,2027) for m in range(1,13)])):
        s=[int(np.searchsorted(days.values,np.datetime64(x))) for x in starts]; s=[x for x in s if x<n]+[n]; pr=np.full(n,np.nan)
        for a,b in zip(s[:-1],s[1:]):
            if b>a: k=np.arange(a,b); f,a2,nu=fit_at(h,a); pr[k]=pbig(f(k)+a2,nu,CUT[h])
        P[nm]=pr
    y=YP[h][TARGET]; ok=np.isfinite(y)&np.isfinite(P['January'])&np.isfinite(P['Every month']); hit=(np.abs(y[ok])>CUT[h]).astype(float); A,B=P['January'][ok],P['Every month'][ok]; d=(A-hit)**2-(B-hit)**2; q=block_ci(d,130 if h==63 else 65); b0=((A-hit)**2).mean()
    rows.append(dict(h=NAME[h],days=int(ok.sum()),said_january=A.mean(),said_monthly=B.mean(),happened=hit.mean(),gain_from_monthly=100*q[0]/b0,lo=100*q[1]/b0,hi=100*q[2]/b0,biggest_gap=100*np.abs(A-B).max()))
T=pd.DataFrame(rows); T.to_csv(FA+'results/refit_check.csv',index=False); print(T.round(3).to_string(index=False))
