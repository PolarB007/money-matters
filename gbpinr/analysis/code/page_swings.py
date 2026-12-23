"""Swings and their traced causes for the page: joins the split of each move with the sourced causes, by date."""
import json,os,glob,re
import pandas as pd
W=os.environ['CS_WORKDIR']; O=W+'/.cache/page'; SH='/mnt/project-files/gbpinr/'
S=pd.read_csv(SH+'analysis/results/swing_split.csv'); L=pd.read_csv(SH+'move-causes/trace_moves.csv'); L=L[L.kind=='swing'].copy()
from common import fx      # rates without the one-day misprints
L['pct']=[100*(fx.gbpinr.loc[:b].iloc[-1]/fx.gbpinr.loc[a:].iloc[0]-1) for a,b in zip(L.start,L.end)]
K=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(SH+'move-causes/parts/causes_*.csv'))]); K=K[K.move_id.str[0]=='L']
ST={**json.load(open(W+'/code/stories.json')),**json.load(open(W+'/code/stories_add.json'))}
NAME={'aljazeera.com':'Al Jazeera','aol.com':'AOL','au.finance.yahoo.com':'Yahoo Finance Australia','sg.finance.yahoo.com':'Yahoo Finance Singapore','businessinsider.in':'Business Insider India','businesstoday.in':'Business Today','currencylive.com':'Currency Live','currencysolutions.com':'Currency Solutions','euronews.com':'Euronews','express-gazette.com':'Express Gazette','fxstreet.com':'FXStreet','ig.com':'IG','india.entrepreneur.com':'Entrepreneur India','indiainfoline.com':'India Infoline','jamaicaobserver.com':'Jamaica Observer','kitco.com':'Kitco','live.euronext.com':'Euronext','lse.co.uk':'London South East','lumonpay.com':'Lumon','malaymail.com':'Malay Mail','moneycorp.com':'moneycorp','poundsterlinglive.com':'Pound Sterling Live','rte.ie':'RTE','thenationalnews.com':'The National','theprint.in':'ThePrint','xe.com':'Xe','ziromarket.com':'Ziro Market','www.inkl.com':'inkl','inkl.com':'inkl','www.timeslive.co.za':'TimesLIVE','uk.finance.yahoo.com':'Yahoo Finance UK','ft.lk':'Daily FT','ibtimes.com':'International Business Times','arabnews.com':'Arab News','www.arabnews.com':'Arab News','www.foxbusiness.com':'Fox Business','www.ft.lk':'Daily FT','www.domain-b.com':'domain-b','www.ibtimes.com':'International Business Times','www.professionaladviser.com':'Professional Adviser','blog.theleapjournal.org':'The Leap Blog','www.bankofengland.co.uk':'Bank of England','www.business-standard.com':'Business Standard','business-standard.com':'Business Standard','www.dawn.com':'Dawn','www.rba.gov.au':'Reserve Bank of Australia','www.indiabudget.gov.in':'India Economic Survey','indiabudget.gov.in':'India Economic Survey','brecorder.com':'Business Recorder','www.brecorder.com':'Business Recorder','www.irishtimes.com':'Irish Times','investing.com':'Investing.com','www.investing.com':'Investing.com','money.cnn.com':'CNN Money','www.oneindia.com':'Oneindia','www.cnbc.com':'CNBC','www.theguardian.com':'The Guardian','www.bbc.co.uk':'BBC','www.bbc.com':'BBC','www.rbi.org.in':'RBI','rbi.org.in':'RBI','economictimes.indiatimes.com':'Economic Times','www.thehindu.com':'The Hindu','www.bis.org':'Bank for International Settlements','www.livemint.com':'Mint','gulfnews.com':'Gulf News','en.mercopress.com':'MercoPress','www.arabnews.com':'Arab News','tradingeconomics.com':'Trading Economics','www.imf.org':'IMF','www.thehindubusinessline.com':'Hindu BusinessLine','www.ndtv.com':'NDTV','www.reuters.com':'Reuters','www.cityam.com':'City A.M.','www.newindianexpress.com':'New Indian Express','timesofindia.indiatimes.com':'Times of India','www.federalreserve.gov':'Federal Reserve'}
LEG={'pound':'Pound side','rupee':'Rupee side','dollar':'Dollar side','both':'Both sides'}; CONF={'high':'Reported at the time','medium':'Looser match','low':'Indirect support'}
ts=pd.Timestamp; mon=lambda d:ts(d).strftime('%b %Y'); rows=[];sw=[];seen=set();used=set()
MO={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
# rows whose effect runs against the swing's direction, checked by reading each one
AG=[('S07','Heavy dollar demand'),('S07',"Moody's blamed"),('S07','Capital inflows slowed'),('S09','Shares crashed'),('S09','Official survey: the global crisis'),('S16','The rupee jumped on 18 May'),('S24',"The Bank of England's 6 October"),('S43','Trade-war tensions'),('S53','War in Ukraine'),('S53','Aggressive US Fed'),('S53','Sharp US Federal'),('S59','Weak July-September growth'),('S60','The rupee had its best month')]
PL=[('Proposed curbs on participatory notes','Proposed curbs on participatory notes, a common route for foreign money into Indian shares,'),('A surge in foreign institutional investment','A surge in foreign money'),('Late phase (November-December): the euro','In November and December the euro'),('Earlier phase (rupee up): a','A'),('Early phase: the','The'),('Late phase: exchange','Exchange'),('banned rupee NDFs to corporates and capped bank positions','stopped banks selling companies offshore rupee contracts and capped the banks\' own positions'),('opened a swap facility for FCNR(B) deposits and foreign borrowing to draw in dollars','offered currency swaps on Indians\' foreign-currency deposits and on foreign borrowing, to draw in dollars'),('FCNR(B) deposit','foreign-currency deposits by Indians abroad'),('FII outflows','selling by foreign investors'),('best G10 currency','best performer among the ten major currencies'),('risk-off markets','nervous markets'),('Portfolio inflows revived','Foreign money returned to Indian shares and bonds'),('a more dovish Fed','a Fed less keen to raise rates'),('foreign equity selling','foreign selling of Indian shares'),('the risk premium investors wanted','the extra return investors wanted')]
def when(per,d,s):  # sort key: the period named in the row, else the source date kept inside the swing
    y=re.search(r'(20\d\d)',per); m=re.search('|'.join(MO),per)
    if y: return f"{y.group(1)}-{MO[m.group(0)] if m else 12:02d}-15"
    return min(d if re.match(r'\d{4}-\d\d',d) else str(s.start),str(s.end))
for s in S.itertuples():
    inn=[l for l in L.itertuples() if min(ts(s.end),ts(l.end))>max(ts(s.start),ts(l.start))]
    for l in inn:
        k=K[K.move_id==l.move_id]
        for x in k.itertuples():
            un=str(x.category)=='unexplained' or str(x.cause).strip().lower().startswith('unexplained'); u=str(x.source_link); d=str(x.date_public)
            against=l.pct*s.change<0; part=f'During the {abs(l.pct):.0f}% {"rise" if l.pct>0 else "dip"} of {mon(l.start)}{"" if mon(l.start)==mon(l.end) else " to "+mon(l.end)}. ' if against else ''
            c=(('No report found for the rest of the move on this side.' if ((k.leg==x.leg)&(k.category!='unexplained')).any() else 'No report found that names a cause for this side.') if un else str(x.cause).replace(' (paraphrase; no verbatim quote retrieved)','').replace(' (start of the leg)','').strip()); key=(s.id,c,x.leg)
            if key in seen: continue
            seen.add(key); site=re.sub(r'^(https?://)?(www\.)?','',u).split('/')[0] if u.startswith('http') else ''
            dd=(lambda q:q.strftime('%-d %b %Y') if len(d)==10 else q.strftime('%b %Y'))(ts(d)) if re.match(r'\d{4}-\d\d',d) else mon(l.start)
            m=re.match(r'(?:Phase [\d-]+ \((.+?)\)|((?:[Ee]arly |[Ll]ate )?[A-Z][a-z]{2}(?:-[A-Z][a-z]{2})? \d{4})(?: \(start of swing\))?|Calendar 2025 as a whole): (.)',c); per=''
            if m:
                per=(m.group(1) or m.group(2) or '2025').replace(', counter-move',''); against2=', counter-move' in m.group(0)
                c=m.group(3).upper()+c[m.end():]; dd=per[0].upper()+per[1:].replace('-',' to ') if re.match(r'\D*-',per) or not re.search(r'\d-',per) else per.replace('-',' to ')
                if against2 and not part: part='Against the main move. '
            c=re.sub(r'^Late phase \(rupee down, May 2010\): ','',c)
            for o,n_ in PL: c=c.replace(o,n_)
            if not part and any(s.id==i and c.startswith(t) for i,t in AG): part='Against the main move. '; used.add((s.id,c[:12]))
            rows.append(dict(swing=s.id,leg=part+LEG.get(x.leg,x.leg),date=dd,_o=when(per,d,s),cause=c,confidence='' if un else CONF.get(x.confidence,x.confidence),link=u if u.startswith('http') and not un else '',site=NAME.get(site,NAME.get('www.'+site,site)),k=f'{s.id}-{len(rows)}'))
    sw.append(dict(id=s.id,start=s.start,end=s.end,from_rate=s.from_rate,to_rate=s.to_rate,change=s.change,world=s.world,uk=s.uk,india=s.india,story=ST.get(s.id,''),n=sum(r['swing']==s.id for r in rows),traced='yes' if all((K.move_id==l.move_id).any() for l in inn) else 'no'))
rows.sort(key=lambda r:(int(r['swing'][1:]),r['_o'])); [r.pop('_o') for r in rows]
for n,r in (('swings',sw),('causes',rows)): json.dump(r,open(f'{O}/{n}.json','w'),ensure_ascii=False,separators=(',',':'),allow_nan=False)
print(len(sw),'swings;',len(rows),'causes; no causes:',[x['id'] for x in sw if not x['n']],'; no story:',[x['id'] for x in sw if not x['story']]); print('L moves covered',K.move_id.nunique(),'of',len(L)); print('unnamed sites',sorted({r['site'] for r in rows if '.' in r['site']}))

print('against rows used',len(used),'of',len(AG))
