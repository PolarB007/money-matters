"""Checks on the test: timing trap, memorising, size on the second source, and (when their predictions exist) planted patterns and no-pattern records. Writes results/checks_*.csv."""
from final import *
def trap():
    dt=pickle.load(open(CW+'d_trap.pkl','rb')); o=[]
    for nm,(y0,y1) in {'2012 to 2026':(2012,2026),'2020 to 2026':(2020,2026)}.items():
        for tag,dd in (('honest',d),('trap',dt)):
            R,t,ix=table(dd,'real' if tag=='honest' else 'trap',[pick['linear'],pick['trees']],y0,y1,blend=None,rules=False)
            for k,v in R.items(): o.append(dict(years=nm,inputs=tag,method=lab[k],days=len(t),**{c:v[c] for c in ('points','pts_lo','pts_hi','right','right_lo','right_hi','right2','right2_lo','right2_hi','gross_yr','net_yr','net_lo','net_hi')}))
    T=pd.DataFrame(o); T.to_csv(RS+'checks_trap.csv',index=False); print(T.round(2).to_string(index=False))
def memorise():
    """A tree model with no brakes, trained once on 2001-2019: right how often on days it studied, and on days it had not?"""
    import lightgbm as lgb; from tab import split; tr,_=split(d['days'],2020); A=d['TAB'].values; y=d['Y'].pair.values; sg=d['SG'].pair.values; z=y/sg; tr=tr[np.isfinite(z[tr])]; te=np.arange(tr[-1]+1,len(y)-1); o=[]
    for name,p in (('no brakes',dict(num_leaves=31,n_estimators=500,learning_rate=.05,min_child_samples=20)),('the tested version',dict(num_leaves=5,n_estimators=150,learning_rate=.02,min_child_samples=100,subsample=.6,subsample_freq=1,colsample_bytree=.2,reg_lambda=20))):
        m=lgb.LGBMRegressor(verbose=-1,random_state=0,n_jobs=2,**p).fit(A[tr],np.clip(z[tr],-6,6)); f=lambda i:100*np.mean(np.sign(m.predict(A[i]))[y[i]!=0]==np.sign(y[i])[y[i]!=0]); pt=lambda i:100*np.mean(np.abs(y[i])-np.abs(y[i]-m.predict(A[i])*sg[i])); o.append(dict(model=name,right_studied=f(tr),right_new=f(te),points_studied=pt(tr),points_new=pt(te),days_studied=len(tr),days_new=len(te)))
    T=pd.DataFrame(o); T.to_csv(RS+'checks_memorising.csv',index=False); print(T.round(2).to_string(index=False))
def size2():
    P,t=frame(d,'real',names,2020,2026); td=np.abs(d['td'].values[t]); sg=d['SG'].pair.values[t]; yr=P[names[0]].year.values; ok=np.isfinite(td)&(td<8); ix=boot_ix(ok.sum()); ea,eb=size_rules(d,t,yr); y=np.abs(d['Y'].pair.values[t]); print('mean miss: usual size',ea.mean().round(2),'last month rule',eb.mean().round(2),{lab[n]:np.mean(100*np.abs(y-P[n].sz.values*sg)).round(2) for n in names if not n.startswith('profit')})
    yy=np.abs(d['Y'].pair.values); b=np.zeros(len(t))
    for q in np.unique(yr): m=yr==q; s=np.arange(360,t[m][0]); s=s[np.isfinite(yy[s])]; b[m]=np.median(yy[s]/d['SG'].pair.values[s])*sg[m]
    print('second source, size: gain over last month rule',{lab[n]:np.round(ci((100*(np.abs(td-b)-np.abs(td-P[n].sz.values*sg)))[ok],ix),2).tolist() for n in names if not n.startswith('profit')})
def planted():
    o=[]
    for tag in ['none_0','none_1','none_2','none_3']+[f'{k}_{p}' for k in ('straight','order') for p in (53,55,58)]:
        if not os.path.exists(CW+f'pred/{tag}/{pick["reward"]}_2026.pkl'): continue
        dd=pickle.load(open(CW+f'd_{tag}.pkl','rb')); R,t,ix=table(dd,tag,[pick[k] for k in ('linear','trees','lstm','reward')],2020,2026,blend=None,rules=False)
        ns=list(R); p,_=best_of(R,ns,'_pts',ix); q,_=best_of(R,ns,'_hit',ix)
        for k,v in R.items(): o.append(dict(record=tag,method=lab[k],**{c:v[c] for c in ('points','pts_lo','pts_hi','right','right_lo','right_hi','net_yr')},found=int(v['pts_lo']>0),found_after_tries=int(p[k]<.025),found_direction=int(q[k]<.025)))
    T=pd.DataFrame(o); T.to_csv(RS+'checks_planted.csv',index=False); print(T.round(2).to_string(index=False)); return T
if __name__=='__main__':
    import sys
    for f in sys.argv[1].split(','): globals()[f]()
