"""What followed similar situations before. Each situation is counted once per spell (a new one starts only 10 trading days after the last), and the share of big GBP/INR moves afterwards is set beside all other days.
Usage: python past.py   writes results/past_situations.csv"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *
CR_=[('2008-09-01','2009-06-30'),('2020-02-15','2020-05-31')]
def spells(m,gap=10):
    i=np.where(m)[0]; o=[]
    for k in i:
        if not o or k-last>gap: o.append(k)
        last=k
    return np.array(o,int)
def after(ix,start='2006-01-01'):
    crisis=np.zeros(n,bool)
    for a,b in CR_: crisis|=(days>=a)&(days<=b)
    ix=ix[days[ix]>=start]; r={}; r['times']=len(ix); r['last']=str(days[ix[-1]].date()) if len(ix) else ''
    for h in HZ:
        y=FWD[h].gbpinr.values; al=(days>=start)&np.isfinite(y); k=ix[np.isfinite(y[ix])]; c=~crisis[k]; g=FWD[h].usdinr.values
        r.update({f'n_{h}':len(k),f'big_{h}':int((np.abs(y[k])>CUT[h]).sum()),f'usual_{h}':float((np.abs(y[al])>CUT[h]).mean()),f'n_calm_{h}':int(c.sum()),f'big_calm_{h}':int((np.abs(y[k][c])>CUT[h]).sum()),f'usual_calm_{h}':float((np.abs(y[al&~crisis])>CUT[h]).mean()),f'pound_up_{h}':float((y[k]>0).mean()) if len(k) else np.nan,f'pound_up_usual_{h}':float((y[al]>0).mean()),f'rupee_weaker_{h}':float((g[k]>0).mean()) if len(k) else np.nan,f'rupee_weaker_usual_{h}':float((g[al]>0).mean()),f'med_{h}':float(np.median(y[k])) if len(k) else np.nan})
    return r
D_=rd(MD+'drivers_daily.csv')
def fred(f): x=pd.read_csv(FA+f'data/{f}.csv'); return pd.Series(pd.to_numeric(x.iloc[:,1],errors='coerce').values,pd.to_datetime(x.iloc[:,0])).dropna()
def brent():
    """FRED spot Brent, then the news-reported daily settles typed into data/live_brent.csv for days FRED has not published. The two differ by a few dollars at times, so the recent file is only compared with itself."""
    x=fred('brent_fred') if os.path.exists(FA+'data/brent_fred.csv') else D_.brent_usd_fred.dropna(); return x[x>0]
def futures_now():
    f=FA+'data/live_brent.csv'
    if not os.path.exists(f): return np.nan
    x=pd.read_csv(f,parse_dates=['date']).set_index('date').settle; a=x[x.index>=x.index[-1]-pd.Timedelta(days=7)]; return float(x.iloc[-1]/a.iloc[0]-1)*100
def situations():
    S={}; b=np.log(brent()).reindex(days,method='ffill',limit=5); S['Brent oil up 10% or more in a week']=((b-b.shift(5))*100>=9.53).values   # ln 1.10
    d=R.usdinr; S['Rupee down five trading days in a row']=((d>0).rolling(5).sum()==5).values
    S['Rupee down 1% or more in a week']=(L.usdinr-L.usdinr.shift(5)>=1).values
    S['Pound down 2% or more against the dollar in a week']=(L.gbpusd-L.gbpusd.shift(5)<=-2).values
    S['Pound up 2% or more against the dollar in a week']=(L.gbpusd-L.gbpusd.shift(5)>=2).values
    x=fred('dollar_broad_fred') if os.path.exists(FA+'data/dollar_broad_fred.csv') else D_.dollar_broad_fred.dropna()
    x=x.reindex(days,method='ffill',limit=5); S['World dollar index at its highest for a year']=(x>=x.rolling(252,min_periods=200).max()-1e-9).values
    m=np.abs(L.gbpinr-L.gbpinr.shift(5)); S['Pound-rupee itself moved 2% or more in a week']=(m>2).values; S['Pound-rupee moved less than 0.5% in a month']=(np.abs(L.gbpinr-L.gbpinr.shift(21))<.5).values
    v=pd.to_numeric(pd.read_csv(FA+'data/vix_fred.csv').iloc[:,1],errors='coerce'); v.index=pd.to_datetime(pd.read_csv(FA+'data/vix_fred.csv').iloc[:,0]); v=v.dropna().reindex(days,method='ffill',limit=5); S['US share fear gauge (VIX) above 30']=(v>30).values
    return S
def main():
    rows=[]
    for k,m in situations().items(): ix=spells(np.asarray(m,bool)); rows.append(dict(situation=k,now=bool(m[-1]) or (k.startswith('Brent') and futures_now()>=10),**after(ix)))
    T=pd.DataFrame(rows); T.to_csv(FA+'results/past_situations.csv',index=False); return T
if __name__=='__main__': T=main(); pd.set_option('display.width',250); print(T.round(3).T.to_string())
