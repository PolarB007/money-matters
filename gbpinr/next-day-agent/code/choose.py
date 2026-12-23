"""Scores of every setting on the choosing years only. Rule: within each method keep the setting with the most points a day (profit agent: the most profit after cost)."""
from score import *
import json
d=pickle.load(open(CW+'d_real.pkl','rb')); pd.set_option('display.width',250,'display.max_columns',40)
G={'linear':['linear','linear_noslow'],'trees':['trees','trees_big'],'lstm':['lstm','lstm_big','lstm_loose'],'transformer':['transformer'],'reward':['reward','reward_frozen','reward_explore'],'profit':['profit','profit_free'],'words':['words','words_rare']}
rows=[]; pick={}
for g,ns in G.items():
    ns=[n for n in ns if os.path.exists(CW+f'pred/real/{n}_2019.pkl')]
    if not ns: continue
    R,t,ix=table(d,'real',ns,2016 if g=='words' else 2012,2019,blend=None,rules=False); s=show(R); s.insert(0,'method',g); s.insert(1,'days',len(t)); rows.append(s); k='net_yr' if g=='profit' else 'points'; pick[g]=s[k].astype(float).idxmax()
S=pd.concat(rows); S['chosen']=[i==pick[m] for i,m in zip(S.index,S.method)]; S.to_csv('/mnt/project-files/gbpinr/next-day-agent/results/choosing.csv',index_label='setting'); json.dump(pick,open('/mnt/project-files/gbpinr/next-day-agent/results/chosen.json','w')); print(S.drop(columns='method').astype(float).round(2).to_string()); print(pick)
R,t,ix=table(d,'real',[pick[g] for g in ('linear',)],2012,2019,blend=None); print(show({k:v for k,v in R.items() if k.startswith('rule')}).astype(float).round(2).to_string())
