"""Same-month relation, deals, festivals and volume around big moves."""
import sys; sys.path[:0]=['/mnt/project-files/gbpinr/wider-drivers/code']
from wd_test import *
from wd_rbi import T,P,N,I_,L_,GI,BO,MA_
RS={}
# ---- 1. what moved in the same month (monthly average rate, change on the month; no publication lag: description only)
M=pd.DataFrame({'gbpinr':np.log(fx.gbpinr),'gbpusd':np.log(fx.gbpusd),'usdinr':np.log(fx.usdinr)}).resample('MS').mean().diff()*100
mo=lambda x:np.log(x.resample('MS').mean()).diff()*100
OC=rd('other_currencies_daily.csv'); up=[c for c in OC if c.startswith('usd_per')]; OC=np.log(OC); OC[up]=-OC[up]; ocm=OC.resample('MS').mean().diff()*100; em=[c for c in OC if c[:3] in ('brl','zar','krw','mxn','thb','sgd','myr')]; dv=['jpy_per_usd','chf_per_usd','usd_per_aud','cad_per_usd']
px=PX.resample('MS').mean(); lp=np.log(px).diff()*100; sp=mo(DR.sp500.dropna()); vv=np.log(VO.resample('MS').mean()).pipe(lambda v:v-v.rolling(12).mean()); y=lambda s:s.dropna().resample('MS').mean().diff()
UG=rd('uk_gilts_daily.csv'); st=lambda x:np.arcsinh(x/x.rolling(36,min_periods=12).std().shift(1))
A={'world dollar and other currencies':pd.DataFrame({'dv':ocm[dv].mean(axis=1),'em':ocm[em].mean(axis=1),'eur':mo(FX.usd_per_eur_h10)}),
 'shares, fear and oil':pd.DataFrame({'sp':sp,'vix':y(DR.vix),'oil':mo(DR.brent_usd_fred.dropna()),'gold':mo(DR.gold_usd_td.dropna())}),
 'bonds and interest rates':pd.DataFrame({'us2':y(YD.us_2y),'us10':y(YD.us_10y),'uk5':y(UG.uk_5y_par_yield),'uk10':y(UG.uk_10y_par_yield),'emb':lp.EMB,'hyg':lp.HYG}),
 'bank shares':pd.DataFrame({'ib':lp[IB].mean(axis=1)-sp,'ub':lp[UB].mean(axis=1)-sp}),
 'fund and share volumes':pd.DataFrame({'fxb':vv.FXB,'ind':vv[IND_].mean(axis=1),'ib':vv[IB].mean(axis=1),'ub':vv[UB].mean(axis=1)}),
 'rupee market turnover':pd.DataFrame({'gt':np.log(T.grand_total)-np.log(T.grand_total).rolling(12).mean(),'net':(T.merchant_inr_sale-T.merchant_inr_purchase)/T.merchant_inr_total,'prem':P.m3.diff()}),
 'money into India':pd.DataFrame({'nri':st(N.month_flow_usd_mn),'fdi':st(I_.net_fdi_usd_mn),'pf':st(I_.net_portfolio_usd_mn),'eq':st(rd('fpi_equity_monthly.csv').fpi_net_equity_inr_crore)}),
 'money out of India':pd.DataFrame({'tr':np.log(L_.travel).diff(12),'ed':np.log(L_.studies).diff(12),'tot':np.log(L_.total).diff(12)}),
 'UK money flows and trade':pd.DataFrame({'gilt':st(BO.nonresident_net_gilt_purchases_gbp_m_nsa),'ind':(GI.iloc[:,0]-GI.iloc[:,1])/(GI.iloc[:,0]+GI.iloc[:,1])}),
 'energy and commodity prices':pd.DataFrame({c:np.log(pd.read_csv(WD+f'data/fred/{c}.csv',index_col=0,parse_dates=True).iloc[:,0]).diff()*100 for c in ('PNGASEUUSDM','PCOALAUUSDM','PPOILUSDM')})}
hol=pd.read_csv(WD+'data/holidays_raw.csv',parse_dates=['date']); hol=hol[hol.country=='IN']; ms=pd.date_range('2009-06-01','2026-10-01',freq='MS'); dm=pd.DatetimeIndex(DIW).to_period('M').to_timestamp()
A['festivals and season']=pd.DataFrame({'diw':[float(x in dm) for x in ms],'wed':ms.month.isin([11,12,1,2]).astype(float),'mar':(ms.month==3).astype(float),'aug':ms.month.isin([8,9]).astype(float)},index=ms)
def cvr2(X,yy,lam=.1):
    b=np.array([(d.year-2009)//1 for d in ms]); e=0; e0=0
    for k in np.unique(b): tr=b!=k; te=~tr; mu,sd=np.nanmean(X[tr],0),np.nanstd(X[tr],0)+1e-9; Z=np.nan_to_num(np.clip((X-mu)/sd,-4,4)); m,w=ridge(Z[tr],yy[tr],lam); e+=np.sum((yy[te]-m-Z[te]@w)**2); e0+=np.sum((yy[te]-yy[tr].mean())**2)
    return 100*(1-e/e0)
rows=[]
for leg in M:
    yy=M[leg].reindex(ms).values; allX=np.concatenate([A[g].reindex(ms).values for g in A],1); full=cvr2(allX,yy)
    for g in A:
        o=np.concatenate([A[k].reindex(ms).values for k in A if k!=g],1); rows.append(dict(leg=LEG[leg],group=g,alone=cvr2(A[g].reindex(ms).values,yy),lost_without=full-cvr2(o,yy),all_together=full,months=len(ms)))
RS['same_month']=pd.DataFrame(rows)
# ---- which single numbers go with the rupee and the pound in the same month
z=pd.concat({g:A[g].reindex(ms) for g in A},axis=1); RS['same_month_corr']=pd.DataFrame({LEG[l]:z.corrwith(M[l].reindex(ms)) for l in M}).round(3).reset_index()
# ---- 2. deals: rate move from the close before the announcement; signed so that plus = the way the deal should push
D=pd.read_csv(WD+'data/deals.csv'); D=D[D.announced.astype(str).str.len()==10].copy(); D['date']=pd.to_datetime(D.announced); L=np.log(fx)*100; days=fx.index; rows=[]
for r in D.itertuples():
    e=str(r.currency_effect).lower()
    if e.startswith('none'): continue
    leg='gbpusd' if 'gbp' in e else 'usdinr'; sg=(1 if 'buy gbp' in e else -1) if leg=='gbpusd' else (-1 if ('buy inr' in e or 'supports inr' in e) else 1); i=np.searchsorted(days,r.date)
    if i<1 or i+21>=len(days): continue
    v={h:sg*(L[leg].iloc[i-1+h]-L[leg].iloc[i-1]) for h in (2,5,21)}; w=L[leg].values; sdv={h:np.nanstd(w[max(0,i-250)+h:i]-w[max(0,i-250):i-h]) for h in (2,5,21)}; rows.append(dict(date=r.date,name=r.name,kind=r.kind,value=r.value_usd_bn,leg=LEG[leg],**{f'd{h}':v[h] for h in v},**{f'z{h}':v[h]/sdv[h] for h in v}))
DE=pd.DataFrame(rows); out=[]
for nm,q in (('all',DE),('pound deals',DE[DE.leg=='pound-dollar']),('rupee deals, share sales and index news',DE[DE.leg=='dollar-rupee'])):
    for h in (2,5,21): x=q[f'z{h}']; out.append(dict(set=nm,days=h,n=len(x),mean_pct=q[f'd{h}'].mean(),median_pct=q[f'd{h}'].median(),right_way=100*(x>0).mean(),t=x.mean()/(x.std()/np.sqrt(len(x)))))
RS['deals']=pd.DataFrame(out); RS['deal_list']=DE
# ---- 3. festivals: weekly rate change and size in festival weeks against other weeks, one value per year
yrs=range(2006,2027); w1=S.diff(); w1a=w1.abs(); out=[]
for nm,Dd,a,b in (('week of Diwali',DIW,-3,3),('4 weeks before Diwali',DIW,1,28),('4 weeks after Diwali',DIW,-28,-1),('week of Eid',EID,-3,3),('4 weeks before Eid',EID,1,28),('week of Holi',HOLI,-3,3)):
    f=ahead(Dd,a,b).values>0
    for leg in S:
        g=[(w1[leg].values[f&(dts.year==q)].mean()-w1[leg].values[~f&(dts.year==q)].mean(),w1a[leg].values[f&(dts.year==q)].mean()-w1a[leg].values[~f&(dts.year==q)].mean()) for q in yrs if (f&(dts.year==q)).any()]; g=np.array(g); t=g.mean(0)/(g.std(0,ddof=1)/np.sqrt(len(g))); out.append(dict(when=nm,leg=LEG[leg],years=len(g),change_diff=g[:,0].mean(),t_change=t[0],size_diff=g[:,1].mean(),t_size=t[1],up_years=int((g[:,0]>0).sum())))
RS['festivals']=pd.DataFrame(out)
# ---- 4. volume before, during and after big weeks
v=pd.DataFrame({'pound fund':AV.FXB,'India funds':AV[IND_].mean(axis=1),'Indian bank shares':AV[IB].mean(axis=1),'UK bank shares':AV[UB].mean(axis=1)}); out=[]
for leg in ('gbpinr','gbpusd','usdinr'):
    a=np.log(w1[leg].abs()+.1)
    for c in v:
        for k in (-4,-2,-1,0,1,2,4): q=pd.concat([v[c],a.shift(-k)],axis=1).loc['2009':].dropna(); out.append(dict(leg=LEG[leg],volume=c,move_weeks_later=k,corr=q.corr().iloc[0,1],n=len(q)))
RS['volume_timing']=pd.DataFrame(out)
if __name__=='__main__':
    pd.set_option('display.width',220)
    for k,x in RS.items(): x.round(4).to_csv(WD+f'results/{k}.csv',index=False)
    print(RS['same_month'].round(1).pivot(index='group',columns='leg',values=['alone','lost_without']).to_string()); print(RS['same_month'].groupby('leg').all_together.first())
    c=RS['same_month_corr']; print(c[(c.iloc[:,2:].abs()>.25).any(axis=1)].to_string()); print(RS['deals'].round(2).to_string()); print(RS['festivals'].round(2).to_string()); print(RS['volume_timing'].pivot_table(index=['leg','volume'],columns='move_weeks_later',values='corr').round(2).to_string())
    i=N.loc['2026':,['month_flow_usd_mn','outstanding_usd_mn']]; print(i.to_string()); print(N.loc['2013-06':'2014-02',['month_flow_usd_mn']].T.to_string()); print(fx.loc['2026-04':].resample('MS').mean()[['usdinr','gbpusd','gbpinr']].round(2).to_string())
