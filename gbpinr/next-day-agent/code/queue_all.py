"""Everything after the choosing runs, in order: pick settings on 2012-2019, freeze them, predict 2020-2026, then the planted-pattern, no-pattern and timing-trap records. No score of 2020-2026 is computed here."""
import subprocess,sys,os,json,time
C_='/mnt/project-files/gbpinr/next-day-agent/code/'; RS=C_+'../results/'; CW=os.environ['CS_WORKDIR']+'/.cache/'
def go(*a): t=time.time(); r=subprocess.run([sys.executable,C_+a[0],*a[1:]],cwd=CW,capture_output=True,text=True); print(a,r.returncode,round(time.time()-t),'s',flush=True); print((r.stdout if a[0]=='choose.py' else '')+(r.stderr[-800:] if r.returncode else ''),flush=True)
while not all(os.path.exists(CW+f'pred/real/{n}_{y}.pkl') for n in ('transformer','profit','profit_free') for y in range(2012,2020)): time.sleep(3)
go('choose.py'); p=json.load(open(RS+'chosen.json'))
go('run.py','real','2020','2026',','.join(p[k] for k in ('linear','trees','words','lstm','reward','transformer','profit')))
fast=p['linear']+','+p['trees']; nets=p['lstm']+','+p['reward']
go('run.py','trap','2012','2026',fast)
for tag in ('straight_58','order_58','none_0','straight_55','order_55','none_1','straight_53','order_53','none_2','none_3'): go('run.py',tag,'2020','2026',fast+','+nets)
