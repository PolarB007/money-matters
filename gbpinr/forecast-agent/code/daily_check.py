"""Does the weekly test hold when the agent runs every trading day? Same model and same refits as final_check.py, forecasts made on each weekday, GBP/INR, 2020 to 2026.
Not used to choose anything: it only checks the move from weekly to daily runs. Writes results/daily_check.csv"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import panel
from panel import *
panel.oi=np.where((days>='2012-01-01')&(np.arange(n)<n-1))[0]; panel.yrs=np.asarray(days[panel.oi].year); WD=['Mondays','Tuesdays','Wednesdays','Thursdays','Fridays']
rows=[]; keep={}
for h in HZ:
    G=lambda T:T[T.pair=='GBP/INR'].set_index('ix'); x=G(allpairs(h)[0]); z=G(allpairs(h,const=True)[0]); x0=x[x.year<2020]; x=x[x.year>=2020]; ay=np.abs(YP[h][TARGET])>CUT[h]; rate=lambda i,w:ay[np.arange(max(0,i-h-w),i-h+1)].mean()
    x=x.assign(same=z.p.reindex(x.index),r5=[rate(i,1260) for i in x.index],r1=[rate(i,252) for i in x.index],wd=days[x.index].weekday); keep[h]=x; u=x0.assign(same=z.p.reindex(x0.index)); d=(u.same-u.hit)**2-(u.p-u.hit)**2; q=block_ci(d.values,130 if h==63 else 65); b=((u.same-u.hit)**2).mean(); rows.append(dict(h=NAME[h],days='Every trading day, 2012 to 2019',n=len(u),big=u.hit.mean(),said=u.p.mean(),same=round(100*q[0]/b,1),same_lo=round(100*q[1]/b,1),same_hi=round(100*q[2]/b,1)))
    for nm,s,Lb in [('Every trading day',slice(None),130 if h==63 else 65)]+[(w,x.wd==j,26 if h==63 else 13) for j,w in enumerate(WD)]:
        u=x[s] if nm!='Every trading day' else x; o=dict(h=NAME[h],days=nm,n=len(u),big=u.hit.mean(),said=u.p.mean())
        for c in ('same','r5','r1'): d=(u[c]-u.hit)**2-(u.p-u.hit)**2; b=((u[c]-u.hit)**2).mean(); q=block_ci(d.values,Lb); o.update({c:round(100*q[0]/b,1),c+'_lo':round(100*q[1]/b,1),c+'_hi':round(100*q[2]/b,1)})
        rows.append(o)
T=pd.DataFrame(rows); T.to_csv(FA+'results/daily_check.csv',index=False); print(T.round(3).to_string(index=False))
B=[]
for h in HZ:
    x=keep[h]
    for nm,m in (('Under 10%',x.p<.1),('10% to 20%',(x.p>=.1)&(x.p<.2)),('20% or more',x.p>=.2)): B.append(dict(h=NAME[h],band=nm,said=100*x.p[m].mean(),days=int(m.sum()),moves=int(x.hit[m].sum()),share=100*x.hit[m].mean()))
B=pd.DataFrame(B); B.to_csv(FA+'results/daily_reliability.csv',index=False); print(B.round(1).to_string(index=False))
x=keep[5]; x=x.assign(d=days[x.index],strong=x.p>=.2); print(x.groupby('year').agg(big=('hit','sum'),strong=('strong','sum'),top=('p','max')).T.to_string()); g=x[x.strong].d; print(g.min(),g.max(),g[g.diff().dt.days>20].tolist(),g[g.shift(-1).sub(g).dt.days>20].tolist())
