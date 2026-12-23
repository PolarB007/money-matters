import sys,re,csv,collections;sys.path.insert(0,'/tmp/rbiwork/code');from common import *
OUT='/mnt/project-files/gbpinr/wider-drivers/data/'
def num(s):
    s=s.strip().replace('−','-').replace('–','-').replace('—','-')
    s=re.sub(r'^\(\-\)\s*','-',s)
    if s in('','-','..','...','NA','N.A.'): return 0.0 if s=='-' else None
    m=re.match(r'^(-?)\s*([\d,]*\.?\d+)',s)
    return float(m.group(1)+m.group(2).replace(',','')) if m else None
def years(months,ik):
    y,m=ik; last=months[-1]; yr=y if last<m else y-1
    out=[0]*len(months)
    for j in range(len(months)-1,-1,-1):
        if j<len(months)-1 and months[j]>=months[j+1]: yr-=1
        out[j]=yr
    return [(a,b) for a,b in zip(out,months)]
store=collections.defaultdict(dict)   # field -> (y,m) -> (val,page)
hist=collections.defaultdict(list)
def put(f,k,v,pid):
    if v is None: return
    hist[(f,k)].append((v,pid)); store[f][k]=(v,pid)
NRI=[('total','1 NRI Deposits')]
LRS=['total','deposit','property','equity_debt','gift','donations','travel','maintenance','medical','studies','others']
def lrskey(lab):
    l=lab.lower().replace(' ','')
    for k,p in [('total',r'outwardremittance|^total'),('deposit','deposit'),('property','purchaseofimmo|purchaseofimmov|immovable|immova'),('equity_debt','investmentinequity|inequity'),('gift','gift'),('donations','donation'),('business',r'businesstravel'),('pilgrim','pilgrimage'),('edu','education'),('othertravel','othertravel'),('travel',r'travel'),('maintenance','maintenance'),('medical','medical'),('studies','studies'),('others',r'^(\d+\.\d*)?others')]:
        if re.search(p,l): return k
def label(r):
    i=0;lab=''
    while i<len(r) and not re.match(r'^[\(\-–]*\s*[\d,]*\.?\d+[\)\s\-–\(]*$|^(-|–|\.\.|)$',r[i].strip()) or (i<len(r) and re.fullmatch(r'(\d+\.|)',r[i].strip()) and not lab):
        lab+=r[i];i+=1
    return lab.strip()
for ik,t,pid in issues():
    R=rows(path(pid))
    dt=next((r[0] for r in R if r and r[0].startswith('Date :')),None)
    mm=re.search(r'(\w{3}) \d+, (\d{4})',dt); idt=(int(mm.group(2)),M[mm.group(1).lower()])
    assert idt==ik,(ik,idt,pid)
    modern=any(c=='Outstanding' for r in R for c in r) or any(r and r[0].strip().startswith('Item') and any(re.match(r'20\d\d(\s|$|\()',c) and '-' not in c for c in r[1:]) for r in R)
    if modern:
        h=None
        for n,r in enumerate(R):
            c=[x for x in r if x]
            if len(c)>=2 and all(single(x) or isrange(x) for x in c): h=n;cols=c;break
        assert h is not None,(ik,t,pid)
        if t=='nri':
            out=cols[:-2];fl=cols[-2:]
            oy=years([single(x) for x in out],ik)
            end=fl[-1].split('.')[-2 if fl[-1].strip().endswith('.') else -1]
            end=M[re.findall(r'[A-Za-z]{3,}',fl[-1])[-1][:3].lower()]
            assert end==oy[-1][1],(pid,cols)
        else:
            use=cols[-3:] if t=='fi' else cols
            ys=years([single(x) for x in use],ik)
        for r in R[h+1:]:
            if len(r)<len(cols)+1: continue
            lab=label(r[:len(r)-len(cols)]) or r[0]
            v=[num(x) for x in r[-len(cols):]]
            if t=='nri':
                if not re.match(r'1\.?\s*NRI',r[0]+' '+r[1]): continue
                for k,x in zip(oy,v[:-2]): put('nri_out',k,x,pid)
                y,m=oy[-1]
                put('nri_ytd',(y,m),v[-1],pid)
                put('nri_ytd',(y-1,m),v[-2],pid)
            elif t=='fi':
                l=r[0].replace(' ','')
                f='net_fdi' if l.startswith('1.1NetForeign') else 'gross' if re.match(r'1\.1\.1\.1Gross',l) else 'netport' if l.startswith('1.2NetPortfolio') else None
                if f:
                    for k,x in zip(ys,v[-3:]): put(f,k,x,pid)
            else:
                if re.match(r'\s*1\.\d+\.\d',r[0]): continue
                k_=lrskey(r[0] if not re.fullmatch(r'[\d\.]*',r[0]) else r[0]+r[1])
                if k_:
                    for k,x in zip(ys,v): put('lrs_'+k_,k,x,pid)
    else:
        fys=[];months=None;sec=None;lastpos=-1;fy=None;gross=False;net=False
        for n,r in enumerate(R):
            if not r: continue
            if r[0].strip() in('Item','Purpose','SCHEME','Scheme'):
                nxt=R[n+1]
                fys=[int(x[:4]) for x in r[1:] if re.match(r'20\d\d-\d\d',x)]
                mc=[x for x in nxt if x]
                if fys and mc and all(single(x) or isrange(x) for x in mc):
                    months=[];fy=fys[0];lp=-1;j=0
                    for x in mc:
                        if isrange(x): months.append(None);continue
                        mo=single(x);p=(mo-4)%12
                        if p<=lp: fy+=1
                        lp=p;months.append((fy if mo>=4 else fy+1,mo))
                    sec='out' if 'End' in ' '.join(r) else 'flow'
                else: months=None
                continue
            if months is None or len(r)<len(months)+1: continue
            if all(single(x) or isrange(x) or not x for x in r): continue
            lab=''.join(r[:len(r)-len(months)]);l=lab.replace(' ','')
            v=[num(x) for x in r[-len(months):]]
            f=None
            if t=='nri':
                if l.lower().startswith('total'): f='nri_out' if sec=='out' else 'nri_flow'
            elif t=='fi':
                if l.startswith('A.NetForeign'): f='net_fdi';net=True
                elif l.startswith('A.Direct'): net=False
                elif l.startswith('I.a.Gross') and net: f='gross'
                elif l.startswith('B.NetPortfolio') or l.startswith('B.Portfolio'): f='netport'
            else:
                k_=lrskey(lab)
                if k_: f='lrs_'+k_
            if f:
                for k,x in zip(months,v):
                    if k: put(f,k,x,pid)
# derived month flow from year-to-date
def prev(k): return (k[0],k[1]-1) if k[1]>1 else (k[0]-1,12)
def ks(a,b): return [(y,m) for y in range(a[0],b[0]+1) for m in range(1,13) if a<=(y,m)<=b]
for k,(v,pid) in store['nri_ytd'].items():
    if k in store['nri_flow']: continue
    if k[1]==4: store['nri_flow'][k]=(v,pid)
    elif prev(k) in store['nri_ytd']: store['nri_flow'][k]=(round(v-store['nri_ytd'][prev(k)][0],1),pid)
# cumulative for reported-monthly years
for k in sorted(store['nri_flow']):
    if k in store['nri_ytd']: continue
    if k[1]==4: store['nri_ytd'][k]=store['nri_flow'][k]
    elif prev(k) in store['nri_ytd']: store['nri_ytd'][k]=(round(store['nri_ytd'][prev(k)][0]+store['nri_flow'][k][0],1),store['nri_flow'][k][1])
def write(name,cols,fields,pagef):
    keys=sorted(set(k for f in fields for k in store[f]))
    with open(OUT+name,'w') as fh:
        w=csv.writer(fh);w.writerow(['date']+cols+['page_id'])
        for k in keys:
            pid=next(store[f][k][1] for f in pagef+fields if k in store[f])
            w.writerow([f'{k[0]}-{k[1]:02d}-01']+[store[f][k][0] if k in store[f] else '' for f in fields]+[pid])
    print(name,keys[0],keys[-1],len(keys),'missing rows',[k for k in ks(keys[0],keys[-1]) if k not in keys])
    for f,c in zip(fields,cols):
        mk=[k for k in keys if k not in store[f]]
        if mk: print('   blank',c,len(mk),mk[:4],mk[-4:])
write('nri_deposits_monthly.csv',['ytd_flow_fiscal_apr_usd_mn','month_flow_usd_mn','outstanding_usd_mn'],['nri_ytd','nri_flow','nri_out'],['nri_out'])
write('foreign_investment_monthly.csv',['net_fdi_usd_mn','gross_inflow_usd_mn','net_portfolio_usd_mn'],['net_fdi','gross','netport'],['netport'])
write('lrs_monthly.csv',LRS,['lrs_'+x for x in LRS],['lrs_total'])
# checks
print('LRS sum mismatch',[(k,v[0],round(s,1)) for k,v in sorted(store['lrs_total'].items()) for s in [sum(store['lrs_'+x].get(k,(0,))[0] for x in LRS[1:])] if abs(s-v[0])>max(1,0.005*v[0])])
bad=[]
for (f,k),h in hist.items():
    a=h[-1][0]
    if any(abs(a-b)>max(50 if not f.startswith('lrs') else 5,0.15*abs(a)) for b,_ in h): bad.append((f,k,sorted(set(h),key=lambda z:z[1])))
print('revisions',len(bad)); 
for b in sorted(bad,key=str)[:60]: print('  ',b)
for f,s in store.items():
    if f in('net_fdi','netport','nri_flow','nri_ytd'): continue
    K=sorted(s)
    for i in range(1,len(K)-1):
        a,b,c=s[K[i-1]][0],s[K[i]][0],s[K[i+1]][0]
        if b>3*max(a,c)>0 and b-max(a,c)>(20 if f.startswith('lrs') else 100): print('spike',f,K[i],a,b,c,s[K[i]][1])
