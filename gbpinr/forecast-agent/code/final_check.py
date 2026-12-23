"""The one look at 2020 to 2026. Rules fixed in DESIGN.md before this was run. Writes results/final_check.csv, results/reliability.csv, results/weekly_odds_gbpinr.csv, results/calendar_days.csv."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from textlayer import *
from newstest import NP
def day_scores(first,last,pairs=None):
    """Daily log score of the past-moves width with and without the calendar, multipliers learned before each year."""
    pairs=pairs or CR; rows=[]; I=np.arange(n)
    for yr in range(first,last+1):
        s0=np.searchsorted(days.values,np.datetime64(f'{yr}-01-01')); s1=np.searchsorted(days.values,np.datetime64(f'{yr+1}-01-01')); m,(ac,b,mu,sd,nuc)=pool_mult(s0,retbase=True); X=[];y=[]
        for p in CR:
            ok=np.isfinite(F1[p]).all(1)&np.isfinite(DAY1[p])&(days>='2006-01-01')&(I<s0); X.append(F1[p][ok]); y.append(DAY1[p][ok])
        X=np.concatenate(X); y=np.concatenate(y); a0,b0,nu0=fit_scale(np.clip((X-mu)/sd,-5,5),y,1e-4)
        for p in pairs:
            i=np.where(np.isfinite(F1[p]).all(1)&np.isfinite(DAY1[p])&(I>=s0)&(I<s1))[0]; Z=np.clip((F1[p][i]-mu)/sd,-5,5); r=DAY1[p][i]; q=D[i]*RELV[p]; l0=a0+Z@b0; l1=ac+Z@b+q@m
            rows.append(pd.DataFrame(dict(pair='/'.join(p),ix=i,ev=q.sum(1)>0,d=-tnll(r,l1,nuc)+tnll(r,l0,nu0),p0=pbig(l0,nu0,1.),p1=pbig(l1,nuc,1.),big=(np.abs(r)>1).astype(float),move=np.abs(r))))
    return pd.concat(rows,ignore_index=True)
def dcmp(T,name):
    x=T.groupby('ix').d.mean().sort_index(); q=block_ci(x.values,21); return dict(test=name,days=len(x),dll=round(100*q[0],2),lo=round(100*q[1],2),hi=round(100*q[2],2),p=round(q[3],4))
def run(lo=2020,hi=2026):
    out=[]; keep={}
    for h in HZ:
        T0,_=allpairs(h,const=True); T1,co=allpairs(h); keep[h]=(T0,T1,co)
        for nm,pp in (('48 pairs',None),('31 pound and rupee pairs without the dollar',['/'.join(p) for p in CR]),('GBP/INR',['GBP/INR'])): out.append(pcmp(T0,T1,h,lo,hi,pairs=pp,name=f'past moves against always-same odds, {nm}'))
    return pd.DataFrame(out),keep

def simple_rules(keep,lo=2020,hi=2026):
    rows=[]
    for h in HZ:
        T0,T1,_=keep[h]; x=T1[T1.pair=='GBP/INR'].set_index('ix'); z=T0[T0.pair=='GBP/INR'].set_index('ix'); s=(x.year>=lo)&(x.year<=hi); y=x.hit; ay=np.abs(YP[h][TARGET])>CUT[h]
        def rate(i,w): j=np.arange(max(0,i-h-w),i-h+1); return ay[j].mean()
        r1=pd.Series([rate(i,252) for i in x.index],x.index); r5=pd.Series([rate(i,1260) for i in x.index],x.index); B=lambda v:((v-y)**2)[s].mean(); Lb=26 if h==63 else 13
        for nm,v in (('always the same odds, from 2001 on',z.p),('how often it happened in the last 5 years',r5),('how often it happened in the last year',r1)): q=block_ci((((v-y)**2-(x.p-y)**2)[s]).values,Lb); rows.append(dict(h=NAME[h],weeks=int(s.sum()),big=y[s].mean(),rule=nm,rule_said=v[s].mean(),model_said=x.p[s].mean(),brier_rule=B(v),brier_model=B(x.p),gain=100*q[0]/B(v),lo=100*q[1]/B(v),hi=100*q[2]/B(v),p=q[3]))
    return pd.DataFrame(rows)
if __name__=='__main__':
    import pickle,time; t=time.time(); RS=FA+'results/'; out,keep=run();
    ch=[]
    for h in HZ:
        T0,T1,_=keep[h]
        for nm,pp in (('48 pairs',None),('GBP/INR',['GBP/INR'])): ch.append(pcmp(T0,T1,h,2012,2019,pairs=pp,name=f'past moves against always-same odds, {nm}'))
    a=pd.DataFrame(ch); a['years']='2012-2019'; out['years']='2020-2026'; pd.concat([a,out]).to_csv(RS+'final_check.csv',index=False); simple_rules(keep).to_csv(RS+'final_check_simple_rules.csv',index=False)
    W_=[]
    for h in HZ:
        T0,T1,_=keep[h]; x=T1[T1.pair=='GBP/INR'].copy(); z=T0[T0.pair=='GBP/INR'].set_index('ix').p; x['date']=days[x.ix]; x['fixed']=x.ix.map(z); x['move']=YP[h][TARGET][x.ix.values]; x['h']=NAME[h]; W_.append(x[['h','date','p','fixed','hit','move','ls','nu']])
    pd.concat(W_).to_csv(RS+'weekly_odds_gbpinr.csv',index=False)
    R=[]
    for h in HZ:
        x=keep[h][1]
        for nm,k in (('GBP/INR',(x.pair=='GBP/INR')&(x.year>=2020)),('48 pairs',x.year>=2020)):
            u=x[k]; g=u.groupby(pd.cut(u.p,[0,.05,.1,.15,.2,.3,1]),observed=True).agg(n=('hit','size'),said=('p','mean'),happened=('hit','mean')).reset_index(); g.insert(0,'pairs',nm); g.insert(0,'h',NAME[h]); R.append(g)
    pd.concat(R).to_csv(RS+'reliability_2020_2026.csv',index=False)
    dd=[]
    for lo,hi in ((2012,2019),(2020,2026)):
        DS=day_scores(lo,hi); g=DS[DS.pair=='GBP/INR']
        for nm,q in (('31 pairs, all days',DS),('31 pairs, event days',DS[DS.ev]),('GBP/INR, all days',g),('GBP/INR, event days',g[g.ev])): dd.append(dict(years=f'{lo}-{hi}',**dcmp(q,nm),big_happened=q.big.mean(),said_with=q.p1.mean(),said_without=q.p0.mean()))
        q=g[~g.ev]; dd.append(dict(years=f'{lo}-{hi}',test='GBP/INR, other days',days=len(q),big_happened=q.big.mean(),said_with=q.p1.mean(),said_without=q.p0.mean()))
    pd.DataFrame(dd).to_csv(RS+'calendar_days.csv',index=False)
    from scenarios import test as sctest; S_=[]
    for h in (21,63):
        for lo,hi in ((2012,2019),(2020,2026)):
            T=sctest(h,lo,hi); q1=block_ci((T.ll-T.ll0).values,26 if h==63 else 13); q=block_ci((T.br0-T.br).values,26 if h==63 else 13); b=T.br0.mean(); S_.append(dict(h=NAME[h],years=f'{lo}-{hi}',weeks=len(T),dll=100*q1[0],lo=100*q1[1],hi=100*q1[2],p=q1[3],brier_gain=100*q[0]/b,brier_lo=100*q[1]/b,brier_hi=100*q[2]/b,in80=T.in80.mean(),**{f'said{j}':T[f'p{j}'].mean() for j in range(5)},**{f'happened{j}':(T.c==j).mean() for j in range(5)}))
    pd.DataFrame(S_).to_csv(RS+'scenario_check.csv',index=False); print(round(time.time()-t),'s'); print(pd.concat([a,out]).to_string(index=False)); print(pd.DataFrame(dd).round(3).to_string(index=False)); print(pd.DataFrame(S_).round(2).to_string(index=False))
