"""Layers E4b (themes) and E5 (headline words): the news about a pair's own country sets the width on top of the past-moves model.
Two steps per test year: (1) past-moves width learned on all pairs since 2001, (2) news weights learned on top of it, on the pairs of the pound and the rupee, from days since 2014.
UK news feeds pound pairs, Indian news feeds rupee pairs, GBP/INR gets both. One set of weights for both countries, so the model learns 'own-country news of this kind' and not one country's story."""
from panel import *
import news,pickle,re
from collections import Counter
ALLP=[p for p in PAIRS if 'GBP' in p or 'INR' in p]      # 33 pairs with the pound or the rupee in them
STOP=set('the a an of to in on for and with at by from as is are was be will its it s after over new says say said not but has have had this that his her he she they their you your we our i how why what who when more up out into about us uk india indian british britain london delhi mumbai news html com www article story read update live video photos watch today day week month year jan feb mar apr may jun jul aug sep oct nov dec january february march april june july august september october november december monday tuesday wednesday thursday friday saturday sunday 2013 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 2025 2026'.split())
def theme_feats(GX):
    O={}
    for cur,g,fxg,cb in (('GBP','UK','POUND','UKCB'),('INR','IN','RUPEE','INCB')):
        e=g+'ECON'; o={'currency news':GX['n_'+fxg],'central bank news':GX['n_'+cb],'economy news':GX['n_'+e]}
        for x,nm in (('EPU_UNCERTAINTY','uncertainty'),('ECON_CURRENCY_EXCHANGE_RATE','exchange rate'),('ECON_STOCKMARKET','stock market'),('ECON_OILPRICE','oil price'),('ELECTION','election'),('RESIGNATION','resignation'),('SANCTIONS','sanctions'),('ARMEDCONFLICT','armed conflict'),('STRIKE','strike'),('ECON_DEBT','debt'),('ECON_INFLATION','inflation')): o[nm]=GX[f'{x}|{e}']
        Z=news.rel(pd.DataFrame(o)); Z['tone']=news.rel(GX[['tone_'+e]].rename(columns={'tone_'+e:'x'}),logs=False).x; O[cur]=Z
    return O
def weekdocs(H,k=5):
    """For every trading day: headline words of the last k calendar days before it, per country, weighted by log(1+articles)."""
    pos_={d:i for i,d in enumerate(days)}; raw={'GBP':{},'INR':{}}
    for d,hs in H.items():
        for cur,tag in (('GBP',('UKECON','POUND','BOE','UKCB')),('INR',('INECON','RUPEE','RBI','INCB'))):
            c=Counter()
            for pr,na,g,tone,w in hs:
                s=g.split('|')
                if any(x in s for x in tag):
                    for x in set(re.findall(r'[a-z]{3,}',w)):
                        if x not in STOP: c[x]+=np.log1p(na)*(1.5 if pr==3 else 1)
            raw[cur][d]=c
    return raw
def docmatrix(raw,vocab,k=7):
    ix={w:i for i,w in enumerate(vocab)}; out={}
    for cur,D_ in raw.items():
        ds=pd.date_range(min(D_),max(D_)); M=np.zeros((len(ds),len(vocab)),np.float32)
        for j,d in enumerate(ds):
            for w,v in D_.get(d,{}).items():
                i=ix.get(w)
                if i is not None: M[j,i]=v
        S_=np.cumsum(M,0); S_=S_-np.r_[np.zeros((k,len(vocab)),np.float32),S_[:-k]]; got=np.array([d in D_ for d in ds]).cumsum(); 
        o=pd.DataFrame(S_,index=ds+pd.Timedelta(days=1)); q=o.index.get_indexer(days,method='ffill',tolerance=pd.Timedelta(days=5)); X=np.where(q[:,None]>=0,S_[q],np.nan); out[cur]=X.astype(np.float32)
    return out
def e1_all(h,yr,start='2001-01-01',lam=1e-4,step=5,PR=None):
    """Past-moves log width for every day and pair, fitted before year yr."""
    PR=PR or PAIRS; s0=np.searchsorted(days.values,np.datetime64(f'{yr}-01-01')); I=np.arange(n); Xs,ys=[],[]
    for p in PR:
        g=np.isfinite(FP[p].values).all(1)&np.isfinite(YP[h][p])&(days>=start)&(I+h<s0); i=np.where(g)[0][::step]; Xs.append(FP[p].values[i]); ys.append(YP[h][p][i])
    X=np.concatenate(Xs); mu,sd=X.mean(0),X.std(0)+1e-9; a,b,nu=fit_scale(np.clip((X-mu)/sd,-5,5),np.concatenate(ys),lam); return {p:a+np.clip((FP[p].values-mu)/sd,-5,5)@b for p in PR},nu
def pairnews(F,p): return (F['GBP'] if 'GBP' in p else 0)+(F['INR'] if 'INR' in p else 0)
def news_walk(h,maker,first=2016,last=2019,start='2014-03-01',lams=(.001,.003,.01,.03,.1,.3,1.),step=2,PR=None,keep=None):
    """maker(end_index) -> dict currency -> array of news gauges for all days, built only from days before end_index. Penalty chosen on the last training year."""
    PR=PR or ALLP; out=[]; W_={}; I=np.arange(n)
    for yr in range(first,last+1):
        s0=np.searchsorted(days.values,np.datetime64(f'{yr}-01-01')); sv=np.searchsorted(days.values,np.datetime64(f'{yr-1}-01-01')); off,_=e1_all(h,yr); F=maker(s0); Xs,ys,os_,ts=[],[],[],[]
        for p in PR:
            x=pairnews(F,p); g=np.isfinite(x).all(1)&np.isfinite(YP[h][p])&(days>=start)&(I+h<s0); i=np.where(g)[0][::step]; Xs.append(x[i]); ys.append(YP[h][p][i]); os_.append(off[p][i]); ts.append(i)
        X=np.concatenate(Xs); y=np.concatenate(ys); o=np.concatenate(os_); t_=np.concatenate(ts); mu,sd=X.mean(0),X.std(0)+1e-9; Z=np.clip((X-mu)/sd,-5,5); tr=t_+h<sv; va=t_>=sv; best=None
        for lam in lams:
            a,b,nu=fit_scale(Z[tr],y[tr],lam,off=o[tr]); a0,_,n0=fit_scale(np.zeros((va.sum(),0)),y[va],0,off=o[va]+Z[va]@b); sc=tnll(y[va],a0+o[va]+Z[va]@b,n0).mean()
            if best is None or sc<best[0]: best=(sc,lam)
        z0,_,zn=fit_scale(np.zeros((va.sum(),0)),y[va],0,off=o[va]); 
        a,b,nu=fit_scale(Z,y,best[1],off=o); W_[yr]=(best[1],b); a1,_,nu1=fit_scale(np.zeros((len(y),0)),y,0,off=o); te0=oi[yrs==yr]
        for p in PR:
            x=pairnews(F,p); te=te0[np.isfinite(x[te0]).all(1)&np.isfinite(YP[h][p][te0])]
            if not len(te): continue
            y1=YP[h][p]; ci=np.where((days>='2001-01-01')&(I+h<s0)&np.isfinite(y1))[0]; c=np.quantile(np.abs(y1[ci]),.85) if p!=TARGET else CUT[h]; hit=np.abs(y1[te])>c
            own_=t_[(np.concatenate([[p==q]*len(i) for q,i in zip(PR,ts)]))]; k=np.isin(np.arange(len(t_)),np.where(np.concatenate([[p==q]*len(i) for q,i in zip(PR,ts)]))[0]); ne=k.sum()*step/h
            for nm,L_,Lt,nu_ in (('base',a1+off[p][te],a1+o[k],nu1),('news',a+off[p][te]+np.clip((x[te]-mu)/sd,-5,5)@b,a+o[k]+Z[k]@b,nu)):
                a2,_,_=fit_scale(np.zeros((k.sum(),0)),y[k],0,off=Lt,fixnu=nu_); ls=L_+a2*ne/(ne+20); pr=pbig(ls,nu_,c); out.append(pd.DataFrame(dict(model=nm,pair='/'.join(p),ix=te,ll=-tnll(y1[te],ls,nu_),p=pr,hit=hit.astype(float),brier=(pr-hit)**2,ls=ls,nu=nu_)))
    T=pd.concat(out,ignore_index=True); T['year']=days[T.ix].year; return T[T.model=='base'].copy(),T[T.model=='news'].copy(),W_
