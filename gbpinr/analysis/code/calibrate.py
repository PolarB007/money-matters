"""Are the simulated market's ranges the right width? Each year's stretch factor is learned only from forecasts whose outcomes were already known, then tested on that year."""
from env import *
import pickle
QS=np.array([.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95])
def crpsq(q,y): e=y[:,None]-q; return 2*np.mean(np.maximum(QS*e,(QS-1)*e),1)
R=pickle.load(open(C+'/sim_oos.pkl','rb')); te=np.concatenate([o['te'] for o in R]); Q=np.concatenate([o['full'] for o in R]); yr=dts[te].year.values; rows=[]; K={}
for k,H in enumerate(HZ):
    y=Y[te,k]; med=Q[:,k,5]; hw=np.where(y>med,Q[:,k,9]-med,med-Q[:,k,1]); z=np.abs(y-med)/hw
    def factor(hi):
        """Stretch so that 80% of known outcomes fall inside, pulled towards 1 when few independent years are known."""
        ok=np.isfinite(z)&(te+H<hi); n=ok.sum()/max(H,13); f=np.quantile(z[ok],.8) if ok.sum()>60 else 1.; w=n/(n+4); return np.exp(w*np.log(f))
    S=np.empty((len(te),11))
    for u in np.unique(yr): i=yr==u; f=factor(te[i][0]); S[i]=med[i][:,None]+f*(Q[i,k]-med[i][:,None])
    ok=np.isfinite(y)&(yr>=2015); K[H]=factor(len(dts)); a,b=crpsq(Q[ok,k],y[ok]),crpsq(S[ok],y[ok]); d,lo,hi=block_ci(a-b,2*H)
    inn=lambda q,i,j:100*np.mean((y[ok]>=q[ok,i])&(y[ok]<=q[ok,j]))
    below,above=100*np.mean(y[ok]<S[ok,1]),100*np.mean(y[ok]>S[ok,9])
    rows.append(dict(H=H,n=ok.sum(),raw80=inn(Q[:,k],1,9),raw90=inn(Q[:,k],0,10),cal80=inn(S,1,9),cal90=inn(S,0,10),cal40=inn(S,3,7),below=below,above=above,gain=100*d/a.mean(),lo=100*lo/a.mean(),hi=100*hi/a.mean(),factor_now=K[H]))
T=pd.DataFrame(rows); print(T.round(2).to_string()); pickle.dump(dict(K=K,T=T),open(C+'/calib.pkl','wb')); T.to_csv('/mnt/project-files/gbpinr/analysis/results/range_calibration.csv',index=False)
