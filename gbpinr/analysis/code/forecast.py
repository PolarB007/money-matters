"""Compare ways of drawing the range of future pound-rupee rates. Every forecast uses only data up to its start week."""
from common import *
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.stats import t as tdist
HS=(4,13,26,52,104); NS=2000; HM=104
def garch_var(x,w,a,b,v0): return np.r_[v0,lfilter([1.],[1.,-b],w+a*x**2,zi=np.array([b*v0]))[0]]   # length n+1, last = next week's
def garch_fit(x,p0=None):
    x=x*100; V=x.var()
    def nll(p):
        a=1/(1+np.exp(-p[0]))*.4; pers=1/(1+np.exp(-p[1])); b=max(pers-a,0); nu=2.1+np.exp(p[2]); w=V*np.exp(p[3])*(1-min(a+b,.9999))
        h=garch_var(x,w,a,b,V)[:-1]; sc=np.sqrt(h*(nu-2)/nu); return -np.sum(tdist.logpdf(x/sc,nu)-np.log(sc))
    o=minimize(nll,p0 if p0 is not None else [-1.5,3,1.5,0],method='Nelder-Mead',options=dict(maxiter=1200,xatol=1e-3,fatol=1e-3)); p=o.x
    a=1/(1+np.exp(-p[0]))*.4; b=max(1/(1+np.exp(-p[1]))-a,0); return dict(p=p,a=a,b=b,nu=2.1+np.exp(p[2]),w=V*np.exp(p[3])*(1-min(a+b,.9999)),V=V)
def hmm_fit(x,it=80):
    x=x*100; m=np.zeros(2); sd=np.array([.7,1.8])*x.std(); P=np.array([[.97,.03],[.06,.94]]); pi=np.array([.7,.3]); n=len(x)
    for _ in range(it):
        L=np.exp(-.5*(x[:,None]/sd)**2)/sd; al=np.empty((n,2)); c=np.empty(n); al[0]=pi*L[0]; c[0]=al[0].sum(); al[0]/=c[0]
        for t in range(1,n): al[t]=(al[t-1]@P)*L[t]; c[t]=al[t].sum(); al[t]/=c[t]
        be=np.ones((n,2))
        for t in range(n-2,-1,-1): be[t]=P@(L[t+1]*be[t+1])/c[t+1]
        g=al*be; xi=(al[:-1,:,None]*P[None]*(L[1:]*be[1:])[:,None,:]/c[1:,None,None]).sum(0)
        P=xi/xi.sum(1,keepdims=True); sd=np.sqrt((g*x[:,None]**2).sum(0)/g.sum(0)); pi=g[0]
    return dict(P=P,sd=sd/100,last=al[-1])
class Models:
    """fit(i): use returns r[:i] (weeks 0..i). paths(i,n): dict of name -> (n,104) cumulative log changes of GBP/INR."""
    def __init__(self,seed=11): self.g=np.random.default_rng(seed); self.gp=[None]*3; self.fit_at=-99
    def fit(self,i):
        if i-self.fit_at<26: return
        self.G=[garch_fit(r[:i,k],self.gp[k]) for k in range(3)]; self.gp=[q['p'] for q in self.G]; self.fit_at=i; self.h=None
        self.HM=hmm_fit(r[:i,2]) 
    def paths(self,i,n=NS,H=HM):
        self.fit(i); g=self.g; R=r[:i]; x=R[:,2]; out={}; L=x.std()
        out['normal']=np.cumsum(g.normal(0,L,(n,H)),1)
        # first version of the page: 8-week blocks of moves scaled by recent volatility
        lam=.5**(1/26); v=np.sqrt(np.r_[x[:26].var(),lfilter([1-lam],[1,-lam],x**2,zi=[lam*x[:26].var()])[0]]); z=x[52:]/v[52:-1]; z=(z-z.mean())/z.std()
        nb=-(-H//8); ix=(g.integers(0,len(z)-7,(n,nb))[:,:,None]+np.arange(8)).reshape(n,-1)[:,:H]; k=.5**(np.arange(H)/52)
        out['block']=np.cumsum(z[ix]*np.sqrt(k*v[-1]**2+(1-k)*np.mean(x**2)),1)
        # past stretches of the rate itself, demeaned
        st=g.integers(0,i-H,n); q=(R[:,2]-R[:,2].mean())[st[:,None]+np.arange(H)]; out['history']=np.cumsum(q*np.sign(g.random((n,1))-.5),1)
        # GARCH(1,1) with fat tails on the pair
        G=self.G[2]; h=np.full(n,garch_var(x*100,G['w'],G['a'],G['b'],G['V'])[-1]); e=np.empty((n,H)); tt=g.standard_t(G['nu'],(n,H))*np.sqrt((G['nu']-2)/G['nu'])
        for t in range(H): e[:,t]=np.sqrt(h)*tt[:,t]; h=G['w']+G['a']*e[:,t]**2+G['b']*h
        out['garch']=np.cumsum(e,1)/100
        # two halves, each with its own GARCH, resampling the same past week for both so they keep moving together
        hv=[garch_var(R[:,k]*100,self.G[k]['w'],self.G[k]['a'],self.G[k]['b'],self.G[k]['V']) for k in (0,1)]
        Z=np.stack([100*R[:,k]/np.sqrt(hv[k][:-1]) for k in (0,1)],1)[52:]; Z=(Z-Z.mean(0))/Z.std(0); pk=g.integers(0,len(Z),(n,H)); hh=[np.full(n,hv[k][-1]) for k in (0,1)]; tot=np.zeros((n,H)); legs=np.zeros((n,H,2))
        for t in range(H):
            for k in (0,1): ee=np.sqrt(hh[k])*Z[pk[:,t],k]; legs[:,t,k]=ee/100; hh[k]=self.G[k]['w']+self.G[k]['a']*ee**2+self.G[k]['b']*hh[k]
        out['twoleg']=np.cumsum(legs.sum(2),1); self.legs=np.cumsum(legs,1)
        # calm and stormy regimes
        M=self.HM; al=np.array([.5,.5])
        for xx in x[-260:]: al=(al@M['P'])*np.exp(-.5*(xx/M['sd'])**2)/M['sd']; al/=al.sum()
        self.p_storm=(al@M['P'])[np.argmax(M['sd'])]; S=(g.random(n)<(al@M['P'])[1]).astype(int); e=np.empty((n,H)); U=g.random((n,H)); N=g.normal(size=(n,H))
        for t in range(H): e[:,t]=M['sd'][S]*N[:,t]; S=np.where(U[:,t]<M['P'][S,1],1,0)
        out['regime']=np.cumsum(e,1); return out
if __name__=='__main__':
    import pickle; from concurrent.futures import ProcessPoolExecutor
    i0=np.searchsorted(dts,pd.Timestamp('2000-01-05'))
    def job(arg):
        k,idx=arg; M=Models(seed=100+k); rec=[]
        for i in idx:
            o=M.paths(i); o['pool']=np.concatenate([o[m][:NS//5] for m in ('block','history','garch','twoleg','regime')]); trend=r[:i,2].mean()
            o['twoleg_trend']=o['twoleg']+trend*np.arange(1,HM+1)
            for H in HS:
                if i+H>=len(s): continue
                y=s[i+H,2]-s[i,2]
                for m,P in o.items():
                    x=P[:,H-1]; q=np.quantile(x,[.05,.1,.25,.75,.9,.95]); rec.append((i,H,m,y,100*crps(x,y),np.mean(x<=y),q[0]<=y<=q[5],q[1]<=y<=q[4],q[2]<=y<=q[3],q[4]-q[1]))
        return rec
    idx=np.arange(i0,len(s)-4,4); parts=[(k,a) for k,a in enumerate(np.array_split(idx,16))]
    import multiprocessing as mp
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex: R=sum(ex.map(job,parts),[])
    d=pd.DataFrame(R,columns='i H model y crps pit in90 in80 in50 width80'.split()); d['date']=dts[d.i]; d.to_pickle(C+'/fc_scores.pkl'); print(len(d))
