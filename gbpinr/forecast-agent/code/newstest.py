"""Layer E4: do news counts add anything once a pair's own past moves are known? Learned on many pairs, each fed the news of its own two countries."""
from panel import *
import news,glob,gzip,json
CC=dict(GBP=['UK'],INR=['IN'],USD=['US'],JPY=['JA'],KRW=['KS'],BRL=['BR'],ZAR=['SF'],EUR=['GM','FR','IT','SP','EI','BG'])
def load_events(refresh=False):
    f=C+'ev_all.pkl'
    if os.path.exists(f) and not refresh: return pd.read_pickle(f)
    A=[]
    for g in sorted(glob.glob(C+'ev/*.csv.gz')):
        d=pd.read_csv(g,dtype={'day':str,'root':str,'geo':str,'by':str},keep_default_na=False); d=d[(d.by!='actor')&(d.day.str.len()==8)]; b=os.path.basename(g).split('.')[0]; A.append(d[d.day.str.startswith(b)])
    d=pd.concat(A,ignore_index=True); d['day']=pd.to_datetime(d.day); d['root']=d.root.str.zfill(2); d[['n','ment','mt','mg']]=d[['n','ment','mt','mg']].astype(float); d.to_pickle(f); return d
def country_features(d):
    pl=d[d.by=='place']; tot=pl.groupby('day').ment.sum(); tot=tot[tot>500]; o={}
    def grp(x): return x.groupby(['day','geo']).ment.sum().unstack('geo').reindex(tot.index).fillna(0)
    M=grp(pl); Tn=pl.groupby(['day','geo']).mt.sum().unstack('geo').reindex(tot.index).fillna(0); HD=grp(pl[pl.root.isin(['15','16','17','18','19','20'])]); PR_=grp(pl[pl.root=='14']); DS=grp(pl[pl.root.isin(['10','11','12','13'])])
    for c,g in CC.items():
        m=M[g].sum(axis=1)+1; o[c]=pd.DataFrame({'volume':news.rel((m/tot).to_frame('x')).x,'tone':news.rel((Tn[g].sum(axis=1)/m).to_frame('x'),logs=False).x,'conflict':news.rel(((HD[g].sum(axis=1)+1)/m).to_frame('x')).x,'protest':news.rel(((PR_[g].sum(axis=1)+1)/m).to_frame('x')).x,'dispute':news.rel(((DS[g].sum(axis=1)+1)/m).to_frame('x')).x})
    oil=[x for x in ('IR','IZ','SA','RS','UP','IS','AE','QA') if x in HD]; ip=d[(d.by=='pair')&d.root.isin(['13','15','16','17','18','19','20'])].groupby('day').ment.sum().reindex(tot.index).fillna(0)+1
    W_=pd.DataFrame({'world conflict':news.rel((HD.sum(axis=1)/tot).to_frame('x')).x,'world tone':news.rel((Tn.sum(axis=1)/tot).to_frame('x'),logs=False).x,'oil conflict':news.rel((HD[oil].sum(axis=1)/tot).to_frame('x')).x,'india pakistan':news.rel((ip/tot).to_frame('x')).x}); return o,W_
def index_features():
    ND=rd(MD+'news_indexes_daily.csv'); NM=rd(MD+'news_indexes_monthly.csv')
    def mon(x,lag): x=np.log(x.dropna()+1); y=x-x.shift(1).rolling(24,min_periods=12).mean(); y.index=y.index+pd.offsets.MonthBegin(1)+pd.Timedelta(days=lag); return y.reindex(days,method='ffill',limit=60)
    g=news.rel(ND.gpr_daily.to_frame('x')+1).x.shift(5); u=news.rel(ND.us_epu_daily.to_frame('x')+1).x.shift(1); return pd.DataFrame({'gpr':g,'us epu':u}),{'GBP':mon(NM.epu_uk,20),'INR':mon(NM.epu_india,40)}
def pair_feats(o,W_,PR):
    E={}
    for p in PR: a,b=o[p[0]],o[p[1]]; q=pd.DataFrame({k:(a[k]+b[k])/2 for k in a}); q['volume max']=np.maximum(a.volume,b.volume); E[p]=np.nan_to_num(np.c_[q.values,W_.values]); E[p][~np.isfinite(a.volume.values+b.volume.values)]=np.nan
    return E,list(q)+list(W_)
NP=[p for p in PAIRS if p[0] in CC and p[1] in CC]
