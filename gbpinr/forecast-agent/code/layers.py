"""Layers E0 to E3 of the big-move model, tested year by year on years not used for fitting."""
from base import *
import sys,re,pickle
# ---------- calendar ----------
SE=pd.read_csv(FA+'data/scheduled_events.csv'); SE['date']=pd.to_datetime(SE.date); SE['note']=SE.note.fillna('')
SE=SE[~SE.note.str.contains('unscheduled',case=False)&~SE.event.str.contains('unscheduled',case=False)].copy()
def split(r):
    if r.type!='election': return r.type
    e=r.event.lower()
    if re.search('local elections|scottish parliament|leaves the eu',e) or 'not known in advance' in r.note: return 'none'
    if r.area=='US': return 'us_election'
    if r.area=='India': return 'india_result'
    return 'uk_vote'
SE['kind']=[split(r) for r in SE.itertuples()]; SE=SE[SE.kind!='none'].copy()
lead={'election':120}; ev=SE.event.str.lower()
SE['known']=SE.date-pd.to_timedelta(np.where(ev.str.contains('leader|commons|meaningful|vote on|article 50|letwin|benn|confidence')&(SE.kind=='uk_vote'),14,np.where(SE.kind.isin(['uk_budget','india_budget']),60,130)),unit='D')
for d,k in (('2017-06-08','2017-04-18'),('2019-12-12','2019-10-29'),('2024-07-04','2024-05-22'),('2016-06-23','2016-02-20'),('2022-09-23','2022-09-18')): SE.loc[SE.date==d,'known']=pd.Timestamp(k)
AFTER={'fomc','uk_vote','us_election'}                       # news comes after the noon New York fixing, so it shows in the next day's rate
KINDS=['boe','fomc','rbi','ecb','uk_cpi','us_cpi','us_jobs','india_cpi','uk_budget','india_budget','uk_vote','india_result','us_election']
LAB=dict(boe='Bank of England decision',fomc='US Fed decision',rbi='RBI decision',ecb='ECB decision',uk_cpi='UK inflation',us_cpi='US inflation',us_jobs='US jobs report',india_cpi='India inflation',uk_budget='UK budget or fiscal statement',india_budget='Indian budget',uk_vote='UK election, referendum or key vote',india_result='Indian general election result',us_election='US election')
from pandas.tseries.holiday import USFederalHolidayCalendar
cal=pd.DatetimeIndex(np.r_[days.values,pd.date_range(days[-1]+pd.Timedelta(days=1),days[-1]+pd.Timedelta(days=400),freq=pd.offsets.CustomBusinessDay(calendar=USFederalHolidayCalendar())).values])      # future days: US business days, as in the Fed's table
pos=lambda t:np.searchsorted(cal.values,np.datetime64(t))
SE['i']=[pos(r.date+pd.Timedelta(days=1 if r.kind in AFTER else 0)) for r in SE.itertuples()]
D=np.zeros((len(cal),len(KINDS)))
for r in SE.itertuples():
    if r.i<len(cal): D[r.i,KINDS.index(r.kind)]=1
def day_mult(end,cols=('gbpinr',),lam=.004,full=False):
    """Daily width multipliers by event type, fitted on days before index `end`. Shrunk towards the average event."""
    c=cols[0]; O=own(c).shift(1); ok=np.where(O.notna().all(axis=1).values&(np.arange(n)<end)&(days>='2006-01-01'))[0]; y=R[c].values[ok]; Z=O.values[ok]; Z=(Z-Z.mean(0))/Z.std(0)
    a,b,nu=fit_scale(Z,y,.001); off=a+Z@b; X=D[ok]; any_=(X.sum(1)>0).astype(float)[:,None]
    a2,g,nu2=fit_scale(np.c_[any_*4,X],y,lam,off=off); mult=g[1:]+4*g[0]
    if full: return mult,nu2,ok,off+a2,y,X
    return mult,a2
def calfac(mult,origins,h,cut=True):
    """Average daily variance factor over the window, relative to ordinary days, using only events already announced at the origin."""
    out=np.zeros(len(origins)); e=SE[(SE.i<len(cal))]; I=e.i.values; Kk=e.kind.map(KINDS.index).values; kn=e.known.values
    for j,t in enumerate(origins):
        s=(I>t)&(I<=t+h)&((kn<=cal.values[t])|(not cut)); m=np.zeros(h); np.add.at(m,I[s]-t-1,mult[Kk[s]]); out[j]=np.exp(2*m).mean()
    return out
# ---------- market gauges as known on the day ----------
def asof(s,lag): s=s.dropna(); s.index=s.index+pd.Timedelta(days=lag); return s[~s.index.duplicated(keep='last')].reindex(days,method='ffill')
fr=lambda f,c:pd.read_csv(FA+'data/'+f,parse_dates=['observation_date']).set_index('observation_date')[c]
VIX=asof(fr('vix_fred.csv','VIXCLS'),1); EVZ=asof(fr('evz_fred.csv','EVZCLS'),1); EVZ[days>'2025-03-14']=np.nan
FS=rd(MD+'financial_stress.csv'); NF=asof(FS.nfci_weekly,7)
fear=pd.DataFrame({'vix':np.log(VIX),'vixchg':np.log(VIX)-np.log(VIX).rolling(21).mean(),'nfci':NF},index=days)
opt=pd.DataFrame({'evz':np.log(EVZ),'evzchg':np.log(EVZ)-np.log(EVZ).rolling(21).mean()},index=days)
oi=days.get_indexer(ORG); yrs=days[oi].year
def walk(name,feat,h,first=2012,last=2026,cal_=False,start='2001-01-01',lams=(.0003,.001,.003,.01,.03,.1),leg='gbpinr',const=False,sel=None,extra_off=None):
    """Returns origin index, log width, nu for each test origin. Trained on every trading day whose outcome was complete before the test year began."""
    Y=FWD[h][leg].values; F=feat.values if feat is not None else np.zeros((n,0)); good=np.isfinite(F).all(1)&(days>=start)
    if sel is not None: good&=sel
    res=[]
    for yr in range(first,last+1):
        te=oi[(yrs==yr)]; te=te[good[te]]
        if not len(te): continue
        s0=np.searchsorted(days.values,np.datetime64(f'{yr}-01-01')); tr=np.where(good&(np.arange(n)+h<s0)&np.isfinite(Y))[0]
        off_tr=np.zeros(len(tr)); off_te=np.zeros(len(te))
        if cal_:
            mult,_=day_mult(s0,(leg,)); kt=.5*np.log(calfac(mult,tr[::5],h)); off_tr=np.interp(tr,tr[::5],kt); off_te=.5*np.log(calfac(mult,te,h))
        if extra_off is not None: off_tr=off_tr+extra_off[tr]; off_te=off_te+extra_off[te]
        if const or F.shape[1]==0: a,b,nu=fit_scale(np.zeros((len(tr),0)),Y[tr],0,off=off_tr); res.append((te,a+off_te,np.full(len(te),nu))); continue
        mu,sd=F[tr].mean(0),F[tr].std(0)+1e-9; Zt=np.clip((F[tr]-mu)/sd,-4,4); Zs=np.clip((F[te]-mu)/sd,-4,4)
        if len(lams)>1:
            bl=np.array_split(np.arange(len(tr)),5); sc=[]
            for lam in lams:
                e=0
                for k in bl:
                    m=np.r_[0:max(k[0]-h,0),min(k[-1]+h,len(tr)):len(tr)][::3]; a,b,nu=fit_scale(Zt[m],Y[tr][m],lam,off=off_tr[m]); e+=tnll(Y[tr][k],a+Zt[k]@b+off_tr[k],nu).sum()
                sc.append(e)
            lam=lams[int(np.argmin(sc))]
        else: lam=lams[0]
        a,b,nu=fit_scale(Zt,Y[tr],lam,off=off_tr); res.append((te,a+Zs@b+off_te,np.full(len(te),nu)))
    ix,ls,nu=[np.concatenate(x) for x in zip(*res)]; keep=np.isfinite(Y[ix]); return dict(ix=ix,ls=ls,nu=nu,y=np.where(keep,Y[ix],np.nan))
def score(m,h):
    ok=np.isfinite(m['y']); y=m['y'][ok]; return pd.DataFrame({'ix':m['ix'][ok],'ll':-tnll(y,m['ls'][ok],m['nu'][ok]),'p':pbig(m['ls'][ok],m['nu'][ok],CUT[h]),'hit':(np.abs(y)>CUT[h]).astype(float)}).assign(brier=lambda d:(d.p-d.hit)**2).set_index('ix')
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    O=own('gbpinr'); jobs=[]
    for h in HZ: jobs+=[('E0',None,h,{}),('E1',O,h,{}),('E2',O,h,dict(cal_=True)),('E3',pd.concat([O,fear],axis=1),h,dict(cal_=True)),('E1o',O,h,dict(sel=np.isfinite(opt.evz.values),first=2012,last=2025,start='2008-06-01')),('E3i',pd.concat([O,opt],axis=1),h,dict(first=2012,last=2025,start='2008-06-01')),('E3f',pd.concat([O,fear],axis=1),h,dict(sel=np.isfinite(opt.evz.values),last=2025,start='2008-06-01'))]
    with ProcessPoolExecutor(int(os.environ.get('NW','3'))) as ex: Rz=list(ex.map(walk,[j[0] for j in jobs],[j[1] for j in jobs],[j[2] for j in jobs],*[[j[3].get(k,d) for j in jobs] for k,d in (('first',2012),('last',2026),('cal_',False),('start','2001-01-01'),('lams',(.0003,.001,.003,.01,.03,.1)),('leg','gbpinr'),('const',False),('sel',None))]))
    M={(j[0],j[2]):r for j,r in zip(jobs,Rz)}; pickle.dump(M,open(C+'layers.pkl','wb')); print('done')
