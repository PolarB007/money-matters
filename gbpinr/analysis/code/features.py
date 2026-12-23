"""Weekly record of what was public on each Wednesday since 2006, and the outcomes that followed. Every column uses only data already published that day (publication lags from market-data/README.md)."""
from common import *
import warnings; warnings.filterwarnings('ignore')
lg=np.log; EV=C+'/ev/'
def dif(x,k): return np.r_[np.full(k,np.nan),x[k:]-x[:-k]]
def zs(x,win=156,mn=52): x=pd.Series(x); return ((x-x.rolling(win,min_periods=mn).mean())/(x.rolling(win,min_periods=mn).std()+1e-9)).values
D=fx.copy(); ld=lg(D[['gbpinr','gbpusd','usdinr','eurusd']]).diff()
rv=lambda c,n:np.sqrt((ld[c]**2).rolling(n).mean()*252).reindex(dts,method='ffill').values*100
OC=rd('other_currencies_daily.csv'); NM=rd('news_indexes_monthly.csv'); ND=rd('news_indexes_daily.csv'); CF=rd('cftc_gbp_weekly.csv'); MA=rd('macro.csv'); BP=rd('india_bop_quarterly.csv'); FS=rd('financial_stress.csv'); RB=rd('rbi_dollar_monthly.csv'); FP=rd('fpi_equity_monthly.csv'); UG=rd('uk_gilts_daily.csv')
def lagd(x,k): x=x.dropna(); y=x.copy(); y.index=y.index+pd.Timedelta(days=k); return y[~y.index.duplicated(keep='last')].reindex(dts,method='ffill').values
def quarterly_known(x,k): x=x.dropna(); y=pd.Series(x.values,index=x.index+pd.offsets.MonthBegin(3)+pd.Timedelta(days=k)); return y.reindex(dts,method='ffill').values
usd_per=[c for c in OC if c.startswith('usd_per')]; O=lg(OC); O[usd_per]=-O[usd_per]          # all as units per dollar
EMc=[c for c in OC if c[:3] in ('brl','zar','krw','mxn','thb','sgd','twd','myr','idr','cny')]; DVc=['jpy_per_usd','chf_per_usd','usd_per_aud','cad_per_usd']
em=O[EMc].mean(axis=1).reindex(dts,method='ffill').values; dv=(O[DVc].mean(axis=1).reindex(dts,method='ffill').values*4-lg(wk.eurusd.values))/5
uk,ind=CP.uk_cpi_index_bis,CP.india_cpi_index_bis; res=lg(IND.fx_reserves_ex_gold_usd_mn)
trd=IND.goods_balance_usd_derived.rolling(3).mean()/IND.goods_imports_usd.rolling(12).mean()
rer=lg(fx.gbpinr.resample('MS').mean())+lg(uk)-lg(ind); q=monthly_known(rer,20)
vix=daily(DR.vix); br=lg(lagd(DR.brent_usd_fred,5)); gold=lg(daily(DR.gold_usd_td)); spx=lg(daily(DR.sp500)); u2=daily(YD.us_2y); u10=daily(YD.us_10y); g10=daily(UG.uk_10y_par_yield); g5=daily(UG.uk_5y_par_yield)
F={'rates: India minus UK':i_in-i_uk,'rates: US minus UK':i_us-i_uk,'rates: India change 26w':dif(i_in,26),'rates: UK change 26w':dif(i_uk,26),'rates: US change 26w':dif(i_us,26),
 'yields: UK 10y minus US 10y':g10-u10,'yields: UK 5y minus US 2y change 13w':dif(g5-u2,13),'yields: US 2y change 13w':dif(u2,13),'yields: UK 10y change 13w':dif(g10,13),'yields: US curve':u10-u2,
 'inflation: India minus UK':monthly_known((lg(ind)-lg(uk)).diff(12)*100,20),'inflation: gap change 6m':monthly_known((lg(ind)-lg(uk)).diff(12).diff(6)*100,20),'value: pound after inflation vs 5y':zs(q,260,104),
 'pair: 1m':dif(s[:,2],4),'pair: 3m':dif(s[:,2],13),'pair: 12m':dif(s[:,2],52),'pound: 1m':dif(s[:,0],4),'pound: 3m':dif(s[:,0],13),'pound: 12m':dif(s[:,0],52),'rupee: 1m':dif(s[:,1],4),'rupee: 3m':dif(s[:,1],13),'rupee: 12m':dif(s[:,1],52),
 'pair: distance from 1y high':s[:,2]-pd.Series(s[:,2]).rolling(52).max().values,'dollar vs rich currencies 3m':dif(dv,13),'dollar vs emerging currencies 3m':dif(em,13),'dollar vs emerging currencies 1m':dif(em,4),
 'oil: 3m':dif(br,13),'oil: 12m':dif(br,52),'gold: 3m':dif(gold,13),'shares: US 3m':dif(spx,13),'shares: India 3m':monthly_known(lg(IND.share_price_index_oecd).diff(3),20),
 'vol: pair 1m':rv('gbpinr',21),'vol: pair 3m':rv('gbpinr',63),'vol: pair 1y':rv('gbpinr',252),'vol: pound 1m':rv('gbpusd',21),'vol: rupee 1m':rv('usdinr',21),'vol: rupee 1y':rv('usdinr',252),'fear: VIX':vix,'fear: VIX change 1m':dif(vix,4),
 'stress: US financial conditions':lagd(FS.nfci_weekly,7),'stress: St Louis index':lagd(FS.stlfsi4_weekly,7),
 'news: geopolitical risk':lagd(lg(ND.gpr_daily.rolling(28).mean()),7),'news: geopolitical risk, India':monthly_known(NM.gpr_india.rolling(3).mean(),10),'news: geopolitical risk, UK':monthly_known(NM.gpr_uk.rolling(3).mean(),10),'news: US policy uncertainty':lagd(lg(ND.us_epu_daily.rolling(28).mean()),2),
 'news: UK policy uncertainty':monthly_known(lg(NM.epu_uk.rolling(3).mean()),20),'news: India policy uncertainty':monthly_known(lg(NM.epu_india.rolling(3).mean()),40),'news: trade policy uncertainty':monthly_known(lg(1+NM.trade_policy_uncertainty.rolling(3).mean()),40),
 'positions: speculators in pound':lagd(CF.noncomm_net_derived/CF.open_interest,3),'positions: change 13w':dif(lagd(CF.noncomm_net_derived/CF.open_interest,3),13),
 'flows: foreign buying of Indian shares 3m':monthly_known(FP.fpi_net_equity_inr_crore.rolling(3).sum()/1e5,5),'flows: RBI net dollar buying 3m':monthly_known(RB.rbi_usd_net_purchase_mn_derived.dropna().rolling(3).sum()/1e4,55),'flows: RBI forward position':monthly_known(RB.rbi_net_forward_position_usd_mn/1e4,55),
 'flows: India reserves 6m':monthly_known(res.diff(6),45),'trade: India goods gap':monthly_known(trd,45),'trade: India current account':quarterly_known(BP.current_account_balance_usd_mn/BP.goods_balance_usd_mn.abs(),90),'trade: UK goods gap':monthly_known((MA.uk_goods_exports_usd-MA.uk_goods_imports_usd).rolling(3).sum()/MA.uk_goods_imports_usd.rolling(3).sum(),45),
 'economy: UK jobless rate change 6m':monthly_known(MA.uk_unemployment_pct.dropna().diff(6),45),'economy: UK growth':quarterly_known(MA.uk_real_gdp_qoq_pct,45),'season: sine':np.sin(2*np.pi*dts.dayofyear/365.25),'season: cosine':np.cos(2*np.pi*dts.dayofyear/365.25)}
def events():
    e=pd.read_csv(EV+'events.csv')[['date','event','category']]; k=pd.read_csv(EV+'events_checked.csv'); k=k[k.status!='not found'][['date','event','category']]
    e=pd.concat([e,k],ignore_index=True); e['when']=[pd.Timestamp(d) if len(d)==10 else pd.Timestamp(d)+pd.offsets.MonthEnd(0) for d in e.date.astype(str)]
    return e.drop_duplicates(['when','category']).sort_values('when').reset_index(drop=True)
E=events(); nonrate=[c for c in E.category.unique() if 'policy_rate' not in c]
for c in ('geopolitical_oil','financial_stress','uk_politics','india_politics','rbi_fx_action','trade_tariffs','pandemic'):
    t=E.loc[E.category==c,'when'].values; age=(dts.values[:,None]-t[None])/np.timedelta64(7,'D'); F['events: '+c]=np.where(age>=0,.5**(age/8),0).sum(1)
X=pd.DataFrame(F,index=dts); IX=np.where(dts>=pd.Timestamp('2006-01-04'))[0]
HZ=(4,13,26,52); Y=np.full((len(dts),4),np.nan)
for k,H in enumerate(HZ): Y[:-H,k]=100*(s[H:,2]-s[:-H,2])
if __name__=='__main__':
    q=X.loc['2006':]; print(X.shape,len(E)); print('missing share',(100*q.isna().mean()).round(0)[lambda v:v>0].to_dict()); print(EMc,DVc)
    q.assign(**{f'next_{H}w_pct':Y[IX,k] for k,H in enumerate(HZ)}).round(4).to_csv('/mnt/project-files/gbpinr/analysis/results/weekly_record.csv')
