"""Can anything known today predict the pound-rupee rate? Expanding-window tests: at each start week, fit on outcomes already seen, then forecast.
Benchmark: no change. R2 > 0 means smaller squared error than no change. Block bootstrap over the overlap."""
from common import *
import functools, warnings; warnings.filterwarnings('ignore')
from sklearn.ensemble import RandomForestRegressor
uk,ind=CP.uk_cpi_index_bis,CP.india_cpi_index_bis; lg=np.log
vix=daily(DR.vix); br=lg(daily(DR.brent_usd_fred)); gold=lg(daily(DR.gold_usd_td)); spx=lg(daily(DR.sp500)); u2=daily(YD.us_2y); u10=daily(YD.us_10y); eur=lg(wk.eurusd.values); cny=lg(wk.usdcny.values)
dif=lambda x,k:np.r_[np.full(k,np.nan),x[k:]-x[:-k]]
infl=(lg(ind).diff(12)-lg(uk).diff(12))*100; ig=monthly_known(infl,20)
rer=lg(fx.gbpinr.resample('MS').mean())+lg(uk)-lg(ind); q=monthly_known(rer,20); qdev=q-pd.Series(q).expanding(60).mean().values
res=lg(IND.fx_reserves_ex_gold_usd_mn); tb=(IND.goods_balance_usd_derived.rolling(12).sum()/IND.goods_imports_usd.rolling(12).sum())
P={ 'Interest gap, India minus UK':i_in-i_uk, 'Inflation gap, India minus UK':ig, 'Pound cheap or dear after inflation':qdev,
 'Last month\'s move':dif(s[:,2],4), 'Last 3 months\' move':dif(s[:,2],13), 'Last 12 months\' move':dif(s[:,2],52),
 'Market fear (VIX)':vix, 'Oil, last 3 months':dif(br,13), 'Dollar vs euro, last 3 months':-dif(eur,13), 'US 2-year yield, last 3 months':dif(u2,13),
 'US shares, last 3 months':dif(spx,13), 'Gold, last 3 months':dif(gold,13), 'Rupee reserves, last 6 months':monthly_known(res.diff(6),45), 'India trade gap, 12 months':monthly_known(tb,45),
 'Indian shares, last 3 months':monthly_known(lg(IND.share_price_index_oecd).diff(3),45), 'Yuan, last 3 months':dif(cny,13)}
X=pd.DataFrame(P,index=dts); S0=pd.Timestamp('2005-01-05')
def run(leg,H,step=4,rf=False):
    y=np.r_[s[H:,leg]-s[:-H,leg],np.full(H,np.nan)]*100; st=[i for i in range(np.searchsorted(dts,S0),len(s)-H,step)]; F={}; A=np.array([y[i] for i in st])
    V=X.values; base=np.searchsorted(dts,pd.Timestamp('1995-01-04'))
    def ols(cols,ridge=0):
        out=[]
        for i in st:
            tr=np.arange(base,i-H+1); Z=V[tr][:,cols]; ok=np.isfinite(Z).all(1); Z=Z[ok]; yy=y[tr][ok]; x=V[i,cols]
            if len(yy)<150 or not np.isfinite(x).all(): out.append(0.); continue
            m,sd=Z.mean(0),Z.std(0)+1e-9; Zs=(Z-m)/sd; xs=np.clip((x-m)/sd,-3,3); b=np.linalg.solve(Zs.T@Zs+ridge*len(yy)*np.eye(len(cols)),Zs.T@(yy-yy.mean())); out.append(yy.mean()+xs@b)
        return np.array(out)
    for k,n in enumerate(X.columns): F[n]=ols([k])
    F['Average of all 16 signals']=np.mean([F[n] for n in X.columns],0); F['All 16 together (ridge regression)']=ols(list(range(len(X.columns))),.5)
    if rf:
        out=[];M=None;last=-99; Vf=pd.DataFrame(V).ffill().fillna(0).values
        for i in st:
            if i-last>=52: tr=np.arange(base,i-H+1,2); M=RandomForestRegressor(200,min_samples_leaf=40,max_features=.33,random_state=0,n_jobs=1).fit(Vf[tr],y[tr]); last=i
            out.append(M.predict(Vf[i:i+1])[0])
        F['All 16 together (random forest)']=np.array(out)
    F['Past average trend']=np.array([(s[i,leg]-s[base,leg])/(i-base)*H*100 for i in st])
    if leg==2: F['Rise by the interest gap']=np.array([(np.log1p(i_in[i]/100)-np.log1p(i_uk[i]/100))*H/52*100 for i in st]); F['Rise by the inflation gap']=np.array([ig[i]*H/52 for i in st])
    rows=[]
    for n,f in F.items():
        d=A**2-(A-f)**2; L=max(H//step,1)*2; adj=d+f**2     # Clark-West adjusted loss difference
        g=np.random.default_rng(3); m=len(d); nb=-(-m//L); ix=(g.integers(0,m,(2000,nb))[:,:,None]+np.arange(L)).reshape(2000,-1)[:,:m]%m
        r2=1-((A-f)[ix]**2).sum(1)/(A[ix]**2).sum(1); cw=adj[ix].mean(1)-adj.mean(); p=np.mean(cw>=adj.mean())
        nz=f!=0; hit=np.mean(np.sign(f[nz])==np.sign(A[nz])) if nz.any() else np.nan; up=np.mean(A>0)
        rows.append(dict(leg=['gbpusd','usdinr','gbpinr'][leg],H=H,signal=n,r2=100*(1-((A-f)**2).sum()/(A**2).sum()),lo=100*np.quantile(r2,.05),hi=100*np.quantile(r2,.95),p=p,hit=100*hit,up=100*up,n=m,rmse=np.sqrt(np.mean((A-f)**2)),rmse0=np.sqrt(np.mean(A**2)),bias=np.mean(A-f)))
    return rows
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; import multiprocessing as mp
    jobs=[(l,H) for l in (2,1,0) for H in (4,13,26,52)]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex: R=sum(ex.map(functools.partial(run,rf=True),[j[0] for j in jobs],[j[1] for j in jobs]),[])
    pd.DataFrame(R).to_pickle(C+'/predict.pkl')
