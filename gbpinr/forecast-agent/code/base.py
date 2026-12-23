"""Shared data and helpers for the big-move agent. Rates: Federal Reserve H.10 (noon New York), 1993 on, misprinted days removed as in the earlier study."""
import os,numpy as np,pandas as pd
from scipy import optimize,special,stats
P='/mnt/project-files/gbpinr/'; MD=P+'market-data/'; FA=P+'forecast-agent/'; W=os.environ.get('CS_WORKDIR','/tmp'); C=W+'/.cache/'
rd=lambda f:pd.read_csv(f,parse_dates=['date']).set_index('date')
FX=rd(MD+'fx_daily.csv'); BAD=pd.to_datetime(['2007-10-09','2008-07-25','2008-08-29','2010-08-20','2011-12-02','2012-09-14','2014-08-29'])
fx=pd.DataFrame({'usdinr':FX.usd_inr_h10,'gbpusd':FX.usd_per_gbp_h10}); fx.loc[fx.index.isin(BAD),'usdinr']=np.nan
def _h(c): return pd.to_numeric(pd.read_csv(FA+f'data/h10/{c}.csv',parse_dates=['observation_date']).set_index('observation_date').iloc[:,0],errors='coerce')
_e=pd.DataFrame({'usdinr':_h('DEXINUS'),'gbpusd':_h('DEXUSUK')}).dropna(); fx=pd.concat([fx,_e[_e.index>fx.index[-1]]])                     # newer Federal Reserve days
if os.path.exists(FA+'data/live_rates.csv'):
    _l=pd.read_csv(FA+'data/live_rates.csv',parse_dates=['date']).set_index('date')[['usdinr','gbpusd']]; fx=pd.concat([fx,_l[_l.index>fx.dropna().index[-1]]])      # last days, before the Fed publishes them
fx=fx.dropna().loc['1999-01-01':]; fx['gbpinr']=fx.usdinr*fx.gbpusd
L=np.log(fx)*100; R=L.diff(); days=fx.index; n=len(days)
HZ=(5,21,63); CUT={5:2.,21:4.,63:6.}; NAME={5:'1 week',21:'1 month',63:'3 months'}
FWD={h:pd.DataFrame(np.where(np.arange(n)[:,None]+h<n,L.values[np.minimum(np.arange(n)+h,n-1)]-L.values,np.nan),index=days,columns=L.columns) for h in HZ}
rv=lambda c,k:np.sqrt((R[c]**2).rolling(k).mean())
def own(c): return pd.DataFrame({f'own{k}':np.log(rv(c,k)+(.02 if c=='usdinr' else .05)) for k in (5,21,63,252)})
wed=pd.date_range('2005-01-05','2026-12-16',freq='W-WED'); ORG=days[np.searchsorted(days.values,wed.values,side='right')-1].unique()
def block_ci(d,Lb,B=4000,seed=1):
    d=np.asarray(d,float); m=len(d); Lb=min(Lb,m); g=np.random.default_rng(seed); nb=-(-m//Lb)
    ix=(g.integers(0,m,(B,nb))[:,:,None]+np.arange(Lb)).reshape(B,-1)[:,:m]%m; b=d[ix].mean(1); mu=d.mean()
    return mu,*np.percentile(b,(2.5,97.5)),(1+np.sum(np.abs(b-mu)>=abs(mu)))/(B+1)
def tnll(u,ls,nu): return -(special.gammaln((nu+1)/2)-special.gammaln(nu/2)-.5*np.log(nu*np.pi)-ls-.5*(nu+1)*np.log1p((u*np.exp(-ls))**2/nu))
def fit_scale(X,y,lam,off=None,fixnu=None,w=None):
    """Width model: y ~ t(0, exp(a+Xb+off), nu), ridge penalty lam on b. X already standardised."""
    m,k=X.shape; off=np.zeros(m) if off is None else off; w=np.ones(m) if w is None else w; W_=w/w.sum(); s0=np.log(np.sqrt(np.average(y**2,weights=w)))-np.average(off,weights=w)
    def f(p):
        a,b,q=p[0],p[1:1+k],p[1+k]; nu=2.1+np.exp(q) if fixnu is None else fixnu; ls=a+X@b+off; e=y*np.exp(-ls); z=e**2/nu; l=np.sum(W_*tnll(y,ls,nu))+lam*b@b+.002*(q-1.5)**2
        dls=W_*(1-(nu+1)*z/(1+z)); dn=W_*(-.5*special.digamma((nu+1)/2)+.5*special.digamma(nu/2)+.5/nu+.5*np.log1p(z)-.5*(nu+1)*z/(1+z)/nu)
        return l,np.r_[dls.sum(),X.T@dls+2*lam*b,(dn.sum()*(nu-2.1) if fixnu is None else 0)+.004*(q-1.5)]
    r=optimize.minimize(f,np.r_[s0,np.zeros(k),1.5],jac=True,method='L-BFGS-B'); p=r.x; return p[0],p[1:1+k],(2.1+np.exp(p[1+k]) if fixnu is None else fixnu)
def pbig(ls,nu,c): return 2*stats.t.sf(c*np.exp(-ls),nu)
