"""One week of headlines on one sheet for the AI reader: the most covered money and politics headlines about the UK and India, with dates, numbers and price levels removed.
Usage for the live run: python sheet.py 2026-12-23 out.json   (downloads the last 7 daily GDELT files, about 15 MB each)"""
import sys,os,re,json,gzip; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd
MON=r'\b(january|february|march|april|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b'
JUNK=re.compile(r'\b(horoscope|recipe|cricket|football|crossword|photos|quiz|lottery|review|film|movie|celebrity|actor|singer|album|premier league|world cup|ipl|tourism|tourist|tickets?|concert|wedding|kate|gigi|zayn|scientists|stroke|cancer|pound (fine|plan|deal|project|investment|boost|scheme|cutbacks)|multimillion|million pound|billion pound|# (m|bn) pound|egypt\w* pound|lebanese pound|slide show|ipo|per pound|a pound|pounders?|lose|weight)\b')
KEY=re.compile(r'\b(econom\w*|market\w*|stocks?|shares|budget|deficit|debt|default\w*|downgrad\w*|rating|election\w*|poll\w*|vote\w*|referendum|brexit|scotland|parliament|minister|pm|government|coalition|resign\w*|quits?|chancellor|modi|cabinet|war|missile\w*|troops|border|attack\w*|strikes?|airstrike\w*|terror\w*|sanction\w*|kashmir|pakistan|china|russia\w*|iran\w*|oil|crude|opec|inflation|prices|rates?|interest|fed|ecb|imf|growth|recession|crisis|crash\w*|slump\w*|plunge\w*|tumble\w*|trade|tariff\w*|export\w*|import\w*|bank\w*|capital|outflow\w*|investors?|bonds?|yields?|gold|protest\w*|riot\w*|emergency|coup|nuclear|demoneti[sz]ation|gst|tax\w*|jobs|unemployment|austerity|bailout|eurozone|greece|eu|taper\w*|emerging)\b')
LABS=dict(fxuk='POUND',fxin='RUPEE',cb='CENTRAL BANKS',uk='UK AND WORLD',ind='INDIA AND WORLD')
def clean(w):
    w=re.sub(r'&\w*;?=?.*$','',w.strip(' .')); w=re.sub(MON,' ',w); w=re.sub(r'\b\w*\d\w*\b',' # ',w); w=re.sub(r'\b(nbsp|html|aspx|story|article|update|news|business|reuters)\b',' ',w); w=re.sub(r'(\s*#\s*)+',' # ',w); return re.sub(r'\s+',' ',w).strip(' #')
def week_items(H,t,caps=dict(fxuk=8,fxin=8,cb=6,uk=11,ind=11)):
    R=[]
    for k in range(1,8):
        for pr,na,g,tone,w in H.get(t-pd.Timedelta(days=k),[]):
            s=set(g.split('|')); c=clean(w)
            if len(c.split())<4 or JUNK.search(c): continue
            nk=len(set(KEY.findall(c))); b='fxuk' if 'POUND' in s else 'fxin' if 'RUPEE' in s else 'cb' if s&{'BOE','RBI'} else 'uk' if 'UKECON' in s else 'ind'
            if b in('uk','ind') and nk==0: continue
            R.append((np.log1p(na)*(1 if b not in('uk','ind') else min(nk,3)),na,b,c[:95]))
    R.sort(key=lambda r:-r[0]); out={b:[] for b in caps}; seen=[]
    for sc,na,b,c in R:
        if len(out[b])>=caps[b]: continue
        ws=set(x for x in c.split() if len(x)>3)
        if not ws or any(len(ws&o)/min(len(ws),len(o))>.5 for o in seen): continue
        seen.append(ws); out[b].append(c)
    return '\n'.join(f'{LABS[b]}: '+'; '.join(v) for b,v in out.items() if v)
def load(folder,days_):
    H={}
    for d in days_:
        f=f'{folder}/{d:%Y%m%d}.json.gz'
        if os.path.exists(f): H[d]=[(h[0],h[1],h[2],h[3],h[5]) for h in json.load(gzip.open(f))['heads']]
    return H
if __name__=='__main__':
    import harvest_gdelt as hg,tempfile
    from concurrent.futures import ThreadPoolExecutor
    t=pd.Timestamp(sys.argv[1]); ds=[t-pd.Timedelta(days=k) for k in range(1,8)]; out=os.environ.get('CS_WORKDIR','/tmp')+'/.cache/gkg'; os.makedirs(out,exist_ok=True)
    with ThreadPoolExecutor(3) as ex: r=list(ex.map(lambda d:hg.gkg(f'{d:%Y%m%d}.gkg.csv.zip',out),ds))
    H=load(out,ds); print('days found',len(H),'of 7',r); json.dump(dict(week=str(t.date()),days=len(H),sheet=week_items(H,t)),open(sys.argv[2],'w'))
