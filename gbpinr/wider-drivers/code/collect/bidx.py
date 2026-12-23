import re,html,subprocess,sys,time,urllib.parse,os,json
t=open('bidx.html',errors='ignore').read()
def hid(n): return html.unescape(re.search(r'name="%s"[^>]*value="([^"]*)"'%n,t).group(1))
U="https://rbi.org.in/Scripts/BS_ViewBulletin.aspx"
out=json.load(open('issues.json')) if os.path.exists('issues.json') else {}
for a in sys.argv[1:]:
    y,m=a.split('-')
    if a in out: continue
    d={n:hid(n) for n in ['__VIEWSTATE','__VIEWSTATEGENERATOR','__EVENTVALIDATION']}
    d.update(hdnYear=y,hdnMonth=m,hdnclick='',__EVENTTARGET='',__EVENTARGUMENT='',btn='')
    open('post.txt','w').write(urllib.parse.urlencode(d))
    subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0','--data','@post.txt','-o',f'b{a}.html',U])
    s=open(f'b{a}.html',errors='ignore').read()
    L=[(i,html.unescape(n).strip()) for i,n in re.findall(r'BS_ViewBulletin.aspx\?Id=(\d+)[^>]*>([^<]*(?:Liberali[sz]ed|Non.Resident|NRI|Foreign Investment)[^<]*)<',s,re.I)]
    out[a]=L; print(a,len(s),[(i,n[:30]) for i,n in L]); time.sleep(0.5)
json.dump(out,open('issues.json','w'))
