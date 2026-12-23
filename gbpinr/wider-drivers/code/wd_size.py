"""Does a group improve the live agent's width model (past moves, 48 pairs)? Added on top of its out-of-sample log width, refitted each January."""
import sys; sys.path[:0]=['/mnt/project-files/gbpinr/forecast-agent/code']
import numpy as np,pandas as pd,panel as Q
def base_widths(first=2008):
    return {h:Q.pwalk(h=h,first=first,last=2026) for h in Q.HZ}
def size_test(GR,dts,BW,lams=(.003,.01,.03,.1,.3)):
    out=[]; OD={}
    for h in Q.HZ:
        m=BW[h]; ix,ls,nu,y=m['ix'],m['ls'],m['nu'],m['y']; dd=Q.days[ix]; row=np.searchsorted(dts.values,dd.values,side='right')-1; yr=dd.year.values      # latest Wednesday row at or before the forecast day
        for g,X in GR.items():
            A=X.values[row]; nl=np.full(len(ix),np.nan); nn=nl.copy(); l0=nl.copy(); n0=nl.copy()
            for t in range(2012,2027):
                te=np.where(yr==t)[0]; s0=np.searchsorted(Q.days.values,np.datetime64(f'{t}-01-01')); tr=np.where((ix+h<s0)&np.isfinite(y))[0]; mu=np.nanmean(A[tr],0); sd=np.nanstd(A[tr],0)+1e-9; Z=np.clip(np.nan_to_num((A-mu)/sd),-3,3)
                bl=np.array_split(np.arange(len(tr)),5); gap=h//5+1; sc=[]
                for lam in lams:
                    e=0
                    for k in bl:
                        f=np.r_[0:max(k[0]-gap,0),min(k[-1]+gap,len(tr)):len(tr)]; a,b,v=Q.fit_scale(Z[tr][f],y[tr][f],lam,off=ls[tr][f]); e+=Q.tnll(y[tr][k],a+Z[tr][k]@b+ls[tr][k],v).sum()
                    sc.append(e)
                a,b,v=Q.fit_scale(Z[tr],y[tr],lams[int(np.argmin(sc))],off=ls[tr]); nl[te]=a+Z[te]@b+ls[te]; nn[te]=v
                a,_,v=Q.fit_scale(np.zeros((len(tr),0)),y[tr],0,off=ls[tr]); l0[te]=a+ls[te]; n0[te]=v
            hit=np.abs(y)>Q.CUT[h]; p1=Q.pbig(nl,nn,Q.CUT[h]); p0=Q.pbig(ls,nu,Q.CUT[h]); p00=Q.pbig(l0,n0,Q.CUT[h]); OD[(g,h)]=pd.DataFrame(dict(date=dd,agent=p0,recal=p00,new=p1,hit=hit,y=y))
            for nm,(a_,b_) in {'2012-2019':(2012,2019),'2020-2026':(2020,2026)}.items():
                ok=(yr>=a_)&(yr<=b_)&np.isfinite(y); L=26 if h==63 else 13
                dl=-Q.tnll(y[ok],nl[ok],nn[ok])+Q.tnll(y[ok],ls[ok],nu[ok]); db=(p0[ok]-hit[ok])**2-(p1[ok]-hit[ok])**2; dr=(p00[ok]-hit[ok])**2-(p1[ok]-hit[ok])**2; B=np.mean((p0[ok]-hit[ok])**2)
                q=Q.block_ci(dl,L); r=Q.block_ci(db,L); one=lambda q:q[3]/2 if q[0]>0 else 1-q[3]/2; rr=Q.block_ci(dr,L)
                out.append(dict(days=h,group=g,period=nm,log_gain=100*q[0],lo=100*q[1],hi=100*q[2],p=one(q),brier_gain=100*r[0]/B,b_lo=100*r[1]/B,b_hi=100*r[2]/B,p_brier=one(r),brier_vs_relevel=100*rr[0]/B,n=int(ok.sum()),big=int(hit[ok].sum())))
    return pd.DataFrame(out),OD
