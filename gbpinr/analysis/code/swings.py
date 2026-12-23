"""Every swing of the pound-rupee rate since 2006: turning points at least TH apart, plus what the pound half, the rupee half and world markets did in each."""
from common import *
TH=.05
def zigzag(p,th):
    """Indices of alternating highs and lows, each reversal at least th (as a fraction)."""
    x=np.log(p); t=np.log1p(th); piv=[0]; hi=lo=0; d=0
    for i in range(1,len(x)):
        if d>=0 and x[i]>x[hi]: hi=i
        if d<=0 and x[i]<x[lo]: lo=i
        if d==0:
            if x[hi]-x[i]>=t: piv.append(hi) if hi>0 else None; d=-1; lo=i
            elif x[i]-x[lo]>=t: piv.append(lo) if lo>0 else None; d=1; hi=i
        elif d==1 and x[hi]-x[i]>=t: piv.append(hi); d=-1; lo=i
        elif d==-1 and x[i]-x[lo]>=t: piv.append(lo); d=1; hi=i
    last=hi if d==1 else lo
    if last!=piv[-1]: piv.append(last)
    if piv[-1]!=len(x)-1: piv.append(len(x)-1)
    return piv
f=fx.loc['2006-01-01':'2026-12-18',['gbpinr','gbpusd','usdinr','eurusd']].copy()
at=lambda x,d:x.dropna().asof(d)
def table(th):
    pv=zigzag(f.gbpinr.values,th); R=[]
    for a,b in zip(pv[:-1],pv[1:]):
        A,B=f.index[a],f.index[b]; g=lambda c:100*np.log(f[c].iloc[b]/f[c].iloc[a]); tot,pu,ru=g('gbpinr'),g('gbpusd'),g('usdinr'); sh=pu/tot
        side='pound' if sh>=.67 else 'rupee' if sh<=.33 else 'both'
        dm=f.gbpinr.iloc[a:b+1]
        R.append(dict(start=A.date(),end=B.date(),weeks=round((B-A).days/7),from_rate=round(f.gbpinr.iloc[a],1),to_rate=round(f.gbpinr.iloc[b],1),change_pct=round(100*(f.gbpinr.iloc[b]/f.gbpinr.iloc[a]-1),1),
          pound_vs_dollar_pct=round(100*(f.gbpusd.iloc[b]/f.gbpusd.iloc[a]-1),1),dollar_vs_rupee_pct=round(100*(f.usdinr.iloc[b]/f.usdinr.iloc[a]-1),1),pound_share=round(100*sh),mostly=side,
          euro_vs_dollar_pct=round(100*(f.eurusd.iloc[b]/f.eurusd.iloc[a]-1),1),brent_from=round(at(DR.brent_usd_fred,A)),brent_to=round(at(DR.brent_usd_fred,B)),vix_from=round(at(DR.vix,A)),vix_to=round(at(DR.vix,B)),
          us_shares_pct=round(100*(at(DR.sp500,B)/at(DR.sp500,A)-1)),us_2y_from=at(YD.us_2y,A),us_2y_to=at(YD.us_2y,B),india_rate_from=at(pol.india_repo,A),india_rate_to=at(pol.india_repo,B),uk_rate_from=at(pol.uk_bank_rate,A),uk_rate_to=at(pol.uk_bank_rate,B)))
    return pd.DataFrame(R)
if __name__=='__main__':
    t=table(TH); t=t[~((t.index==len(t)-1)&(t.change_pct.abs()<100*TH))]      # the last days since the latest turning point are not yet a move
    ids=pd.read_csv('/mnt/project-files/gbpinr/move-causes/moves.csv').query("level=='swing'").set_index('start').id      # keep the names other files use: S04 and S05 fell away when the 9 October 2007 misprint was dropped
    t.insert(0,'id',[ids[str(d)] for d in t.start]); t.to_csv(C+'/swings.csv',index=False); print(len(t),(t.change_pct.abs()>=100*TH).sum())
