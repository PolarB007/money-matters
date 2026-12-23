"""Agent section and hedging table for the page: datasets strategies, agentplan, agentyears, options, plus facts_agent.json. Run after evaluate.py, agent_today.py, agent_timing.py and control.py."""
import env as E_
from env import *
import json,pickle,glob
RS='/mnt/project-files/gbpinr/analysis/results/'; O=C+'/page/'; r1=lambda v,n=1:round(float(v),n)+0.
def put(name,rows): json.dump(rows,open(O+name+'.json','w'),ensure_ascii=False,separators=(',',':'),allow_nan=False); print(name,len(rows),*rows,sep='\n  ')
NAME={'all on day one':'Convert it all on day one','equal weekly instalments':'Equal weekly instalments','wait to the end':'Wait until the bill is due','half now, half spread':'Half on day one, half weekly','buy more on dips':'Buy more on dips','wait, but buy if it rises 3%':'Wait, but buy if the pound rises 3%','perfect hindsight (impossible)':'Perfect hindsight (impossible)','Agent: lowest average cost':'Agent, lowest cost','Agent: balanced':'Agent, balanced','Agent: cautious':'Agent, cautious'}
S=pd.read_csv(RS+'agent_scores.csv').set_index('strategy'); order=['Agent: lowest average cost','Agent: balanced','Agent: cautious','all on day one','half now, half spread','equal weekly instalments','buy more on dips','wait, but buy if it rises 3%','wait to the end','perfect hindsight (impossible)']
put('strategies',[dict(strategy=NAME[k],kind='agent' if k[:5]=='Agent' else 'hindsight' if 'hindsight' in k else 'rule',average=r1(S.average[k]),p10=r1(S.p10[k]),p90=r1(S.p90[k]),worst_tenth=r1(S.worst_tenth[k]),vs_equal=r1(S.vs_equal[k]),vs_lo=r1(S.vs_lo[k]),vs_hi=r1(S.vs_hi[k])) for k in order])
Y=pd.read_csv(RS+'agent_by_year.csv'); put('agentyears',[dict(year=str(int(x.year)),wait=r1(x.wait),equal=r1(x.equal),lowest=r1(x['agent0.0']),balanced=r1(x['agent0.05']),cautious=r1(x['agent0.2'])) for _,x in Y.iterrows()])
Q=pickle.load(open(C+'/plan_today.pkl','rb')); T=Q['T'].set_index('strategy'); lab={'agent 0.0':'Agent, lowest cost','agent 0.05':'Agent, balanced','agent 0.2':'Agent, cautious','all on day one':'Convert it all today','equal weekly instalments':'Equal weekly instalments','wait to the end':'Wait until the bill is due'}
put('agentplan',[dict(strategy=v,now=round(T.now[k]),by13=round(T.by13[k]),by26=round(T.by26[k]),average=r1(T.average[k]),p10=r1(T.p10[k]),p90=r1(T.p90[k])) for k,v in lab.items()])
# why the balanced agent wants what it wants today: set one input at a time to its 2006-2026 average and see how the first purchase changes
import agent as A
D=pickle.load(open(C+'/agent/2027.pkl','rb')); m=Market(len(dts)-1); E_.lp=lp.copy(); E_.lp[-1]=np.log(SPOT); N=8; i0=np.full(N,len(dts)-1); P,G,XF,J=m.run(i0,52,np.random.default_rng(1)); c,F=A.pack(P,G,XF); base=A.policy(D['grid'],D['P'],1,0,F)[:,0].mean(); mu=np.nanmean(m.X[START:],0); why={}
for j,n in enumerate(NAMES): F2=F.copy(); F2[...,j]=mu[j]; why[n]=100*(A.policy(D['grid'],D['P'],1,0,F2)[:,0].mean()-base)
f_gap=round(100*base+why['interest gap'])
print('first purchase today %.0f%%; change if this input were at its average:'%(100*base),{k:round(v,1) for k,v in why.items()}); print('inputs now',dict(zip(NAMES,F[0,0,:NF].round(2))),'mean',mu.round(2))
f=dict(ag_n=int(sum(len(pickle.load(open(x,'rb')).get('te',[])) for x in glob.glob(C+'/agent/20*.pkl'))))
for k,n in (('Agent: lowest average cost','low'),('Agent: balanced','bal'),('Agent: cautious','cau'),('wait to the end','wait'),('equal weekly instalments','eq')):
    f.update({f'ag_{n}':r1(S.average[k]),f'ag_{n}_worst':r1(S.worst_tenth[k]),f'ag_{n}_vs':r1(S.vs_equal[k]),f'ag_{n}_vlo':r1(S.vs_lo[k]),f'ag_{n}_vhi':r1(S.vs_hi[k])})
f.update(ag_wait_lo=r1(S.avg_lo['wait to the end']),ag_wait_hi=r1(S.avg_hi['wait to the end']),wait_early=r1(S.vs_2012_2016['wait to the end']),wait_late=r1(S.vs_2022_2025['wait to the end']))
t=pd.read_csv(RS+'agent_timing.csv'); t=t[t.against=='its own average timetable'].set_index('risk')
for l,n in ((0.,'low'),(.05,'bal'),(.2,'cau')): lo,hi=[float(x) for x in t.ci104[l].strip('[]').split(',')]; f.update({f'tm_{n}':r1(t.gain[l],2),f'tm_{n}_lo':r1(lo),f'tm_{n}_hi':r1(hi)})
f.update(now_bal_gap=int(f_gap),now_bal=round(T.now['agent 0.05']),now_cau=round(T.now['agent 0.2']),now_low=round(T.now['agent 0.0']))
K={x['b']:x for x in pickle.load(open(C+'/control_known.pkl','rb'))}; f.update(kn_r2=round(K[.002]['r2']),kn_gain=r1(K[.002]['calendar0.0']-K[.002]['agent0.0']),kn_zero=r1(K[0.]['calendar0.0']-K[0.]['agent0.0'])+0.)
H=[]
for x in sorted(glob.glob(C+'/control/hidden_*.npz')):
    b,k=x[:-4].split('hidden_')[1].split('_'); d=np.load(x)['twin'][:,1].astype(float); z,lo,hi=block_ci(d,104,B=1000,q=(5,95)); H.append(dict(b=float(b),rep=int(k),gain=-z,lo=-hi,hi=-lo))
H=pd.DataFrame(H); print(H.round(2).to_string())
V=pd.read_csv(RS+'agent_value_of_looking.csv').set_index('risk'); f['real_twin']=r1(V.real_gain[.05])
for b,n in ((0.,'0'),(.0015,'m'),(.002,'s')):
    x=H[H.b==b]
    if len(x): f.update({f'hd{n}_n':len(x),f'hd{n}_found':int((x.lo>0).sum()),f'hd{n}_gain':r1(x.gain.mean()),f'hd{n}_min':r1(x.gain.min()),f'hd{n}_max':r1(x.gain.max())})
f['kn_r2m']=round(K[.0015]['r2'])
json.dump(f,open(O+'facts_agent.json','w')); print(f)
g=lambda k:(f"{T.average[k]:+.1f}%".replace('-','−'),f"{T.p10[k]:+.1f}% to {T.p90[k]:+.1f}%".replace('-','−')); fw=Q['forward_cost']; hf='https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=13773&Mode=0'
opt=[('Convert it all now','0%','Fixed','Anyone with the rupees ready, within the yearly limits below','If the pound falls you miss out. Put the pounds in a savings account: the best one-year fix was 5.8% on 21 December.','https://www.which.co.uk/money/savings-and-isas/savings-accounts/how-to-find-the-best-savings-account-aAWTh2N0jTx5','Which?'),
('Half now, half in weekly parts',*g('half now, half spread'),'Anyone','Halves the swings compared with instalments, and the gains too. Many small transfers cost more in fixed fees.','',''),
('Equal instalments, every four weeks',*g('equal four-weekly instalments'),'Anyone, and it suits money that arrives monthly','You pay close to the year\'s average rate, whatever it turns out to be.','',''),
('Wait until the bill is due',*g('wait to the end'),'Anyone','The full risk is yours. Rupee interest pays for part of it.','',''),
('Earn or hold pounds','No conversion needed','Fixed','Anyone with pound income','The cheapest hedge there is: pounds you earn and spend never need converting.','',''),
('One-year pound deposit in India, called FCNR(B)','Depends on the rate','Fixed','Non-residents (NRIs) only','Protects against the rupee, but pays about 3% to 4%, less than UK savings. Published rates disagree, so check with the bank.','https://www.policybazaar.com/fd-interest-rates/state-bank-of-india-fd-rates/fcnr/','Policybazaar'),
('Bank forward contract, one year',f'about +{100*(sum(fw)/2-1):.0f}%','Fixed','RBI rules allow it for a real, contracted bill. I found no bank that publishes a small pound–rupee forward for individuals.','My estimate, before the bank\'s margin. Since 3 December banks must hold 20% of such deals with the RBI, which is likely to raise the price.',hf,'RBI'),
('Pound–rupee futures on the NSE','Close to a forward','Mostly fixed','Needs a real pound bill not hedged elsewhere, with records kept','Contracts of £1,000 that pay out in rupees, so you still convert at the end. You also post a deposit and settle gains and losses daily. I could not find how easily this contract trades.','https://www.nseindia.in/static/products-services/currency-derivatives-contract-specification-inr','NSE')]
put('options',[dict(zip(('option','average','range','who','catch','link','source'),o)) for o in opt])
