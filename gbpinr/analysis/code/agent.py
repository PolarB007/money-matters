"""The agent: decides each week how much of the pounds needed for one bill, 52 weeks away, to buy now. Trained only inside simulated markets built from earlier years,
then run once through the real weeks of the next year. Cost of buying at week t = rate at t / rate at start, less the extra interest the rupees earned by waiting (policy rates)."""
import os
os.environ.setdefault('XLA_FLAGS','--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1')
from env import *
import pickle,sys
T=52; LAMS=(0.,.05,.2)      # dislike of uncertainty: the agent minimises average cost + LAM/2 x variance (both in % of the bill). 0.05 = would pay about 2% to avoid a typical year's 9% swing, 0.2 = about 8%.
# (A first version penalised only the worst tenth; that penalty grows in step with the amount left, so the answer was always all now or all later.)
def episodes(m,N,g,B=None,**k):
    """N starts from real past weeks, plus N more starting 52 weeks into each simulated history, where the agent faces states that never happened."""
    i0=g.integers(START,m.cut+1,N); P,G,XF,J=m.run(i0,2*T,g,B=B,**k); o=[]
    for a in (0,T): p=P[:,a:a+T+1]; q=G[:,a:a+T+1]; o.append(pack(p,q,XF[:,a:a+T+1]))
    return tuple(np.concatenate(z) for z in zip(*o))
def pack(p,q,X_):
    """Cost of converting at each week, and what the agent may look at (market features + price since start)."""
    cg=np.concatenate([np.zeros((len(p),1)),np.cumsum(q[:,:-1],1)/5200],1); c=np.exp(p-p[:,:1]-cg); av=np.cumsum(p,1)/np.arange(1,T+2)
    f=np.concatenate([X_,((p-p[:,:1])/.09)[...,None],((p-av)/.05)[...,None]],-1); return c.astype(np.float32),f.astype(np.float32)
NIN=NF+2
def real(te):
    """Real starts at week positions te; features are filled in per market (the mood filter differs by market)."""
    ix=te[:,None]+np.arange(T+1); return lp[ix],gapw[ix],ix
import jax,jax.numpy as jnp,optax
def init(k,h=16): a,b,c=jax.random.split(k,3); return dict(a=jax.random.normal(a,(NIN+2,h))*.5/np.sqrt(NIN+2),ab=jnp.zeros(h),b=jax.random.normal(b,(h,h))/np.sqrt(h),bb=jnp.zeros(h),c=jnp.zeros(h),cb=jnp.array(0.))
sq=lambda x:x/(1+jnp.abs(x))
def act(p,F,mask):
    """Shares bought in weeks 0..52; a zero network means equal weekly instalments."""
    F=jnp.moveaxis(F,1,0)*mask
    def step(rem,x):
        f,t=x; n=T+1-t; z=jnp.concatenate([f,jnp.full((f.shape[0],1),2*t/T-1),(2*rem-1)[:,None]],1); h=sq(z@p['a']+p['ab']); h=sq(h@p['b']+p['bb']); u=jax.nn.sigmoid(-jnp.log(jnp.maximum(n-1,1e-6))+jnp.clip(h@p['c']+p['cb'],-8,8)*2)
        a=jnp.where(n==1,rem,rem*u); return rem-a,a
    _,A=jax.lax.scan(step,jnp.ones(F.shape[1]),(F,jnp.arange(T+1.))); return A.T
def score(c,lam): x=100*(c-1); return x.mean()+lam/2*x.var()
def train(C_,F_,steps=600,batch=1024,seeds=2,lams=LAMS,seed0=0,lr=6e-3):
    """Trains seeds x risk levels x {sees the market, sees only the calendar} together, by following the exact slope of the cost with respect to every decision."""
    C_=jnp.array(C_); F_=jnp.array(F_); masks=jnp.array([[1.]*NIN,[0.]*NIN]); grid=[(l,mk,sd) for l in range(len(lams)) for mk in (0,1) for sd in range(seeds)]
    L=jnp.array([lams[g[0]] for g in grid]); Mk=jnp.array([g[1] for g in grid]); K=jnp.stack([jax.random.PRNGKey(seed0+g[2]) for g in grid]); opt=optax.chain(optax.clip_by_global_norm(1.),optax.adam(optax.cosine_decay_schedule(lr,steps)))
    ks=jax.random.split(jax.random.PRNGKey(seed0+99),steps); p0=jax.vmap(init)(K); st0=jax.vmap(opt.init)(p0)
    def one(p,st,lam,mk,F,c):
        v,g=jax.value_and_grad(lambda q:score((act(q,F,masks[mk])*c).sum(1),lam))(p); u,st=opt.update(g,st,p); return optax.apply_updates(p,u),st,v
    @jax.jit
    def step(c,k):
        i=jax.random.randint(k,(batch,),0,C_.shape[0]); p,st,v=jax.vmap(one,(0,0,0,0,None,None))(c[0],c[1],L,Mk,F_[i],C_[i]); return (p,st),v
    s_=(p0,st0); vs=[]
    for k in ks: s_,v=step(s_,k); vs.append(v)
    return grid,s_[0],np.array(jnp.stack(vs)).T
def policy(grid,P,l,mk,F):
    """Average of the seeds' weekly purchases."""
    j=[i for i,g in enumerate(grid) if g[0]==l and g[1]==mk]; mask=jnp.array([[1.]*NIN,[0.]*NIN][mk]); return np.mean([np.array(act(jax.tree.map(lambda x:x[i],P),jnp.array(F),mask)) for i in j],0)
def rules(c,p):
    """Simple rules a person could follow, as weekly shares."""
    n=len(c); W=T+1; o={}; e=np.eye(W); o['all on day one']=np.repeat(e[:1],n,0); o['equal weekly instalments']=np.full((n,W),1/W); mo=np.zeros(W); mo[0:49:4]=1/13; o['equal four-weekly instalments']=np.repeat(mo[None],n,0); o['wait to the end']=np.repeat(e[-1:],n,0)
    o['half now, half spread']=.5*o['all on day one']+.5*o['equal weekly instalments']; q=np.zeros(W); q[0:13]=1/13; o['spread over first 3 months']=np.repeat(q[None],n,0)
    dip=np.zeros((n,W)); rem=np.ones(n); st=np.zeros((n,W)); rs=np.ones(n)
    for t in range(W):
        left=W-t; a=np.where(p[:,t]<p[:,:t+1].mean(1)-1e-12,2.,.5)/left; a=np.minimum(a,1)*rem if t<W-1 else rem; dip[:,t]=a; rem=rem-a
        b=rs if t==W-1 else rs*(p[:,t]>p[:,0]+np.log(1.03)); st[:,t]=b; rs=rs-b
    o['buy more on dips']=dip; o['wait, but buy if it rises 3%']=st; return o
def year(yr):
    os.environ['XLA_FLAGS']='--xla_cpu_multi_thread_eigen=false'; m=Market(cutoff(yr)); g=np.random.default_rng(yr); C_,F_=episodes(m,12000,g); grid,P,v=train(C_,F_)
    Ce,Fe=episodes(m,6000,np.random.default_rng(yr+5000)); out={'yr':yr,'grid':grid,'P':jax.tree.map(np.array,P),'v':v[:,::20],'sim':{},'real':{}}
    te=np.where((dts.year==yr)&(np.arange(len(dts))+T<len(dts)))[0]
    if len(te): p,q,ix=real(te); c,F=pack(p,q,m.X[ix]); out['te']=te; out['c']=c; ru=rules(c,p); out['real'].update({k:(a*c).sum(1) for k,a in ru.items()})
    pe=None
    for l,lam in enumerate(LAMS):
        for mk,n in enumerate(('agent','calendar')):
            a=policy(grid,P,l,mk,Fe); x=(a*Ce).sum(1); out['sim'][(n,lam)]=(100*(x.mean()-1),100*(np.sort(x)[-len(x)//10:].mean()-1),a.mean(0))
            if len(te): a=policy(grid,P,l,mk,F); out['real'][(n,lam)]=(a*c).sum(1); out[('acts',n,lam)]=a.astype(np.float32)
    x=Ce; out['sim']['all on day one']=(0,0,None); w=x[:,-1]; out['sim']['wait to the end']=(100*(w.mean()-1),100*(np.sort(w)[-len(w)//10:].mean()-1),None); w=x.mean(1); out['sim']['equal weekly instalments']=(100*(w.mean()-1),100*(np.sort(w)[-len(w)//10:].mean()-1),None)
    print(yr,'theta %.2f'%m.beta[0],{k:tuple(round(z,2) for z in v[:2]) for k,v in out['sim'].items()},flush=True); return out
if __name__=='__main__':
    import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
    ys=[int(a) for a in sys.argv[1:]] or list(range(2012,2028)); D=C+'/agent'; os.makedirs(D,exist_ok=True); ys=[y for y in ys if not os.path.exists(f'{D}/{y}.pkl')]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('spawn')) as ex:
        for o in ex.map(year,ys): pickle.dump(o,open(f"{D}/{o['yr']}.pkl",'wb'))
    print('done')
