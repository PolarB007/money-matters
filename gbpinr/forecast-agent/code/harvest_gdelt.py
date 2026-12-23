"""Daily news counts for GBP/INR from the free GDELT archives (https://www.gdeltproject.org).
Part 1 (events, 2006 on): events per day, place and type, with mentions, tone and Goldstein score.
Part 2 (gkg, April 2013 on): articles per day about the UK, India, the rupee, the pound, the Bank of England and the RBI, with themes, tone and headline words taken from the article address.
Streams each file, keeps only small daily summaries, and can be stopped and restarted. Usage: harvest_gdelt.py events|gkg OUTDIR WORKERS"""
import sys,os,re,io,json,time,zlib,zipfile,gzip,urllib.request,hashlib
from concurrent.futures import ProcessPoolExecutor,as_completed
B='https://storage.googleapis.com/data.gdeltproject.org/'
def get(p,tries=5):
    for k in range(tries):
        try: return urllib.request.urlopen(B+p,timeout=180).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(3*2**k)
        except Exception: time.sleep(3*2**k)
    raise RuntimeError('download failed '+p)
def index(p): return sorted(set(re.findall(r'href="([^"]+\.zip)"',get(p).decode('latin1'),flags=re.I)))
PLACES='UK IN US PK CH RS UP IR IS SA IZ GM FR IT GR TU JA KS KN BR SF AE QA SP EI BG CE NP'.split()
def events(f,out):
    import pandas as pd
    dst=f'{out}/{f[:8] if len(f)>14 else f[:6]}.csv.gz'
    if os.path.exists(dst): return f,0
    raw=get('events/'+f)
    if raw is None: return f,-1
    z=zipfile.ZipFile(io.BytesIO(raw)); use=[1,7,17,28,29,30,31,34,51,56]; nm=['sql','a1','a2','root','quad','gold','ment','tone','geo','added']
    d=pd.read_csv(z.open(z.namelist()[0]),sep='\t',header=None,usecols=use,names=nm if False else None,dtype=str,encoding='latin1',quoting=3,on_bad_lines='skip'); d.columns=nm
    daily=len(f)>14; d['day']=(d.added if daily else d.sql).str[:8]
    for c in ('gold','ment','tone'): d[c]=pd.to_numeric(d[c],errors='coerce').fillna(0)
    d['geo']=d.geo.where(d.geo.isin(PLACES),'OT'); d['mt']=d.ment*d.tone; d['mg']=d.ment*d.gold; d['n']=1
    a=d.groupby(['day','geo','root'],observed=True)[['n','ment','mt','mg']].sum().round(1).reset_index(); a.insert(0,'by','place')
    P=[]
    for c in ('GBR','IND','USA','PAK','CHN','RUS','IRN'):
        q=d[(d.a1==c)|(d.a2==c)].groupby(['day','root'],observed=True)[['n','ment','mt','mg']].sum().round(1).reset_index(); q.insert(1,'geo',c); q.insert(0,'by','actor'); P.append(q)
    q=d[((d.a1=='IND')&(d.a2=='PAK'))|((d.a1=='PAK')&(d.a2=='IND'))].groupby(['day','root'],observed=True)[['n','ment','mt','mg']].sum().round(1).reset_index(); q.insert(1,'geo','INDPAK'); q.insert(0,'by','pair'); P.append(q)
    pd.concat([a]+P).to_csv(dst+'.tmp',index=False,compression='gzip'); os.replace(dst+'.tmp',dst); return f,len(d)
SLUG=re.compile(rb'https?://([^/]+)/(?:[^<>\s]*/)?([^/<>\s?#]*[a-z]+[-_][a-z]+[-_][^/<>\s?#]*)')
FXR=re.compile(rb'\b(rupee|inr|forex|rbi)\b'); FXP=re.compile(rb'\b(sterling|gbp|pound)\b'); CBP=re.compile(rb'\b(bank of england|boe|mpc)\b'); CBR=re.compile(rb'\b(rbi|reserve bank|repo rate)\b')
def slug(urls):
    for u in urls.split(b'<UDIV>')[:4]:
        m=SLUG.search(u.lower())
        if m:
            t=re.sub(rb'\.(html?|php|aspx?|cms|ece|jsp)$',b'',m.group(2)); t=re.sub(rb'[-_+%]+',b' ',t); t=re.sub(rb'\b[a-z]?\d{4,}\b',b' ',t); t=re.sub(rb'\s+',b' ',t).strip()
            if t.count(b' ')>=3: return m.group(1).replace(b'www.',b''),t[:140]
    return b'',b''
def gkg(f,out):
    day=f[:8]; dst=f'{out}/{day}.json.gz'
    if os.path.exists(dst): return f,0
    raw=get('gkg/'+f)
    if raw is None: return f,-1
    z=zipfile.ZipFile(io.BytesIO(raw)); data=z.read(z.namelist()[0]); del raw
    G={g:dict(n=0,arts=0,tone=0.,neg=0.,pol=0.,th={}) for g in ('ALL','UK','IN','RUPEE','POUND','BOE','RBI','UKECON','INECON','UKCB','INCB')}; keep=[]; k=0
    def add(g,na,t,th):
        q=G[g]; q['n']+=1; q['arts']+=na; q['tone']+=t[0]; q['neg']+=t[2]; q['pol']+=t[3]
        if th is not None:
            for x in th: q['th'][x]=q['th'].get(x,0)+1
    for ln in data.split(b'\n'):
        p=ln.split(b'\t')
        if len(p)<11 or p[0]==b'DATE': continue
        k+=1
        try: na=int(p[1]); t=[float(x) for x in p[7].split(b',')[:4]]
        except ValueError: continue
        if len(t)<4: continue
        uk=b'#UK#' in p[4]; ind=b'#IN#' in p[4]; samp=k%20==0
        if not(uk or ind):
            add('ALL',na,t,None); 
            if not samp: continue
            th=[x for x in set(p[3].split(b';')) if x and not x.startswith((b'TAX_',b'WB_'))]
            for x in th: G['ALL']['th'][x]=G['ALL']['th'].get(x,0)+1
            continue
        th=[x for x in set(p[3].split(b';')) if x and not x.startswith((b'TAX_',b'WB_'))]
        add('ALL',na,t,th if samp else None)
        org=p[6]; dom,sl=slug(p[10]); g=[]
        if uk: g.append('UK')
        if ind: g.append('IN')
        ec=b'ECON_' in p[3] or b'EPU_' in p[3]
        if uk and ec: g.append('UKECON')
        if ind and ec: g.append('INECON')
        if ind and (any(b'RUPEE' in x for x in th if x.startswith(b'ECON_WORLDC')) and b'EXCHANGE_RATE' in p[3] or FXR.search(sl)): g.append('RUPEE')
        if uk and (any(b'STERLING' in x for x in th) and b'EXCHANGE_RATE' in p[3] or FXP.search(sl)): g.append('POUND')
        cb=b'ECON_CENTRALBANK' in p[3] or b'MONETARY_POLICY' in p[3]
        if uk and (cb and b'bank of england' in p[3].lower()+org or CBP.search(sl)): g.append('BOE')
        if ind and (cb and b'reserve bank' in org or CBR.search(sl)): g.append('RBI')
        if uk and cb: g.append('UKCB')
        if ind and cb: g.append('INCB')
        for x in g: add(x,na,t,th)
        if sl and ec:
            s=set(g); pr=3 if s&{'RUPEE','POUND'} else 2 if s&{'BOE','RBI'} else 1
            keep.append((pr,na,zlib.crc32(sl),'|'.join(x for x in g if x not in('UK','IN')),round(t[0],1),dom.decode('ascii','ignore'),sl.decode('ascii','ignore')))
    seen=set(); K=[]; cap={3:350,2:200,1:350}; c={1:0,2:0,3:0}
    for r in sorted(keep,key=lambda r:(-r[0],-r[1],r[2])):
        w=r[6][:60]
        if w in seen or c[r[0]]>=cap[r[0]]: continue
        seen.add(w); c[r[0]]+=1; K.append([r[0],r[1],r[3],r[4],r[5],r[6]])
    for g in G.values(): g['th']={a.decode('ascii','ignore'):b for a,b in sorted(g['th'].items(),key=lambda x:-x[1])[:160]}; g['tone']=round(g['tone'],1); g['neg']=round(g['neg'],1); g['pol']=round(g['pol'],1)
    with gzip.open(dst+'.tmp','wt') as h: json.dump(dict(day=day,groups=G,heads=K),h)
    os.replace(dst+'.tmp',dst); return f,k
if __name__=='__main__':
    kind,out,w=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.makedirs(out,exist_ok=True)
    if kind=='events': fs=[f for f in index('events/index.html') if re.match(r'20(0[5-9]|1[0-3])\d\d\.zip$',f) or re.match(r'20\d{6}\.export',f)]; fn=events
    else: fs=[f for f in index('gkg/index.html') if re.match(r'20\d{6}\.gkg\.csv',f)]; fn=gkg
    if len(sys.argv)>4: fs=fs[::int(sys.argv[4])]
    t=time.time(); done=0; bad=[]
    with ProcessPoolExecutor(w) as ex:
        for j in as_completed([ex.submit(fn,f,out) for f in fs]):
            try: j.result()
            except Exception as e: bad.append(repr(e)[:120])
            done+=1
            if done%100==0: print(kind,done,'of',len(fs),round(time.time()-t),'s bad',len(bad),flush=True)
    print('finished',kind,done,'bad',len(bad),bad[:5],round(time.time()-t),'s',flush=True)
