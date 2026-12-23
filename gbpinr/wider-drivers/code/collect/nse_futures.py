import subprocess,datetime as D,os,sys,io,zipfile,csv,concurrent.futures as C,time
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36"; os.makedirs('nse',exist_ok=True)
def get(d):
    f=f'nse/{d}.zip'
    if os.path.exists(f): return
    N='https://nsearchives.nseindia.com/archives/cd/bhav/'
    us=[N+f'CD_Bhavcopy{d:%d%m%y}.zip'] if d<=D.date(2024,7,8) else [N+f'BhavCopy_NSE_CD_0_0_0_{d:%Y%m%d}_F_0000.csv.zip']
    for u in us:
        r=subprocess.run(['curl','-s','-m','30','--retry','2','-A',UA,u],capture_output=True).stdout
        if r[:2]==b'PK': open(f,'wb').write(r); return
    open(f'nse/{d}.miss','w').write(str(len(r))+r[:80].decode('latin1'))
a,b=map(D.date.fromisoformat,sys.argv[1:3]); step=int(sys.argv[3]); days=[a+D.timedelta(i) for i in range(0,(b-a).days+1,step)]; days=[d for d in days if d.weekday()<5 and not os.path.exists(f'nse/{d}.miss')]
t=time.time()
with C.ThreadPoolExecutor(5) as ex: list(ex.map(get,days))
print(len(days),sum(os.path.exists(f'nse/{d}.zip') for d in days),round(time.time()-t))
