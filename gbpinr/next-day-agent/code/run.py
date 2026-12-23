"""python run.py TAG Y0 Y1 name[,name...]   trains every named setting for each test year on earlier years only and saves its daily predictions in .cache/pred/TAG/."""
import os,sys,pickle,time
os.environ.setdefault('XLA_FLAGS','--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1'); os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
CW=os.environ['CS_WORKDIR']+'/.cache/'
N0=dict(hid=24,lr=2e-3,wd=1e-2,batch=128,steps=600,drop=.3,shrink=.02)
R0=dict(hid=24,lr=2e-3,wd=1e-2,batch=128,steps=600,drop=.3,ent=.02,online=1.)
F0=dict(hid=24,lr=2e-3,wd=1e-2,batch=16,steps=400,drop=.3,cost=.03,risk=.05)
T0=dict(dim=32,look=20,lr=2e-3,wd=1e-2,batch=256,steps=1000,drop=.15,shrink=.01)      # one setting only: the slowest method to train
CFG={'linear':('tab','linear',dict()),'linear_noslow':('tab','linear',dict(slow=False)),
 'trees':('tab','trees',dict(leaves=5,lr=.02,trees=150)),'trees_big':('tab','trees',dict(leaves=12,lr=.03,trees=400)),
 'words':('tab','words',dict(min_df=20)),'words_rare':('tab','words',dict(min_df=5)),
 'lstm':('nets','lstm',N0),'lstm_big':('nets','lstm',{**N0,'hid':48,'drop':.5}),'lstm_loose':('nets','lstm',{**N0,'shrink':.002,'drop':.2}),
 'reward':('nets','reward',R0),'reward_frozen':('nets','reward',{**R0,'online':0.}),'reward_explore':('nets','reward',{**R0,'ent':.1}),
 'profit':('nets','profit',F0),'profit_free':('nets','profit',{**F0,'cost':.0}),
 'transformer':('nets','transformer',T0)}
_D={}
def data(tag):
    if tag not in _D: _D[tag]=pickle.load(open(CW+f'd_{tag}.pkl','rb'))
    return _D[tag]
def job(a):
    tag,name,yr,seeds=a; import importlib; f=CW+f'pred/{tag}/{name}_{yr}.pkl'
    if os.path.exists(f): return f'{name} {yr} there'
    t=time.time(); mod,fn,c=CFG[name]; m=importlib.import_module(mod); kw=dict(seeds=seeds) if mod=='nets' and seeds else {}; te,mu,sz,info=getattr(m,fn)(data(tag),yr,c,**kw); os.makedirs(os.path.dirname(f),exist_ok=True); pickle.dump(dict(te=te,mu=mu,sz=sz,info=info),open(f+'.t','wb')); os.replace(f+'.t',f)
    s=f'{tag} {name} {yr}: {time.time()-t:.0f}s mu sd {mu.std():.3f} max {abs(mu).max():.2f}'; print(s,flush=True); return s
if __name__=='__main__':
    import multiprocessing as mp; from concurrent.futures import ProcessPoolExecutor
    tag,y0,y1,names=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4].split(','); seeds=int(sys.argv[5]) if len(sys.argv)>5 else 0
    J=[(tag,n,y,seeds) for n in names for y in range(y0,y1+1) if not (n.startswith('words') and y<2016)]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('spawn')) as ex: list(ex.map(job,J))
