"""Every number shown on the page, built from the saved results. One JSON list of rows per dataset, in .cache/page/."""
import json,sys
from drivers import *
import pickle, statsmodels.api as sm
O=C+'/page'; os.makedirs(O,exist_ok=True); SH='/mnt/project-files/gbpinr/'; RS=SH+'analysis/results/'
def put(name,rows):
    def cl(v):
        if isinstance(v,(np.floating,float)): return None if not np.isfinite(v) else float(v)
        if isinstance(v,(np.integer,)): return int(v)
        return v
    rows=[{k:cl(v) for k,v in r_.items()} for r_ in rows]; json.dump(rows,open(f'{O}/{name}.json','w'),ensure_ascii=False,separators=(',',':')); print(name,len(rows),os.path.getsize(f'{O}/{name}.json')//1024,'KB',rows[0])
R1=lambda v,n=1:round(float(v),n)
t=pickle.load(open(C+'/today.pkl','rb')); H0=pd.Timestamp('2026-12-21')
# history: weekly from January 2006, plus today's quote
h=wk.loc['2005-12-28':,['gbpinr','usdinr','gbpusd']]; rows=[dict(date=str(d.date()),pound_rupee=R1(a,2),dollar_rupee=R1(b,2),pound_dollar=R1(c,3)) for d,a,b,c in h.itertuples()]; rows.append(dict(date='2026-12-21',pound_rupee=SPOT,dollar_rupee=R1(SPOT/GBPUSD,2),pound_dollar=GBPUSD)); put('history',rows)
put('fan',[dict(week=i,date=str((H0+pd.Timedelta(weeks=i)).date()),**{f'q{q}':R1(v,1) for q,v in zip((5,10,25,50,75,90,95),t['fan'][i])}) for i in range(105)])
lab={13:'In 3 months',26:'In 6 months',52:'In 1 year',104:'In 2 years'}
put('odds',[dict(horizon=lab[k],lo=R1(t['fan'][k][1]),hi=R1(t['fan'][k][5]),below110=round(t['below'][k][110]),below115=round(t['below'][k][115]),above121=round(100-t['below'][k][121]),above125=round(100-t['below'][k][125]),above130=round(100-t['below'][k][130])) for k in lab])
put('touch',[dict(horizon={13:'Within 3 months',26:'Within 6 months',52:'Within 1 year'}[k],down110=round(v[('down',110)]),down112=round(v[('down',112)]),down115=round(v[('down',115)]),up121=round(v[('up',121)]),up125=round(v[('up',125)]),up130=round(v[('up',130)])) for k,v in t['touch'].items()])
put('paths',[dict(week=i,v=' '.join('%.1f'%x for x in t['paths'][:,i])) for i in range(105)])
# shares of weekly movement
rows=[]
import split as SP
wd=SP.ds.resample('W-WED').sum()
for a,b,l in (('2006','2013','2006 to 2013'),('2014','2021','2014 to 2021'),('2022','2024','2022 to 2024'),('2025','2026','2025 and 2026')):
    q=wd.loc[a:b,['world','uk','india']]; T=q.sum(axis=1); rows.append(dict(period=l,**{k:round(100*q[k].cov(T)/T.var()) for k in q},typical_week=R1(100*T.std(),2)))
put('shares',rows)
# pull of each force, four-week changes
rows=[]
for f,l,u in (('World dollar (rich currencies)','Dollar up 2% against rich-country currencies',np.log(1.02)),('US shares','US shares fall 10%',np.log(.9)),('Market fear (VIX)','Fear index (VIX) up 10 points',1),('Gold','Gold up 10%',np.log(1.1)),('Oil (Brent)','Oil up 10%',np.log(1.1)),('US 2-year yield','US two-year yield up half a point',.5)):
    o={}
    for a,b,n in (('2006','2026','all'),('2022','2026','recent')):
        for leg in ('gbpinr','gbpusd','usdinr'):
            m=sm.OLS(Y4[leg].loc[a:b],sm.add_constant(F4[f].loc[a:b])).fit(cov_type='HAC',cov_kwds={'maxlags':3}); o[f'{leg}_{n}']=R1(m.params.iloc[1]*u,1); o[f't_{leg}_{n}']=R1(m.tvalues.iloc[1],1); o[f'n_{n}']=int(m.nobs)
    rows.append(dict(force=l,pair=o['gbpinr_all'],pound=o['gbpusd_all'],dollar_rupee=o['usdinr_all'],pair_recent=o['gbpinr_recent'],clear='yes' if abs(o['t_gbpinr_all'])>=2 else 'no',clear_recent='yes' if abs(o['t_gbpinr_recent'])>=2 else 'no',**{k:v for k,v in o.items() if k[:2] in ('t_','n_')}))
put('forces',rows)
v,tot,n=shapley(Y4['gbpinr'].loc['2006':].values,F4.loc['2006':].values); tot3=tot; print('all forces together explain',tot,n)
# event types
e=pd.read_csv(RS+'event_tests.csv'); print(e[['event','n','size','usual','q_size','mean_pair','agree_pound','agree_rupee','after_13w','usual_13w','q_after_13w']].round(2).to_string())
put('eventtypes',[dict(event=x.event,n=int(x.n),size=R1(x['size'],2),usual=R1(x.usual,2),ratio=R1(x['size']/x.usual,1),clear='yes' if x.q_size<.05 else 'no',after13=R1(x.after_13w,1),usual13=R1(x.usual_13w,1)) for _,x in e.sort_values('size',ascending=False).iterrows()])
# realism
z=pd.read_csv(RS+'sim_realism.csv'); z.columns=['m','lo','mid','hi','real','pct']; nm={'weekly sd %':('Typical weekly move, %',2),'worst week %':('Worst week, %',1),'best week %':('Best week, %',1),'52w change sd %':('Typical one-year move, %',1),'trend %/yr':('Trend, % a year',1),'deepest fall %':('Deepest fall from a peak, %',0),'turns of 5% or more':('Swings of 5% or more',0),'corr |move| 1 week apart':('Do big weeks cluster? (0 = no)',2)}
put('realism',[dict(measure=nm[x.m][0],real=R1(x.real,nm[x.m][1]),mid=R1(x.mid,nm[x.m][1]),lo=R1(x.lo,nm[x.m][1]),hi=R1(x.hi,nm[x.m][1])) for x in z.itertuples() if x.m in nm])
# skill of every forecaster against 'no change', tested 2012-2026
QS=np.array([.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95]); cq=lambda q,y:2*np.mean(np.maximum(QS*(y[:,None]-q),(QS-1)*(y[:,None]-q)),1)
import model as MO
M=pickle.load(open(C+'/model_oos.pkl','rb')); SO=pd.read_csv(RS+'sim_forecast_scores.csv'); rows=[]
for k,H in enumerate(MO.HZ):
    te=np.concatenate([o[('flat',H)][0] for o in M]); y=MO.Ya[te,k]; ok=np.isfinite(y); f0=cq(np.concatenate([o[('flat',H)][1] for o in M])[ok],y[ok])
    for nme,l in (('trend','Long-run trend'),('linear','Linear model, 68 inputs'),('trees','Decision trees'),('neural','Neural network'),('blend','Average of the models')):
        d=f0-cq(np.concatenate([o[(nme,H)][1] for o in M])[ok],y[ok]); b,lo,hi=block_ci(d,2*H); rows.append(dict(horizon=f'{H} weeks',model=l,skill=R1(100*b/f0.mean()),lo=R1(100*lo/f0.mean()),hi=R1(100*hi/f0.mean()),n=int(ok.sum())))
    x=SO[(SO.H==H)&(SO.period=='2012-2026')&(SO.model=='full')].iloc[0]; rows.append(dict(horizon=f'{H} weeks',model='Simulated market',skill=R1(x.skill),lo=R1(x.lo),hi=R1(x.hi),n=int(x.n)))
put('skill',rows); print(pd.DataFrame(rows).to_string())
c=pd.read_csv(RS+'range_calibration.csv'); put('calibration',[dict(horizon=f'{int(x.H)} weeks',in80=round(x.cal80),in90=round(x.cal90),raw80=round(x.raw80),n=int(x.n)) for x in c.itertuples()])
# trading rules
q=pd.read_csv(RS+'trading_rules.csv'); print(q.round(1).to_string()); put('trading',[dict(rule=x.rule,start=str(x.start)[:4],per_year=R1(x.per_year),lo=R1(x.lo),hi=R1(x.hi),worst_fall=round(100*(np.exp(x.worst_fall/100)-1)),first=R1(x.first_half),second=R1(x.second_half)) for x in q.itertuples()])

# FACTS: single numbers quoted in sentences
import env as E_
f={}; q52=t['fan'][52]; f.update(spot='%.1f'%SPOT,lo52=R1(q52[1]),hi52=R1(q52[5]),med52=R1(q52[3]),lo52r=round(q52[1]),hi52r=round(q52[5]))
src=open(os.path.dirname(os.path.abspath(__file__))+'/second_look.py').read(); src=src[:src.index('# (b) pooled')].replace("print(","_p("); L=[]; ns={'_p':lambda *a:L.append(a)}; exec(compile(src,'second_look_a','exec'),ns); a=[x for x in L if x[0]==13][0]; nums=[float(z) for z in __import__('re').findall(r'\d+\.\d+',a[1])]; now=[x for x in L if str(x[0]).startswith('forecast now')][0][0]; nn_=[float(z) for z in __import__('re').findall(r'\d+\.?\d*',now)]; print(a,now)
f.update(mv_calm=R1(nums[0]),mv_jumpy=R1(nums[2]),vol_now=nn_[1],vol_avg=nn_[2]); s2=pickle.load(open(C+'/second.pkl','rb')); vv=s2['vol'].query("H==13 and method=='model'").iloc[0]; f.update(vol_r2=round(vv.r2),vol_lo=round(vv.lo),vol_hi=round(vv.hi)); pl=s2['planted'].query('H==4').set_index('planted_r2').found; f.update(pl_20=round(pl[20.0]),pl_10=int(np.floor(pl[10.0]+.5)))
f['storm_share']=round(100*E_.Market(len(dts)-1).F[E_.START:,1].mean()); q=wd.loc['2006':'2026',['world','uk','india']]; T=q.sum(axis=1); f.update({'sh_'+k:round(100*q[k].cov(T)/T.var()) for k in q}); f['r2_forces']=round(tot3)
b_=e[e.event=='Bank of England raises'].iloc[0]; f.update(boe_up=round(b_.agree_pound),boe_n=int(b_.n)); TR=pd.read_csv(RS+'trading_rules.csv').set_index('rule'); c1=TR.loc['Hold rupees, short pound (carry)']; b1=TR.iloc[0]; assert TR.index[0]=='Trained model: linear'; f.update(tr_nn=R1(TR.per_year['Trained model: neural net']),tr_tree=R1(TR.per_year['Trained model: trees'])); f.update(n_rules=len(TR),tr_best=R1(b1.per_year),tr_real=round(b1.chance_real),tr_carry=R1(c1.per_year),tr_carry_lo=R1(c1.lo),tr_carry_hi=R1(c1.hi),tr_carry_dd=round(100*(1-np.exp(c1.worst_fall/100)))); j=dts>='2006-01-01'; f['gap_avg']=R1((i_in-i_uk)[j].mean())
f['n_events']=len(json.load(open(O+'/events.json'))); f['bank_lo']=round(1.34*92.10); f['bank_hi']=round(1.40*100)
fw=[SPOT*(1+x)*1.0474/1.0429 for x in (.0429,.0459)]; f.update(fwd_lo=round(fw[0]),fwd_hi=round(fw[1])); f['p_bank']=round(100-np.interp(f['bank_lo'],t['fan'][52],[5,10,25,50,75,90,95])); S_=pd.read_csv(RS+'swing_split.csv'); f['n_swings']=int((S_.change.abs()>=4.95).sum())
if os.path.exists(O+'/facts_agent.json'): f.update(json.load(open(O+'/facts_agent.json')))
put('facts',[f]); print(f)
