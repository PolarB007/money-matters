"""The simulated pound-rupee market. Each simulated week replays the shocks of a real past week (pound move, rupee move, interest-rate changes and any event attached to it),
drawn from weeks in the same mood (calm or stormy). Drift and patterns are not fixed: every simulated history draws its own from what the data up to the cut-off date can support.
Everything is estimated only from weeks between January 2006 and the cut-off, so a market built for 2015 knows nothing after 2014."""
from features import *
from scipy.special import logsumexp
START=np.where(dts>=pd.Timestamp('2006-01-04'))[0][0]
GRP={'Britain':['uk_politics','uk_policy_rate'],'India':['india_politics','india_policy_rate','rbi_fx_action'],'World':['geopolitical_oil','financial_stress','trade_tariffs','pandemic','us_policy_rate']}
def flags():
    """Weeks (ending on that Wednesday) holding an event. Rate changes come from the full policy record, other events from the timeline."""
    J=np.zeros((len(dts),3))
    for k,(g,cs) in enumerate(GRP.items()):
        t=E.loc[E.category.isin([c for c in cs if 'policy_rate' not in c]),'when'].values; i=np.searchsorted(dts.values,t); J[i[i<len(dts)],k]=1
    for k,x in ((0,i_uk),(1,i_in),(2,i_us)): J[1:,k]=np.maximum(J[1:,k],np.abs(np.diff(x))>1e-9)
    return J
EVF=flags(); DEC=.5**(1/4)
def decay(J):
    A=np.zeros_like(J); a=np.zeros(J.shape[1])
    for t in range(len(J)): a=a*DEC+J[t]; A[t]=a
    return A
EVD=decay(EVF); lp=s[:,2]; lu=s[:,1]; gapw=(i_in-i_uk)
NAMES=['pair 1m','pair 3m','pair 12m','rupee 3m','distance from 3-year average','interest gap','storminess','news Britain','news India','news world']; NF=len(NAMES)
SCL=np.array([.026,.047,.09,.035,.09,2.,.5,1.,1.,1.]); CEN=np.array([0,0,0,0,0,4.,.5,.5,.5,.5])
class HMM:
    """Two moods with their own size and linkage of pound and rupee moves, fitted by expectation-maximisation."""
    def __init__(h,y,it=200):
        n=len(y); v=np.abs(y).sum(1); p=np.c_[v<np.quantile(v,.7),v>=np.quantile(v,.7)].astype(float)*.8+.1; h.A=np.array([[.97,.03],[.08,.92]]); h.p0=np.array([.7,.3]); S0=np.cov(y.T)
        for _ in range(it):
            h.S=np.stack([((p[:,k,None]*y).T@y+5*S0)/(p[:,k].sum()+5) for k in (0,1)])
            f=np.zeros((n,2)); B=h.dens(y); a=h.p0
            for t in range(n): q=(a if t==0 else f[t-1]@h.A)*B[t]; f[t]=q/q.sum()
            b=f.copy(); X_=np.zeros((2,2))
            for t in range(n-2,-1,-1): pr=f[t]@h.A; J=f[t][:,None]*h.A*(b[t+1]/pr)[None]; X_+=J; b[t]=J.sum(1)
            p=b; h.A=(X_+np.array([[19,1],[1,9]]))/(X_+np.array([[19,1],[1,9]])).sum(1,keepdims=True); h.p0=b[0]
        if np.trace(h.S[0])>np.trace(h.S[1]): h.S=h.S[::-1]; h.A=h.A[::-1,::-1]; p=p[:,::-1]
        h.sm=p
    def dens(h,y):
        o=[]
        for k in (0,1): P=np.linalg.inv(h.S[k]); o.append(np.exp(-.5*np.einsum('...i,ij,...j',y,P,y))/np.sqrt(np.linalg.det(h.S[k])))
        return np.stack(o,-1)+1e-300
    def filt(h,y):
        f=np.zeros((len(y),2)); a=np.array([.7,.3]); B=h.dens(y)
        for t in range(len(y)): q=a*B[t]; f[t]=q/q.sum(); a=f[t]@h.A
        return f
def feats(lp_t,lu_t,gap,storm,ev):
    """Features from histories: lp_t(k), lu_t(k) give the log rate k weeks ago; mean over 156 weeks passed in as lp_t('m')."""
    x=np.stack([lp_t(0)-lp_t(4),lp_t(0)-lp_t(13),lp_t(0)-lp_t(52),lu_t(0)-lu_t(13),lp_t(0)-lp_t('m'),gap,storm],-1); x=np.concatenate([x,ev],-1); return np.clip((x-CEN)/SCL,-3,3)
class Market:
    def __init__(m,cut,TAU=(1e-6,2e-4,4e-4,8e-4,1.6e-3)):
        """cut: position of the last week the builder may see."""
        m.cut=cut; a=START; leg=r[a:cut,:2]; m.mu_leg=leg.mean(0); m.h=HMM(leg-m.mu_leg); m.F=np.full((len(dts),2),np.nan); m.F[a:]=np.r_[[m.h.p0],m.h.filt(r[a:,:2]-m.mu_leg)]
        m.X=feats(lambda k:(pd.Series(lp).rolling(156).mean().values if k=='m' else np.r_[np.full(k,np.nan),lp[:len(lp)-k]]),lambda k:np.r_[np.full(k,np.nan),lu[:len(lu)-k]],gapw,m.F[:,1],EVD)
        Z=np.c_[gapw/5200,m.X][a:cut]; y=r[a:cut,2]; Pn=m.F[a:cut]@m.h.A; vk=np.array([np.ones(2)@S@np.ones(2) for S in m.h.S]); w=1/(Pn@vk)
        m.post=[]; le=[]
        for t in TAU:
            V0=np.diag(np.r_[.25,np.full(NF,t**2)]); m0=np.r_[.5,np.zeros(NF)]; e=y-Z@m0; Pi=np.linalg.inv(V0); K=Pi+(Z*w[:,None]).T@Z; Vn=np.linalg.inv(K); mn=Vn@((Z*w[:,None]).T@e)
            le.append(-.5*(np.linalg.slogdet(K)[1]-np.linalg.slogdet(Pi)[1])+.5*mn@K@mn); m.post.append((m0+mn,np.linalg.cholesky(Vn+1e-18*np.eye(NF+1))))
        le=np.array(le); m.tw=np.exp(le-logsumexp(le)); m.TAU=TAU; m.beta=sum(w_*p[0] for w_,p in zip(m.tw,m.post))
        m.fit=Z@m.beta; res=leg-m.mu_leg; m.e=res-res.mean(0); m.di=np.c_[np.diff(i_in)[a:cut],np.diff(i_uk)[a:cut]]; m.di=m.di-m.di.mean(0); m.J=EVF[a+1:cut+1]; m.sp=m.h.sm; m.lr=(i_in[a:cut+1].mean(),i_uk[a:cut+1].mean())
        m.cp=np.cumsum(m.sp/m.sp.sum(0),0)
    def draw(m,N,g):
        k=g.choice(len(m.TAU),N,p=m.tw); B=np.stack([m.post[j][0] for j in range(len(m.TAU))])[k]; L=np.stack([m.post[j][1] for j in range(len(m.TAU))])[k]; return B+np.einsum('nij,nj->ni',L,g.normal(size=(N,NF+1)))
    def run(m,i0,T,g,B=None,jump=True,volu=.15,want=False):
        """Simulate T weeks from the real state at week positions i0 (one path each). Returns log pair paths, interest gaps, features the agent may see, and event flags."""
        N=len(i0); B=m.draw(N,g) if B is None else B; H=156; P=np.empty((N,H+T+1),np.float32); U=np.empty((N,H+T+1),np.float32)
        ix=i0[:,None]+np.arange(-H,1); P[:,:H+1]=lp[ix]; U[:,:H+1]=lu[ix]; f=m.F[i0].copy(); ev=EVD[i0].copy(); ii=i_in[i0].copy(); iu=i_uk[i0].copy(); z=(g.random(N)<f[:,1]).astype(int); vol=np.exp(volu*g.normal(size=N))
        G=np.empty((N,T+1),np.float32); XF=np.empty((N,T+1,NF),np.float32); J=np.zeros((N,T,3),bool); G[:,0]=ii-iu; RI=np.empty((N,T+1),np.float32); RI[:,0]=ii; Sm=P[:,1:H+1].sum(1).astype(float); Cp=m.cp
        for t in range(T+1):
            c=H+t; x=feats(lambda k:Sm/H if k=='m' else P[:,c-k],lambda k:U[:,c-k],G[:,t],f[:,1],ev); XF[:,t]=x
            if t==T: break
            z=np.where(g.random(N)<m.h.A[z,1],1,0); u=g.random(N); j=np.where(z==0,np.searchsorted(Cp[:,0],u),np.searchsorted(Cp[:,1],u)).clip(0,len(Cp)-1)
            e=m.e[j]*(vol*np.exp(.15*g.normal(size=N)-.011))[:,None]
            if jump: q=g.random(N)<1/520; e=e+q[:,None]*g.normal(size=(N,2))*np.array([.04,.02])     # a shock of a kind not seen before, about once in ten years (my assumption)
            mean=B[:,0]*G[:,t]/5200+(B[:,1:]*x).sum(1); dp=mean+e.sum(1); du=.5*mean+e[:,1]
            P[:,c+1]=P[:,c]+dp; U[:,c+1]=U[:,c]+du; Sm+=P[:,c+1]-P[:,c+1-H]
            ii=np.maximum(ii+m.di[j,0]-.004*(ii-m.lr[0]),2.); iu=np.maximum(iu+m.di[j,1]-.004*(iu-m.lr[1]),.1); G[:,t+1]=ii-iu; RI[:,t+1]=ii; J[:,t]=m.J[j]; ev=ev*DEC+m.J[j]
            q_=(f@m.h.A)*m.h.dens(np.c_[e[:,0],e[:,1]]); f=q_/q_.sum(1,keepdims=True)
        m.last=(U[:,H:],RI); return P[:,H:],G,XF,J
def cutoff(yr): return np.where(dts<pd.Timestamp(yr,1,1))[0][-1]

def set_world(pair,rupee,ri,gap,J):
    """Replace the real record from 2006 on with a made-up one, so the whole pipeline (market building, training, testing) can be run on a history whose hidden pattern is known."""
    G_=globals(); n=len(pair); G_['lp']=np.r_[lp[:START],pair]; G_['lu']=np.r_[lu[:START],rupee]; G_['r']=np.c_[np.diff(G_['lp']-G_['lu']),np.diff(G_['lu']),np.diff(G_['lp'])]
    G_['i_in']=np.r_[i_in[:START],ri]; G_['gapw']=np.r_[gapw[:START],gap]; G_['i_uk']=G_['i_in']-G_['gapw']; G_['EVF']=np.r_[EVF[:START+1],J]; G_['EVD']=decay(G_['EVF'])
