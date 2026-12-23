"""Daily news features from the harvested GDELT files. Everything is relative to its own past year, so growth in the archive does not matter, and shifted one day because each file is complete only the next morning."""
from base import *
import glob,gzip,json,pickle,re,sys
def build_events():
    fs=sorted(glob.glob(C+'ev/*.csv.gz')); A=[]
    for f in fs:
        d=pd.read_csv(f,dtype={'day':str,'root':str}); d=d[d.day.str.len()==8]
        key=os.path.basename(f)[:6]; d=d[d.day.str[:6]==key] if len(os.path.basename(f))<15 else d
        A.append(d)
    d=pd.concat(A); d['day']=pd.to_datetime(d.day,errors='coerce'); d=d.dropna(subset=['day']); d['root']=d.root.str.zfill(2)
    pl=d[d.by=='place']; tot=pl.groupby('day').ment.sum(); O={}
    G=pl.groupby(['day','geo']).agg(m=('ment','sum'),t=('mt','sum')).unstack('geo')
    hard=pl[pl.root.isin(['15','16','17','18','19','20'])].groupby(['day','geo']).ment.sum().unstack('geo'); prot=pl[pl.root=='14'].groupby(['day','geo']).ment.sum().unstack('geo'); talk=pl[pl.root.isin(['10','11','12','13'])].groupby(['day','geo']).ment.sum().unstack('geo')
    for g in ('UK','IN'):
        O[f'vol_{g}']=G.m[g]/tot; O[f'tone_{g}']=G.t[g]/G.m[g]; O[f'conflict_{g}']=hard[g]/G.m[g]; O[f'protest_{g}']=prot[g]/G.m[g]; O[f'dispute_{g}']=talk[g]/G.m[g]
    O['conflict_world']=hard.sum(axis=1)/tot; O['tone_world']=G.t.sum(axis=1)/tot
    oil=['IR','IZ','SA','RS','UP','IS','AE','QA','KS'][:8]; O['conflict_oil']=hard[[x for x in oil if x in hard]].sum(axis=1)/tot
    ip=d[(d.by=='pair')&d.root.isin(['13','15','16','17','18','19','20'])].groupby('day').ment.sum(); O['india_pakistan']=(ip+1).reindex(tot.index).fillna(1)/tot
    X=pd.DataFrame(O).sort_index(); X=X[tot.reindex(X.index)>1000]; X.to_pickle(C+'news_ev.pkl'); return X
TH=['EPU_UNCERTAINTY','ECON_INFLATION','ECON_INTEREST_RATES','ELECTION','RESIGNATION','SANCTIONS','ARMEDCONFLICT','ECON_OILPRICE','ECON_STOCKMARKET','ECON_DEBT','ECON_TRADE_DISPUTE','ECON_BANKRUPTCY','ECON_CURRENCY_EXCHANGE_RATE','ECON_WORLDCURRENCIES','STRIKE','UNREST_BELLIGERENT','CRISISLEX_CRISISLEXREC','EPU_CATS_MONETARY_POLICY']
def build_gkg():
    O={}; H={}
    for f in sorted(glob.glob(C+'gkg/*.json.gz')):
        try: d=json.load(gzip.open(f))
        except Exception: print('bad',f); continue
        t=pd.Timestamp(d['day']); G=d['groups']; a=max(G['ALL']['n'],1); r={'all':a}
        for g in ('UK','IN','RUPEE','POUND','UKCB','INCB','UKECON','INECON'):
            q=G[g]; r['n_'+g]=(q['n']+.5)/a; r['tone_'+g]=q['tone']/q['n'] if q['n']>=5 else np.nan
        for g in ('UKECON','INECON'):
            q=G[g]
            for x in TH: r[f'{x}|{g}']=(q['th'].get(x,0)+.5)/(q['n']+1)
        O[t]=r; H[t]=[(h[0],h[1],h[2],h[3],h[5]) for h in d['heads']]
    X=pd.DataFrame(O).T.sort_index(); X.to_pickle(C+'news_gkg.pkl'); pickle.dump(H,open(C+'heads.pkl','wb')); return X,H
def rel(X,logs=True,win=365,k=7):
    """Last week against the year before it, in units of that year's weekly spread, as known at the end of day t-1, on trading days."""
    X=X.asfreq('D'); Y=np.log(X.clip(lower=1e-7)) if logs else X; w=Y.rolling(k,min_periods=3).mean(); m=w.shift(k).rolling(win,min_periods=150).mean(); s=w.shift(k).rolling(win,min_periods=150).std()
    Z=((w-m)/(s+1e-9)).clip(-6,6); Z.index=Z.index+pd.Timedelta(days=1); return Z.reindex(days,method='ffill',limit=5)
if __name__=='__main__':
    X=build_events(); print(X.shape,X.index[0],X.index[-1])
