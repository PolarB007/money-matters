"""Inputs and outcomes for the next-day GBP/INR test. Row t = trading day t; every input was public at noon New York on day t.
build(plant=None) returns a dict of arrays. `plant` adds a made-up daily rupee move (log per cent, indexed by day it lands on) and everything built from rates is recomputed from the changed record."""
import os,sys,pickle,warnings; warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
sys.path.insert(0,'/mnt/project-files/gbpinr/forecast-agent/code')
import panel as P_, news
from panel import SE,KINDS,days as DAYS_ALL,FA,MD,V as V0
CW=os.environ['CS_WORKDIR']+'/.cache/'; NC=CW+'news/'
END=pd.Timestamp('2026-12-18')                                       # last Federal Reserve day in the files; later rows come from another source
days=DAYS_ALL[(DAYS_ALL>='2000-01-01')&(DAYS_ALL<=END)]; n=len(days); OFF=np.searchsorted(DAYS_ALL.values,days.values[0])
rd=lambda f:pd.read_csv(MD+f,parse_dates=['date']).set_index('date')
def last_close(x,extra=0): return x.dropna().reindex(days,method='ffill').shift(1+extra)      # closes after noon New York count only from the next trading day
def scaled(x,win=252): return (x/(x.rolling(win,min_periods=60).std()+1e-9)).clip(-6,6)           # change in units of its own past year's daily spread
def news_daily():
    f=CW+'news_daily.pkl'
    if os.path.exists(f): return pd.read_pickle(f)
    news.C=NC; ev=news.build_events().astype(float); g,H=news.build_gkg(); g=g.astype(float); pickle.dump(H,open(CW+'heads.pkl','wb')); o={}
    def rel(X,logs,k):
        Z=news.rel(X,logs=logs,k=k) if k>1 else None
        if k==1:
            Xd=X.asfreq('D'); Y=np.log(Xd.clip(lower=1e-7)) if logs else Xd; m=Y.shift(1).rolling(365,min_periods=150).mean(); s=Y.shift(1).rolling(365,min_periods=150).std(); Z=((Y-m)/(s+1e-9)).clip(-6,6); Z.index=Z.index+pd.Timedelta(days=1); Z=Z.reindex(P_.days,method='ffill',limit=3)
        return Z
    for k in (1,7):
        tone=[c for c in ev if c.startswith('tone')]; a=rel(ev.drop(columns=tone),True,k); b=rel(ev[tone],False,k)
        gc=[c for c in g if c.startswith('n_')]; gt=[c for c in g if c.startswith('tone_')]; c=rel(g[gc],True,k); d=rel(g[gt],False,k)
        for z in (a,b,c,d):
            for q in z: o[f'news {q} {k}d']=z[q]
    X=pd.DataFrame(o).reindex(days); X.to_pickle(f); return X
def build(plant=None,trap=False):
    V=V0.copy()
    if plant is not None: V['INR']=V['INR']+plant.reindex(V.index).fillna(0).cumsum()             # V: units per dollar, log per cent
    V=V.loc[days]; pair=(V.INR-V.GBP); pound=-V.GBP; rupee=V.INR; r={'pair':pair.diff(),'pound':pound.diff(),'rupee':rupee.diff()}
    q=r['pair']**2; sig=np.sqrt(.75*q.ewm(halflife=20,min_periods=60).mean()+.25*q.rolling(252,min_periods=100).mean()).clip(lower=.1)
    Y=pd.DataFrame({k:v.shift(-1) for k,v in r.items()}); SG=pd.DataFrame({k:(np.sqrt(.75*(v**2).ewm(halflife=20,min_periods=60).mean()+.25*(v**2).rolling(252,min_periods=100).mean())).clip(lower=.05) for k,v in r.items()}); SG['pair']=sig
    DR,YD,UG,FXd=rd('drivers_daily.csv'),rd('yields_daily.csv'),rd('uk_gilts_daily.csv'),rd('fx_daily.csv'); lg=lambda x:100*np.log(x)
    dv=V.diff(); lc=(lambda x:x.dropna().reindex(days,method='ffill')) if trap else last_close
    ch={'pair':r['pair'],'pound':r['pound'],'rupee':r['rupee'],'euro':-dv.EUR,'yen':dv.JPY,'aussie':-dv.AUD,'asia':dv[['KRW','THB','SGD','TWD']].mean(axis=1),'other emerging':dv[['ZAR','BRL','MXN']].mean(axis=1),'dollar, all':dv.drop(columns=['USD','INR','GBP']).mean(axis=1),
        'yuan':lg(FXd.usd_cny_h10.dropna().reindex(days,method='ffill')).diff(),
        'VIX':lc(lg(DR.vix)).diff(),'US shares':lc(lg(DR.sp500)).diff(),'gold':lc(lg(DR.gold_usd_td)).diff(),'oil':lc(lg(DR.brent_usd_fred.fillna(DR.brent_usd_alphavantage).clip(lower=5))).diff(),
        'US 2y':lc(YD.us_2y).diff(),'US 10y':lc(YD.us_10y).diff(),'UK 10y':lc(UG.uk_10y_par_yield).diff(),'UK 5y':lc(UG.uk_5y_par_yield).diff()}
    if trap: ch['evening quote against noon']=lg(FXd.gbp_inr_td.dropna().reindex(days,method='ffill'))-pair
    CH=pd.DataFrame({k:scaled(v) for k,v in ch.items()}); own=r['pair']
    lv=pd.DataFrame({'size 5d':np.log(np.sqrt((own**2).rolling(5).mean())+.05),'size 21d':np.log(np.sqrt((own**2).rolling(21).mean())+.05),'size 63d':np.log(np.sqrt((own**2).rolling(63).mean())+.05),'size 252d':np.log(np.sqrt((own**2).rolling(252,min_periods=200).mean())+.05),
        'rupee size 21d':np.log(np.sqrt((r['rupee']**2).rolling(21).mean())+.03),'pound size 21d':np.log(np.sqrt((r['pound']**2).rolling(21).mean())+.05),'VIX level':np.log(lc(DR.vix)),'abs today':(own.abs()/sig).clip(upper=6)})
    N=news_daily(); ND=rd('news_indexes_daily.csv'); N=N.copy(); N['geopolitical risk']=np.log(ND.gpr_daily.rolling(7).mean()).pipe(lambda x:x.set_axis(x.index+pd.Timedelta(days=7))).reindex(days,method='ffill'); N['US policy uncertainty']=np.log(ND.us_epu_daily.rolling(7).mean()).pipe(lambda x:x.set_axis(x.index+pd.Timedelta(days=2))).reindex(days,method='ffill')
    # calendar: events whose news lands in the move from t to t+1 (already announced), and events that landed today
    nx=np.zeros((n,len(KINDS))); td=np.zeros((n,len(KINDS)))
    for e in SE.itertuples():
        i=e.i-OFF; k=KINDS.index(e.kind)
        if 0<=i-1<n and e.known<=days[i-1]: nx[i-1,k]=1
        if 0<=i<n: td[i,k]=1
    CAL=pd.DataFrame(np.c_[nx,td],index=days,columns=[f'due next: {k}' for k in KINDS]+[f'today: {k}' for k in KINDS])
    nextday=np.r_[days.values[1:],(days[-1]+pd.offsets.BDay(1)).to_datetime64()]; gap=(nextday-days.values)/np.timedelta64(1,'D')
    WD=pd.DataFrame({**{f'weekday {j}':(days.dayofweek==j).astype(float) for j in range(5)},'days until next quote':gap,'month end':(pd.DatetimeIndex(nextday).month!=days.month).astype(float),'last 3 of month':((days+pd.offsets.BMonthEnd(0)-days).days<=3).astype(float)},index=days)
    WR=pd.read_csv('/mnt/project-files/gbpinr/analysis/results/weekly_record.csv'); WR.index=pd.to_datetime(WR.iloc[:,0]); WR=WR.iloc[:,1:]; WR=WR[[c for c in WR if not c.startswith('next_')]]
    SL=WR.reindex(days,method='ffill',limit=7).shift(1)
    lag=pd.concat([CH.add_suffix(' today')]+[CH.shift(k).add_suffix(f' {k}d ago') for k in (1,2)]+[(CH.rolling(5).sum()/5**.5).add_suffix(' 5d'),(CH.rolling(21).sum()/21**.5).add_suffix(' 21d')],axis=1)
    TAB=pd.concat([lag,lv,N,CAL,WD,SL.add_prefix('slow ')],axis=1).astype(float)
    n1=[c for c in N if c.endswith(' 1d') and any(c.startswith('news '+x) for x in ('vol_UK','vol_IN','tone_UK 1','tone_IN 1','conflict_oil','india_pakistan','tone_world','n_UKCB','n_INCB','n_RUPEE','n_POUND','tone_UKECON','tone_INECON'))]
    SEQ=pd.concat([CH,N[n1],lv[['abs today']]],axis=1).astype(float)
    sk=['rates: India minus UK','rates: US minus UK','yields: UK 10y minus US 10y','inflation: India minus UK','value: pound after inflation vs 5y','pair: 1m','pair: 3m','pair: 12m','pair: distance from 1y high','stress: US financial conditions','news: geopolitical risk','positions: speculators in pound','flows: RBI net dollar buying 3m','flows: India reserves 6m','trade: India current account','dollar vs emerging currencies 1m']
    STA=pd.concat([SL[sk],lv,CAL.iloc[:,:len(KINDS)],WD],axis=1).astype(float)
    a=(P_.fx.index,); gapr=(WR['rates: India minus UK'].reindex(days,method='ffill',limit=7).shift(1)).fillna(0).values/100*gap/365*100      # interest given up per day by holding pounds, per cent
    td_=FXd.gbp_inr_td.reindex(days); tdy=(100*np.log(td_)).diff().shift(-1)
    return dict(days=days,TAB=TAB,SEQ=SEQ,STA=STA,Y=Y,SG=SG,V=V,gap=gapr,td=tdy,r=pd.DataFrame(r),CH=CH,CAL=CAL)
if __name__=='__main__':
    d=build(); print(n,days[0],days[-1],{k:d[k].shape for k in ('TAB','SEQ','STA','Y')}); m=d['TAB'].loc['2006':].isna().mean(); print('missing since 2006',(100*m[m>.02]).round().to_dict()); print(d['Y'].loc['2012':].describe().round(3)); print(list(d['SEQ'].columns))
