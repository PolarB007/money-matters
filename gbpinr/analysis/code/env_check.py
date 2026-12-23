
from env import *
import time
for yr in (2012,2027):
    t0=time.time(); m=Market(cutoff(yr)); print(yr,'weeks',m.cut-START,'A',m.h.A.round(3).tolist(),'sd/yr calm, stormy (pound, rupee, pair)',[[round(100*np.sqrt(52*v),1) for v in (S[0,0],S[1,1],S.sum())] for S in m.h.S],'share stormy %.2f'%m.sp[:,1].mean(),'fit %.1fs'%(time.time()-t0))
    print(' tau weights',dict(zip(m.TAU,m.tw.round(3)))); print(' theta %.2f'%m.beta[0],{n:round(100*b,3) for n,b in zip(NAMES,m.beta[1:])}); mv=np.array([p[0][0] for p in m.post]); sd=np.array([np.sqrt((p[1]@p[1].T)[0,0]) for p in m.post]); print(' theta sd',sd.round(2)); print(' in-sample sd of weekly mean %.3f%% vs weekly sd %.2f%%'%(100*m.fit.std(),100*r[START:m.cut,2].std()))
m=Market(cutoff(2027)); g=np.random.default_rng(0); t0=time.time(); i0=g.integers(START,m.cut+1,4000); P,G,XF,J=m.run(i0,1040,g); print('sim 4000 x 20y %.1fs'%(time.time()-t0))
# realism: twenty-year simulated histories against the real one
def stats(p):
    d=np.diff(p); o={'weekly sd %':100*d.std(),'excess kurtosis':((d-d.mean())**4).mean()/d.var()**2-3,'worst week %':100*d.min(),'best week %':100*d.max(),'corr |move| 1 week apart':np.corrcoef(abs(d[1:]),abs(d[:-1]))[0,1],'corr |move| 13 weeks apart':np.corrcoef(abs(d[13:]),abs(d[:-13]))[0,1],'corr move 1 week apart':np.corrcoef(d[1:],d[:-1])[0,1]}
    for H in (13,52): x=p[H:]-p[:-H]; o['%dw change sd %%'%H]=100*x.std()
    o['trend %/yr']=100*(p[-1]-p[0])/(len(p)-1)*52; pk=np.maximum.accumulate(p); o['deepest fall %']=100*(np.exp((p-pk).min())-1)
    n=0; hi=lo=p[0]; dr=0
    for v in p:
        hi,lo=max(hi,v),min(lo,v)
        if dr>=0 and v<hi-.05: n+=1; dr=-1; lo=v
        elif dr<=0 and v>lo+.05: n+=1; dr=1; hi=v
        if dr==1: hi=max(hi,v)
        if dr==-1: lo=min(lo,v)
    o['turns of 5% or more']=n; return o
R=pd.DataFrame([stats(P[k].astype(float)) for k in range(1500)]); real=stats(lp[START:]); q=R.quantile([.05,.5,.95]).T; q['real']=pd.Series(real); q['real percentile']=[100*np.mean(R[c]<real[c]) for c in R]; print(q.round(2).to_string())
q.to_csv('/mnt/project-files/gbpinr/analysis/results/sim_realism.csv'); print('interest gap in sim: mean %.1f, 5-95%% %.1f to %.1f; events per year %s, real %s'%(G.mean(),*np.quantile(G,[.05,.95]),(J.mean((0,1))*52).round(1),(EVF[START:].mean(0)*52).round(1)))
