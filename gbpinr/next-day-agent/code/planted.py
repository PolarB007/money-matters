"""python planted.py : saves made-up records. straight_p / order_p = a planted link that a perfect reader would call right about p% of the time; none_k = pound and rupee moves shuffled in 20-day blocks, so no link with anything is left."""
from make import *
import data as D_
def signal(kind):
    CH=D_.build()['CH']; z=lambda x:((x-x.rolling(504,min_periods=100).mean())/x.rolling(504,min_periods=100).std()).clip(-4,4).fillna(0)
    if kind=='straight': return z(CH['US shares']-CH['oil'])                      # yesterday's US shares against oil
    x=CH['US shares'].fillna(0); return z(x.rolling(3).sum()/3**.5-x.shift(3).rolling(7).sum()/7**.5)      # last three days against the seven before: needs the order of days
def shuffled(seed):
    g=np.random.default_rng(seed); V=V0.copy(); dv=V[['INR','GBP']].diff().fillna(0).values; m=len(dv); nb=-(-m//20); b=g.permutation(nb); ix=np.concatenate([np.arange(k*20,min(k*20+20,m)) for k in b]); V[['INR','GBP']]=V[['INR','GBP']].iloc[0].values+np.cumsum(dv[ix],0); return V
if __name__=='__main__':
    base=build(); 
    for kind in ('straight','order'):
        s=signal(kind)
        for p in (53,55,58):
            rho=np.sin(np.pi*(p/100-.5)); a=(rho/np.sqrt(1-rho**2)*s*base['SG'].pair).shift(1).fillna(0); d=build(plant=a); sg=d['Y'].pair; m=(d['days']>='2012-01-01')&np.isfinite(sg)&(sg!=0)&(s!=0); print(kind,p,'a perfect reader is right',round(100*np.mean(np.sign(s[m])==np.sign(sg[m])),1),'% of days'); save(d,f'{kind}_{p}')
    keep=D_.V0
    for k in range(4): D_.V0=shuffled(k); save(build(),f'none_{k}'); D_.V0=keep
