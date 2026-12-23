"""Build data/scheduled_events.csv from downloaded files in data/sources plus dates read off web pages on 2026-12-22.
Run: python3 -I build_scheduled_events.py"""
import csv, re, datetime as dt, collections
B='/mnt/project-files/gbpinr/forecast-agent/data/'; S=B+'sources/'
rows={}
def add(date,typ,area,event,src,note=''):
    if '2006-01-01'<=date<='2027-12-31': rows[(date,typ,event if typ in('election',) else '')]=[date,typ,area,event,src,note]
def md(year,s): return [f'{year}-{x}' for x in s.split()]
rd=lambda f:list(csv.DictReader(l for l in open(S+f) if not l.startswith('#')))
GH='https://raw.githubusercontent.com/'
DAN=GH+'daniil-777/fx-regime-radar/HEAD/data/events.csv'; JL=GH+'jlbou/ebisu/HEAD/estudios/estudio3/eventos.csv'
TWIN=GH+'twkchua/economic-data/HEAD/India.csv'; TWUK=GH+'twkchua/economic-data/HEAD/United%20Kingdom.csv'
a=rd('daniil-777_fx-regime-radar.csv'); j=rd('jlbou_ebisu.csv')
A=lambda t:{x['date'] for x in a if x['type']==t and x['date']>='2006'}
J=lambda c,e:{x['fecha'] for x in j if (x['divisa'],x['evento'])==(c,e) and x['fecha']>='2006'}
two='two independent public files agree (daniil-777, jlbou/ebisu)'; one='one public file only'
# BoE
jb=J('GBP','BoE')
for d in A('BOE'): add(d,'boe','UK','BoE MPC decision',DAN,two if d in jb else one)
for bad,good,u in [('2015-06-03','2015-06-04','june/mpc-june-2015'),('2015-07-08','2015-07-09','july/mpc-july-2015')]:
    rows.pop((bad,'boe',''),None); add(good,'boe','UK','BoE MPC decision','https://www.bankofengland.co.uk/news/2015/'+u,'official page; corrects a public file')
for bad,good,u in [('2013-10-09','2013-10-10','news/2013/october/mpc-october-2013'),('2014-04-09','2014-04-10','news/2014/april/mpc-april-2014'),('2014-10-08','2014-10-09','news/2014/october/mpc-october-2014'),('2015-05-08','2015-05-11','news/2015/may/mpc-may-2015')]:
    rows.pop((bad,'boe',''),None); add(good,'boe','UK','BoE MPC decision','https://www.bankofengland.co.uk/'+u,'official page; corrects both public files')
add('2013-09-05','boe','UK','BoE MPC decision','https://www.bankofengland.co.uk/news/2013/september/mpc-september-2013','official page')
add('2008-10-08','boe','UK','BoE coordinated rate cut','https://www.canada.ca/en/news/archive/2008/10/central-banks-announce-coordinated-interest-rate-reductions.html','unscheduled')
add('2020-03-11','boe','UK','BoE special MPC rate cut','https://www.bankofengland.co.uk/-/media/boe/files/news/2020/march/interest-rate-cut-11-march-2020-transcript.pdf','unscheduled; date from the document title in search results, PDF not opened')
add('2020-03-19','boe','UK','BoE special MPC rate cut and QE','https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/2020/monetary-policy-summary-for-the-special-monetary-policy-committee-meeting-on-19-march-2020','unscheduled')
for d in md(2027,'02-04 03-18 04-29 06-17 07-29 09-16 11-04 12-16'): add(d,'boe','UK','BoE MPC decision','https://www.bankofengland.co.uk/monetary-policy/upcoming-mpc-dates','official, confirmed')
# FOMC
st={x['announcement_date'] for x in rd('28licaris_stockalert.csv')}
for d in A('FOMC'): add(d,'fomc','US','FOMC decision',DAN,'also in 28licaris/stockalert list' if d in st else one)
for d in md(2012,'01-25 03-13 04-25 06-20 08-01 09-13 10-24 12-12'): add(d,'fomc','US','FOMC decision','https://www.federalreserve.gov/monetarypolicy/fomchistorical2012.htm','official')
for d in md(2027,'01-27 03-17 04-28 06-09 07-28 09-15 10-27 11-17'): add(d,'fomc','US','FOMC decision','https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm','official; tentative until confirmed')
P='https://www.federalreserve.gov/newsevents/pressreleases/'
for d,u in [('2007-08-10','2007all.htm'),('2007-08-17','monetary20070817b.htm'),('2008-01-22','2008all.htm'),('2008-10-08','2008all.htm')]: add(d,'fomc','US','FOMC statement between meetings',P+u,'unscheduled')
for d in ['2020-03-03','2020-03-15','2020-03-23']: add(d,'fomc','US','FOMC statement between meetings','https://www.federalreserve.gov/monetarypolicy/fomchistorical2020.htm','unscheduled')
# ECB
je=J('EUR','BCE')
for d in A('ECB'): add(d,'ecb','Euro','ECB Governing Council rate decision',DAN,two if d in je else one)
for d in md(2027,'02-04 03-18 04-29 06-10 07-22 09-09 10-28 12-16'): add(d,'ecb','Euro','ECB Governing Council rate decision','https://www.ecb.europa.eu/press/calendars/mgcgc/html/index.en.html','official')
# US releases
for t,typ,ev in [('CPI','us_cpi','US CPI release'),('NFP','us_jobs','US Employment Situation (nonfarm payrolls)')]:
    for d in A(t): add(d,typ,'US',ev,DAN,'BLS-attributed public file; 2008, 2013, 2025 matched BLS schedule pages')
    for y in ['2008','2013','2025']:
        for d in A(t):
            if d[:4]==y: add(d,typ,'US',ev,f'https://www.bls.gov/schedule/{y}/home.htm','official')
for d in md(2027,'01-08 02-05 03-05 04-02 05-07 06-04 07-02 08-06 09-03 10-08 11-05 12-03'): add(d,'us_jobs','US','US Employment Situation (nonfarm payrolls)','https://www.bls.gov/schedule/2027/home.htm','official, scheduled')
for d in md(2027,'01-13 02-11 03-10 04-13 05-12 06-10 07-14 08-11 09-14 10-14 11-10 12-10'): add(d,'us_cpi','US','US CPI release','https://www.bls.gov/schedule/2027/home.htm','official, scheduled')
# UK CPI
for x in rd('tw_United%20Kingdom.csv'):
    d=x['Date']
    if x['United Kingdom Consumer Price Index (CPI) MoM'] and d>='2012-04-01': add(d,'uk_cpi','UK','UK CPI release',TWUK,'public calendar export; 10 dates in 2018-19 matched ONS')
O='https://www.ons.gov.uk/economy/inflationandpriceindices/bulletins/consumerpriceinflation/previousreleases'
for d in md(2026,'03-25 04-22 05-20 06-17 07-22 08-19 09-16 10-21 11-18 12-16'): add(d,'uk_cpi','UK','UK CPI release',O,'official')
for d in md(2019,'01-16 02-13 03-20 04-17 05-22 06-19 07-17 08-14 09-18')+['2018-12-19']: add(d,'uk_cpi','UK','UK CPI release',O+'?page=7','official')
for d in md(2027,'01-20 02-17 03-24 04-21 05-19 06-16 07-21 08-18 09-15 10-20 11-17 12-15'):
    add(d,'uk_cpi','UK','UK CPI release','https://www.financecalendar.com/uk-cpi-report/','secondary site, marked confirmed; ONS pages matched Mar-Jun')
# India CPI
for x in rd('in.csv'):
    d=x['Date']
    if x['India Consumer Price Index (CPI) YoY'] and d>='2013-06-01': add(d,'india_cpi','India','India CPI release',TWIN,'public calendar export, not checked against MOSPI before 2026')
ARC='https://www.mospi.gov.in/uploads/documents/releaseCalender/1796812454321-ARC%202026-27%20updated%20till%20November%202026.pdf'
for d in md(2026,'04-13 05-12 06-12 07-13 08-12 09-14 10-12 11-12'): add(d,'india_cpi','India','India CPI release',ARC,'official calendar')
add('2026-12-14','india_cpi','India','India CPI release','https://www.mospi.gov.in/uploads/latestReleases/latest_release_1797244360891_8394876e-f412-48b4-b0b5-0ebbf643aa45_Press_Release_of_CPI_for_November_2026.pdf','official press release')
for d in md(2027,'01-12 02-12 03-12'): add(d,'india_cpi','India','India CPI release',ARC,'official calendar, scheduled')
# RBI
def rbi(ds,src,note='',ev='RBI policy review'):
    for d in ds.split(): add(d,'rbi','India',ev,src,note)
HEN=GH+'henryrweiland/Central-Bank-Meeting-Dates/HEAD/individual_central_banks/rbi_meeting_dates.csv'
RP='https://www.rbi.org.in/Scripts/BS_ViewMonetaryCreditPolicy.aspx'
for x in rd('rbi_h.csv'):
    if x['rbi_meeting_date_indicator']=='1' and '2006-01-01'<=x['date']<'2016-04-01' and x['date']!='2006-04-17': rbi(x['date'],HEN,'public file')
for x in rd('in.csv'):
    if x['India Interest Rate Decision'] and '2012-04-01'<=x['Date']<'2016-04-01' and ('rbi' and (x['Date'],'rbi','') not in rows): rbi(x['Date'],TWIN,'public calendar export')
rbi('2006-04-18 2006-07-25 2006-10-31 2007-01-31 2007-04-24 2007-07-31 2007-10-30 2008-01-29 2008-04-29 2008-07-29 2008-10-24',RP,'official')
for d,p in [('2010-09-16','23134'),('2010-12-16','23589'),('2011-09-16','25076'),('2011-12-16','25602'),('2012-09-17','27222')]:
    rbi(d,'https://rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid='+p,'official, mid-quarter review')
rbi('2011-06-16','https://rbi.org.in/scripts/AnnualReportPublications.aspx?Id=1040','official annual report')
rbi('2012-03-15','https://rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=26110','official advance notice, mid-quarter review')
for l in open(S+'rbi_s.yaml'):
    m=re.search(r'date: ([\d-]+), note: "(.*?)", source: "(.*?)"',l)
    if m:
        d,n,u=m.groups(); rbi(d,u,'unscheduled' if d in('2020-03-27','2020-04-17','2020-05-22','2021-05-05','2022-05-04') else 'RBI link taken from a public file', 'RBI Governor statement' if 'Governor\'s statement' in n else 'RBI policy review')
rbi('2026-12-04','https://raw.githubusercontent.com/anshup7085-rgb/STOCK-MARKET-ANALYSIS/HEAD/data/events.csv','public file')
rbi('2027-02-05','https://www.rbi.org.in/Scripts/annualpolicy.aspx','official schedule, meeting 3-5 Feb')
for d in '2008-10-20 2008-11-03 2008-12-08 2009-01-05 2009-03-05 2010-03-19 2010-07-02 2015-01-15 2015-03-04'.split():
    rbi(d,'https://helloaccounting.in/rbi-rates/repo-rate-history','unscheduled (rate change outside review dates); secondary source','RBI off-cycle repo change')
# UK budgets
def ub(d,ev,src,note='announced in advance'): add(d,'uk_budget','UK',ev,src,note)
W='https://en.wikipedia.org/wiki/'; E_='/mnt/project-files/gbpinr/events-forecasts/events.csv'
for d in '2006-12-06 2007-10-09 2008-11-24 2009-12-09'.split(): ub(d,'Pre-Budget Report',W+'Autumn_Statement')
for d in '2010-11-29 2011-11-29 2012-12-05 2013-12-05 2014-12-03 2015-11-25 2016-11-23'.split(): ub(d,'Autumn Statement',W+'Autumn_Statement')
ub('2007-03-21','Budget','https://www.theyworkforyou.com/debates/?id=2007-03-21b.815.3')
ub('2010-03-24','Budget',W+'March_2010_United_Kingdom_budget'); ub('2010-06-22','Emergency Budget',W+'June_2010_United_Kingdom_budget')
ev=list(csv.DictReader(open(E_)))
for x in ev:
    e=x['event']; d=x['date']
    if e.startswith(('UK Budget','UK summer','UK Spring','UK Autumn Budget')): ub(d,'Budget',x['source_link'])
    if e.startswith(('Union Budget','Interim Union','Indian Union Budget')): add(d,'india_budget','India','Interim Union Budget' if 'Interim' in e else 'Union Budget',x['source_link'],'from project events.csv')
for d in '2018-03-13 2019-03-13 2022-03-23 2025-03-26 2026-03-03'.split(): ub(d,'Spring Statement',W+'Spring_Statement')
C='https://commonslibrary.parliament.uk/research-briefings/SN00813/'
ub('2022-09-23','Mini-budget',W+'September_2022_United_Kingdom_mini-budget','announced days before')
ub('2022-10-17','Chancellor Hunt statement',C,'unscheduled (announced at short notice)')
ub('2022-11-17','Autumn Statement',C); ub('2023-11-22','Autumn Statement',C); ub('2026-10-28','Budget',C)
# elections and votes
def el(d,area,ev,src,note=''): add(d,'election',area,ev,src,note)
for x in j:
    if x['evento']=='Elecciones' and x['divisa'] in('GBP','USD') and x['fecha']>='2008':
        t=x['fuente'].split('title=')[1].split('&')[0]
        el(x['fecha'],{'GBP':'UK','USD':'US'}[x['divisa']],t.replace('_',' '),W+t,'US midterms' if t.endswith('United_States_elections') else '')
el('2007-06-24','UK','Labour leadership: Gordon Brown declared (next PM)',W+'2007_Labour_Party_leadership_election_(UK)')
el('2016-07-11','UK','Conservative leadership: May becomes leader',W+'2016_Conservative_Party_(UK)_leadership_election','date brought forward when rival withdrew; not known in advance')
el('2019-07-23','UK','Conservative leadership result: Johnson',W+'2019_Conservative_Party_leadership_election')
el('2022-09-05','UK','Conservative leadership result: Truss',W+'July%E2%80%93September_2022_Conservative_Party_leadership_election')
el('2022-10-24','UK','Conservative leadership result: Sunak',W+'October_2022_Conservative_Party_leadership_election','nomination deadline, set days before')
el('2026-07-17','UK','Labour leadership result: Burnham','https://aljazeera.com/news/2026/7/17/burnham-confirmed-as-leader-of-uks-governing-labour-party-headed-for-pm')
for d,u in [('2009-05-16',W+'2009_Indian_general_election'),('2014-05-16',W+'2014_in_India'),('2019-05-23','https://www.aljazeera.com/news/2019/05/india-election-2019-final-voting-190519031830636.html'),('2024-06-04',W+'2024_Indian_general_election')]:
    el(d,'India','Indian general election results',u)
IFG='https://www.instituteforgovernment.org.uk/article/explainer/parliament-meaningful-vote-brexit'
for d,ev_ in [('2019-01-15','Brexit meaningful vote 1'),('2019-03-12','Brexit meaningful vote 2'),('2019-03-13','Brexit no-deal vote'),('2019-03-14','Brexit Article 50 extension vote'),('2019-03-27','Brexit indicative votes'),('2019-03-29','Brexit third vote on Withdrawal Agreement'),('2019-04-01','Brexit indicative votes round 2'),('2019-10-19','Brexit deal vote (Saturday sitting)'),('2019-10-22','Brexit bill second reading and programme motion'),('2019-12-20','Withdrawal Agreement Bill second reading')]: el(d,'UK',ev_,IFG,'set days in advance')
el('2017-03-29','UK','Article 50 triggered',W+'Article_50_of_the_Treaty_on_European_Union','announced in advance')
el('2020-01-31','UK','UK leaves the EU',W+'Article_50_of_the_Treaty_on_European_Union','')
el('2026-05-04','India','State assembly election results (incl. West Bengal, Tamil Nadu)','https://newsonair.gov.in/counting-begins-for-assembly-elections-in-assam-west-bengal-keralam-tamil-nadu-and-puducherry/','')
el('2026-05-07','UK','Scottish Parliament election',W+'2026_Scottish_Parliament_election')
el('2027-05-06','UK','UK local elections',W+'2027_United_Kingdom_local_elections','scheduled')
out=sorted(rows.values(),key=lambda r:(r[0],r[1]))
with open(B+'scheduled_events.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('date type area event source_link note'.split()); w.writerows(out)
# checks
c=collections.Counter((r[1],r[0][:4]) for r in out); types=sorted({r[1] for r in out})
print('year '+' '.join(types))
for y in map(str,range(2006,2028)): print(y,' '.join(str(c[t,y]) for t in types))
print({t:sum(r[1]==t for r in out) for t in types},len(out))
dup=[k for k,v in collections.Counter((r[0],r[1],r[3]) for r in out).items() if v>1]; print('dups',dup)
usual={'boe':[3],'fomc':[1,2],'us_jobs':[4],'ecb':[3],'uk_cpi':[1,2]}
for r in out:
    wd=dt.date.fromisoformat(r[0]).weekday()
    if (r[1] in usual and wd not in usual[r[1]]) or (wd>=5 and r[1]!='election'): print('WD',r[0],'MTWTFSS'[wd],wd,r[1],r[3],r[5][:40])
# near-duplicates within a type
last={}
for r in out:
    if r[1] in('election',): continue
    d=dt.date.fromisoformat(r[0])
    if r[1] in last and (d-last[r[1]]).days<8: print('NEAR',r[1],last[r[1]],d)
    last[r[1]]=d
