"""The live agent. 1) odds of a big move from the tested past-moves model, refitted on every finished outcome; 2) which dated events ahead raise the risk of a big day; 3) scenarios that add to 100%.
Usage: python live.py out.json   (run refresh.py first, and put the last two or three days in data/live_rates.csv)"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scenarios import *
def fit_now(h,step=5,lam=1e-4,shrink=20,start='2001-01-01'):
    """Exactly the tested recipe (panel.allpairs), trained on all outcomes finished by today."""
    I=np.arange(n); Xs,ys,tr=[],[],{}
    for p in PAIRS:
        g=np.isfinite(FP[p].values).all(1)&np.isfinite(YP[h][p])&(days>=start); i=np.where(g)[0][::step]; tr[p]=i; Xs.append(FP[p].values[i]); ys.append(YP[h][p][i])
    X=np.concatenate(Xs); mu,sd=X.mean(0),X.std(0)+1e-9; a,b,nu=fit_scale(np.clip((X-mu)/sd,-5,5),np.concatenate(ys),lam); f=lambda p,k:a+np.clip((FP[p].values[k]-mu)/sd,-5,5)@b
    def one(p):
        i=tr[p]; a2,_,nu2=fit_scale(np.zeros((len(i),0)),YP[h][p][i],0,off=f(p,i)); ne=len(i)*step/h; return f(p,np.arange(n))+a2*ne/(ne+shrink),nu2
    return one
def fixed_now(h):
    y=YP[h][TARGET]; k=np.where((days>='2001-01-01')&np.isfinite(y))[0]; r=np.where((days>=days[-1]-pd.Timedelta(days=5*365))&np.isfinite(y))[0]; return float(np.mean(np.abs(y[k])>CUT[h])),float(np.mean(np.abs(y[r])>CUT[h]))
def scen_now(h,one,spot):
    wg,_=one(PG); wi,_=one(PI); wt,nt=one(TARGET); z=zpairs(h,n,wg,wi); g,i=draw(z,wg[-1],wi[-1]); x=g-i
    s=np.interp(np.linspace(.02,.98,49),np.linspace(0,1,len(x)),np.sort(np.abs(x))); q=np.exp(wt[-1])*stats.t.ppf(.5+np.linspace(.02,.98,49)/2,nt); k=float(np.median(q/s)); g,i=g*k,i*k; x=g-i           # same width as the tested GBP/INR model
    c=classify(g,i,h); o=[]
    for j,nm in enumerate(NAMES):
        m=c==j; r=spot*np.exp(np.percentile(x[m],(10,50,90))/100); o.append(dict(name=nm,p=float(m.mean()),lo=float(r[0]),mid=float(r[1]),hi=float(r[2]),pound_vs_dollar=float(np.median(g[m])),rupee_vs_dollar=float(np.median(i[m])),big=float((np.abs(x[m])>CUT[h]).mean())))
    return o,k
def event_days(spot,horizon=66):
    m,(ac,b,mu,sd,nuc)=pool_mult(n,retbase=True); f=feats(LP[TARGET]).values[-1]; base=ac+np.clip((f-mu)/sd,-5,5)@b; p0=pbig(base,nuc,1.); out=[]
    for r in SE[(SE.i>=n)&(SE.i<n+horizon)].sort_values('date').itertuples():
        j=KINDS.index(r.kind); 
        if not relevant(TARGET,r.kind): continue
        out.append(dict(date=str(r.date.date()),kind=r.kind,event=LAB[r.kind],mult=float(np.exp(m[j])),p1=float(pbig(base+m[j],nuc,1.)),note=r.note,source=r.source_link))
    dd={}
    for e in out: dd.setdefault(e['date'],[]).append(e)
    by=[dict(date=k,events=[x['event'] for x in v],kinds=[x['kind'] for x in v],mult=float(np.prod([x['mult'] for x in v])),p1=float(pbig(base+np.sum([m[KINDS.index(x['kind'])] for x in v]),nuc,1.)),notes=[x['note'] for x in v],sources=[x['source'] for x in v]) for k,v in sorted(dd.items())]
    return float(p0),out,by,{KINDS[j]:float(np.exp(m[j])) for j in range(len(KINDS))}
def main(out):
    spot=float(fx.gbpinr.iloc[-1]); d=dict(made_from=str(days[-1].date()),spot=spot,usdinr=float(fx.usdinr.iloc[-1]),gbpusd=float(fx.gbpusd.iloc[-1]),own={k:round(float(np.exp(v)),3) for k,v in FP[TARGET].iloc[-1].items()},h={})
    hist=FP[TARGET].own21['2006-01-01':]; d['calm_rank']=float((hist<hist.iloc[-1]).mean())
    for h in HZ:
        one=fit_now(h); ls,nu=one(TARGET); w=ls[-1]; e=dict(end=str(cal[n-1+h].date()),cut=CUT[h],p_big=float(pbig(w,nu,CUT[h])),width=float(np.exp(w)),nu=float(nu)); e['p_fixed'],e['p_5y']=fixed_now(h)
        for k in (.5,.8,.9): q=np.exp(w)*stats.t.ppf(.5+k/2,nu)/100; e[f'r{int(k*100)}']=[spot*np.exp(-q),spot*np.exp(q)]
        if h>5: e['scenarios'],e['leg_scale']=scen_now(h,one,spot)
        s=pbig(ls[-260:],nu,CUT[h]); e['p_month_ago']=float(s[-22]); e['p_year_range']=[float(np.nanmin(s)),float(np.nanmax(s))]; d['h'][str(h)]=e
    d['p1_ordinary'],d['events'],d['days'],d['mult']=event_days(spot); json.dump(d,open(out,'w'),indent=1); return d
if __name__=='__main__': main(sys.argv[1])
