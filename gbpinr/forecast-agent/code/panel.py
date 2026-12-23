"""Width model learned from many currency pairs together and applied to GBP/INR."""
from layers import *
S=dict(JPY='DEXJPUS',BRL='DEXBZUS',ZAR='DEXSFUS',KRW='DEXKOUS',CHF='DEXSZUS',THB='DEXTHUS',SGD='DEXSIUS',AUD='DEXUSAL',CAD='DEXCAUS',MXN='DEXMXUS',SEK='DEXSDUS',NOK='DEXNOUS',NZD='DEXUSNZ',TWD='DEXTAUS',EUR='DEXUSEU')
def h10(c):
    x=pd.read_csv(FA+f'data/h10/{S[c]}.csv',parse_dates=['observation_date']).set_index('observation_date').iloc[:,0]; x=pd.to_numeric(x,errors='coerce').reindex(days); x=np.log(x)*100; return -x if S[c].startswith('DEXUS') else x      # units per dollar, log per cent
V=pd.DataFrame({c:h10(c) for c in S}); V['INR']=L.usdinr; V['GBP']=-L.gbpusd; V=V.ffill(limit=3); V['USD']=0.
PAIRS=[(a,'USD') for a in V if a!='USD']+[('GBP',b) for b in V if b not in('GBP','USD')]+[('INR',b) for b in V if b not in('INR','USD','GBP')]; TARGET=('GBP','INR')
LP={p:(V[p[1]]-V[p[0]]) for p in PAIRS}                              # log price of the first in units of the second (up = first currency stronger)
def feats(x):
    r=x.diff(); q=r**2; f=pd.DataFrame({f'own{k}':.5*np.log(q.rolling(k,min_periods=int(.9*k)).mean()+.0025) for k in (5,21,63,252)}); f['long']=.5*np.log(q.expanding(500).mean()+.0025); return f
FP={p:feats(x) for p,x in LP.items()}
def fwd(x,h): return (x.shift(-h)-x)
YP={h:{p:fwd(x,h).values for p,x in LP.items()} for h in HZ}
def pwalk(cols=None,extra=None,h=5,first=2012,last=2026,cal_=False,start='2001-01-01',lam=1e-4,step=5,sel=None,extra_pair=None,own_a=.02,years=None,ret=False,pairs=None):
    """extra: gauges common to all pairs. extra_pair: dict pair -> DataFrame. Trains on every `step`-th day for all pairs, then adjusts the level on GBP/INR itself (shrunk)."""
    out=[]; base=cols or ['own5','own21','own63','own252','long']; G=None if extra is None else extra.values; PR=pairs or PAIRS; coef={}
    def mk(p):
        f=FP[p][base].values
        if G is not None: f=np.c_[f,G]
        if extra_pair is not None: f=np.c_[f,extra_pair[p].values if p in extra_pair else np.zeros((n,next(iter(extra_pair.values())).shape[1]))]
        return f
    A={p:mk(p) for p in PR}
    for yr in range(first,last+1):
        te=oi[yrs==yr]; T=A[TARGET]; ok=np.isfinite(T).all(1)&(days>=start)
        if sel is not None: ok&=sel
        te=te[ok[te]]
        if not len(te): continue
        s0=np.searchsorted(days.values,np.datetime64(f'{yr}-01-01')); Xs,ys,ws=[],[],[]
        for p in PR:
            y=YP[h][p]; g=np.isfinite(A[p]).all(1)&np.isfinite(y)&(days>=start)&(np.arange(n)+h<s0)
            if sel is not None: g&=sel
            i=np.where(g)[0][::step]; Xs.append(A[p][i]); ys.append(y[i]); ws.append(np.ones(len(i)))
        X=np.concatenate(Xs); y=np.concatenate(ys); w=np.concatenate(ws); mu,sd=X.mean(0),X.std(0)+1e-9; a,b,nu=fit_scale(np.clip((X-mu)/sd,-5,5),y,lam,w=w); coef[yr]=b/sd
        f=lambda i:a+np.clip((T[i]-mu)/sd,-5,5)@b
        yt=YP[h][TARGET]; tr=np.where(ok&np.isfinite(yt)&(np.arange(n)+h<s0))[0][::2]; ot,oe=f(tr),f(te)
        if cal_: mult,_=day_mult(s0); kt=.5*np.log(calfac(mult,tr[::3],h)); ot=ot+np.interp(tr,tr[::3],kt); oe=oe+.5*np.log(calfac(mult,te,h))
        a2,_,nu2=fit_scale(np.zeros((len(tr),0)),yt[tr],0,off=ot); neff=len(tr)*2/h; a2*=neff/(neff+20); out.append((te,oe+a2,np.full(len(te),nu2)))
    ix,ls,nu=[np.concatenate(x) for x in zip(*out)]; m=dict(ix=ix,ls=ls,nu=nu,y=YP[h][TARGET][ix]); return (m,coef) if ret else m
def allpairs(h,extra=None,extra_pair=None,first=2012,last=2026,start='2001-01-01',lam=1e-4,step=5,sel=None,const=False,off_pair=None,base=('own5','own21','own63','own252','long'),PR=None,shrink=20):
    """Same as pwalk but keeps the forecasts for every pair: long table with pair, day index, log score, big-move odds and outcome."""
    PR=PR or PAIRS; G=None if extra is None else extra.values; A={}; out=[]; coef={}
    for p in PR:
        f=FP[p][list(base)].values
        if G is not None: f=np.c_[f,G]
        if extra_pair is not None: f=np.c_[f,extra_pair[p]]
        A[p]=f
    for yr in range(first,last+1):
        s0=np.searchsorted(days.values,np.datetime64(f'{yr}-01-01')); d0=(days>=start)&(np.arange(n)+h<s0); tr={}; Xs,ys,os_=[],[],[]
        for p in PR:
            g=np.isfinite(A[p]).all(1)&np.isfinite(YP[h][p])&d0
            if sel is not None: g&=sel
            i=np.where(g)[0][::step]; tr[p]=i
            if len(i)>60: Xs.append(A[p][i]); ys.append(YP[h][p][i]); os_.append(np.zeros(len(i)) if off_pair is None else off_pair[p][i])
        if not Xs: continue
        if not const:
            X=np.concatenate(Xs); mu,sd=X.mean(0),X.std(0)+1e-9; a,b,nu=fit_scale(np.clip((X-mu)/sd,-5,5),np.concatenate(ys),lam,off=np.concatenate(os_)); coef[yr]=np.r_[b/sd]
        te0=oi[yrs==yr]
        for p in PR:
            i=tr[p]
            if len(i)<60: continue
            te=te0[np.isfinite(A[p][te0]).all(1)&np.isfinite(YP[h][p][te0])]
            if sel is not None: te=te[sel[te]]
            if not len(te): continue
            f=(lambda k:np.zeros(len(k))) if const else (lambda k:a+np.clip((A[p][k]-mu)/sd,-5,5)@b+(0 if off_pair is None else off_pair[p][k]))
            y=YP[h][p]; a2,_,nu2=fit_scale(np.zeros((len(i),0)),y[i],0,off=f(i)); ne=len(i)*step/h; a2=a2 if const else a2*ne/(ne+shrink); ls=f(te)+a2; ci=np.where((days>='2001-01-01')&(np.arange(n)+h<s0)&np.isfinite(y))[0]; c=np.quantile(np.abs(y[ci]),.85) if p!=TARGET else CUT[h]; pr=pbig(ls,nu2,c); hit=np.abs(y[te])>c
            out.append(pd.DataFrame(dict(pair='/'.join(p),ix=te,ll=-tnll(y[te],ls,nu2),p=pr,hit=hit.astype(float),brier=(pr-hit)**2,ls=ls,nu=nu2)))
    T=pd.concat(out,ignore_index=True); T['year']=days[T.ix].year; return (T,coef)
def pcmp(TA,TB,h,lo,hi,pairs=None,name=''):
    a=TA.set_index(['pair','ix']); b=TB.set_index(['pair','ix']); k=a.index.intersection(b.index); a,b=a.loc[k],b.loc[k]; s=(a.year>=lo)&(a.year<=hi)
    if pairs is not None: s&=a.index.get_level_values(0).isin(pairs)
    a,b=a[s],b[s]; dl=(b.ll-a.ll).groupby(level=1).mean().sort_index(); db=(a.brier-b.brier).groupby(level=1).mean().sort_index(); Lb=26 if h==63 else 13; q=block_ci(dl.values,Lb); r=block_ci(db.values,Lb); B=a.brier.mean()
    return dict(test=name,h=NAME[h],pairs=a.index.get_level_values(0).nunique(),weeks=len(dl),dll=round(100*q[0],2),lo=round(100*q[1],2),hi=round(100*q[2],2),p=round(q[3],4),bss=round(100*r[0]/B,2),bss_lo=round(100*r[1]/B,2),bss_hi=round(100*r[2]/B,2))
# ---------- calendar effect learned on pound and rupee pairs together ----------
UKK={'boe','uk_cpi','uk_budget','uk_vote'}; INK={'rbi','india_cpi','india_budget','india_result'}; CR=[p for p in PAIRS if 'USD' not in p]      # crosses of the pound or the rupee
def relevant(p,k): return ('GBP' in p) if k in UKK else ('INR' in p) if k in INK else (('EUR' not in p) if k=='ecb' else True)
RELV={p:np.array([relevant(p,k) for k in KINDS],float) for p in PAIRS}
DAY1={p:LP[p].diff().values for p in PAIRS}; F1={p:FP[p].shift(1).values for p in PAIRS}
def pool_mult(end,lam=.002,pairs=None,start='2006-01-01',retbase=False):
    pairs=pairs or CR; X,y,DD=[],[],[]
    for p in pairs:
        ok=np.isfinite(F1[p]).all(1)&np.isfinite(DAY1[p])&(days>=start)&(np.arange(n)<end); X.append(F1[p][ok]); y.append(DAY1[p][ok]); DD.append(D[:n][ok]*RELV[p])
    X=np.concatenate(X); y=np.concatenate(y); DD=np.concatenate(DD); mu,sd=X.mean(0),X.std(0); Z=np.clip((X-mu)/sd,-5,5); a,b,nu=fit_scale(Z,y,1e-4); off=a+Z@b
    any_=(DD.sum(1)>0)*2.; a2,g,nu2=fit_scale(np.c_[any_,DD],y,lam,off=off); m=g[1:]+2*g[0]; m=np.where(DD.sum(0)>0,m,2*g[0])
    return (m,(a+a2,b,mu,sd,nu2)) if retbase else m
def cal_off(p,mult,idx,h):
    """Half the log of the average daily variance factor over the next h days, for pair p."""
    I=SE.i.values; k=SE.kind.map(KINDS.index).values; kn=SE.known.values; r=RELV[p][k]>0; o=np.zeros(len(idx))
    for j,t in enumerate(idx):
        s=r&(I>t)&(I<=t+h)&(kn<=cal.values[t]); m=np.zeros(h); np.add.at(m,I[s]-t-1,mult[k[s]]); o[j]=.5*np.log(np.exp(2*m).mean())
    return o

Ik=SE.i.values; Kv=SE.kind.map(KINDS.index).values; Kn=np.searchsorted(cal.values,SE.known.values)
def cal_fast(p,mult,h):
    """Log width factor from the calendar for every origin day (window mean of daily variance factors), additive within the window."""
    a=np.zeros(len(cal)+1); r=RELV[p]
    for i,k,kn in zip(Ik,Kv,Kn):
        if r[k]:
            lo=max(i-h,kn,0); hi=min(i,len(cal))
            if hi>lo: v=np.exp(2*mult[k])-1; a[lo]+=v; a[hi]-=v
    return .5*np.log1p(np.cumsum(a)[:len(cal)]/h)
def cal_walk(h,first=2012,last=2026,lam=.002,PR=None,**kw):
    """E2: calendar multipliers and width model refitted together at the start of each test year."""
    PR=PR or CR; T=[]; mm={}
    for yr in range(first,last+1):
        m=pool_mult(np.searchsorted(days.values,np.datetime64(f'{yr}-01-01')),lam=lam); mm[yr]=m; O={p:cal_fast(p,m,h)[:n] for p in PR}; t,_=allpairs(h,first=yr,last=yr,off_pair=O,PR=PR,**kw); T.append(t)
    return pd.concat(T,ignore_index=True),mm
