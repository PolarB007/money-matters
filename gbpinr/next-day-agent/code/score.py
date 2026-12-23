"""Scores saved predictions. All figures in per cent of GBP/INR unless named otherwise; points in hundredths of a per cent per day."""
import os,pickle,numpy as np,pandas as pd
CW=os.environ['CS_WORKDIR']+'/.cache/'; BLOCK=20; COST=.03
def load(d,tag,name,y0,y1):
    """Predictions for days whose outcome falls in years y0..y1: table with day index, predicted move, direction figure, predicted size."""
    o=[]
    for y in range(y0,y1+1):
        p=pickle.load(open(CW+f'pred/{tag}/{name}_{y}.pkl','rb')); lean=np.array(p['info'].get('lean',p['mu'])); lev=np.array(p['info'].get('lev',np.ones(len(p['te'])))); o.append(pd.DataFrame(dict(t=p['te'],mu=p['mu'],lean=lean,sz=p['sz'],lev=lev,year=y)))
    return pd.concat(o,ignore_index=True)
def frame(d,tag,names,y0,y1):
    P={k:load(d,tag,k,y0,y1) for k in names}; t=None
    for v in P.values(): t=v.t.values if t is None or len(v)<len(t) else t
    y=d['Y'].pair.values; t=np.array([i for i in t if np.isfinite(y[i])]); return {k:v.set_index('t').loc[t].reset_index() for k,v in P.items()},t
def boot_ix(n,B=4000,seed=1,L=BLOCK): g=np.random.default_rng(seed); nb=-(-n//L); return ((g.integers(0,n,(B,nb))[:,:,None]+np.arange(L)).reshape(B,-1)[:,:n])%n
def ci(x,ix): b=np.nanmean(x[ix],1); return np.nanmean(x),*np.percentile(b,(2.5,97.5))
def simple(d,t):
    """Rules anybody could follow. Direction only: +1 pound up, -1 pound down."""
    r=d['r'].pair.values; cum=np.nancumsum(np.nan_to_num(r)); exp=lambda i:np.nanmean(r[:i+1]); return {'past average':np.array([np.sign(exp(i)) for i in t]),'same as today':np.sign(r[t]),'opposite of today':-np.sign(r[t]),'follow the last month':np.sign(cum[t]-cum[t-21])}
def one(d,t,mu,dirn,sz,ix,pos=None):
    y=d['Y'].pair.values[t]; sg=d['SG'].pair.values[t]; gap=np.nan_to_num(d['gap'][t]); td=d['td'].values[t]; o={}
    if mu is not None:
        pts=100*(np.abs(y)-np.abs(y-mu*sg)); o.update(zip(('points','pts_lo','pts_hi'),ci(pts,ix))); o['_pts']=pts; o['avg_said']=100*np.mean(np.abs(mu*sg)); o['corr']=np.corrcoef(mu*sg,y)[0,1] if mu.std()>1e-9 else np.nan
    hit=np.where((y==0)|(dirn==0),np.nan,(np.sign(dirn)==np.sign(y)).astype(float)); o.update({k:100*v for k,v in zip(('right','right_lo','right_hi'),ci(hit,ix))}); o['_hit']=hit-.5
    ok=np.isfinite(td)&(td!=0)&(np.abs(td)<8); h2=np.where(ok&(dirn!=0),(np.sign(dirn)==np.sign(td)).astype(float),np.nan); o.update({k:100*v for k,v in zip(('right2','right2_lo','right2_hi'),ci(h2,ix))}); o['_hit2']=h2-.5
    p=np.sign(dirn) if pos is None else pos; g=p*(y-gap); ch=np.abs(np.diff(np.r_[0,p])); net=g-COST*ch; o.update(zip(('gross_yr','gross_lo','gross_hi'),[252*v for v in ci(g,ix)])); o.update(zip(('net_yr','net_lo','net_hi'),[252*v for v in ci(net,ix)])); o['breakeven_cost']=g.sum()/max(ch.sum(),1e-9); o['turnover_yr']=ch.mean()*252; o['_net']=net; o['_gross']=g
    if sz is not None and np.isfinite(sz).all(): o['_sizeerr']=100*np.abs(np.abs(y)-sz*sg); o['size_corr']=np.corrcoef(sz*sg,np.abs(y))[0,1]
    return o
def size_rules(d,t,years):
    """(a) the usual size so far, (b) last month's size times the usual ratio. Both learned only from earlier days."""
    y=np.abs(d['Y'].pair.values); sg=d['SG'].pair.values; a=np.zeros(len(t)); b=np.zeros(len(t))
    for yr in np.unique(years): m=years==yr; e=t[m][0]; s=np.arange(360,e); s=s[np.isfinite(y[s])&np.isfinite(sg[s])]; a[m]=np.median(y[s]); b[m]=np.median(y[s]/sg[s])*sg[t[m]]
    return 100*np.abs(y[t]-a),100*np.abs(y[t]-b)
def table(d,tag,names,y0,y1,blend=('linear','trees','lstm','transformer','reward'),rules=True,B=4000):
    P,t=frame(d,tag,names,y0,y1); ix=boot_ix(len(t),B); R={}
    for k,v in P.items(): R[k]=one(d,t,None if k.startswith('profit') else v.mu.values,v.lean.values if not k.startswith('profit') else v.mu.values,v.sz.values,ix,pos=v.mu.values*v.lev.values if k.startswith('profit') else None)
    if blend and all(b in P for b in blend): mu=np.mean([P[b].mu.values for b in blend],0); sz=np.mean([P[b].sz.values for b in blend],0); R['blend']=one(d,t,mu,mu,sz,ix)
    yr=next(iter(P.values())).year.values; ea,eb=size_rules(d,t,yr)
    for k,v in R.items():
        if '_sizeerr' in v: v.update(zip(('size_vs_usual','su_lo','su_hi'),ci(ea-v['_sizeerr'],ix))); v.update(zip(('size_vs_recent','sr_lo','sr_hi'),ci(eb-v['_sizeerr'],ix))); v['_sz']=eb-v['_sizeerr']
    if rules:
        for k,v in simple(d,t).items(): R['rule: '+k]=one(d,t,None,v,None,ix)
        R['rule: size from the last month']=dict(zip(('size_vs_usual','su_lo','su_hi'),ci(ea-eb,ix)))
    return R,t,ix
def best_of(R,names,key,ix):
    """Chance that the best of these methods looks this good by luck alone (max-statistic bootstrap on t-like ratios)."""
    X=np.stack([np.nan_to_num(R[k][key]) for k in names],1); m=X.mean(0); b=np.stack([X[i].mean(0) for i in ix]); s=b.std(0)+1e-12; st=m/s; mx=((b-m)/s).max(1); return {k:float(np.mean(mx>=v)) for k,v in zip(names,st)},names[int(np.argmax(st))]
def show(R,cols=('points','pts_lo','pts_hi','avg_said','corr','right','right_lo','right_hi','right2','gross_yr','net_yr','net_lo','net_hi','breakeven_cost','size_vs_usual','size_vs_recent','sr_lo','sr_hi')): return pd.DataFrame({k:{c:v.get(c,np.nan) for c in cols} for k,v in R.items()}).T
