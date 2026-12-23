"""Fetch the newest Federal Reserve daily rates (free, FRED). Run first on every run."""
import urllib.request,os,csv,io,sys
FA='/mnt/project-files/gbpinr/forecast-agent/data/'
ids=[f[:-4] for f in os.listdir(FA+'h10') if f.endswith('.csv')]
OTHER={'VIXCLS':'vix_fred','DCOILBRENTEU':'brent_fred','DTWEXBGS':'dollar_broad_fred'}
def one(i):
    try:
        t=urllib.request.urlopen('https://fred.stlouisfed.org/graph/fredgraph.csv?id='+i,timeout=60).read().decode(); r=list(csv.reader(io.StringIO(t)))
        if len(r)<1000 or r[0][0]!='observation_date': raise ValueError('unexpected answer')
        p=FA+(OTHER[i] if i in OTHER else 'h10/'+i)+'.csv'; open(p,'w').write(t); print(i,r[-1])
    except Exception as e: print(i,'kept old file:',repr(e)[:100])
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex: list(ex.map(one,sorted(ids)+list(OTHER)))
