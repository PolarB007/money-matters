"""Neural methods in JAX: LSTM forecaster, reward agent (points), profit agent, and a transformer trained on 48 currency pairs."""
import numpy as np,jax,jax.numpy as jnp,optax
from tab import split,standard,CLIP
L=30                                                   # days the networks read
glorot=lambda k,a,b:jax.random.normal(k,(a,b))*jnp.sqrt(2./(a+b))
def init_body(k,c,s,h,ds=16): a,b,e,f=jax.random.split(k,4); return dict(Wx=glorot(a,c,4*h),Wh=glorot(b,h,4*h)*.5,b=jnp.zeros(4*h).at[h:2*h].set(1.),Ws=glorot(e,s,ds),bs=jnp.zeros(ds))
def body(p,x,s,key,drop):
    """x: batch x days x channels, s: slow inputs. Returns one summary vector per day."""
    if key is not None: k1,k2,k3=jax.random.split(key,3); x=x*jax.random.bernoulli(k1,1-drop,(x.shape[0],1,x.shape[2]))/(1-drop); s=s*jax.random.bernoulli(k2,1-drop,s.shape)/(1-drop)
    h=p['Wh'].shape[0]; B=x.shape[0]
    def step(c,xt):
        H,C=c; g=xt@p['Wx']+H@p['Wh']+p['b']; i,f,o,u=jnp.split(g,4,1); C=jax.nn.sigmoid(f)*C+jax.nn.sigmoid(i)*jnp.tanh(u); H=jax.nn.sigmoid(o)*jnp.tanh(C); return (H,C),None
    (H,_),_=jax.lax.scan(step,(jnp.zeros((B,h)),jnp.zeros((B,h))),x.transpose(1,0,2)); z=jnp.concatenate([H,jnp.tanh(s@p['Ws']+p['bs'])],1)
    if key is not None: z=z*jax.random.bernoulli(k3,1-drop,z.shape)/(1-drop)
    return z
def prep(d,yr):
    tr,te=split(d['days'],yr); X=standard(d['SEQ'].values,tr).astype(np.float32); S=standard(d['STA'].values,tr).astype(np.float32); Z=np.clip(d['Y'].values/d['SG'].values,-CLIP,CLIP).astype(np.float32); tr=tr[(tr>=L)&np.isfinite(Z[tr]).all(1)]; return tr,te,jnp.array(X),jnp.array(S),jnp.array(np.nan_to_num(Z))
WIN=jnp.arange(-L+1,1)
def tll(y,mu,ls,nu): e=(y-mu)*jnp.exp(-ls); g=jax.scipy.special.gammaln; return -(g((nu+1)/2)-g(nu/2)-.5*jnp.log(nu*jnp.pi)-ls-.5*(nu+1)*jnp.log1p(e**2/nu))
def fit(loss,init,tr,cfg,seeds,val):
    """AdamW on random batches, one network per seed; keeps the weights that did best on the last 15% of the training years."""
    cut=int(len(tr)*.85); a=jnp.array(tr[:cut-5]); v=jnp.array(tr[cut:]); opt=optax.chain(optax.clip_by_global_norm(1.),optax.adamw(cfg['lr'],weight_decay=cfg['wd'])); every=20
    def one(key):
        p=init(key); st=opt.init(p)
        def step(c,k): p,st=c; k1,k2=jax.random.split(k); ix=a[jax.random.randint(k1,(cfg['batch'],),0,len(a))]; g=jax.grad(loss)(p,ix,k2); u,st=opt.update(g,st,p); return (optax.apply_updates(p,u),st),None
        def block(c,ks): (p,st,bp,bv)=c; (p,st),_=jax.lax.scan(step,(p,st),ks); q=val(p,v); b=q<bv; return (p,st,jax.tree.map(lambda x,y:jnp.where(b,x,y),p,bp),jnp.where(b,q,bv)),q
        (p,st,bp,bv),q=jax.lax.scan(block,(p,st,p,jnp.inf),jax.random.split(jax.random.fold_in(key,1),cfg['steps']).reshape(-1,every,*jax.random.PRNGKey(0).shape)); return bp,q
    return jax.jit(jax.vmap(one))(jax.random.split(jax.random.PRNGKey(cfg.get('seed',0)),seeds))
from scipy import stats as _st
def lstm(d,yr,cfg,seeds=6):
    """Learns by likelihood: centre and width of a fat-tailed bell curve for the pair, the pound and the rupee."""
    tr,te,X,S,Z=prep(d,yr); h=cfg['hid']; dz=h+16; wt=jnp.array([1.,.5,.5])
    def init(k): a,b=jax.random.split(k); return dict(body=init_body(a,X.shape[1],S.shape[1],h),M=jnp.zeros((dz,3)),mb=jnp.zeros(3),W=jnp.zeros((dz,3)),wb=jnp.zeros(3)-.3,nu=jnp.array(1.))
    def out(p,ix,key): z=body(p['body'],X[ix[:,None]+WIN],S[ix],key,cfg['drop']); return z@p['M']+p['mb'],z@p['W']+p['wb'],2.5+jnp.exp(p['nu'])
    def nll(p,ix,key): mu,ls,nu=out(p,ix,key); return jnp.mean(tll(Z[ix],mu,ls,nu)*wt)
    P,q=fit(lambda p,ix,k:nll(p,ix,k)+cfg['shrink']*jnp.sum(p['M']**2),init,tr,cfg,seeds,lambda p,ix:nll(p,ix,None))
    mu,ls,nu=jax.jit(jax.vmap(lambda p:out(p,jnp.array(te),None)))(P); mu,ls,nu=map(np.asarray,(mu,ls,nu)); s=np.exp(ls[:,:,0])*_st.t.ppf(.75,nu)[:,None]; return te,mu[:,:,0].mean(0),np.sqrt(s**2+0*mu[:,:,0]**2).mean(0),dict(val=[float(np.min(x)) for x in q],first=[float(x[0]) for x in q])
ACT=jnp.array([-2.,-1.2,-.7,-.4,-.2,-.1,0.,.1,.2,.4,.7,1.2,2.]); SZ=jnp.array([.05,.15,.25,.35,.45,.55,.7,.9,1.15,1.5,2.,3.])
def reward(d,yr,cfg,seeds=6):
    """The reward agent. State: last 30 days and slow figures. Action 1: which move to announce. Action 2: how big a move to announce. Points: how much closer than 'no change' / than the usual size.
    Learning rule: policy gradient. The points every possible action would have earned are known the next day, so all actions are updated at once, weighted by how likely the agent was to choose them."""
    tr,te,X,S,Z=prep(d,yr); h=cfg['hid']; dz=h+16; U=float(np.median(np.abs(np.asarray(Z)[tr,0])))
    def init(k): a,b=jax.random.split(k); return dict(body=init_body(a,X.shape[1],S.shape[1],h),A=jnp.zeros((dz,len(ACT))),ab=jnp.zeros(len(ACT)),B=jnp.zeros((dz,len(SZ))),bb=jnp.zeros(len(SZ)))
    def pol(p,ix,key): z=body(p['body'],X[ix[:,None]+WIN],S[ix],key,cfg['drop']); return jax.nn.log_softmax(z@p['A']+p['ab']),jax.nn.log_softmax(z@p['B']+p['bb'])
    def pts(ix): y=Z[ix,0][:,None]; return jnp.abs(y)-jnp.abs(y-ACT),jnp.abs(jnp.abs(y)-U)-jnp.abs(jnp.abs(y)-SZ)
    def loss(p,ix,key,ent): a,b=pol(p,ix,key); r1,r2=pts(ix); pa,pb=jnp.exp(a),jnp.exp(b); return -jnp.mean((pa*r1).sum(1)+(pb*r2).sum(1))+ent*jnp.mean((pa*a).sum(1)+(pb*b).sum(1))
    P,q=fit(lambda p,ix,k:loss(p,ix,k,cfg['ent']),init,tr,cfg,seeds,lambda p,ix:loss(p,ix,None,0.))
    opt=optax.chain(optax.clip_by_global_norm(1.),optax.adam(cfg['lr']*.3)); T=jnp.array(te); pool=cfg.get('recent',750)
    def live(p,key):
        """Goes through the test year one day at a time: collect yesterday's points, learn, then announce today's answer."""
        st=opt.init(p)
        def day(c,tk): p,st=c; t,k=tk; k1,k2=jax.random.split(k); ix=jnp.r_[t-1,t-1-jax.random.randint(k1,(63,),0,pool)]; g=jax.grad(loss)(p,ix,k2,cfg['ent']); u,st=opt.update(g,st,p); p=jax.tree.map(lambda a,b:a+cfg['online']*b,p,u); a,b=pol(p,t[None],None); return (p,st),(jnp.exp(a[0]),jnp.exp(b[0]))
        return jax.lax.scan(day,(p,st),(T,jax.random.split(key,len(te))))[1]
    pa,pb=jax.jit(jax.vmap(live))(P,jax.random.split(jax.random.PRNGKey(9),seeds)); pa=np.asarray(pa).mean(0); pb=np.asarray(pb).mean(0); A_=np.asarray(ACT); B_=np.asarray(SZ)
    med=lambda p,g:np.array([np.interp(.5,np.cumsum(x)-x/2,g) for x in p])
    return te,med(pa,A_),med(pb,B_),dict(lean=(pa@A_).tolist(),picks=A_[pa.argmax(1)].tolist(),val=[float(np.min(x)) for x in q])
def profit(d,yr,cfg,seeds=6):
    """The profit agent. Holds a position between -1 (long rupee) and +1 (long pound), sized so that every day carries the same usual risk. Reward: position x move x size, minus cost of changing position, minus a charge for risk."""
    tr,te,X,S,Z=prep(d,yr); h=cfg['hid']; dz=h+16; sg=d['SG'].pair.values; bar=np.nanmedian(sg[tr]); lev=jnp.array(np.nan_to_num(np.clip(bar/sg,.3,2.),nan=1.),jnp.float32); g_=np.nan_to_num(d['gap']); y=jnp.array(np.nan_to_num(d['Y'].pair.values-g_),jnp.float32); SEG=60; cost=cfg['cost']; bar=float(bar)
    def init(k): a,b=jax.random.split(k); return dict(body=init_body(a,X.shape[1],S.shape[1],h),w=jnp.zeros(dz),b=jnp.array(0.),keep=jnp.array(1.))
    def roll(p,ix,key,p0):
        z=body(p['body'],X[ix[:,None]+WIN],S[ix],key,cfg['drop']); m=z@p['w']+p['b']
        def st(pos,i): new=jnp.tanh(m[i]+p['keep']*pos); hold=new*lev[ix[i]]; old=pos*lev[ix[i]-1]; r=(hold*y[ix[i]]-cost*jnp.abs(hold-old))/bar; return new,(new,r)
        last,(pos,r)=jax.lax.scan(st,p0,jnp.arange(len(ix))); return pos,r
    segs=lambda ix0:ix0[:,None]+jnp.arange(SEG)
    def obj(p,starts,key):
        ks=None if key is None else jax.random.split(key,len(starts)); f=lambda s,k:roll(p,s,k,jnp.array(0.))[1]; r=jax.vmap(f)(segs(starts),ks) if ks is not None else jax.vmap(lambda s:roll(p,s,None,jnp.array(0.))[1])(segs(starts)); r=r[:,3:]; return -(r.mean()-cfg['risk']*r.var())
    cut=int(len(tr)*.85); a0,a1=int(tr[0])+1,int(tr[cut])-SEG-5; v=jnp.arange(int(tr[cut]),int(tr[-1])-SEG,SEG//2); trs=np.arange(a0,a1)
    opt=optax.chain(optax.clip_by_global_norm(1.),optax.adamw(cfg['lr'],weight_decay=cfg['wd']))
    def one(key):
        p=init(key); s=opt.init(p)
        def step(c,k): p,s=c; k1,k2=jax.random.split(k); g=jax.grad(obj)(p,jax.random.randint(k1,(cfg['batch'],),a0,a1),k2); u,s=opt.update(g,s,p); return (optax.apply_updates(p,u),s),None
        def block(c,ks): p,s,bp,bv=c; (p,s),_=jax.lax.scan(step,(p,s),ks); q=obj(p,v,None); b=q<bv; return (p,s,jax.tree.map(lambda x,y:jnp.where(b,x,y),p,bp),jnp.where(b,q,bv)),q
        (p,s,bp,bv),q=jax.lax.scan(block,(p,s,p,jnp.inf),jax.random.split(jax.random.fold_in(key,1),cfg['steps']).reshape(-1,20,2)); return bp,q
    P,q=jax.jit(jax.vmap(one))(jax.random.split(jax.random.PRNGKey(0),seeds)); pos,_=jax.jit(jax.vmap(lambda p:roll(p,jnp.array(te),None,jnp.array(0.))))(P); pos=np.asarray(pos).mean(0); return te,pos,np.full(len(te),np.nan),dict(lev=np.asarray(lev)[te].tolist(),val=[float(np.min(x)) for x in q])
# ---------------- transformer on 48 pairs ----------------
def pooled_inputs(d):
    import pandas as pd; from panel import PAIRS
    V=d['V']; CH=d['CH']; G=CH[['dollar, all','asia','other emerging','VIX','US shares','gold','oil','US 2y','US 10y']].values; X=[];Y=[];lab=[]
    sc=lambda x:(x/(x.rolling(252,min_periods=60).std()+1e-9)).clip(-6,6)
    for a,b in PAIRS:
        x=V[b]-V[a]; r=x.diff(); s=np.sqrt(.75*(r**2).ewm(halflife=20,min_periods=60).mean()+.25*(r**2).rolling(252,min_periods=100).mean()).clip(lower=.03 if a!='THB' else .05); s5=np.sqrt((r**2).rolling(5).mean()); f=np.stack([(r/s.shift(1)).clip(-6,6),sc(-V[a].diff()),sc(-V[b].diff()) if b!='USD' else 0*r,np.log((s5+.02)/s),np.log(s)],1)
        if (a,b)==('GBP','INR'): s=d['SG'].pair
        X.append(np.concatenate([f,G],1)); Y.append((r.shift(-1)/s).clip(-CLIP,CLIP).values); lab.append(f'{a}/{b}')
    return np.stack(X).astype(np.float32),np.stack(Y).astype(np.float32),lab
def transformer(d,yr,cfg,seeds=3):
    L=cfg['look']; WIN=jnp.arange(-L+1,1)
    Xa,Ya,lab=d['pool']; tr,te=split(d['days'],yr); tr=tr[tr>=300]; m=np.nanmean(Xa[:,tr],(0,1)); s=np.nanstd(Xa[:,tr],(0,1))+1e-6; X=jnp.array(np.nan_to_num(np.clip((Xa-m)/s,-5,5))); ok=np.isfinite(Ya)&np.isfinite(Xa[:,:,0]); Y=jnp.array(np.nan_to_num(Ya)); D=cfg['dim']; c=X.shape[2]; k0=lab.index('GBP/INR')
    cut=tr[int(len(tr)*.85)]; I,J=np.where(ok); g=(J>=300)&(J<=tr[-1]); I,J=I[g],J[g]; A=jnp.array(np.stack([I[J<cut-5],J[J<cut-5]],1)); vv=np.stack([I[J>=cut],J[J>=cut]],1); vv=jnp.array(vv[np.random.default_rng(0).permutation(len(vv))[:4000]])
    def init(k):
        ks=jax.random.split(k,12); p=dict(E=glorot(ks[0],c,D),pos=.02*jax.random.normal(ks[1],(L,D)),M=jnp.zeros(D),mb=jnp.array(0.),W=jnp.zeros(D),wb=jnp.array(-.3),nu=jnp.array(1.),bl=[])
        for j in range(2): q=ks[2+4*j:6+4*j]; p['bl'].append(dict(Q=glorot(q[0],D,3*D),O=glorot(q[1],D,D),F1=glorot(q[2],D,2*D),F2=glorot(q[3],2*D,D),n1=jnp.ones(D),n2=jnp.ones(D)))
        return p
    ln=lambda x,g:g*(x-x.mean(-1,keepdims=True))/(x.std(-1,keepdims=True)+1e-5)
    def net(p,ix,key):
        x=X[ix[:,0][:,None],ix[:,1][:,None]+WIN]; dr=cfg['drop']
        if key is not None: ks=jax.random.split(key,4); x=x*jax.random.bernoulli(ks[0],1-dr,(x.shape[0],1,c))/(1-dr)
        x=x@p['E']+p['pos']; H=4
        for j,b in enumerate(p['bl']):
            z=ln(x,b['n1']); q,k,v=[t.reshape(t.shape[0],L,H,D//H).transpose(0,2,1,3) for t in jnp.split(z@b['Q'],3,-1)]; a=jax.nn.softmax(q@k.transpose(0,1,3,2)/jnp.sqrt(D/H),-1); u=(a@v).transpose(0,2,1,3).reshape(x.shape)@b['O']
            if key is not None: u=u*jax.random.bernoulli(ks[1+j],1-dr,u.shape)/(1-dr)
            x=x+u; x=x+jax.nn.gelu(ln(x,b['n2'])@b['F1'])@b['F2']
        z=x[:,-1]; return z@p['M']+p['mb'],z@p['W']+p['wb'],2.5+jnp.exp(p['nu'])
    def nll(p,ix,key): mu,ls,nu=net(p,ix,key); return jnp.mean(tll(Y[ix[:,0],ix[:,1]],mu,ls,nu))
    opt=optax.chain(optax.clip_by_global_norm(1.),optax.adamw(optax.cosine_decay_schedule(cfg['lr'],cfg['steps']),weight_decay=cfg['wd']))
    def one(key):
        p=init(key); s=opt.init(p)
        def step(c_,k): p,s=c_; k1,k2=jax.random.split(k); ix=A[jax.random.randint(k1,(cfg['batch'],),0,len(A))]; g=jax.grad(lambda p:nll(p,ix,k2)+cfg['shrink']*jnp.sum(p['M']**2))(p); u,s=opt.update(g,s,p); return (optax.apply_updates(p,u),s),None
        def block(c_,ks): p,s,bp,bv=c_; (p,s),_=jax.lax.scan(step,(p,s),ks); q=nll(p,vv,None); b=q<bv; return (p,s,jax.tree.map(lambda x,y:jnp.where(b,x,y),p,bp),jnp.where(b,q,bv)),q
        (p,s,bp,bv),q=jax.lax.scan(block,(p,s,p,jnp.inf),jax.random.split(jax.random.fold_in(key,1),cfg['steps']).reshape(-1,50,2)); return bp,q
    P,q=jax.jit(jax.vmap(one))(jax.random.split(jax.random.PRNGKey(0),seeds)); ix=jnp.array(np.stack([np.full(len(te),k0),te],1)); f=jax.jit(jax.vmap(lambda p,ix:net(p,ix,None),in_axes=(0,None)))
    mu,ls,nu=map(np.asarray,f(P,ix)); trk=tr[-1000:]; mt,lt,nt=map(np.asarray,f(P,jnp.array(np.stack([np.full(len(trk),k0),trk],1)))); sz=lambda l,v:(np.exp(l)*_st.t.ppf(.75,v)[:,None]).mean(0); y=np.abs(np.nan_to_num(Ya[k0,trk])); k=np.median(y/sz(lt,nt))
    return te,mu.mean(0),k*sz(ls,nu),dict(val=[float(np.min(x)) for x in q],first=[float(x[0]) for x in q])
