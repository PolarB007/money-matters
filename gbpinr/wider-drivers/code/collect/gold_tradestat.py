import subprocess,re,html,sys
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36"; U='https://tradestat.commerce.gov.in/meidb/commoditywise_import'
def c(*a): return subprocess.run(['curl','-s','-L','-m','40','-A',UA,'-b','ck','-c','ck',*a,U],capture_output=True,text=True).stdout
def tok(t): return re.search(r'name="_token" value="([^"]+)"',t)[1]
def q(m,y,hs='7108'):
    t=c(); d=dict(_token=tok(t),imddMonth=m,imddYear=y,comlev='specific',comval=hs,imddReportVal=1,imddReportYear=2)
    return c(*sum([['--data-urlencode',f'{k}={v}'] for k,v in d.items()],[]))
if __name__=='__main__':
    t=q(10,2026); i=t.find('<table'); print(len(t),re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' | ',t[i:])))[:1500])
def one(m,y):
    t=q(m,y); s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' | ',t[t.find('<table'):]))); x=[a.strip() for a in s.split('|') if a.strip()]
    try: i=x.index('7108'); return x[4:6],x[i+2].replace(',',''),x[i+3].replace(',','')
    except ValueError: return None
R={}
for y in range(2018,2027):
    for m in range(1,13):
        if (y,m)>(2026,11): break
        r=None
        for _ in range(2):
            r=one(m,y)
            if r: break
        if not r: print('none',y,m); continue
        def put(k,v,p):
            try: v=float(v)
            except: return
            if k not in R or p: R[k]=v
        put((y,m),r[2],y==2018 or (y,m) not in R); put((y-1,m),r[1],1)  # later page has the revised figure
w=csv.writer(open('/mnt/project-files/gbpinr/wider-drivers/data/gold_imports_monthly.csv','w')); w.writerow(['date','gold_imports_usd_mn']); [w.writerow([f'{y}-{m:02d}-01',v]) for (y,m),v in sorted(R.items())]
print(len(R),sorted(R.items())[:3],sorted(R.items())[-14:])
