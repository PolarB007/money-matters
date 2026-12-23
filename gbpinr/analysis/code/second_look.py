"""Second look: (a) can the SIZE of coming moves be predicted, (b) does training on 17 other currencies help, (c) how large an edge could these tests have found?"""
from features import *
from model import cvridge,ridge,prep,vi,Xa,Ya,da,QS,crpsq
out={}
# (a) realised volatility of the next 4 and 13 weeks, from daily moves
v2=(ld.gbpinr**2); cum=v2.cumsum(); cw=cum.reindex(dts,method='ffill').values; cnt=pd.Series(np.arange(len(v2)),index=v2.index).reindex(dts,method='ffill').values
first=np.where(da.year==2012)[0][0]; rows=[]
VF=['vol: pair 1m','vol: pair 3m','vol: pair 1y','vol: pound 1m','vol: rupee 1m','fear: VIX','stress: US financial conditions','news: geopolitical risk','news: US policy uncertainty','news: UK policy uncertainty','news: India policy uncertainty']
for H in (4,13,26):
    fut=np.full(len(dts),np.nan); fut[:-H]=100*np.sqrt(252*(cw[H:]-cw[:-H])/(cnt[H:]-cnt[:-H])); y=np.log(fut)[IX]; P={k:np.full(len(IX),np.nan) for k in ('average so far','last month','last year','model')}
    base=np.log(Xa[VF[:6]].clip(lower=1)).assign(**{c:Xa[c] for c in VF[6:]}).values
    for yr in range(2012,2027):
        te=np.where(da.year==yr)[0]; tr=np.arange(te[0]-H); tr=tr[np.isfinite(y[tr])]; m,sd=np.nanmean(base[tr],0),np.nanstd(base[tr],0); Z=np.nan_to_num(np.clip((base-m)/sd,-3,3)); a,w=cvridge(Z[tr],y[tr],H,(.003,.01,.03,.1,.3,1)); P['model'][te]=a+Z[te]@w
        P['average so far'][te]=y[tr].mean(); P['last month'][te]=np.log(Xa['vol: pair 1m'].values[te]); P['last year'][te]=np.log(Xa['vol: pair 1y'].values[te])
    ok=np.isfinite(y)&np.isfinite(P['model']); e0=(y[ok]-P['average so far'][ok])**2
    for n,p in P.items(): e=(y[ok]-p[ok])**2; d,lo,hi=block_ci(e0-e,2*H); rows.append(dict(H=H,method=n,r2=100*d/e0.mean(),lo=100*lo/e0.mean(),hi=100*hi/e0.mean(),corr=np.corrcoef(p[ok],y[ok])[0,1] if p[ok].std()>0 else 0,n=ok.sum()))
    # what it means in rupees: actual size of moves after calm and jumpy forecasts
    mv=np.abs(100*(s[H:,2]-s[:-H,2])); mvv=np.r_[mv,np.full(H,np.nan)][IX]; q=pd.Series(P['model'][ok]).rank(pct=True).values
    print(H,'typical move after calm third %.2f, middle %.2f, jumpy third %.2f'%tuple(np.nanmean(mvv[ok][m]) for m in (q<1/3,(q>=1/3)&(q<2/3),q>=2/3)),'realised vol',[round(float(np.exp(y[ok][m].mean())),1) for m in (q<1/3,(q>=1/3)&(q<2/3),q>=2/3)]); 
    if H==13: now=np.exp(P['model'][-1]); print('forecast now, 13w vol %.1f, average %.1f, percentile %.0f'%(now,np.exp(y[ok].mean()),100*np.mean(P['model'][ok]<P['model'][-1])))
out['vol']=pd.DataFrame(rows); print(out['vol'].round(2).to_string())
# (b) pooled training on many currencies, price-based signals only
p=pd.read_csv(C+'/daily.csv',parse_dates=['Date']).pivot_table(index='Date',columns='Country',values='Exchange rate')
cs=[c for c in p if c not in ('Venezuela','Hong Kong','China','Denmark','India','United Kingdom')]; L=np.log(p[cs]).resample('W-WED').last().ffill().reindex(dts); L['gbp']=-s[:,0]; L['inr']=s[:,1]; A={c:L[c].values for c in L}
crosses={c:A['gbp']*-1+A[c] for c in cs+['inr']}      # pound priced in each currency, like pound-rupee
def pf(x): v=pd.Series(np.r_[0,np.diff(x)]).ewm(halflife=26).std().values+1e-9; z=pd.Series(x); return np.stack([dif(x,k)/(v*np.sqrt(k)) for k in (1,4,13,26,52)]+[((z-z.rolling(w).mean())/(v*np.sqrt(w))).values for w in (156,260)],1),v
rows=[]
for H in (1,4,13,26,52):
    T={}
    for c,x in crosses.items(): Z,v=pf(x); yy=np.r_[x[H:]-x[:-H],np.full(H,np.nan)]/(v*np.sqrt(H)); T[c]=(Z,yy,v)
    pr=np.full(len(dts),np.nan); 
    for yr in range(2006,2027):
        te=np.where(dts.year==yr)[0]; hi=te[0]-H; Zt=np.concatenate([T[c][0][300:hi] for c in crosses]); yt=np.concatenate([T[c][1][300:hi] for c in crosses]); ok=np.isfinite(Zt).all(1)&np.isfinite(yt); m,w=ridge(np.clip(Zt[ok],-4,4),yt[ok],.02); pr[te]=(m+np.clip(np.nan_to_num(T['inr'][0][te]),-4,4)@w)*T['inr'][2][te]*np.sqrt(H)
    y=np.r_[s[H:,2]-s[:-H,2],np.full(H,np.nan)]; ok=np.isfinite(y)&np.isfinite(pr); d=y[ok]**2-(y[ok]-pr[ok])**2; b,lo,hi_=block_ci(d,max(2*H,8)); q=np.mean(y[ok]**2); rows.append(dict(H=H,r2=100*b/q,lo=100*lo/q,hi=100*hi_/q,hit=100*np.mean(np.sign(pr[ok])==np.sign(y[ok])),up=100*np.mean(y[ok]>0),n=ok.sum()))
out['panel']=pd.DataFrame(rows); print(out['panel'].round(2).to_string())
# (c) planted edge: add a known, persistent signal of chosen strength to the real outcomes and rerun the linear forecaster
rows=[]
for H,k in ((4,0),(13,1),(52,3)):
    y0=Ya[:,k]; ok0=np.isfinite(y0); sd=np.nanstd(y0)
    for R2 in (0,.02,.05,.1,.2):
        hits=[];sk=[]
        for rep in range(40):
            g=np.random.default_rng(1000*k+rep); e=g.normal(size=len(y0)); sig=np.zeros(len(y0)); rho=.98
            for t in range(1,len(y0)): sig[t]=rho*sig[t-1]+np.sqrt(1-rho**2)*e[t]
            sig=(sig-sig.mean())/sig.std(); y=np.sqrt(1-R2)*y0+np.sqrt(R2)*sd*sig; XX=np.c_[sig,Xa.values[:,g.choice(Xa.shape[1],15,replace=False)]]; pr=np.full(len(y),np.nan)
            for yr in range(2012,2027):
                te=np.where(da.year==yr)[0]; tr=np.arange(te[0]-H); tr=tr[np.isfinite(y[tr])]; m,s_=np.nanmean(XX[tr],0),np.nanstd(XX[tr],0)+1e-9; Z=np.clip(np.nan_to_num((XX-m)/s_),-3,3); a,w=cvridge(Z[tr],y[tr],H,(.1,.3,1,3,10)); pr[te]=a+Z[te]@w
            ok=np.isfinite(pr)&np.isfinite(y); d=y[ok]**2-(y[ok]-pr[ok])**2; b,lo,_=block_ci(d,2*H,B=600,q=(5,95)); hits.append(lo>0); sk.append(100*b/np.mean(y[ok]**2))
        rows.append(dict(H=H,planted_r2=100*R2,found=100*np.mean(hits),median_skill=np.median(sk)))
out['planted']=pd.DataFrame(rows); print(out['planted'].round(1).to_string())
import pickle; pickle.dump(out,open(C+'/second.pkl','wb'))
