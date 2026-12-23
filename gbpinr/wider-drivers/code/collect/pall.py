import sys,re,html
def rows(f):
    t=open(f,encoding='utf8',errors='ignore').read(); out=[]
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S|re.I):
        c=[html.unescape(re.sub(r'<[^>]+>|\s+',' ',x)).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',tr,re.S|re.I)]
        if len(c)>=1: out.append(c)
    return out
def title(f):
    t=open(f,encoding='utf8',errors='ignore').read()
    m=re.findall(r'<(?:td|b|strong|h\d)[^>]*class="(?:tableheader|head)"[^>]*>(.*?)</',t,re.S|re.I)
    if m: return ' | '.join(html.unescape(re.sub(r'<[^>]+>|\s+',' ',x)).strip() for x in m[:3])[:200]
    s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
    m=re.search(r'(No\. ?\d+[A-Z]? ?:.{0,100}|Table (?:No\. )?\d+[A-Z]? ?:.{0,100})',s)
    return m.group(1) if m else '?'
if __name__=='__main__':
    for f in sys.argv[1:]:
        R=rows(f); print('##',f,len(R),title(f))
