"""Forecasts from the simulated market, tested on years it has not seen: for every week from 2012, run 4,000 futures from that week's real state in a market built only on earlier years."""
from env import *
import pickle,sys
QS=np.array([.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95])
def crpsq(q,y): e=y[:,None]-q; return 2*np.mean(np.maximum(QS*e,(QS-1)*e),1)
def year(yr,N=4000):
    m=Market(cutoff(yr)); te=np.where(dts.year==yr)[0]; g=np.random.default_rng(yr); i0=np.repeat(te,N); out={'te':te}
    B=m.draw(len(i0),g); keep={}
    for n,b in (('full',B),('no drift or pattern',B*0),('drift only',B*np.r_[1,np.zeros(NF)])):
        P,G,XF,J=m.run(i0,52,np.random.default_rng(yr+1),B=b); x=100*(P[:,[4,13,26,52]]-P[:,:1]).reshape(len(te),N,4); q=np.quantile(x,QS,axis=1); keep[n]=np.moveaxis(q,0,2)      # weeks, horizon, quantile
        keep[n+' mean']=x.mean(1)
    out.update(keep); out['theta']=m.beta[0]; return out
if __name__=='__main__':
    import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4,mp_context=mp.get_context('spawn')) as ex: R=list(ex.map(year,range(2012,2027)))
    pickle.dump(R,open(C+'/sim_oos.pkl','wb'))
    M=pickle.load(open(C+'/model_oos.pkl','rb')); da=dts[IX]; rows=[]
    for k,H in enumerate(HZ):
        for lab,(a,b) in {'2012-2026':(2012,2026),'2012-2016':(2012,2016),'2017-2021':(2017,2021),'2022-2026':(2022,2026)}.items():
            base=[];sc={n:[] for n in ('full','no drift or pattern','drift only')}; cov={n:[] for n in sc}; ys=[]; med=[]
            for r_,m_ in zip(R,M):
                if not a<=dts[r_['te'][0]].year<=b: continue
                y=Y[r_['te'],k]; ok=np.isfinite(y); te2,q=m_[('flat',H)]; assert (IX[te2]==r_['te']).all(); base.append(crpsq(q[ok],y[ok])); ys.append(y[ok])
                for n in sc: Q=r_[n][:,k]; sc[n].append(crpsq(Q[ok],y[ok])); cov[n].append(np.stack([(y[ok]>=Q[ok,1])&(y[ok]<=Q[ok,9]),(y[ok]>=Q[ok,0])&(y[ok]<=Q[ok,10]),Q[ok,9]-Q[ok,1]],1))
                med.append(r_['full'][ok,k,5])
            base=np.concatenate(base); med=np.concatenate(med); ys=np.concatenate(ys)
            for n in sc: d=base-np.concatenate(sc[n]); m1,lo,hi=block_ci(d,2*H); c=np.concatenate(cov[n]).mean(0); rows.append(dict(H=H,period=lab,model=n,skill=100*m1/base.mean(),lo=100*lo/base.mean(),hi=100*hi/base.mean(),in80=100*c[0],in90=100*c[1],width80=c[2],n=len(d),hit=100*np.mean(np.sign(med)==np.sign(ys)) if n=='full' else np.nan,up=100*np.mean(ys>0)))
    T=pd.DataFrame(rows); T.to_csv('/mnt/project-files/gbpinr/analysis/results/sim_forecast_scores.csv',index=False); print(T[T.period=='2012-2026'].round(1).to_string()); print(T[(T.model=='full')&(T.period!='2012-2026')].round(1).to_string()); print([round(r_['theta'],2) for r_ in R])
