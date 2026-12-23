"""Today's outlook from the simulated market: 40,000 futures from 21 December 2026 (118.0 rupees per pound), built on every week from January 2006 to 16 December 2026."""
import env as E_
from env import *
import pickle
E_.lp=lp.copy(); E_.lu=lu.copy(); E_.lp[-1]=np.log(SPOT); E_.lu[-1]=np.log(SPOT/GBPUSD)
m=Market(len(dts)-1); N=40000; g=np.random.default_rng(2026); i0=np.full(N,len(dts)-1); B=m.draw(N,g)
P,G,XF,J=m.run(i0,104,np.random.default_rng(1),B=B); P0,G0,_,_=m.run(i0,104,np.random.default_rng(1),B=B*0)
K=pickle.load(open(C+'/calib.pkl','rb'))['K']; kw=np.interp(np.arange(105),[0,4,13,26,52,104],[1,K[4],K[13],K[26],K[52],K[52]])      # width correction learned from 2012-2026; the two-year value is assumed equal to the one-year value
o={'kw':kw,'raw80':{h:np.percentile(np.exp(P[:,h]),[10,90]) for h in (13,26,52,104)}}; med=np.median(P,0); P=med+(P-med)*kw; med0=np.median(P0,0); P0=med0+(P0-med0)*kw; R=np.exp(P).astype(float); R0=np.exp(P0).astype(float); print('raw 80%',o['raw80'],'factors',{h:round(float(kw[h]),2) for h in (4,13,26,52)})
q=[5,10,25,50,75,90,95]; o['fan']=np.percentile(R,q,axis=0).T; o['fan0']=np.percentile(R0,q,axis=0).T
TH=(100,105,110,115,118,121,125,130,135)
for h in (4,13,26,52,104): print(h,'weeks: 80%%: %.1f to %.1f, 50%%: %.1f to %.1f, median %.1f | no trend: %.1f to %.1f'%(*np.percentile(R[:,h],[10,90,25,75,50]),*np.percentile(R0[:,h],[10,90])),{t:round(100*np.mean(R[:,h]<t)) for t in TH})
o['below']={h:{t:100*np.mean(R[:,h]<t) for t in TH} for h in (13,26,52,104)}
o['touch']={h:{('up',t):100*np.mean(R[:,1:h+1].max(1)>=t) for t in (121,125,130)}|{('down',t):100*np.mean(R[:,1:h+1].min(1)<=t) for t in (115,112,110)} for h in (13,26,52)}; print(o['touch'])
cg=np.concatenate([np.zeros((N,1)),np.cumsum(G[:,:-1],1)/5200],1); c=np.exp(P-P[:,:1]-cg); print('waiting a year at policy rates: average cost %.2f%%, chance dearer than today %.0f%%, worst tenth %.1f%%; gap now %.1f, average gap over the year %.2f'%(100*(c[:,52].mean()-1),100*np.mean(c[:,52]>1),100*(np.sort(c[:,52])[-N//10:].mean()-1),G[0,0],G[:,:52].mean()))
print('storm chance now %.2f'%m.F[-1,1],{n:round(float(v),2) for n,v in zip(NAMES,XF[0,0])},'beta',dict(zip(['gap']+NAMES,(100*m.beta).round(3))))
gk=np.random.default_rng(3); wq=[4,13,26,39,52,65,78,91,104]; qs=[5,10,25,50,75,90,95]; full=np.percentile(R[:,wq],qs,axis=0); cand=[gk.choice(N,800,replace=False) for _ in range(1500)]; k=min(cand,key=lambda j:np.abs(np.percentile(R[j][:,wq],qs,axis=0)/full-1).max())   # of 1,500 random samples of 800 paths, the one whose ranges are closest to all of them
o['paths']=R[k][:, :105]; print('800-path check vs all, 52w 10/50/90',np.percentile(o['paths'][:,52],[10,50,90]).round(1),np.percentile(R[:,52],[10,50,90]).round(1))
o['m_F']=m.F[-1]; o['XF0']=XF[0,0]
pickle.dump(o,open(C+'/today.pkl','wb'))
