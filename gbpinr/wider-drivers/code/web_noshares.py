"""Same-week links again, without the US-listed Indian and UK shares."""
import sys
src=open('/mnt/project-files/gbpinr/wider-drivers/code/web_map.py').read().split('# links: correlation')[0]
src=src.replace("T.round(2).to_csv(WD + 'results/web_explained.csv', index=False);","")
exec(src)
W2=V.drop(columns=['India share funds','Indian bank shares','UK bank shares'])
for c,dr in (('Pound–rupee',['Pound–dollar','Dollar–rupee']),('Pound–dollar',['Pound–dollar']),('Dollar–rupee',['Dollar–rupee'])): print('without US-listed Indian/UK shares',c,round(oos(W2.drop(columns=dr).values,Y[c].values),1))
