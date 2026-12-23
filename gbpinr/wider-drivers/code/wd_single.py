"""Every single input against later moves, 2008 to 2026, with a sliding-shift chance level."""
import sys; sys.path[:0]=['/mnt/project-files/gbpinr/wider-drivers/code','/mnt/project-files/gbpinr/forecast-agent/code']
from wd_test import *; import wd_size
new=pd.concat({g:v for g,v in G.items()},axis=1); a=np.where(dts>='2008-06-01')[0]; X=new.iloc[a]; X=X.clip(X.quantile(.01),X.quantile(.99),axis=1)
def zz(M,ok=None): M=M-np.nanmean(M,0); return np.nan_to_num(M/(np.nanstd(M,0)+1e-12))
def test(y,B=500,seed=0):
    ok=np.isfinite(y); Y=np.where(ok,y,np.nan); Y=zz(np.clip(Y,np.nanquantile(Y,.01),np.nanquantile(Y,.99))[:,None])[:,0]; Z=zz(X.values); c=Z.T@Y/ok.sum(); g=np.random.default_rng(seed); n=len(Y); nul=np.array([np.roll(Z,k,0).T@Y/ok.sum() for k in g.integers(52,n-52,B)]); sd=nul.std(0)+1e-9; t=c/sd; mx=np.abs(nul/sd).max(1)
    return c,t,(1+(np.abs(nul)>=np.abs(c)).sum(0))/(B+1),(1+(mx[:,None]>=np.abs(t)).sum(0))/(B+1),np.quantile(mx,.95)
def power(r2,h,reps=40):
    g=np.random.default_rng(3); y=np.r_[S.gbpinr.values[h:]-S.gbpinr.values[:-h],np.full(h,np.nan)][a]; f=0; global X; X0=X
    for r in range(reps):
        e=g.normal(size=len(y)); n_=e.copy()
        for t in range(1,len(y)): n_[t]=.9*n_[t-1]+np.sqrt(.19)*e[t]
        X=X0.copy(); X.iloc[:,0]=np.sqrt(r2)*np.nan_to_num(y/np.nanstd(y))+np.sqrt(1-r2)*n_; f+=test(y,200,r)[3][0]<.05
    X=X0; return 100*f/reps
if __name__=='__main__':
    out=[]
    for leg in S:
        for h in (4,13): y=np.r_[S[leg].values[h:]-S[leg].values[:-h],np.full(h,np.nan)][a]; c,t,p,pm,b=test(y); out+=[dict(kind='direction',leg=LEG[leg],weeks=h,group=g,input=i,corr=x,z=u,p=v,p_best_of_all=w) for (g,i),x,u,v,w in zip(X.columns,c,t,p,pm)]
    BW=wd_size.base_widths(2008)
    for h,hw in ((21,4),(63,13)):
        m=BW[h]; s_=pd.Series(np.log(np.abs(m['y'])*np.exp(-m['ls'])+.1),index=wd_size.Q.days[m['ix']]); y=s_.reindex(dts,method='ffill',limit=1).values[a]; y[np.isnan(np.r_[S.gbpinr.values[hw:],np.full(hw,np.nan)][a])]=np.nan
        c,t,p,pm,b=test(y); out+=[dict(kind='size beyond the agent',leg=LEG['gbpinr'],weeks=hw,group=g,input=i,corr=x,z=u,p=v,p_best_of_all=w) for (g,i),x,u,v,w in zip(X.columns,c,t,p,pm)]
    O=pd.DataFrame(out); O.round(4).to_csv(WD+'results/single_inputs.csv',index=False); pd.set_option('display.width',200)
    print(O.groupby(['kind','leg','weeks']).agg(n=('p','size'),below05=('p',lambda v:(v<.05).sum()),best=('p_best_of_all','min')).to_string()); print(O.sort_values('p_best_of_all').head(16).round(3).to_string())
    print('found with best-of-all bar, 4 weeks:',{r:power(r,4) for r in (.05,.1,.2)},'13 weeks',{r:power(r,13) for r in (.1,.2)})
