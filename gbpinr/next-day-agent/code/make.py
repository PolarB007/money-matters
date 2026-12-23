"""python make.py  builds and saves the datasets: real, trap (closes not yet known at noon)."""
import sys,pickle,os
from data import *
from nets import pooled_inputs
from tab import headline_docs
def save(d,tag,pool=True,docs=None):
    if pool: d['pool']=pooled_inputs(d)
    if docs is not None: d['docs']=docs
    pickle.dump(d,open(CW+f'd_{tag}.pkl','wb'))
if __name__=='__main__':
    d=build(); H=pickle.load(open(CW+'heads.pkl','rb')); docs=headline_docs(d['days'],H); print(len(docs),'days with headlines; words per day',np.median([len(v) for v in docs.values()])); save(d,'real',docs=docs); save(build(trap=True),'trap',pool=False); print(d['pool'][0].shape)
