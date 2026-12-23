"""Trading rules on the pound against the rupee, 2006 to 2026, weekly, after costs. Position +1 = long pound against rupee, -1 = short.
Weekly profit = position x (rate change + interest on pounds - interest on rupees), at policy rates, less 0.10% of the amount traded on every change of position."""
from features import *
import pickle
from scipy.stats import norm,skew,kurtosis
a=IX[0]; T=len(dts); gap=(i_in-i_uk)/5200; R=np.r_[r[:,2],np.nan]; lpx=pd.Series(s[:,2]); xs=R-gap       # xs[t]: profit of long pound from week t to t+1
sg=lambda x:np.nan_to_num(np.sign(x))
rules={'Hold rupees, short pound (carry)':-np.ones(T),'Hold pounds':np.ones(T),'Carry only when the gap is above 4 points':-(i_in-i_uk>4).astype(float),
 'Follow the last month':sg(lpx-lpx.shift(4)),'Follow the last 3 months':sg(lpx-lpx.shift(13)),'Follow the last 12 months':sg(lpx-lpx.shift(52)),
 'Above or below the 10-week average':sg(lpx-lpx.rolling(10).mean()),'Above or below the 40-week average':sg(lpx-lpx.rolling(40).mean()),
 '10-week against 40-week average':sg(lpx.rolling(10).mean()-lpx.rolling(40).mean()),
 'Bet on a return to the 3-year average':-sg(lpx-lpx.rolling(156).mean()),'Bet against last month':-sg(lpx-lpx.shift(4)),
 'Buy after a 5% fall from the 1-year high':(lpx-lpx.rolling(52).max()<-.05).astype(float).values,'Short rupee when fear (VIX) is above 25':(X['fear: VIX']>25).astype(float).values,
 'Follow oil over 3 months':sg(X['oil: 3m'].values),'Follow the dollar against emerging currencies, 3 months':sg(X['dollar vs emerging currencies 3m'].values)}
M=pickle.load(open(C+'/model_oos.pkl','rb')); S_=pickle.load(open(C+'/sim_oos.pkl','rb'))
def fromq(get): p=np.full(T,np.nan); [p.__setitem__(i,v) for i,v in get()]; return p
lin=np.full(T,np.nan); tr=np.full(T,np.nan); nn=np.full(T,np.nan); si=np.full(T,np.nan)
for m in M:
    for arr,k in ((lin,'linear'),(tr,'trees'),(nn,'neural')): te,q=m[(k,13)]; arr[IX[te]]=q[:,5]
for o in S_: si[o['te']]=o['full mean'][:,1]
for n,arr in (('Trained model: linear',lin),('Trained model: trees',tr),('Trained model: neural net',nn),('Simulated market forecast',si)): rules[n]=np.where(np.isfinite(arr),np.sign(arr-100*13*gap),np.nan)
rng=np.random.default_rng(0); rows=[]
def stat(x): return x.mean()*52*100,x.std()*np.sqrt(52)*100,x.mean()/(x.std()+1e-12)*np.sqrt(52)
P={}
for n,p in rules.items():
    p=np.asarray(p,float); st=a if np.isfinite(p[a]) else np.where(np.isfinite(p))[0][0]; q=p[st:T-1]; x=q*xs[st:T-1]-.001*np.abs(np.diff(np.r_[0,q])); P[n]=(st,x)
    m,v,sh=stat(x); L=26; nb=-(-len(x)//L); ix=(rng.integers(0,len(x),(3000,nb))[:,:,None]+np.arange(L)).reshape(3000,-1)[:,:len(x)]%len(x); b=x[ix].mean(1)*5200
    c=np.cumsum(x); dd=100*(c-np.maximum.accumulate(np.r_[0,c])[1:]).min(); h=len(x)//2
    rows.append(dict(rule=n,start=str(dts[st].date()),per_year=m,lo=np.percentile(b,2.5),hi=np.percentile(b,97.5),swing=v,ratio=sh,worst_fall=dd,first_half=stat(x[:h])[0],second_half=stat(x[h:])[0],trades_per_year=np.abs(np.diff(np.r_[0,q])).sum()/2/(len(x)/52)))
D=pd.DataFrame(rows)
# luck-adjusted: the best of N tries is expected to look good by chance (deflated Sharpe ratio, Bailey and Lopez de Prado)
sr=D.ratio.values/np.sqrt(52); V=sr.var(); N=len(sr); e=.5772; sr0=np.sqrt(V)*((1-e)*norm.ppf(1-1/N)+e*norm.ppf(1-1/(N*np.e)))
D['chance_real']=[100*norm.cdf((z-sr0)*np.sqrt(len(P[n][1])-1)/np.sqrt(1-skew(P[n][1])*z+(kurtosis(P[n][1],fisher=False)-1)/4*z*z)) for n,z in zip(D.rule,sr)]
D=D.sort_values('ratio',ascending=False); D.to_csv('/mnt/project-files/gbpinr/analysis/results/trading_rules.csv',index=False); print(D.round(2).to_string()); print('rules',N,'best-of-N hurdle, yearly ratio %.2f'%(sr0*np.sqrt(52)))
