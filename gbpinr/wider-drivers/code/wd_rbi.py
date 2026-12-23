"""Official monthly and quarterly tables as public on each Wednesday (publication lags after the end of the period: turnover, NRI, foreign investment, money sent abroad 50 days; forward premium 5; UK trade 45, gilts 35, travel 60, mergers 75)."""
from common import *
WD='/mnt/project-files/gbpinr/wider-drivers/data/'
m=lambda f:pd.read_csv(WD+f,parse_dates=['date']).set_index('date')
T,P,N,I_,L_,TR,GI,MA_,BO=[m(f+'.csv') for f in ('fx_turnover_monthly','forward_premia_monthly','nri_deposits_monthly','foreign_investment_monthly','lrs_monthly','uk_travel_monthly','uk_india_goods','uk_ma_quarterly','boe_monthly')]
S_=lambda v:pd.Series(v,index=dts); k=lambda x,lag:S_(monthly_known(x,lag))
lt=np.log(T); net=(T.merchant_inr_sale-T.merchant_inr_purchase)/T.merchant_inr_total; res=IND.fx_reserves_ex_gold_usd_mn; r3=lambda x:x.rolling(3).sum(); yo=lambda x:np.log(x.rolling(3).sum().clip(lower=1)).diff(12)
sh=lambda x:np.arcsinh(x)   # keeps one huge month from dominating
qk=lambda x,lag:S_(pd.Series(x.dropna().values,index=x.dropna().index+pd.offsets.MonthBegin(3)+pd.Timedelta(days=lag)).reindex(dts,method='ffill').values)
R={'rupee market turnover':{'turnover vs past year':k(lt.grand_total-lt.grand_total.rolling(12).mean(),50),'customer turnover vs past year':k(lt.merchant_inr_total-lt.merchant_inr_total.rolling(12).mean(),50),'customers net dollar buying 3m':k(r3(T.merchant_inr_sale-T.merchant_inr_purchase)/r3(T.merchant_inr_total),50),'customer forward share':k(T.merchant_inr_forward/T.merchant_inr_total,50),'swap share between banks':k(T.interbank_inr_swap/T.interbank_inr_total,50)},
 'forward premium':{'3m premium':k(P.m3,5),'3m premium change 3m':k(P.m3.diff(3),5),'curve 6m minus 1m':k(P.m6-P.m1,5),'premium minus rate gap to US':k(P.m3,5)-S_(i_in-i_us)},
 'money into India':{'NRI deposits 3m':k(sh(r3(N.month_flow_usd_mn)/2000),50),'NRI deposits growth 12m':k(np.log(N.outstanding_usd_mn).diff(12),50),'net direct investment 3m':k(sh(r3(I_.net_fdi_usd_mn)/5000),50),'net portfolio money 3m':k(sh(r3(I_.net_portfolio_usd_mn)/5000),50)},
 'money out of India':{'sent abroad, growth 12m':k(yo(L_.total),50),'travel spending, growth 12m':k(yo(L_.travel),50),'studies abroad, growth 12m':k(yo(L_.studies),50),'shares and bonds abroad, growth 12m':k(yo(L_.equity_debt),50)},
 'UK money flows':{'foreign gilt buying 3m':k(r3(BO.nonresident_net_gilt_purchases_gbp_m_nsa)/1e4,35),'foreign gilt buying 12m':k(BO.nonresident_net_gilt_purchases_gbp_m_nsa.rolling(12).sum()/1e4,35),'net company takeovers 6m':qk((MA_.inward_acquisitions_of_uk_cos_gbp_m-MA_.outward_acquisitions_by_uk_cos_gbp_m).rolling(2).sum()/1e4,75),
  'UK goods trade with India, balance 6m':k((GI.iloc[:,0]-GI.iloc[:,1]).rolling(6).sum()/(GI.iloc[:,0]+GI.iloc[:,1]).rolling(6).sum(),45),'UK travel deficit 12m':k((TR.uk_spend_abroad_gbp_m_nsa-TR.overseas_spend_in_uk_gbp_m_nsa).rolling(12).sum()/1e4,60)}}
