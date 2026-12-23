"""Runs every group through the direction and size tests and writes results/direction.csv and results/size.csv."""
import sys; sys.path[:0]=['/mnt/project-files/gbpinr/wider-drivers/code','/mnt/project-files/gbpinr/forecast-agent/code']
from wd_test import *; import wd_size
OLD=pd.read_csv('/mnt/project-files/gbpinr/analysis/results/weekly_record.csv',parse_dates=[0],index_col=0); OLD=OLD[[c for c in OLD if not c.startswith('next_')]].reindex(dts)
new=pd.concat(G.values(),axis=1); GR=dict(G); GR['all new together']=new; GR['old 68 columns']=OLD; GR['old and new together']=pd.concat([new,OLD],axis=1)
def drift(leg,Hz,first=2012,start='2008-01-01'):
    y=np.r_[S[leg].values[Hz:]-S[leg].values[:-Hz],np.full(Hz,np.nan)]; p=np.full(len(y),np.nan); st=np.searchsorted(dts,pd.Timestamp(start))
    for yr in range(first,2027): te=np.where(dts.year==yr)[0]; p[te]=y[st:te[0]-Hz].mean()
    return y,p
def job(a):
    leg,Hz=a; out=[]; y,p0=drift(leg,Hz)
    for g,X in {'past average only':None,**GR}.items():
        p=p0 if X is None else direction(X.values,leg,Hz)[1]
        for nm,sel in PER.items():
            ok=sel&np.isfinite(y)&np.isfinite(p); q=np.mean(y[ok]**2); L=26 if Hz==13 else 13; e=(y[ok]-p[ok])**2; a_=bp(y[ok]**2-e,L); b=bp((y[ok]-p0[ok])**2-e,L) if X is not None else (np.nan,)*4
            out.append(dict(leg=LEG[leg],weeks=Hz,group=g,period=nm,vs_nochange=100*a_[0]/q,vs_avg=100*b[0]/q,lo=100*b[1]/q,hi=100*b[2]/q,p=b[3],n=int(ok.sum())))
    return out
def sj(h):
    H0=wd_size.Q.HZ; wd_size.Q.HZ=(h,); r=wd_size.size_test(GR,dts,wd_size.base_widths()); wd_size.Q.HZ=H0; return r
def both(T_,gain,idx):
    w=T_.pivot_table(index=idx+['group'],columns='period',values=[gain,'p','holm'],sort=False); return w[(w[gain]['2012-2019']>0)&(w[gain]['2020-2026']>0)].round(3)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: a=[ex.submit(sj,h) for h in (5,21,63)]; b=list(ex.map(job,[(l,h) for l in LEG for h in (1,4,13)])); r=[x.result() for x in a]
    T1=pd.DataFrame(sum(b,[])); T2=pd.concat([x[0] for x in r])
    for T_ in (T1,T2): T_['holm']=np.nan; ok=(T_.period=='2020-2026')&T_.p.notna()&~T_.group.str.contains('old|together'); T_.loc[ok,'holm']=holm(T_.loc[ok,'p'])
    T1.round(4).to_csv(WD+'results/direction.csv',index=False); T2.round(4).to_csv(WD+'results/size.csv',index=False)
    pd.set_option('display.width',220)
    print('DIRECTION gain in both'); print(both(T1,'vs_avg',['leg','weeks']).to_string()); print('SIZE gain in both'); print(both(T2,'log_gain',['days']).to_string()); print(both(T2,'brier_gain',['days']).to_string())
    print('min holm',T1.holm.min(),T2.holm.min()); print(T1.query("period=='2020-2026'").sort_values('p').head(6).round(3).to_string()); print(T2.query("period=='2020-2026'").sort_values('p').head(8).round(3).to_string())
    print(T1[T1.leg=='pound-rupee'].pivot_table(index=['weeks','group'],columns='period',values='vs_avg',sort=False).round(2).to_string()); print(T2.pivot_table(index=['days','group'],columns='period',values=['log_gain','brier_gain'],sort=False).round(2).to_string())
