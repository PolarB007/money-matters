import sys,re,csv,collections
sys.path.insert(0,'/tmp/rbiwork/code');from pall import rows
H='/tmp/rbiwork/html/';OUT='/mnt/project-files/gbpinr/wider-drivers/data/'
M={m:i+1 for i,m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
# edition order old -> new, so newer overwrites
TO=[8766,9720,10733,11797,12897,13797,14565,15330,15999,16652,17344,18670,19936,20605,21297,22009,22677,23381,24033]
PR=[8767,9721,10734,11798,12898,13798,14566,15331,16000,16653,17345,18671,19937,20606,21298,22010,22678,23382,24034]
def num(s):
    s=re.sub(r'[,\s\xad$#@*]','',s)
    if s in('','.','-','–','..','...','—','NA','N.A.'):return None
    return float(s)
def mon(s):
    m=re.match(r'\s*([A-Za-z]{3})[a-z]*\.?\s*[\*\$#@P]*\s*$',s)
    return M.get(m.group(1).lower()) if m else None
turn={};conf=[]
for pid in TO:
    fy=None;m=None;d={};last=-1
    for r in rows(H+f'p{pid}.html'):
        h=re.match(r'((?:19|20)\d\d)\s*-\s*\d\d',r[0]) if r else None
        if h: fy=int(h.group(1));last=-1;continue
        if fy is None or not r: continue
        c=r
        if mon(c[0]):
            m=mon(c[0]);pos=(m-4)%12
            if pos<last: fy+=1;print('  implied year',pid,fy,m)
            last=pos;rest=c[1:]
        elif c[0]=='' : rest=c[1:]
        else: rest=c
        if not rest or m is None: continue
        k=rest[0].strip().lower()[:1]
        if k not in 'ps' or not k or len(rest)!=16: continue
        v=[num(x) for x in rest[1:]]
        d.setdefault((fy if m>=4 else fy+1,m),{})[k]=v
    print(pid,len(d),min(d,default=None),max(d,default=None))
    for k,x in d.items():
        if len(x)!=2: print('half',pid,k);continue
        if all(z is None for z in x['p']):continue
        if k in turn:
            o=turn[k][0]
            diff=max(abs((o[s][14] or 0)-(x[s][14] or 0))/(x[s][14] or 1) for s in 'ps')
            if diff>0.02: conf.append((k,turn[k][1],pid,round(diff,3)))
        turn[k]=(x,pid)
print('revisions>2%',conf)
# column index in v: 0 spot,1 fwd,2 cancel,3-5 fcyfcy,6 merch total,7 ib spot,8 swap,9 fwd,10-12 fcyfcy,13 ib total,14 grand
bad=[]
for k,(x,pid) in sorted(turn.items()):
    for s in 'ps':
        v=[z or 0 for z in x[s]]
        for name,got,tot in [('merch',sum(v[0:6]),v[6]),('ib',sum(v[7:13]),v[13]),('grand',v[6]+v[13],v[14])]:
            if abs(got-tot)>max(2,0.001*tot): bad.append((k,s,pid,name,round(got,1),tot))
print('sumbad',len(bad),bad[:40])
with open(OUT+'fx_turnover_monthly.csv','w') as f:
    w=csv.writer(f);w.writerow('date merchant_inr_total merchant_inr_spot merchant_inr_forward interbank_inr_total interbank_inr_spot interbank_inr_swap interbank_inr_forward grand_total merchant_inr_purchase merchant_inr_sale page_id'.split())
    turn={k:v for k,v in turn.items() if k>=(2004,4)}
    for k,(x,pid) in sorted(turn.items()):
        def s(*ix):
            vals=[x[a][i] for a in 'ps' for i in ix]
            return '' if all(z is None for z in vals) else round(sum(z or 0 for z in vals),1)
        g=s(14)
        alt=round(sum(sum(z or 0 for z in x[a][:6])+(x[a][13] or 0) for a in 'ps'),1)
        if abs(alt-g)>0.001*g: print('grand recomputed',k,g,alt);g=alt
        def one(a):return round(sum(x[a][i] or 0 for i in (0,1,2)),1)
        w.writerow([f'{k[0]}-{k[1]:02d}-01',s(0,1,2),s(0),s(1),s(7,8,9),s(7),s(8),s(9),g,one('p'),one('s'),pid])
# premia
pr={}
pc=[]
for pid in PR:
    pages=[([],[])]
    for r in rows(H+f'p{pid}.html'):
        if r and r[0].startswith('Year'):
            if pages[-1][0] or pages[-1][1]: pages.append(([],[]))
            continue
        i=0;col=0
        while i<len(r) and col<2:
            a=r[i].strip()
            y=re.fullmatch(r'((?:19|20)\d\d)[\s\*\$#@]*',a)
            if y:
                pages[-1][col].append(('y',int(y.group(1))));col+=1;i+=1
                while i<len(r) and r[i]=='' : i+=1
                continue
            if len(r)>4 and i%4==0 and r[i:i+4]==['']*4: col+=1;i+=4;continue
            m=mon(a)
            if m and i+3<len(r):
                pages[-1][col].append((m,[num(z) for z in r[i+1:i+4]]));col+=1;i+=4;continue
            i+=1
    d={};yr=None;lm=0
    for pg in pages:
        for side in pg:
            for k,v in side:
                if k=='y': yr=v;lm=0;continue
                if yr is None: continue
                if k<=lm: yr+=1;print('  prem implied year',pid,yr,k)
                lm=k
                if any(z is not None for z in v): d[(yr,k)]=v
    print('prem',pid,len(d),min(d,default=None),max(d,default=None))
    for k,v in d.items():
        if k in pr and any(a is not None and b is not None and abs(a-b)>0.05 for a,b in zip(v,pr[k][0])): pc.append((k,pr[k],v,pid))
        pr[k]=(v,pid)
pr={k:v for k,v in pr.items() if k>=(2000,1)}
pc=[c for c in pc if c[0]>=(2000,1)]
print('prem revisions',len(pc),pc[:10])
with open(OUT+'forward_premia_monthly.csv','w') as f:
    w=csv.writer(f);w.writerow('date m1 m3 m6 page_id'.split())
    for k,(v,pid) in sorted(pr.items()):
        w.writerow([f'{k[0]}-{k[1]:02d}-01']+['' if z is None else z for z in v]+[pid])
for nm,dd in (('turn',turn),('prem',pr)):
    ks=sorted(dd);a,b=ks[0],ks[-1]
    allm=[(y,m) for y in range(a[0],b[0]+1) for m in range(1,13) if a<=(y,m)<=b]
    print(nm,a,b,len(ks),'missing',[k for k in allm if k not in dd])
def spikes(dd,f):
    ks=sorted(dd)
    for i in range(1,len(ks)-1):
        a,b,c=f(dd[ks[i-1]]),f(dd[ks[i]]),f(dd[ks[i+1]])
        for j,(p,q,r) in enumerate(zip(a,b,c)):
            if p and q and r and (q>3*max(p,r) or q<min(p,r)/3): print('spike',ks[i],j,p,q,r)
spikes(turn,lambda t:[(t[0]['p'][i] or 0)+(t[0]['s'][i] or 0) for i in (0,1,7,8,9,14)])
spikes(pr,lambda t:t[0])
