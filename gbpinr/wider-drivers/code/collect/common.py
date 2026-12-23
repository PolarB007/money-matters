import sys,json,re,os
sys.path.insert(0,'/tmp/rbiwork/code');from pall import rows
H='/tmp/rbiwork/html/'
d=json.load(open(H+'issues.json'))
M={m:i+1 for i,m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
MR=r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*[\.,]?(?:\s*\([A-Za-z]+\))?[\s\*]*'
single=lambda s: M[s.strip()[:3].lower()] if re.fullmatch(MR,s.strip(),re.I) else None
isrange=lambda s: bool(re.fullmatch(MR+r'[-–—]\s*'+MR,s.strip(),re.I))
def kind(n):
    if re.search('NRI|Non.Resident',n): return 'nri'
    if 'Foreign Investment' in n: return 'fi'
    return 'lrs'
def path(i): return H+(f'bl{i}.html' if os.path.exists(H+f'bl{i}.html') else f'p{i}.html')
def issues():
    out=[]
    for k,v in d.items():
        y,m=map(int,k.split('-'))
        for i,n in v:
            if os.path.exists(path(i)): out.append(((y,m),kind(n),i))
    return sorted(out)
