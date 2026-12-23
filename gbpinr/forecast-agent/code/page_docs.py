"""Writes the page's dataset records after the data files have been uploaded.
  python page_docs.py OUTDIR agentnow=<opaque_id> agentodds=<opaque_id> ...
Then write each OUTDIR/ds_<id>.json to datasets/<id> with db_write_files (op set, ifVersion = the version read just before)."""
import sys,os,json,datetime
T=dict(agentnow=('News agent: latest run','The headline numbers of the latest forecast.'),
 agentodds=('Odds of a big move','Chance of a big pound–rupee move over 1 week, 1 month and 3 months, from the latest run.'),
 agentscen=('Five outcomes and their chances','Chances and ranges from the model. Causes are Claude\'s reading of the news.'),
 agentdays=('Days with more risk','Dated events ahead and the chance of a 1% move on the day.'),
 agentnews=('News read for the latest run','What happened, what followed similar news before, and a link to the report.'),
 agentwatch=('Other dates being watched','UK, India, trade between them and world events that could move the rate. No tested odds.'),
 buyday=('Daily buy-day check','Chance that the pound stays at or above the last close for 21 trading days, and the 90% floor.'),
 agentpast=('What followed similar situations','Counted from daily rates since 2006.'),
 agentlog=('Forecast record','Every saved forecast and, once due, its result.'),
 agenttests=('News agent against simple rules','Pound–rupee forecasts on every trading day of 2020 to 2026, made with earlier data only.'),
 agenttrust=('Stated odds and what happened','Pound–rupee forecasts on every trading day of 2020 to 2026, grouped by the odds given.'),
 agenttried=('Ideas tested for the news agent','What was tried, how it scored and whether it was kept.'))
FIXED=('agenttests','agenttrust','agenttried'); out=sys.argv[1]; os.makedirs(out,exist_ok=True); now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
for a in sys.argv[2:]:
    k,i=a.split('='); d=dict(title=T[k][0],description=T[k][1],source=dict(kind='file',url='/_blob/'+i,name=k+'.json',format='json'),updated=dict(at=now,by='Claude'))
    d.update(dict(fixed=True) if k in FIXED else dict(fixed=True,staleAfterHours=100)); json.dump(d,open(f'{out}/ds_{k}.json','w'),ensure_ascii=False)
print(sorted(os.listdir(out)))
