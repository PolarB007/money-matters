"""Could the agent find a pattern if there were one? Two checks.
1. 'known': the agent trains in a market where a pattern of chosen strength is certain, then plays fresh histories. Shows the learning works and what a pattern is worth.
2. 'hidden': a made-up 21-year history contains the pattern but nobody says so. The full pipeline builds its market from the past, trains and plays the later years, exactly as with the real record."""
import env as E_, sys, os, pickle
from env import *
KEY=NAMES.index('pair 3m')+1
def with_pattern(m,strength,N,g):
    """Everything as estimated except: no other patterns, and last 3 months' move carries on. strength = share of 13-week moves explained (R2), set by trial below."""
    B=np.zeros((N,NF+1)); B[:,0]=.45; B[:,KEY]=strength; return B
def r2_13(m,b,g):
    i0=g.integers(START,m.cut+1,3000); P,G,XF,J=m.run(i0,156,g,B=with_pattern(m,b,3000,g)); x=XF[:,26:144:13,KEY-1].ravel(); y=(P[:,39:157:13]-P[:,26:144:13]).ravel(); return np.corrcoef(x,y)[0,1]**2
def known(b):
    import agent as A; m=Market(cutoff(2027)); g=np.random.default_rng(5); r2=r2_13(m,b,g); N=8000; C_,F_=A.episodes(m,N,g,B=with_pattern(m,b,N,g)); grid,P,v=A.train(C_,F_,steps=500,seeds=1,lams=(0.,.05)); Ce,Fe=A.episodes(m,6000,np.random.default_rng(77),B=with_pattern(m,b,6000,g)); o=dict(kind='known',b=b,r2=100*r2)
    for l,lam in enumerate((0.,.05)):
        x=[(A.policy(grid,P,l,k,Fe)*Ce).sum(1) for k in (0,1)]; w=[100*(np.sort(z)[-len(z)//10:].mean()-1) for z in x]; o.update({f'agent{lam}':100*(x[0].mean()-1),f'calendar{lam}':100*(x[1].mean()-1),f'worst_agent{lam}':w[0],f'worst_calendar{lam}':w[1]})
    print(o,flush=True); return o
def hidden(a):
    b,rep=a; import agent as A; m=Market(cutoff(2027)); g=np.random.default_rng(100+rep); n=len(dts)-1-START; P,G,XF,J=m.run(np.array([START]),n,g,B=with_pattern(m,b,1,g)); U,RI=m.last; set_world(P[0].astype(float),U[0].astype(float),RI[0].astype(float),G[0].astype(float),J[0].astype(float))
    for k in ('lp','lu','r','i_in','i_uk','gapw','EVF','EVD'): setattr(A,k,getattr(E_,k))          # hand the made-up record to the agent code too
    d=[];w=[];tw=[];own=[]
    for y0,y1 in ((2012,2016),(2017,2021),(2022,2025)):
        mk=E_.Market(cutoff(y0)); g2=np.random.default_rng(rep*7+y0); C_,F_=A.episodes(mk,6000,g2); grid,Pp,v=A.train(C_,F_,steps=350,seeds=1,lams=(0.,.05)); te=np.where((dts.year>=y0)&(dts.year<=y1)&(np.arange(len(dts))+52<len(dts)))[0]; p,q,ix=A.real(te); c,F=A.pack(p,q,mk.X[ix]); a=[np.asarray(A.policy(grid,Pp,l,0,F)) for l in (0,1)]
        d.append(np.stack([(a[l]*c).sum(1)-(A.policy(grid,Pp,l,1,F)*c).sum(1) for l in (0,1)],1)); own.append(np.stack([(a[l]*c).sum(1)-c@a[l].mean(0) for l in (0,1)],1)); w.append(c.mean(1)); tw.append(sum(t for t,z in zip(mk.tw,mk.TAU) if z>3e-4))
    d=100*np.concatenate(d); own=100*np.concatenate(own); os.makedirs(C+'/control',exist_ok=True); np.savez_compressed(C+f'/control/hidden_{b}_{rep}.npz',twin=d.astype('f4'),own=own.astype('f4')); o=dict(kind='hidden',b=b,rep=rep,tw=tw)
    for l,lam in enumerate((0.,.05)): z,lo,hi=block_ci(d[:,l],104,B=1000,q=(5,95)); o.update({f'gain{lam}':-z,f'lo{lam}':-hi,f'hi{lam}':-lo}); z,lo,hi=block_ci(own[:,l],104,B=1000,q=(5,95)); o.update({f'own{lam}':-z,f'ownlo{lam}':-hi,f'ownhi{lam}':-lo})
    print(o,flush=True); return o
if __name__=='__main__':
    import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
    if sys.argv[1]=='size':
        m=Market(cutoff(2027)); g=np.random.default_rng(1); print({b:round(100*r2_13(m,b,g),1) for b in (0,.001,.002,.003,.004,.006)})
    else:
        bs=[float(x) for x in sys.argv[3:]]; n=int(sys.argv[2]); jobs=bs if sys.argv[1]=='known' else [(b,k) for b in bs for k in range(n)]
        with ProcessPoolExecutor(4,mp_context=mp.get_context('spawn'),max_tasks_per_child=1) as ex: R=list(ex.map(known if sys.argv[1]=='known' else hidden,jobs))
        pickle.dump(R,open(C+f"/control_{sys.argv[1]}{'' if sys.argv[1]=='known' else '_'+'_'.join(sys.argv[3:])}.pkl",'wb'))
