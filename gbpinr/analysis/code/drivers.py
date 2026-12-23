"""What moves the rate: split every week since 2006 into world-dollar, Britain-only and India-only parts, using 16 other currencies; then measure the pull of each force."""
from common import *
import itertools, math
p=pd.read_csv(C+'/daily.csv',parse_dates=['Date']).pivot_table(index='Date',columns='Country',values='Exchange rate')
DEV=['Euro','Japan','Switzerland','Canada','Sweden','Norway','Australia','New Zealand']; EM=['South Korea','Thailand','Malaysia','Singapore','Taiwan','China','South Africa','Brazil','Mexico']
INVERTED=[]                                   # filled below: series quoted as dollars per unit are flipped to units per dollar
W1=np.log(p).resample('W-WED').last().ffill().reindex(dts)
chk={'Euro':(.6,1.25),'Australia':(.9,2.2),'New Zealand':(1.1,2.6)}
for c,(a,b) in chk.items():
    v=float(np.exp(W1[c].loc['2015':].median()))
    if not a<=v<=b or (c!='Euro' and v<1): W1[c]=-W1[c]; INVERTED.append(c)
dW=W1.diff(); usd_dev=dW[DEV].mean(axis=1); usd_em=dW[EM].mean(axis=1)
w=pd.DataFrame({'pair':np.r_[np.nan,r[:,2]],'gbpusd':np.r_[np.nan,r[:,0]],'usdinr':np.r_[np.nan,r[:,1]],'dev':usd_dev,'em':usd_em},index=dts).loc['2003':]
def rolling_split(w,L=156):
    """Trailing three-year regressions, so each week's split uses only earlier weeks."""
    out=pd.DataFrame(index=w.index,columns=['world_pound','uk','world_rupee','india'],dtype=float)
    A=w.values
    for i in range(L,len(w)):
        Z=np.c_[np.ones(L),A[i-L:i,3:5]]; b1=np.linalg.lstsq(Z,A[i-L:i,1],rcond=None)[0]; b2=np.linalg.lstsq(Z,A[i-L:i,2],rcond=None)[0]
        x=A[i,3:5]; out.iloc[i]=[x@b1[1:],A[i,1]-x@b1[1:],x@b2[1:],A[i,2]-x@b2[1:]]
    return out.dropna()
sp=rolling_split(w)
def shares(d):
    v=d.sum(axis=1).var(); return {c:100*d[c].cov(d.sum(axis=1))/v for c in d}
F4=pd.DataFrame({'World dollar (rich currencies)':W1[DEV].mean(axis=1),'World dollar (emerging currencies)':W1[EM].mean(axis=1),'Oil (Brent)':np.log(daily(DR.brent_usd_fred)),'Market fear (VIX)':daily(DR.vix)/10,'US shares':np.log(daily(DR.sp500)),
  'US 2-year yield':daily(YD.us_2y),'Gold':np.log(daily(DR.gold_usd_td)),'India minus UK policy rate':i_in-i_uk},index=dts).iloc[::-4][::-1].diff()
Y4=pd.DataFrame(s,index=dts,columns=['gbpusd','usdinr','gbpinr']).iloc[::-4][::-1].diff()*100
def shapley(y,X):
    n=X.shape[1]; ok=np.isfinite(X).all(1)&np.isfinite(y); y=y[ok]; X=(X[ok]-X[ok].mean(0))/X[ok].std(0); c=np.corrcoef(np.c_[X,y].T); R2={(): 0.}
    for k in range(1,n+1):
        for S in itertools.combinations(range(n),k): S=list(S); R2[tuple(S)]=c[S,-1]@np.linalg.solve(c[np.ix_(S,S)],c[S,-1])
    out=[sum(math.factorial(len(S))*math.factorial(n-len(S)-1)/math.factorial(n)*(R2[tuple(sorted(S+(j,)))]-R2[S]) for k in range(n) for S in itertools.combinations([i for i in range(n) if i!=j],k)) for j in range(n)]
    return np.array(out)*100,R2[tuple(range(n))]*100,len(y)
if __name__=='__main__':
    print('flipped',INVERTED,'latest',np.exp(W1.iloc[-1][DEV]).round(2).to_dict())
    print(w.loc['2006':].corr().round(2))
    for a,b in (('2006','2013'),('2014','2021'),('2022','2024'),('2025','2026'),('2006','2026')): d=sp.loc[a:b]; print(a,b,{k:round(v) for k,v in shares(d).items()},'weekly sd %.2f'%(100*d.sum(axis=1).std()))
    for a,b in (('2006','2013'),('2014','2021'),('2022','2026'),('2006','2026')):
        for l in Y4: v,t,n=shapley(Y4[l].loc[a:b].values,F4.loc[a:b].values); print(a,b,l,'total %.0f n=%d'%(t,n),dict(zip([c[:14] for c in F4],v.round(0))))
    units={'Oil (Brent)':np.log(1.1),'Market fear (VIX)':1,'US shares':np.log(.9),'US 2-year yield':.5,'Gold':np.log(1.1),'World dollar (rich currencies)':np.log(1.02),'World dollar (emerging currencies)':np.log(1.02)}
    import statsmodels.api as sm
    for a,b in (('2006','2013'),('2014','2021'),('2022','2026'),('2006','2026')):
        for f,u in units.items():
            o=[]
            for l in Y4: m=sm.OLS(Y4[l].loc[a:b],sm.add_constant(F4[f].loc[a:b])).fit(cov_type='HAC',cov_kwds={'maxlags':3}); o.append('%s %+.2f (t %.1f)'%(l,m.params.iloc[1]*u,m.tvalues.iloc[1]))
            print(a,b,f[:22],o)
    t=pd.read_csv(C+'/swings.csv',parse_dates=['start','end']); c=sp.cumsum(); R=[]
    for _,x in t.iterrows():
        A,B=c.asof(x.start),c.asof(x.end)
        if A.isna().any(): A=c.iloc[0]*0
        v=100*(B-A); R.append(dict(id=x.id,start=x.start.date(),end=x.end.date(),change=x.change_pct,**v.round(1).to_dict(),biggest=(v*np.sign(x.change_pct)).idxmax()))
    R=pd.DataFrame(R); print(R.to_string()); print(R.groupby('biggest').size()); R.to_csv(C+'/swing_split.csv',index=False)
