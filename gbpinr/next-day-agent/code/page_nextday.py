"""Writes the page's three next-day datasets from this test's results: page/data/nextday.json, nextfacts.json, nextchecks.json. Run after final.py and checks.py."""
import json,pandas as pd,numpy as np
RS='/mnt/project-files/gbpinr/next-day-agent/results/'; PD='/mnt/project-files/gbpinr/page/data/'; C_='/mnt/project-files/gbpinr/next-day-agent/code/'
T=pd.read_csv(RS+'final_2020_2026.csv').set_index('method'); A=pd.read_csv(RS+'final_2012_2019.csv').set_index('method'); K=pd.read_csv(RS+'checks_trap.csv'); M=pd.read_csv(RS+'checks_memorising.csv').set_index('model'); G=pd.read_csv(RS+'checks_planted.csv'); S=pd.read_csv(RS+'size_sorting.csv').set_index('method'); P=pd.read_csv(RS+'daily_predictions.csv'); B=json.load(open(RS+'best_of.json'))
meta=[dict(label=f,value=open(C_+f).read(),type='code',lang='python') for f in ('final.py','score.py')]
W=lambda k,r:(json.dump(dict(rows=r,meta=meta),open(PD+k+'.json','w'),ensure_ascii=False,allow_nan=False),print(k,json.dumps(r,ensure_ascii=False)[:1800]))
NM=[('reward','Reward agent (your idea)'),('lstm','Neural net that reads 30 days in order (LSTM)'),('transformer','Neural net trained on 48 currency pairs (transformer)'),('trees','Decision trees'),('linear','Linear model'),('words','Words in news headlines'),('blend','Average of the first five')]
r2=lambda v:round(float(v)+0.0,2); r1=lambda v:round(float(v)+0.0,1)
W('nextday',[dict(method=n,points=r2(T.points[k]),lo=r2(T.pts_lo[k]),hi=r2(T.pts_hi[k]),right=r1(T.right[k]),right_lo=r1(T.right_lo[k]),right_hi=r1(T.right_hi[k]),days=int(T.days[k])) for k,n in NM])
q=P[P.next_day>='2020-01-01']; F=pd.read_csv('/mnt/project-files/gbpinr/forecast-agent/data/h10/DEXINUS.csv',index_col=0).iloc[:,0].astype(float)*pd.read_csv('/mnt/project-files/gbpinr/forecast-agent/data/h10/DEXUSUK.csv',index_col=0).iloc[:,0].astype(float); y=100*np.log(F.reindex(q.next_day).values/F.reindex(q.day).values); miss=lambda c:np.mean(np.abs(np.abs(y)-q[c].values))*100
ma=float(miss('lstm_size')); us=ma+T.size_vs_usual['lstm']; mo=ma+T.size_vs_recent['lstm']; L='rule: past average'
pl=lambda kind,p,m:G[(G.record==f'{kind}_{p}')&(G.method==m)].iloc[0]; found=lambda p,ms=('linear','trees','lstm'):int(sum(pl(k,p,m).found for k in ('straight','order') for m in ms)); no=G[G.record.str.startswith('none')]
f=dict(days=f"{int(T.days['reward']):,}",typical=r2(np.median(np.abs(y))),said=round(float(np.median(np.abs(q.reward_move))),3),right_old=r1(A.right['reward']),right_new=r1(T.right['reward']),right_new_lo=r1(T.right_lo['reward']),right_new_hi=r1(T.right_hi['reward']),luck=int(round(100*B['points']['luck'])),
 up=r1(T.right[L]),up_yr=r1(T.net_yr[L]),up_lo=r1(T.net_lo[L]),up_hi=r1(T.net_hi[L]),profit=r1(T.net_yr['profit']),profit_lo=r1(T.net_lo['profit']),profit_hi=r2(T.net_hi['profit']),
 calm=r2(S.calm_fifth_typical['lstm']/100),jumpy=r2(S.jumpy_fifth_typical['lstm']/100),size_month=r1(100*(mo-ma)/mo),size_month_lo=r1(100*T.sr_lo['lstm']/mo),size_month_hi=r1(100*T.sr_hi['lstm']/mo),size_usual=r1(100*(us-ma)/us),
 f58=found(58),f55=found(55),f53=found(53),r58=found(58,('reward',)),r55=found(55,('reward',)),r53=found(53,('reward',)),false_n=int(no.found.sum()),false_of=len(no))
W('nextfacts',[f])
t=K[(K.years=='2020 to 2026')&(K.inputs=='trap')&(K.method=='trees')].iloc[0]; b=M.loc['no brakes']
W('nextchecks',[dict(test='A model allowed to memorise, on days it had studied',right=r1(b.right_studied),shows='It can learn every past day by heart.'),
 dict(test='The same model, on days it had never seen',right=r1(b.right_new),shows='What it memorised was no use the next day.'),
 dict(test='A careless test that lets in prices from a few hours after noon',right=r1(t.right),shows=f'It looks like {r1(t.net_yr):g}% a year after costs. It is false: checked against evening prices, it is right on {r1(t.right2)}% of days.'),
 dict(test='A strong pattern that I hid in the record, found by the trees',right=r1(pl('straight',58,'trees').right),shows='If a pattern this strong were there, the test would find it.')])
