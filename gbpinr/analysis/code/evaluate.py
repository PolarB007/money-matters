"""Scores of the convert-or-wait agent on the real weeks it never saw: every weekly start from January 2012 to December 2025, one bill 52 weeks later."""
from env import *
import pickle,glob
D=[pickle.load(open(f,'rb')) for f in sorted(glob.glob(C+'/agent/20*.pkl'))]; A=[d for d in D if 'te' in d]; te=np.concatenate([d['te'] for d in A]); yr=dts[te].year.values; S={k:np.concatenate([d['real'][k] for d in A]) for k in A[0]['real']}; c=np.concatenate([d['c'] for d in A]); S['perfect hindsight (impossible)']=c.min(1)
LAB={('agent',0.):'Agent: lowest average cost',('agent',.05):'Agent: balanced',('agent',.2):'Agent: cautious',('calendar',0.):'Calendar only: lowest average cost',('calendar',.05):'Calendar only: balanced',('calendar',.2):'Calendar only: cautious'}
eq=S['equal weekly instalments']; rows=[]
for k,v in S.items():
    o=np.sort(v); d,lo,hi=block_ci(100*(v-eq),104); e,l2,h2=block_ci(100*(v-1),104); name=LAB.get(k,k)
    acts=np.concatenate([d_[('acts',)+k] for d_ in A]).mean(0) if isinstance(k,tuple) else None
    rows.append(dict(strategy=name,average=100*(v.mean()-1),avg_lo=l2,avg_hi=h2,worst_tenth=100*(o[-(len(o)//10):].mean()-1),p10=100*(np.quantile(v,.1)-1),p90=100*(np.quantile(v,.9)-1),vs_equal=d,vs_lo=lo,vs_hi=hi,**{f'vs_{a}_{b}':100*(v-eq)[(yr>=a)&(yr<=b)].mean() for a,b in ((2012,2016),(2017,2021),(2022,2025))},by4=100*acts[:5].sum() if acts is not None else np.nan,by13=100*acts[:14].sum() if acts is not None else np.nan,by26=100*acts[:27].sum() if acts is not None else np.nan))
T=pd.DataFrame(rows).sort_values('average'); print(len(te),'starts',dts[te[0]].date(),dts[te[-1]].date()); print(T.round(2).to_string())
V=[]
for lam in (0.,.05,.2):
    d=100*(S[('agent',lam)]-S[('calendar',lam)]); m,lo,hi=block_ci(d,104); si=np.mean([x['sim'][('agent',lam)][0]-x['sim'][('calendar',lam)][0] for x in A]); V.append(dict(risk=lam,real_gain=-m,lo=-hi,hi=-lo,simulated_gain=-si,better_share=100*np.mean(d<0),**{f'g{a}':-d[(yr>=a)&(yr<=b)].mean() for a,b in ((2012,2016),(2017,2021),(2022,2025))}))
V=pd.DataFrame(V); print(V.round(2).to_string())
Z=[]
for d_ in A:
    i=d_['yr']; Z.append(dict(year=i,wait=100*(d_['real']['wait to the end'].mean()-1),equal=100*(d_['real']['equal weekly instalments'].mean()-1),**{f'agent{l}':100*(d_['real'][('agent',l)].mean()-1) for l in (0.,.05,.2)},**{f'first4w_{l}':100*d_[('acts','agent',l)][:,:5].sum(1).mean() for l in (0.,.05,.2)}))
Z=pd.DataFrame(Z); print(Z.round(1).to_string())
o='/mnt/project-files/gbpinr/analysis/results/'; T.to_csv(o+'agent_scores.csv',index=False); V.to_csv(o+'agent_value_of_looking.csv',index=False); Z.to_csv(o+'agent_by_year.csv',index=False); pickle.dump(dict(T=T,V=V,Z=Z,S=S,te=te),open(C+'/eval.pkl','wb'))
