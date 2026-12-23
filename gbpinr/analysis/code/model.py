"""The forecaster. For each start week it gives a full range for the change in the pound-rupee rate 4, 13, 26 and 52 weeks ahead.
Trained from January 2006, refitted once a year, always tested on the following year it has never seen. A training row is used only if its outcome was known before the test year began."""
from features import *
import sys
QS=np.array([.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95]); Xa=X.iloc[IX]; Ya=Y[IX]; da=dts[IX]; n0=len(IX); first=2012
def prep(tr):
    m=np.nanmean(Xa.values[tr],0); sd=np.nanstd(Xa.values[tr],0)+1e-9; m=np.nan_to_num(m); return lambda A:np.clip(np.nan_to_num((A-m)/sd),-3,3)
VOLS=[c for c in Xa if c.startswith(('vol:','fear:','stress:','news:'))]; vi=[list(Xa).index(c) for c in VOLS]
def crpsq(q,y):
    """CRPS from quantiles (twice the average pinball loss), one value per row."""
    e=y[:,None]-q; return 2*np.mean(np.maximum(QS*e,(QS-1)*e),1)
def ridge(Z,y,lam): m=y.mean(); return m,np.linalg.solve(Z.T@Z+lam*len(y)*np.eye(Z.shape[1]),Z.T@(y-m))
def cvridge(Z,y,H,grid=(.03,.1,.3,1,3,10,30)):
    """Penalty chosen inside the training years: five blocks in time with gaps as long as the forecast."""
    n=len(y); b=np.array_split(np.arange(n),5); L=[]
    for lam in grid:
        e=0
        for k in b: tr=np.r_[0:max(k[0]-H,0),min(k[-1]+H,n):n]; m,w=ridge(Z[tr],y[tr],lam); e+=np.sum((y[k]-m-Z[k]@w)**2)
        L.append(e)
    return ridge(Z,y,grid[int(np.argmin(L))])
def fit_nn(Zt,Yt,Mt,Zs,seeds=8,steps=700,hid=24):
    import jax,jax.numpy as jnp,optax
    V=np.nanstd(np.where(Mt,Yt,np.nan),0); Yn=jnp.array(np.nan_to_num(Yt/V)); M=jnp.array(Mt.astype(float)); Zt=jnp.array(Zt); Zs=jnp.array(Zs); d=Zt.shape[1]; n=len(Zt)
    cut=int(n*.8); wtr=jnp.arange(n)<cut-52; wva=jnp.arange(n)>=cut
    def init(k): a,b,c,e=jax.random.split(k,4); return dict(w1=jax.random.normal(a,(d,hid))*.3/jnp.sqrt(d),b1=jnp.zeros(hid),mu=jnp.zeros((hid,4)),mb=jnp.zeros(4),ls=jnp.zeros((hid,4)),lb=jnp.zeros(4),nu=jnp.array(1.5))
    def net(p,Z,k=None):
        if k is not None: Z=Z*jax.random.bernoulli(k,.7,Z.shape)/.7
        h=jnp.tanh(Z@p['w1']+p['b1']); return h@p['mu']+p['mb'],h@p['ls']+p['lb']
    def nll(p,Z,Y_,W,k=None):
        mu,ls=net(p,Z,k); nu=3+jnp.exp(p['nu']); e=(Y_-mu)*jnp.exp(-ls); l=ls+.5*(nu+1)*jnp.log1p(e**2/nu)-jax.scipy.special.gammaln((nu+1)/2)+jax.scipy.special.gammaln(nu/2)+.5*jnp.log(nu)
        return jnp.sum(l*W)/jnp.sum(W)
    opt=optax.adamw(3e-3,weight_decay=3e-2)
    def one(key):
        p=init(key); st=opt.init(p)
        def step(c,k):
            p,st,bp,bv=c; g=jax.grad(lambda q:nll(q,Zt,Yn,M*wtr[:,None],k)+.02*jnp.sum(q['mu']**2)+.01*jnp.sum(q['ls']**2))(p); u,st=opt.update(g,st,p); p=optax.apply_updates(p,u); v=nll(p,Zt,Yn,M*wva[:,None])
            b=v<bv; return (p,st,jax.tree.map(lambda x,y:jnp.where(b,x,y),p,bp),jnp.where(b,v,bv)),v
        (p,_,bp,bv),_=jax.lax.scan(step,(p,st,p,jnp.inf),jax.random.split(key,steps)); mu,ls=net(bp,Zs); return mu,jnp.exp(ls),3+jnp.exp(bp['nu'])
    mu,sg,nu=jax.jit(jax.vmap(one))(jax.random.split(jax.random.PRNGKey(0),seeds)); return np.array(mu)*V,np.array(sg)*V,np.array(nu)
def year(yr):
    import lightgbm as lgb
    te=np.where(da.year==yr)[0]; start=te[0]; out={}
    allk=np.arange(start); f=prep(allk); Z=f(Xa.values); Zs=Z[te]
    Mt=np.stack([(allk+H<start) for H in HZ],1)&np.isfinite(Ya[allk]); g=np.random.default_rng(yr); T=g.standard_t
    mu,sg,nu=fit_nn(Z[allk],np.nan_to_num(Ya[allk]),Mt,Zs)
    for k,H in enumerate(HZ):
        tr=allk[Mt[:,k]]; y=Ya[tr,k]; m={}; sdv=y.std()
        m['flat']=np.repeat(np.quantile(y-y.mean(),QS)[None],len(te),0)                                          # no change, one fixed width learned from training years
        mv=np.repeat(y.mean(),len(te)); m['trend']=m['flat']+mv[:,None]
        a=np.log(np.abs(y)+.25*sdv); mm,w=cvridge(Z[tr][:,vi],a,H); sc=np.exp(mm+Z[tr][:,vi]@w); e=np.quantile((y-0)/sc,QS); e=(e-e[::-1])/2; s_te=np.exp(mm+Zs[:,vi]@w); m['width']=e[None]*s_te[:,None]   # no change, width set by volatility, fear and news
        mm,w=cvridge(Z[tr],y,H); c=mm+Zs@w; m['linear']=c[:,None]+m['width']                                      # all inputs, linear centre
        q=np.stack([lgb.LGBMRegressor(objective='quantile',alpha=a_,n_estimators=120,learning_rate=.04,num_leaves=6,min_child_samples=60,subsample=.7,subsample_freq=1,colsample_bytree=.4,reg_lambda=5,verbose=-1,n_jobs=1,random_state=0).fit(Z[tr],y).predict(Zs) for a_ in QS],1); m['trees']=np.sort(q,1)
        S=np.concatenate([mu[j,:,k][:,None]+sg[j,:,k][:,None]*np.random.default_rng(j).standard_t(nu[j],(len(te),400)) for j in range(len(nu))],1); m['neural']=np.quantile(S,QS,axis=1).T
        m['blend']=(m['width']+m['linear']+m['trees']+m['neural'])/4
        for nme,qq in m.items(): out[(nme,H)]=(te,qq)
    return out
if __name__=='__main__':
    import pickle,multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4,mp_context=mp.get_context('spawn')) as ex: R=list(ex.map(year,range(first,2027)))
    pickle.dump(R,open(C+'/model_oos.pkl','wb')); print('saved',len(R))
