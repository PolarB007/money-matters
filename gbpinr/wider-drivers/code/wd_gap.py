"""Amendment 3: pound-rupee futures, gold imports and foreign trades in Indian government bonds. Same rules as the other groups. Writes results/gap_*.csv."""
import sys; sys.path[:0]=['/mnt/project-files/gbpinr/wider-drivers/code','/mnt/project-files/gbpinr/forecast-agent/code']
from wd_test import *; import wd_size
q=lambda f:pd.read_csv(WD+f'data/{f}.csv',parse_dates=['date']).set_index('date')
FU=q('gbpinr_futures_daily'); GO=q('gold_imports_monthly').gold_imports_usd_mn; DB=q('fpi_debt_daily').net_inr_crore
at=lambda s,lag=0:s.set_axis(s.index+pd.Timedelta(days=lag)).pipe(lambda x:x.reindex(x.index.union(wkd)).ffill(limit=6).reindex(wkd).set_axis(dts))     # latest value by Tuesday evening
lv=np.log(FU.contracts.rolling(5,min_periods=3).sum().clip(lower=1)); lo=np.log(FU.open_interest.rolling(5,min_periods=3).mean().clip(lower=1)); px=np.log(fx.gbpinr)
F1=at(lv-lv.rolling(250,min_periods=125).mean()); O1=at(lo-lo.rolling(250,min_periods=125).mean()); w5=100*pd.Series(px.reindex(wkd,method='ffill').values,index=dts).diff()
FG={'pound-rupee futures':pd.DataFrame({'futures volume 1w':F1,'futures volume 4w':F1.rolling(4).mean(),'futures open interest':O1,'open interest change 4w':at(lo).diff(4),'futures volume x direction':F1*w5})}
mk=lambda s,lag:pd.Series(s.values,index=s.index+pd.offsets.MonthBegin(1)+pd.Timedelta(days=lag)).reindex(dts,method='ffill')
lg=np.log(GO.clip(lower=50)); G2=pd.DataFrame({'gold imports vs year before':mk(lg.diff(12),20),'gold imports 3m vs year before':mk(np.log(GO.rolling(3).sum()).diff(12),20)}); G2.loc[G2.index>pd.Timestamp('2026-12-25')]=np.nan
DD=DB.asfreq('D').fillna(0); D2=pd.DataFrame({f'foreign bond buying {n}':at(DD.rolling(k).sum()/1e4,3) for n,k in (('1w',7),('4w',28),('13w',91))}); D2[(D2.index<'2017-10-01')|(D2.index>'2025-04-05')]=np.nan
def single(X,y,B=1000,seed=0):
    r=[]
    for c in X:
        ok=(np.isfinite(X[c].values)&np.isfinite(y)); x=X[c].values[ok]; v=y[ok]; cl=lambda u:np.clip(u,*np.quantile(u,[.01,.99])); z=lambda u:(u-u.mean())/u.std(); x,v=z(cl(x)),z(cl(v)); n=len(x); cc=(x@v)/n
        k=np.linspace(26,n-26,min(B,n-52)).astype(int); nul=np.array([np.roll(x,j)@v/n for j in k]); r.append(dict(input=c,n=n,corr=cc,p=(1+(abs(nul)>=abs(cc)).sum())/(len(k)+1)))
    return r
if __name__=='__main__':
    T1=dirtable(FG,legs=('gbpinr',)); BW=wd_size.base_widths(2008); T2,_=wd_size.size_test(FG,dts,BW)
    # against the past average move
    zero={'avg':pd.DataFrame(np.zeros((len(dts),1)),index=dts)}; rows=[]
    for Hz in (1,4,13):
        y,p=direction(FG['pound-rupee futures'].values,'gbpinr',Hz); _,p0=direction(zero['avg'].values,'gbpinr',Hz)
        for nm,sel in PER.items(): ok=sel&np.isfinite(y)&np.isfinite(p); d=(y[ok]-p0[ok])**2-(y[ok]-p[ok])**2; m,lo_,hi,pv=bp(d,26 if Hz==13 else 13); b=np.mean((y[ok]-p0[ok])**2); rows.append(dict(weeks=Hz,period=nm,vs_avg=100*m/b,lo=100*lo_/b,hi=100*hi/b,p=pv,n=int(ok.sum())))
    A1=pd.DataFrame(rows); A1.round(4).to_csv(WD+'results/gap_direction.csv',index=False); T2.round(4).to_csv(WD+'results/gap_size.csv',index=False); print(A1.round(2).to_string()); print(T2.round(2).to_string())
    allX=pd.concat([FG['pound-rupee futures'],G2,D2],axis=1); R=[]
    for h in (4,13):
        for leg in ('gbpinr','usdinr'):
            y=np.r_[S[leg].values[h:]-S[leg].values[:-h],np.full(h,np.nan)]; R+=[dict(kind='direction',leg=LEG[leg],weeks=h,**r) for r in single(allX,y)]
    for h,hw in ((21,4),(63,13)):
        m=BW[h]; s_=pd.Series(np.log(np.abs(m['y'])*np.exp(-m['ls'])+.1),index=wd_size.Q.days[m['ix']]); y=s_.reindex(dts,method='ffill',limit=1).values.copy(); y[np.isnan(np.r_[S.gbpinr.values[hw:],np.full(hw,np.nan)])]=np.nan; R+=[dict(kind='size beyond the agent',leg='pound-rupee',weeks=hw,**r) for r in single(allX,y)]
    R=pd.DataFrame(R); R['holm']=holm(R.p); R.round(4).to_csv(WD+'results/gap_single.csv',index=False); print(R.sort_values('p').head(12).round(3).to_string())
    # same month
    M=pd.DataFrame({'pound-rupee':px,'dollar-rupee':np.log(fx.usdinr)}).resample('MS').mean().diff()*100; mv=np.log(FU.contracts.resample('MS').mean()); mm=pd.DataFrame({'futures volume vs past year':mv-mv.rolling(12).mean(),'gold imports vs year before':lg.diff(12),'foreign bond buying':DB.resample('MS').sum()}); mm.loc[mm.index>'2025-03-01','foreign bond buying']=np.nan; O=[]
    for l in M: O+=[dict(leg=l,what='same month change',**r) for r in single(mm,M[l].reindex(mm.index).values)]
    O+=[dict(leg='pound-rupee',what='same month size',**r) for r in single(mm,M['pound-rupee'].reindex(mm.index).abs().values)]
    W=np.abs(np.r_[np.nan,np.diff(px.reindex(wkd,method='ffill').values)]*100); V=at(lv-lv.rolling(250,min_periods=125).mean()).values
    for k in (-1,0,1): v=pd.Series(W).shift(-k).values; O+=[dict(leg='pound-rupee',what=f'size of move {k:+d} week from volume',**r) for r in single(pd.DataFrame({'futures volume 1w':V}),v)]
    O=pd.DataFrame(O); O.round(4).to_csv(WD+'results/gap_same_month.csv',index=False); print(O.round(3).to_string())
