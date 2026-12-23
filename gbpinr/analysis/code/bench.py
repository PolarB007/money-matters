
import time; from agent import *
m=Market(cutoff(2016)); g=np.random.default_rng(0); C_,F_=episodes(m,3000,g); print(C_.shape,F_.shape)
for n in (3,40): t0=time.time(); grid,P,v=train(C_,F_,steps=n); print(n,time.time()-t0)
