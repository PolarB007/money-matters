"""Read NSDL "Daily Trends in FPI Investments" exports (HTML saved as .xls) into data/fpi_nsdl_daily.csv.

Net investment in crore rupees per reporting date. A reporting date covers trades up to the previous trading day.
Usage: python3 nsdl_daily.py FOLDER_WITH_XLS OUT_CSV
"""
import csv, datetime as dt, glob, html, re, sys

def cells(path):
    t = open(path, errors='replace').read()
    for r in re.split(r'<tr', t, flags=re.I)[1:]:
        yield [re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', c))).strip()
               for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, re.S | re.I)]

def num(s):
    s = s.replace(',', '')
    return -float(s[1:-1]) if s.startswith('(') else float(s)

NAME = {'Equity': 'equity', 'Debt-General Limit': 'debt_general', 'Debt-VRR': 'debt_vrr', 'Debt-FAR': 'debt_far', 'Hybrid': 'hybrid'}
out = {}
for f in sorted(glob.glob(sys.argv[1] + '/Archive_Data*.xls')):
    day = kind = None
    for r in cells(f):
        if r and 'Derivative Trades' in r[0]: break       # second table: futures and options
        if r and re.fullmatch(r'\d\d-[A-Z][a-z]{2}-\d{4}', r[0]):
            day = dt.datetime.strptime(r[0], '%d-%b-%Y').date()
            assert day not in out, (f, day)
            out[day] = {'usdinr_nsdl': next(c[3:] for c in r if c.startswith('Rs.'))}
            r = r[1:]
        if day is None or not r: continue
        if r[0] in NAME: kind = NAME[r[0]]
        elif r[0] in ('Mutual Funds', 'AIFs'): kind = None
        if r[0] == 'Sub-total' and kind: out[day][kind] = num(r[3])
        if r[0] == 'Total': out[day]['total'] = num(r[3]); day = kind = None
cols = ['equity', 'debt_general', 'debt_vrr', 'debt_far', 'hybrid', 'total', 'usdinr_nsdl']
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['report_date'] + cols)
    for d in sorted(out): w.writerow([d] + [out[d].get(c, '') for c in cols])
