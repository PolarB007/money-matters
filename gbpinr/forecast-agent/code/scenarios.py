"""Scenarios for GBP/INR, defined by numbers so they can be scored later.
What the pound and the rupee each do against the dollar is drawn from past pairs of moves (each divided by the width the past-moves model gave that day), then scaled to today's widths. Average move removed, so the centre is today's rate."""
from textlayer import *
QUIET={21:2.,63:3.}; PG,PI=('GBP','USD'),('INR','USD')
NAMES=['quiet','up_rupee','up_pound','down_rupee','down_pound']      # up = the pound costs more rupees
def classify(g,i,h):
    """g = pound against the dollar, i = rupee against the dollar, in log per cent; GBP/INR move = g - i."""
    x=g-i; c=np.where(np.abs(x)<=QUIET[h],0,np.where(x>0,np.where(-i>=g,1,2),np.where(i>=-g,3,4))); return c
def widths(h,yr): o,_=e1_all(h,yr); return o[PG],o[PI],o[TARGET]
def zpairs(h,s0,wg,wi,start='2001-01-01'):
    I=np.arange(n); g,i=YP[h][PG],YP[h][PI]; k=np.where((days>=start)&(I+h<s0)&np.isfinite(g)&np.isfinite(i)&np.isfinite(wg)&np.isfinite(wi))[0]; z=np.c_[g[k]*np.exp(-wg[k]),i[k]*np.exp(-wi[k])]; return z-z.mean(0)
def draw(z,wg,wi,mirror=False):
    q=np.r_[z,-z] if mirror else z; return q[:,0]*np.exp(wg),q[:,1]*np.exp(wi)
def test(h,first,last,mirror=False):
    out=[]
    for yr in range(first,last+1):
        s0=np.searchsorted(days.values,np.datetime64(f'{yr}-01-01')); wg,wi,wt=widths(h,yr); z=zpairs(h,s0,wg,wi); I=np.arange(n); k=np.where((days>='2001-01-01')&(I+h<s0)&np.isfinite(YP[h][PG])&np.isfinite(YP[h][PI]))[0]; f0=(np.bincount(classify(YP[h][PG][k],YP[h][PI][k],h),minlength=5)+1)/(len(k)+5)
        for t in oi[yrs==yr]:
            if not (np.isfinite(YP[h][PG][t]) and np.isfinite(YP[h][PI][t]) and np.isfinite(wg[t])): continue
            g,i=draw(z,wg[t],wi[t],mirror); p=(np.bincount(classify(g,i,h),minlength=5)+1)/(len(g)+5); c=classify(YP[h][PG][t:t+1],YP[h][PI][t:t+1],h)[0]; x=g-i; big=np.mean(np.abs(x)>CUT[h]); lo_,hi_=np.percentile(x,(10,90)); y=YP[h][TARGET][t]
            out.append(dict(ix=t,year=yr,c=c,ll=np.log(p[c]),ll0=np.log(f0[c]),br=((p-np.eye(5)[c])**2).sum(),br0=((f0-np.eye(5)[c])**2).sum(),big=big,in80=lo_<=y<=hi_,**{f'p{j}':p[j] for j in range(5)},**{f'f{j}':f0[j] for j in range(5)}))
    return pd.DataFrame(out)
