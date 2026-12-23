"""Do events move the rate, by how much, in which direction, and does anything follow afterwards? Policy decisions come from the full record of rate changes; other events from the timeline, which was compiled with hindsight."""
from features import *
d=fx[['gbpinr','gbpusd','usdinr']].dropna(); d=d.loc['2006-01-01':]; L=lg(d)*100; days=d.index; n=len(days)
def pos(t): return np.searchsorted(days.values,np.datetime64(t))            # first trading day on or after the event
P=pol.loc['2006-01-01':'2026-12-16']; ev={}
for lab,c,sg in (('Bank of England raises','uk_bank_rate',1),('Bank of England cuts','uk_bank_rate',-1),('RBI raises','india_repo',1),('RBI cuts','india_repo',-1),('US Fed raises','us_fed_mid',1),('US Fed cuts','us_fed_mid',-1)):
    x=P[c].diff(); ev[lab]=list(x.index[(np.sign(x)==sg)&(x.abs()>1e-9)])
NM_={'uk_politics':'British politics and budgets','india_politics':'Indian politics and budgets','geopolitical_oil':'Wars and oil shocks','financial_stress':'Financial stress','rbi_fx_action':'RBI currency measures','trade_tariffs':'Tariffs and trade','pandemic':'Pandemic'}
for c,l in NM_.items(): ev[l]=list(E.loc[E.category==c,'when'])
WANT={'Bank of England raises':(1,1,0),'Bank of England cuts':(-1,-1,0),'RBI raises':(-1,0,-1),'RBI cuts':(1,0,1),'US Fed raises':(0,-1,1),'US Fed cuts':(0,1,-1)}   # textbook direction for pair, pound, dollar-rupee; 0 = no clear answer
V=L.values; g=np.random.default_rng(0); rows=[]
def mv(p,a,b): p=np.asarray(p); ok=(p+a>=0)&(p+b<n); return V[p[ok]+b]-V[p[ok]+a]
for lab,ts in ev.items():
    p=np.array(sorted({pos(t) for t in ts if pos(t)<n})); k=len(p); yr=np.array([days[q].year for q in p]); by={y:np.where(days.year==y)[0] for y in set(yr)}
    R=np.stack([g.choice(by[y],4000) for y in yr],1)                       # random dates from the same years, so a stormy year is compared with itself
    two=mv(p,-1,1); o=dict(event=lab,n=k)
    for j,c in enumerate(('pair','pound','rupee')):
        size=np.abs(two[:,j]).mean(); rs=np.stack([np.abs(mv(R[b],-1,1)[:,j]).mean() for b in range(1500)]) if j==0 else None
        if j==0: o.update(size=size,usual=rs.mean(),p_size=(1+np.sum(rs>=size))/(1+len(rs)))
        o['mean_'+c]=two[:,j].mean(); w=WANT.get(lab,(0,0,0))[j]
        if w: o['agree_'+c]=100*np.mean(np.sign(two[:,j])==w)
    for h,nme in ((20,'4w'),(65,'13w')):
        a=mv(p,1,1+h)[:,0]; rs=np.array([mv(R[b],1,1+h)[:,0].mean() for b in range(1500)]); m0=rs.mean(); o['after_'+nme]=a.mean(); o['usual_'+nme]=m0; o['p_after_'+nme]=(1+np.sum(np.abs(rs-m0)>=abs(a.mean()-m0)))/(1+len(rs))
    rows.append(o)
T=pd.DataFrame(rows)
def bh(p): p=np.asarray(p); o=np.argsort(p); q=p[o]*len(p)/np.arange(1,len(p)+1); q=np.minimum.accumulate(q[::-1])[::-1]; r_=np.empty(len(p)); r_[o]=np.minimum(q,1); return r_
T['q_size']=bh(T.p_size); a=bh(np.r_[T.p_after_4w,T.p_after_13w]); T['q_after_4w']=a[:len(T)]; T['q_after_13w']=a[len(T):]
T.to_csv('/mnt/project-files/gbpinr/analysis/results/event_tests.csv',index=False); print(T.round(2).T.to_string())
# scheduled dates: do weeks containing any policy change move more?
