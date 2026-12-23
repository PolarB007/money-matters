import sys,re,html
def rows(f):
    t=open(f,encoding='utf8',errors='ignore').read(); out=[]
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S|re.I):
        c=[html.unescape(re.sub(r'<[^>]+>|\s+',' ',x)).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',tr,re.S|re.I)]
        if len(c)>2: out.append(c)
    return out
if __name__=='__main__':
    for i in sys.argv[1:]:
        R=rows(f'/tmp/rbi/h/{i}.html'); print('##',i,len(R))
        for r in R[:7]+[['...']]+R[-3:]: print('  ',[c[:15] for c in r[:13]])
