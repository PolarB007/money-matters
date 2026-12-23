"""Table-based methods: linear (ridge), boosted trees, headline words. Each returns predictions in units of the day's usual size (z)."""
import numpy as np,pandas as pd
CLIP=6.
def split(days,yr,start='2001-06-01'):
    s0=np.searchsorted(days.values,np.datetime64(f'{yr}-01-01')); e0=min(np.searchsorted(days.values,np.datetime64(f'{yr+1}-01-01')),len(days)); a=np.searchsorted(days.values,np.datetime64(start))
    return np.arange(a,s0-1),np.arange(s0-1,e0-1)          # training outcomes all fall before the year starts; test outcomes all fall inside it
def standard(A,tr,c=5.):
    m=np.nanmean(A[tr],0); m=np.nan_to_num(m); s=np.nanstd(A[tr],0); s=np.where((s>1e-6)&np.isfinite(s),s,1.); return np.nan_to_num(np.clip((A-m)/s,-c,c)).astype(np.float64)
def ridge_path(Z,y,lams):
    K=Z.T@Z; w,U=np.linalg.eigh(K); b=U.T@(Z.T@y); return [U@(b/(w+l*len(y))) for l in lams]
LAMS=(.01,.03,.1,.3,1,3,10,30,100,1e6)
def cv_ridge(Z,y,lams=LAMS,k=8,gap=5):
    n=len(y); e=np.zeros((len(lams),k))
    for j,b in enumerate(np.array_split(np.arange(n),k)):
        tr=np.r_[0:max(b[0]-gap,0),min(b[-1]+gap,n):n]; m=y[tr].mean()
        for i,w in enumerate(ridge_path(Z[tr],y[tr]-m,lams)): e[i,j]=np.mean((y[b]-m-Z[b]@w)**2)
    i=int(np.argmin(e.mean(1))); m=y.mean(); return m,ridge_path(Z,y-m,[lams[i]])[0],lams[i]
def linear(d,yr,cfg):
    tr,te=split(d['days'],yr); T=d['TAB']; cols=[c for c in T if cfg.get('slow',True) or not c.startswith('slow ')]; A=T[cols].values; Z=standard(A,tr); z=np.clip(d['Y'].pair.values/d['SG'].pair.values,-CLIP,CLIP); ok=tr[np.isfinite(z[tr])]
    m,w,lam=cv_ridge(Z[ok],z[ok]); a=np.log(np.abs(z)+.2); ms,ws,l2=cv_ridge(Z[ok],a[ok]); s=ms+Z@ws; k=np.median(np.abs(z[ok])/np.exp(s[ok]))
    return te,m+Z[te]@w,k*np.exp(s[te]),dict(lam=lam,lam_size=l2)
def trees(d,yr,cfg):
    import lightgbm as lgb
    tr,te=split(d['days'],yr); A=d['TAB'].values; z=np.clip(d['Y'].pair.values/d['SG'].pair.values,-CLIP,CLIP); ok=tr[np.isfinite(z[tr])]
    p=dict(num_leaves=cfg['leaves'],learning_rate=cfg['lr'],n_estimators=cfg['trees'],min_child_samples=100,subsample=.6,subsample_freq=1,colsample_bytree=.2,reg_lambda=20,verbose=-1,n_jobs=1)
    mu=np.mean([lgb.LGBMRegressor(objective='huber',alpha=1.5,random_state=s,**p).fit(A[ok],z[ok]).predict(A[te]) for s in range(3)],0)
    sz=np.mean([lgb.LGBMRegressor(objective='l1',random_state=s,**{**p,'n_estimators':300,'learning_rate':.03,'num_leaves':6}).fit(A[ok],np.abs(z[ok])).predict(A[te]) for s in range(2)],0)
    return te,mu,np.clip(sz,.05,None),{}
STOP=set('the a an of to in on for and with at by from as is are was be will its it s after over new says say said not but has have had this that his her he she they their you your we our i how why what who when more up out into about news html com www article story read update live video photos watch today day week month year monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december'.split())
def headline_docs(days,H):
    """Words of all headlines from the calendar days since the last trading day, ending the day before."""
    import re; ds=pd.DatetimeIndex(sorted(H)); pos=np.searchsorted(days.values,ds.values,side='right'); out={}      # a file for calendar day c is used on the first trading day after c
    for c,i in zip(ds,pos):
        if i>=len(days) or (days[i]-c).days>5: continue
        for pr,na,g,tone,w in H[c]:
            u='uk_' if any(x in g for x in ('UK','POUND','BOE')) else ''; v='in_' if any(x in g for x in ('IN','RUPEE','RBI')) else ''; toks=[x for x in re.findall(r'[a-z]{3,}',w) if x not in STOP]
            for tag in (u,v):
                if tag: out.setdefault(i,[]).extend(tag+x for x in toks)
    return out
def words(d,yr,cfg):
    from sklearn.feature_extraction.text import TfidfVectorizer
    docs=d['docs']; tr,te=split(d['days'],yr,'2013-04-02'); z=np.clip(d['Y'].pair.values/d['SG'].pair.values,-CLIP,CLIP); tr=np.array([i for i in tr if i in docs and np.isfinite(z[i])]); has=np.array([i in docs for i in te])
    vec=TfidfVectorizer(analyzer=lambda x:x,min_df=cfg['min_df'],max_df=.9,sublinear_tf=True); X=vec.fit_transform([docs[i] for i in tr]); Xt=vec.transform([docs.get(i,[]) for i in te]); mu=X.mean(0); 
    K=np.asarray((X@X.T).todense()); Kt=np.asarray((Xt@X.T).todense()); kb=K.mean(0); K=K-kb-kb[:,None]+K.mean(); Kc=lambda Q:Q-Q.mean(1)[:,None]-kb+np.asarray((X@X.T).mean())
    Kt=Kc(Kt); n=len(tr); y=z[tr]; a=np.log(np.abs(y)+.2)
    def kr(y,lams=(.03,.1,.3,1,3,10,1e6)):
        e=np.zeros(len(lams)); m=y.mean()
        for b in np.array_split(np.arange(n),6):
            q=np.r_[0:max(b[0]-5,0),min(b[-1]+5,n):n]; w,U=np.linalg.eigh(K[np.ix_(q,q)]); c=U.T@(y[q]-m)
            for i,l in enumerate(lams): e[i]+=np.sum((y[b]-m-K[np.ix_(b,q)]@(U@(c/(np.maximum(w,0)+l))))**2)
        l=lams[int(np.argmin(e))]; co=np.linalg.solve(K+l*np.eye(n),y-m); return m+K@co,m+Kt@co,l
    f,p,l=kr(y); fs,ps,l2=kr(a); k=np.median(np.abs(y)/np.exp(fs)); return te,np.where(has,p,y.mean()),np.where(has,k*np.exp(ps),np.median(np.abs(y))),dict(lam=l,lam_size=l2,vocab=len(vec.vocabulary_),days=n)
