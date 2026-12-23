import re,html,subprocess,sys,time
t=open('idx.html',errors='ignore').read()
def hid(n): return html.unescape(re.search(r'name="%s"[^>]*value="([^"]*)"'%n,t).group(1))
U="https://rbi.org.in/Scripts/AnnualPublications.aspx?head=Handbook%20of%20Statistics%20on%20Indian%20Economy"
import urllib.parse,os
for y in sys.argv[1:]:
    d={n:hid(n) for n in ['__VIEWSTATE','__VIEWSTATEGENERATOR','__EVENTVALIDATION']}
    d.update(hdnYear=y,__EVENTTARGET='',__EVENTARGUMENT='',**{'UsrFontCntr$txtSearch':'','UsrFontCntr$btn':''})
    d.pop('UsrFontCntr$btn')
    open('post.txt','w').write(urllib.parse.urlencode(d))
    subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0','--data','@post.txt','-o',f'idx{y}.html',U])
    s=open(f'idx{y}.html',errors='ignore').read()
    print(y,len(s),[(i,n) for i,n in re.findall(r'PublicationsView.aspx\?id=(\d+)[^>]*>([^<]*(?:Turnover in|Forward Premia)[^<]*)<',s,re.I)])
    time.sleep(1)
