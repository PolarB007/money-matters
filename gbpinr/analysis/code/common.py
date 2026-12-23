"""Shared inputs for the GBP/INR study. Weekly rate = last quote up to each Wednesday. All horizons are weeks; moves are log changes.
Inputs are the files collected in market-data/: Federal Reserve H.10 daily rates, BIS policy rates and consumer prices, FRED/OECD yields, Brent, VIX, gold, S&P 500, Indian reserves and trade."""
import os, numpy as np, pandas as pd
ROOT=os.environ.get('CS_WORKDIR','.'); C=ROOT+'/.cache'; MD=C+'/md/'
SPOT,GBPUSD=118.0,1.277; TODAY=pd.Timestamp('2026-12-21')      # mid-market quotes read on 21 Dec 2026
IN_RATE,UK_RATE=6.0,4.0                                        # policy rates on 21 Dec 2026 (RBI raised to 6% on 4 Dec, not yet in the BIS file)
rd=lambda f:pd.read_csv(MD+f,parse_dates=['date']).set_index('date')
FX,DR,PR,RM,CP,IND,YD=[rd(f) for f in ('fx_daily.csv','drivers_daily.csv','policy_rates.csv','rates_monthly.csv','cpi_monthly.csv','india_monthly.csv','yields_daily.csv')]
fx=pd.DataFrame({'usdinr':FX.usd_inr_h10,'gbpusd':FX.usd_per_gbp_h10,'eurusd':FX.usd_per_eur_h10,'usdcny':FX.usd_cny_h10}).loc['1993-03-01':]
BAD=pd.to_datetime(['2007-10-09','2008-07-25','2008-08-29','2010-08-20','2011-12-02','2012-09-14','2014-08-29'])   # one-day dollar-rupee prints 1.2% to 2.5% away from the second source (usual gap 0.14%) that reverse the next day: misprints, none on a Wednesday
fx.loc[BAD,'usdinr']=np.nan
fx=fx.dropna(subset=['usdinr','gbpusd']); fx['gbpinr']=fx.usdinr*fx.gbpusd
wk=fx.resample('W-WED').last().ffill().loc[:'2026-12-16']; dts=wk.index
s=np.log(wk[['gbpusd','usdinr','gbpinr']].values); r=np.diff(s,axis=0)   # r[i]: change from week i to i+1
pol=PR.copy(); pol.loc[pd.Timestamp('2026-12-04'),'india_repo']=IN_RATE; pol=pol.sort_index().ffill()
i_in=pol.india_repo.reindex(dts,method='ffill').values; i_uk=pol.uk_bank_rate.reindex(dts,method='ffill').values; i_us=pol.us_fed_mid.reindex(dts,method='ffill').values
def monthly_known(x,lag_days):
    """A monthly series as it was public on each Wednesday: month start + one month + lag_days for publication."""
    x=x.dropna(); y=pd.Series(x.values,index=x.index+pd.offsets.MonthBegin(1)+pd.Timedelta(days=lag_days)); return y[~y.index.duplicated(keep='last')].reindex(dts,method='ffill').values
daily=lambda x:x.dropna().reindex(dts,method='ffill').values
def crps(x,y):
    """Continuous ranked probability score of a sample x for outcome y: lower is better, same units as y."""
    x=np.sort(x); n=len(x); return np.mean(np.abs(x-y))-np.sum((2*np.arange(1,n+1)-n-1)*x)/n**2
def block_ci(d,L,B=4000,seed=1,q=(2.5,97.5)):
    """Mean of d with a circular block bootstrap interval; L = block length covering the overlap."""
    d=np.asarray(d,float); n=len(d); L=min(L,n); g=np.random.default_rng(seed); nb=-(-n//L)
    ix=(g.integers(0,n,(B,nb))[:,:,None]+np.arange(L)).reshape(B,-1)[:,:n]%n
    return d.mean(),*np.percentile(d[ix].mean(1),q)
