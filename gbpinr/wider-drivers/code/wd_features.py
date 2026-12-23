"""New weekly inputs (volumes, banks, bonds, money, import prices, travel, festivals, value), each as known on the Tuesday before the Wednesday forecast."""
import sys; sys.path[:0]=['/mnt/project-files/gbpinr/analysis/code']
from common import *
WD='/mnt/project-files/gbpinr/wider-drivers/'
E=pd.read_csv(WD+'data/etf_daily.csv',parse_dates=['date']); E=E[E.date<'2026-12-23']; PX=E.pivot(index='date',columns='symbol',values='close').ffill(limit=5); VO=E.pivot(index='date',columns='symbol',values='volume')
wkd=dts-pd.Timedelta(days=1)                      # Tuesday closes
wl=lambda x:x.reindex(x.index.union(wkd)).ffill(limit=6).reindex(wkd).set_axis(dts)
LP=np.log(wl(PX)); WV=np.log(VO.rolling(5,min_periods=3).sum().replace(0,np.nan)); AV=wl(WV-WV.rolling(252,min_periods=126).mean())  # five-day volume against its own past year
d=lambda x,k:x-x.shift(k); F={}; spx=pd.Series(np.log(DR.sp500.dropna().reindex(DR.index).ffill().reindex(wkd,method='ffill').values),index=dts)
IND_=['INDA','EPI','INDY']; IT=['INFY','WIT']; IB=['IBN','HDB']; UB=['HSBC','BCS','LYG','NWG']
sm=lambda c,k:AV[c].mean(axis=1).rolling(k).mean()
F['volumes']={'pound fund volume 1w':AV.FXB,'pound fund volume 4w':AV.FXB.rolling(4).mean(),'India fund volume 1w':sm(IND_,1),'India fund volume 4w':sm(IND_,4),'India bank share volume 4w':sm(IB,4),'UK bank share volume 4w':sm(UB,4),'emerging bond fund volume 4w':AV.EMB.rolling(4).mean(),
 'India fund volume x direction':AV[IND_].mean(axis=1)*d(LP[IND_].mean(axis=1),1)*100,'pound fund volume x direction':AV.FXB*d(LP.FXB,1)*100}
cf=pd.read_csv(MD+'cftc_gbp_weekly.csv',parse_dates=['date']).set_index('date').open_interest; oi=pd.Series(np.log(cf.values),index=cf.index+pd.Timedelta(days=3)); oi=oi[~oi.index.duplicated()].reindex(dts,method='ffill'); F['volumes']['pound futures outstanding vs 1y']=oi-oi.rolling(52).mean(); F['volumes']['pound futures outstanding 4w change']=d(oi,4)
rel=lambda c,k:d(LP[c],k).mean(axis=1)-d(spx,k)
F['banks']={'Indian banks vs US shares 4w':rel(IB,4),'Indian banks vs US shares 13w':rel(IB,13),'UK banks vs US shares 4w':rel(UB,4),'UK banks vs US shares 13w':rel(UB,13),'Indian IT vs US shares 13w':rel(IT,13),'India funds vs US shares 4w':rel(IND_,4),'India funds vs US shares 13w':rel(IND_,13),'UK fund vs US shares 13w':rel(['EWU'],13)}
def fred(c,lag,monthly=False):
    x=pd.read_csv(WD+f'data/fred/{c}.csv'); x=pd.Series(pd.to_numeric(x.iloc[:,1],errors='coerce').values,index=pd.to_datetime(x.iloc[:,0])).dropna(); x.index=(x.index+pd.offsets.MonthBegin(1) if monthly else x.index)+pd.Timedelta(days=lag); return x[~x.index.duplicated(keep='last')].reindex(dts,method='ffill')
b,ry,be=fred('BAA10Y',1),fred('DFII10',1),fred('T10YIE',1)
F['bonds']={'emerging bonds 4w':d(LP.EMB,4),'emerging bonds 13w':d(LP.EMB,13),'risky US bonds 4w':d(LP.HYG,4),'risky US bonds 13w':d(LP.HYG,13),'corporate spread':b,'corporate spread 13w':d(b,13),'US real yield 13w':d(ry,13),'US expected inflation 13w':d(be,13)}
wa,tg,sw=np.log(fred('WALCL',2)),fred('WTREGEN',2),fred('SWPT',2)
F['world money']={'Fed balance sheet 13w':d(wa,13),'Fed balance sheet 52w':d(wa,52),'US Treasury cash 13w':d(tg,13)/np.exp(wa),'Fed dollar loans abroad':np.log1p(sw),'India overnight rate minus policy':fred('IRSTCI01INM156N',45,True)-pd.Series(i_in,index=dts)}
c=lambda s,k:d(np.log(fred(s,20,True)),k)
F['import prices']={'European gas 13w':c('PNGASEUUSDM',13),'European gas 52w':c('PNGASEUUSDM',52),'coal 13w':c('PCOALAUUSDM',13),'palm oil 13w':c('PPOILUSDM',13),'all commodities 13w':c('PALLFNFINDEXM',13),'all commodities 52w':c('PALLFNFINDEXM',52)}
F['travel']={'India travel agent share 13w':d(LP.MMYT,13)-d(spx,13),'India travel agent volume 4w':AV.MMYT.rolling(4).mean(),'summer travel months':pd.Series(dts.month.isin([5,6,7]).astype(float),index=dts),'student fee months':pd.Series(dts.month.isin([8,9]).astype(float),index=dts)}
rr=lambda s:np.log(fred(s,20,True)); q1,q2=rr('RBINBIS'),rr('RBGBBIS'); z=lambda x:(x-x.rolling(260,min_periods=104).mean())/x.rolling(260,min_periods=104).std()
F['value']={'rupee after inflation vs 5y':z(q1),'pound after inflation vs 5y':z(q2),'pound minus rupee vs 5y':z(q2-q1),'UK reserves 13w':d(np.log(fred('TRESEGGBM052N',30,True)),13),'India leading indicator 26w':d(fred('INDLOLITOAASTSAM',45,True),26),'UK leading indicator 26w':d(fred('GBRLOLITOAASTSAM',45,True),26)}
H=pd.read_csv(WD+'data/holidays_raw.csv',parse_dates=['date']); H=H[H.country=='IN']
pick=lambda k:H[H.name.str.contains(k)].date.values
DIW=pick(r'^Diwali'); EID=pick('Id-ul-Fitr'); HOLI=pick('^Holi$|; Holi$'); DUS=pick(r'^Dussehra(?:;|$)')
def ahead(D,a,b): t=(D[None]-dts.values[:,None])/np.timedelta64(1,'D'); return pd.Series(((t>=a)&(t<=b)).any(1).astype(float),index=dts)
F['festivals']={'Diwali in next 4 weeks':ahead(DIW,0,28),'5 to 9 weeks before Diwali':ahead(DIW,29,63),'4 weeks after Diwali':ahead(DIW,-28,-1),'Eid in next 4 weeks':ahead(EID,0,28),'Holi in next 4 weeks':ahead(HOLI,0,28),'wedding season Nov-Feb':pd.Series(dts.month.isin([11,12,1,2]).astype(float),index=dts),'Indian year-end March':pd.Series((dts.month==3).astype(float),index=dts),'December holidays':pd.Series((dts.month==12).astype(float),index=dts)}
try: from wd_rbi import R; F.update(R)
except ImportError: pass
G={g:pd.DataFrame(v) for g,v in F.items()}
