"""One bill due in 52 weeks, seen from 21 December 2026: what each way of converting could cost, using the simulated market from today and the agents trained on everything to the end of the record.
Costs are relative to converting it all today, in today's money, at policy interest rates. Paths are narrowed by the width correction learned from past forecasts; the agents' decisions use the paths as simulated."""
import env as E_
from env import *
import pickle
E_.lp=lp.copy(); E_.lu=lu.copy(); E_.lp[-1]=np.log(SPOT); E_.lu[-1]=np.log(SPOT/GBPUSD)
import agent as A
D=pickle.load(open(C+'/agent/2027.pkl','rb')); m=Market(len(dts)-1); N=20000; i0=np.full(N,len(dts)-1); B=m.draw(N,np.random.default_rng(2026)); P,G,XF,J=m.run(i0,52,np.random.default_rng(1),B=B)
kw=pickle.load(open(C+'/today.pkl','rb'))['kw'][:53]; med=np.median(P,0); Q=med+(P-med)*kw; c0,F=A.pack(P,G,XF); cg=np.concatenate([np.zeros((N,1)),np.cumsum(G[:,:-1],1)/5200],1); c=np.exp(Q-Q[:,:1]-cg)
def line(name,x,sh=None):
    s=np.sort(x); return dict(strategy=name,average=100*(x.mean()-1),median=100*(np.median(x)-1),p10=100*(np.quantile(x,.1)-1),p90=100*(np.quantile(x,.9)-1),worst_tenth=100*(s[-N//10:].mean()-1),dearer=100*np.mean(x>1),now=100*sh[0] if sh is not None else np.nan,by4=100*sh[:5].sum() if sh is not None else np.nan,by13=100*sh[:14].sum() if sh is not None else np.nan,by26=100*sh[:27].sum() if sh is not None else np.nan)
R=[line(k,(a*c).sum(1),a.mean(0)) for k,a in A.rules(c,Q).items()]; sched={}
for l,lam in enumerate(A.LAMS):
    for mk,n in enumerate(('agent','calendar')): a=A.policy(D['grid'],D['P'],l,mk,F); R.append(line(f'{n} {lam}',(a*c).sum(1),a.mean(0))); sched[(n,lam)]=np.r_[a.mean(0)]
f=[SPOT*(1+x)*(1.0474)/(1.0429) for x in (.0429,.0459)]; print('one-year forward estimate',np.round(f,1)); fc=[x/(1+.06)/(SPOT/(1+.04)) for x in f]; print('forward cost vs converting today, policy rates',[round(100*(x-1),1) for x in fc],'before margin; no-win level over 52 weeks',round(SPOT*np.exp(cg[:,52].mean()),1))
T=pd.DataFrame(R); print(T.round(1).to_string()); T.to_csv('/mnt/project-files/gbpinr/analysis/results/plan_from_today.csv',index=False); pickle.dump(dict(T=T,sched=sched,forward=f,forward_cost=fc),open(C+'/plan_today.pkl','wb'))
