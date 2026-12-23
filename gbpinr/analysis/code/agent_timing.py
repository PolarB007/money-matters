"""Is the agent's edge timing, or only carrying more or less risk? Compares it with its own average timetable applied blindly to every start."""
from env import *
import pickle,glob
D=[pickle.load(open(f,'rb')) for f in sorted(glob.glob(C+'/agent/20*.pkl'))]; A=[d for d in D if 'te' in d]; c=np.concatenate([d['c'] for d in A]); te=np.concatenate([d['te'] for d in A]); yr=dts[te].year.values; rows=[]
for lam in (0.,.05,.2):
    a=np.concatenate([d[('acts','agent',lam)] for d in A]).astype(float); k=np.concatenate([d[('acts','calendar',lam)] for d in A]).astype(float)
    ag=100*((a*c).sum(1)-1); ca=100*((k*c).sum(1)-1); st=100*(c@a.mean(0)-1); sy=np.concatenate([100*(d['c']@d[('acts','agent',lam)].astype(float).mean(0)-1) for d in A])
    held=lambda z:100*np.mean(1-np.cumsum(z,1)[:,:-1])
    for n,o in (('its calendar-only twin',ca),('its own average timetable',st),("its own average timetable that year",sy)):
        z=[block_ci(o-ag,L) for L in (52,104,156)]; rows.append(dict(risk=lam,against=n,gain=z[0][0],**{f'ci{L}':'[%.2f, %.2f]'%q[1:] for L,q in zip((52,104,156),z)},years_better=np.mean([ (o-ag)[yr==y].mean()>0 for y in np.unique(yr)]),held_agent=held(a),held_twin=held(k)))
T=pd.DataFrame(rows); print(T.round(2).to_string()); T.to_csv('/mnt/project-files/gbpinr/analysis/results/agent_timing.csv',index=False)
# what does the balanced agent respond to? correlation of the share it buys on day one with what it sees on day one
a=np.concatenate([d[('acts','agent',.05)] for d in A]).astype(float); 
X1=np.concatenate([Market(cutoff(d['yr'])).X[d['te']] for d in A]); print({n:round(np.corrcoef(a[:,0],X1[:,j])[0,1],2) for j,n in enumerate(NAMES)}); print('day-one share: spread',np.percentile(a[:,0],[5,25,50,75,95]).round(2))
