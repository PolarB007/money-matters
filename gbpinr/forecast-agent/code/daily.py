"""The daily run of the news-reading risk agent. Three steps (see RUNBOOK.md):
  python daily.py data 2026-12-30     new rates, model odds, scenarios, event days, past situations, headline sheet
  (then the AI writes ledger/news/<day>.json and ledger/ai/<day>.json)
  python daily.py save 2026-12-30     adds the forecast to the ledger, never changing an old line, and scores the ones that are due
  python daily.py page 2026-12-30     writes the files the page reads into page/data/
  python daily.py dates 2026-12-30    lists the event dates that need another look"""
import sys,os,json,subprocess,datetime; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
FA='/mnt/project-files/gbpinr/forecast-agent/'; LG=FA+'ledger/'; PD='/mnt/project-files/gbpinr/page/data/'
NM={'5':'1 week','21':'1 month','63':'3 months'}; SC=dict(quiet='Little change',up_rupee='Pound dearer, rupee leads',up_pound='Pound dearer, pound leads',down_rupee='Pound cheaper, rupee leads',down_pound='Pound cheaper, pound leads')
nice=lambda d:f'{int(d[8:])} {datetime.date.fromisoformat(d):%B %Y}'; short=lambda d:f'{int(d[8:])} {datetime.date.fromisoformat(d):%b}'
def data(day):
    for a in (['refresh.py'],['live.py',LG+f'live/{day}.json'],['past.py'],['sheet.py',day,LG+f'live/{day}_sheet.json']): r=subprocess.run([sys.executable,HERE+'/'+a[0]]+a[1:],capture_output=True,text=True); print(a[0],'ok' if r.returncode==0 else 'FAILED '+r.stderr[-600:])
def save(day):
    import pandas as pd
    f=LG+'forecasts.csv'; old=pd.read_csv(f,dtype={'made':str}) if os.path.exists(f) else pd.DataFrame(columns=['made'])
    L=json.load(open(LG+f'live/{day}.json')); a=LG+f'ai/{day}.json'; A=json.load(open(a)) if os.path.exists(a) else {}
    if (old.made==day).any(): print('already in the ledger, left as it is')
    else:
        R=[]
        for h,e in L['h'].items():
            s={x['name']:x['p'] for x in e.get('scenarios',[])}; R.append(dict(made=day,rates_to=L['made_from'],start=round(L['spot'],3),usdinr=round(L['usdinr'],4),gbpusd=round(L['gbpusd'],5),h=int(h),until=e['end'],cut=e['cut'],p=round(e['p_big'],4),p_same=round(e['p_fixed'],4),p_5y=round(e['p_5y'],4),p_ai=round(A[h]/100,4) if h in A else None,lo80=round(e['r80'][0],2),hi80=round(e['r80'][1],2),lo50=round(e['r50'][0],2),hi50=round(e['r50'][1],2),width=round(e['width'],4),nu=round(e['nu'],3),**{'s_'+k:round(s[k],4) if s else None for k in SC}))
        (pd.concat([old,pd.DataFrame(R)],ignore_index=True) if len(old) else pd.DataFrame(R)).to_csv(f,index=False); g=LG+'event_days.csv'; o=pd.read_csv(g) if os.path.exists(g) else pd.DataFrame(); pd.concat(([o] if len(o) else [])+[pd.DataFrame([dict(made=day,date=x['date'],events=' and '.join(x['events']),p=round(x['p1'],4),p_ordinary=round(L['p1_ordinary'],4)) for x in L['days']])],ignore_index=True).to_csv(g,index=False); print('saved',len(R),'forecasts')
    score()
def score():
    """A forecast is due once the rate h trading days after its last rate is known. Move measured from the start rate it was saved with. Federal Reserve noon rate where published, else the market close in live_rates.csv."""
    import numpy as np,pandas as pd; from scenarios import fx,days,n,classify,NAMES
    F=pd.read_csv(LG+'forecasts.csv',dtype={'made':str}); R=[]; fed=pd.read_csv(FA+'data/h10/DEXINUS.csv'); fed=pd.to_datetime(fed[pd.to_numeric(fed.iloc[:,1],errors='coerce').notna()].iloc[-1,0])
    for r in F.itertuples():
        i=int(np.searchsorted(days.values,np.datetime64(r.rates_to))); j=i+r.h
        if days[min(i,n-1)]!=pd.Timestamp(r.rates_to) or j>=n: continue
        e=float(fx.gbpinr.iloc[j]); x=100*np.log(e/r.start); b=float(abs(x)>r.cut); g=100*np.log(fx.gbpusd.iloc[j]/r.gbpusd); q=-100*np.log(fx.usdinr.iloc[j]/r.usdinr); c=NAMES[int(classify(np.array([g]),np.array([q]),r.h)[0])] if r.h>5 else ''
        R.append(dict(made=r.made,h=r.h,on=str(days[j].date()),end=round(e,3),move=round(100*(e/r.start-1),2),big=int(b),inside80=int(r.lo80<=e<=r.hi80),scenario=c,final=int(days[j]<=fed),brier=round((r.p-b)**2,4),brier_same=round((r.p_same-b)**2,4),brier_5y=round((r.p_5y-b)**2,4),brier_ai=round((r.p_ai-b)**2,4) if r.p_ai==r.p_ai else None))
    pd.DataFrame(R,columns=['made','h','on','end','move','big','inside80','scenario','final','brier','brier_same','brier_5y','brier_ai']).to_csv(LG+'outcomes.csv',index=False); print('scored so far',len(R))
def record(O):
    """Daily forecasts overlap, so the text counts the different weeks they were made in, not only the forecasts."""
    if not len(O): return 'No result is due yet.'
    import pandas as pd
    w=pd.to_datetime(O.made).dt.to_period('W').nunique(); b=int(O.big.sum()); g=100*(1-O.brier.sum()/O.brier_same.sum()); many=lambda k,a,c:f'{k} {a if k==1 else c}'
    return f"{many(len(O),'result','results')} so far, from forecasts made in {many(w,'week','different weeks')}. {many(b,'was a big move','were big moves')}. The agent's odds have scored {abs(g):.0f}% {'better' if g>=0 else 'worse'} than the usual odds"+(', but that is far too little to go on.' if w<150 else '.')
def since(F,day):
    o=F[(F.made<day)&(F.h==21)].sort_values('made'); return 'This was its first run.' if not len(o) else f"The run before, on {nice(o.made.iloc[-1])}, said {round(100*o.p.iloc[-1])}%."
def watch(day):
    """Dated events with no tested odds (data/watch_events.csv), from today on. Loose windows of more than 100 days go last."""
    import csv
    d=datetime.date.fromisoformat; R=[]
    for r in csv.DictReader(open(FA+'data/watch_events.csv')):
        a=r['date']; b=r['date_end'] or a
        if b<day: continue
        long=(d(b)-d(a)).days>100; month=a[8:]=='01' and (d(b)+datetime.timedelta(1)).day==1 and a!=b
        when=('Some time in '+a[:4] if a[5:]=='01-01' and b[5:]=='12-31' else f'{d(a):%b} to {d(b):%b %Y}') if month else short(a)+' '+a[:4] if a==b else f'{int(a[8:])} to {short(b)} {b[:4]}' if a[:7]==b[:7] else f'{short(a)} to {short(b)} {b[:4]}'
        R.append((long,max(a,day) if not long else b,dict(key=a+' '+r['event'],when=when,area=r['area'],event=r['event'],why=r['why'],status=dict(confirmed='Set',expected='Expected',window='Not fixed yet')[r['status']],link=r['link'],source=r['source'])))
    return [x[2] for x in sorted(R,key=lambda x:x[:2])]
def dates(day):
    """What the date check has to look at today: python daily.py dates DAY"""
    import csv
    end=str(datetime.date.fromisoformat(day)+datetime.timedelta(30)); old=str(datetime.date.fromisoformat(day)-datetime.timedelta(7)); S=[r for r in csv.DictReader(open(FA+'data/scheduled_events.csv')) if r['date']>=day]; last={}
    print('Next 30 days, with tested odds:'); [print(' ',r['date'],r['type'],'|',r['note'],'|',r['source_link']) for r in S if r['date']<=end]
    print('Next 30 days, watched, last checked over a week ago (open the link again):'); [print(' ',r['date'],r['event'],'|',r['link']) for r in csv.DictReader(open(FA+'data/watch_events.csv')) if day<=(r['date_end'] or r['date']) and r['date']<=end and r['checked']<old]
    for r in S: last[r['type']]=r['date']
    print('Last date known for each kind (find more when it is under 90 days away):',last)
def page(day):
    import pandas as pd
    os.makedirs(PD,exist_ok=True); L=json.load(open(LG+f'live/{day}.json')); N=json.load(open(LG+f'news/{day}.json')); F=pd.read_csv(LG+'forecasts.csv',dtype={'made':str}); O=pd.read_csv(LG+'outcomes.csv',dtype={'made':str}); P=pd.read_csv(FA+'results/past_situations.csv'); me=open(os.path.abspath(__file__)).read(); src=[dict(label='daily.py',value=me,type='code',lang='python'),dict(label='Rates used to',value=L['made_from'])]
    W=lambda k,rows:json.dump(dict(rows=rows,meta=src),open(PD+k+'.json','w'),ensure_ascii=False); r1=lambda v:round(100*v); T=F[F.made==day].set_index('h')
    q=T.p[21]/T.p_same[21]; lev='much lower than' if q<.6 else 'a little lower than' if q<.9 else 'about the same as' if q<=1.1 else 'a little higher than' if q<=1.5 else 'much higher than'
    D=[x for x in L['days'] if x['p1']/L['p1_ordinary']>1.05]; top=max((x for x in D if x['date']<=L['h']['63']['end']),key=lambda x:x['p1']); S={x['name']:x for x in L['h']['21']['scenarios']}
    due=F[~F.set_index(['made','h']).index.isin(O.set_index(['made','h']).index)].until.min(); W('agentnow',[dict(made=nice(day),rates_to=nice(L['made_from']),spot=f"{L['spot']:.2f}",usdinr=f"{L['usdinr']:.2f}",gbpusd=f"{L['gbpusd']:.4f}",p_month=r1(T.p[21]),p_same=r1(T.p_same[21]),level=lev,until=nice(T.until[21]),until3=nice(T.until[63]),ordinary=r1(L['p1_ordinary']),quiet=r1(S['quiet']['p']),n_saved=len(F),n_scored=len(O),next_due=nice(due),driver=N.get('summary',''),top_day=nice(top['date']),top_event=' and '.join(top['events']),top_chance=r1(top['p1']),record=record(O),since=since(F,day))])
    W('agentodds',[dict(horizon=NM[str(h)],until=T.until[h],cut=T.cut[h],agent=r1(T.p[h]),same=r1(T.p_same[h]),last5=r1(T.p_5y[h]),ai=None if T.p_ai[h]!=T.p_ai[h] else r1(T.p_ai[h]),lo=round(T.lo80[h],1),hi=round(T.hi80[h],1)) for h in T.index])
    W('agentscen',[dict(key=f'{h}-{x["name"]}',horizon=NM[h],name=SC[x['name']],p=r1(x['p']),lo=round(x['lo'],1),hi=round(x['hi'],1),cause=N['scenarios'][x['name']]['cause'],before=N['scenarios'][x['name']]['before']) for h in ('21','63') for x in L['h'][h]['scenarios']])
    W('agentdays',[dict(date=x['date'],event=' and '.join(x['events']),chance=r1(x['p1']),usual=r1(L['p1_ordinary']),times=round(x['p1']/L['p1_ordinary'],1),expected='expected date' if any('expected' in str(z) or 'tentative' in str(z) for z in x['notes']) else '',link=x['sources'][0],source='Date') for x in D])
    W('agentnews',N['items']); W('agentwatch',watch(day))
    W('agentpast',[dict(situation=x.situation.replace('Pound-rupee','Pound–rupee'),now='Yes' if x.now else 'No',times=int(x.times),week=f'{x.big_5} of {x.n_5}',week_pc=r1(x.big_5/x.n_5),week_usual=r1(x.usual_5),month=f'{x.big_21} of {x.n_21}',month_pc=r1(x.big_21/x.n_21),month_usual=r1(x.usual_21)) for x in P.itertuples()])
    M=F.merge(O,on=['made','h'],how='left').sort_values(['made','h'],ascending=[False,True]); last=sorted(F.made.unique())[-5:]; done=M[M.end.notna()].sort_values(['on','h'],ascending=[False,True]).head(30); M=pd.concat([M[M.end.isna()&M.made.isin(last)],done]); W('agentlog',[dict(key=f'{x.made}-{x.h}',made=x.made,until=x.until,start=round(x.start,1),cut=x.cut,agent=r1(x.p),same=r1(x.p_same),ai=None if x.p_ai!=x.p_ai else r1(x.p_ai),range=f'₹{x.lo80:.1f} to ₹{x.hi80:.1f}',result='Open' if x.end!=x.end else f'₹{x.end:.1f}, {x.move:+.1f}%'.replace('-','−'),verdict='' if x.end!=x.end else ('Big move' if x.big else 'No big move')+(', inside the range' if x.inside80 else ', outside the range')) for x in M.itertuples()])
    print('page files written:',sorted(os.listdir(PD)))
if __name__=='__main__': dict(data=data,save=save,page=page,dates=dates)[sys.argv[1]](*sys.argv[2:])
