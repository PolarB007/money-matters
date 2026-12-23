"""The final check, 2020 to 2026, with the settings in results/chosen.json; and the same table for the choosing years. Writes results/final_*.csv."""
from score import *
import json
RS='/mnt/project-files/gbpinr/next-day-agent/results/'; d=pickle.load(open(CW+'d_real.pkl','rb')); pick=json.load(open(RS+'chosen.json')); pd.set_option('display.width',260,'display.max_columns',60)
order=['linear','trees','lstm','transformer','reward','words','profit']; names=[pick[k] for k in order]; lab={v:k for k,v in pick.items()}
bl=tuple(pick[k] for k in ('linear','trees','lstm','transformer','reward')); COL=['points','pts_lo','pts_hi','avg_said','corr','right','right_lo','right_hi','right2','right2_lo','right2_hi','gross_yr','gross_lo','gross_hi','net_yr','net_lo','net_hi','breakeven_cost','turnover_yr','size_vs_usual','su_lo','su_hi','size_vs_recent','sr_lo','sr_hi','size_corr']
def period(y0,y1,nm,ns=names):
    R,t,ix=table(d,'real',ns,y0,y1,blend=bl if all(b in ns for b in bl) else None); T=show(R,COL); T.index=[lab.get(i,i) for i in T.index]; T.insert(0,'days',len(t)); T.to_csv(RS+f'final_{nm}.csv',index_label='method'); y=np.abs(d['Y'].pair.values[t]); print(f'\n{nm}: {len(t)} days, average move {100*y.mean():.1f} hundredths of a per cent, median {100*np.median(y):.1f}'); print(T.astype(float).round(2).to_string()); return R,t,ix
if __name__=='__main__':
    R,t,ix=period(2020,2026,'2020_2026'); all8=[n for n in names if not n.startswith('profit')]+['blend']; out={}
    for key,ns,nm in (('_pts',all8,'points'),('_hit',all8+[pick['profit']],'direction'),('_hit2',all8+[pick['profit']],'direction, second source'),('_net',all8+[pick['profit']],'profit after cost'),('_gross',all8+[pick['profit']],'profit before cost'),('_sz',[n for n in all8 if '_sz' in R[n]],'size against last month')):
        p,b=best_of(R,ns,key,ix); out[nm]=dict(best=lab.get(b,b),luck=round(p[b],3)); print(nm,'best:',lab.get(b,b),'chance of a best this good by luck',round(p[b],3))
    json.dump(out,open(RS+'best_of.json','w'),indent=1)
    A,ta,_=period(2012,2019,'2012_2019',[n for n in names if not n.startswith('words')]); W_,_,_=period(2016,2019,'2016_2019',[pick['linear'],pick['words']])
    rows=[]                                             # year by year
    for y in range(2012,2027):
        ns=[n for n in names if not (n.startswith('words') and y<2016)]; Q,tt,i2=table(d,'real',ns,y,y,blend=bl,rules=False,B=200)
        for k,v in Q.items(): rows.append(dict(year=y,method=lab.get(k,k),days=len(tt),points=v.get('points'),right=v['right'],net_yr=v['net_yr']))
    Y=pd.DataFrame(rows); Y.to_csv(RS+'by_year.csv',index=False); print(Y.pivot(index='year',columns='method',values='points').round(2).to_string()); print(Y.pivot(index='year',columns='method',values='right').round(1).to_string())
    rw=load(d,'real',pick['reward'],2020,2026); sg=d['SG'].pair.values[rw.t.values]; m=100*np.abs(rw.mu.values*sg); print('reward agent says: median size of its call',np.median(m).round(2),'90th pct',np.percentile(m,90).round(2),'max',m.max().round(1),'(hundredths of a per cent)')
    # does the size answer sort calm days from jumpy ones?
    y=100*np.abs(d['Y'].pair.values[t]); P,_=frame(d,'real',names,2020,2026); sgt=d['SG'].pair.values[t]; q=[]
    for k,s in [(lab[n],P[n].sz.values*sgt) for n in names if not n.startswith('profit')]+[('last month rule',sgt)]:
        o=np.argsort(s,kind='stable'); f=len(o)//5; a,b=y[o[:f]],y[o[-f:]]; q.append(dict(method=k,calm_fifth_typical=np.median(a),jumpy_fifth_typical=np.median(b),calm_over_1pct=100*np.mean(a>100),jumpy_over_1pct=100*np.mean(b>100)))
    Q=pd.DataFrame(q); Q.to_csv(RS+'size_sorting.csv',index=False); print(Q.round(1).to_string(index=False))
