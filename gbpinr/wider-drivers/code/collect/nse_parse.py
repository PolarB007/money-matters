import struct,zipfile,glob,csv,io,datetime as D,re,collections
O=[]; HD=collections.Counter()
def table(name,b):
    if name.lower().endswith('dbf'):
        hl,rl=struct.unpack('<HH',b[8:12]); n=struct.unpack('<I',b[4:8])[0]; F=[]; i=32
        while b[i]!=13: F.append((b[i:i+11].split(b'\0')[0].decode().strip(),b[i+16])); i+=32
        R=[[x for x,_ in F]]
        for k in range(n):
            q=b[hl+k*rl+1:hl+(k+1)*rl]; j=0; r=[]
            for _,l in F: r.append(q[j:j+l].decode('latin1').strip()); j+=l
            R.append(r)
        return R
    return list(csv.reader(io.StringIO(b.decode('latin1').replace('\r\n','\n').replace('\r','\n'))))
for f in sorted(glob.glob('nse/*.zip')):
    d=f[4:14]
    try: z=zipfile.ZipFile(f)
    except Exception: print('bad',f); continue
    v=o=val=0; seen=0
    for n in z.namelist():
        if '_OP' in n.upper(): continue
        R=table(n,z.read(n)); 
        if not R or not R[0]: print('empty',f,n,len(z.read(n))); continue
        h=[x.strip() for x in R[0]]
        for r in R[1:]:
            if 'TckrSymb' in h:
                if len(r)<len(h)-5 or r[h.index('TckrSymb')]!='GBPINR' or r[h.index('FinInstrmTp')][:3]!='CDF': continue
                g=lambda c:float(r[h.index(c)] or 0); v+=g('TtlTradgVol'); o+=g('OpnIntrst'); val+=1e5*g('TtlTrfVal'); seen+=1
            else:
                if not r or 'FUTCURGBPINR' not in r[0]: continue
                g=lambda c:float(r[c] or 0); v+=g(9); o+=g(8); val+=g(11); seen+=1; HD[tuple(h[8:12])]+=1
    O.append((d,v,o,val,seen))
w=csv.writer(open('/mnt/project-files/gbpinr/wider-drivers/data/gbpinr_futures_daily.csv','w')); w.writerow(['date','contracts','open_interest','value_inr','listed']); w.writerows(O)
print(len(O),[x for x in O if x[4]==0][:10],sum(x[4]==0 for x in O)); 
y=collections.defaultdict(lambda:[0,0,0])
for d,v,o,val,_ in O: y[d[:4]][0]+=1; y[d[:4]][1]+=v; y[d[:4]][2]+=val/1e7
print({k:(n,round(a/n),round(b/n)) for k,(n,a,b) in y.items()}); print(O[-3:])
print(HD)
