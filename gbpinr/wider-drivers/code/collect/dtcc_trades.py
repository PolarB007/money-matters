"""Collect rupee trades from the US public trade record (DTCC swap data repository, CFTC rules).

One zip a day at https://pddata.dtcc.com (served from the bucket below). Files before 2025 are in
cold storage and cannot be fetched. Keeps each GBP/INR line, and daily counts and sizes for USD/INR.
Usage: python3 dtcc_trades.py OUTDIR [START END]
"""
import csv, io, sys, zipfile, datetime as dt, urllib.request, urllib.error, os
from concurrent.futures import ProcessPoolExecutor
URL = 'https://kgc0418-tdw-data-0.s3.amazonaws.com/cftc/eod/CFTC_CUMULATIVE_FOREX_%s.zip'
KEEP = ['Dissemination Identifier', 'Original Dissemination Identifier', 'Action type', 'Event type',
        'Event timestamp', 'Execution Timestamp', 'Effective Date', 'Expiration Date',
        'Notional amount-Leg 1', 'Notional currency-Leg 1', 'Notional amount-Leg 2', 'Notional currency-Leg 2',
        'Call amount', 'Call currency', 'Put amount', 'Put currency', 'Exchange rate', 'Exchange rate basis',
        'Strike Price', 'Option Type', 'UPI FISN', 'UPI Underlier Name']

def num(s):
    try: return float((s or '').replace(',', '').replace('+', ''))
    except ValueError: return 0.0

def day(d):
    tag = d.strftime('%Y_%m_%d')
    for k in range(4):
        try:
            raw = urllib.request.urlopen(URL % tag, timeout=90).read(); break
        except urllib.error.HTTPError as e:
            return d, e.code, [], None
        except Exception as e:
            err = repr(e)
    else:
        return d, err, [], None
    z = zipfile.ZipFile(io.BytesIO(raw)); pairs = []; n = 0; usd = 0.0; tot = 0; big = 0
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), 'utf-8', errors='replace')):
        tot += 1
        c = {r.get('Notional currency-Leg 1'), r.get('Notional currency-Leg 2')}
        o = {r.get('Call currency'), r.get('Put currency')}
        u = set((r.get('UPI Underlier Name') or '').split())
        if {'GBP', 'INR'} in (c, o, u):
            pairs.append([d.isoformat()] + [r.get(k, '') for k in KEEP])
        elif {'USD', 'INR'} in (c, o, u) and r.get('Action type') == 'NEWT':
            n += 1
            for a, b in (('Notional amount-Leg 1', 'Notional currency-Leg 1'), ('Notional amount-Leg 2', 'Notional currency-Leg 2')):
                if r.get(b) == 'USD':
                    x = num(r.get(a))          # above $1bn is almost always rupees typed as dollars
                    if x > 1e9: big += 1
                    else: usd += x
                    break
    return d, 200, pairs, (tot, n, usd, big)

if __name__ == '__main__':
    out = sys.argv[1]
    a = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else dt.date(2024, 12, 15)
    b = dt.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else dt.date(2026, 12, 22)
    days = [a + dt.timedelta(i) for i in range((b - a).days + 1)]
    days = [d for d in days if d.weekday() < 5]
    with ProcessPoolExecutor(8) as ex, open(f'{out}/dtcc_gbpinr_trades.csv', 'w', newline='') as f, \
            open(f'{out}/dtcc_inr_daily.csv', 'w', newline='') as g:
        w, v = csv.writer(f), csv.writer(g)
        w.writerow(['file_date'] + KEEP); v.writerow(['date', 'status', 'all_fx_lines', 'usdinr_new_trades', 'usdinr_usd', 'usdinr_left_out', 'gbpinr_lines'])
        for d, s, p, u in ex.map(day, days):
            w.writerows(p); v.writerow([d, s] + (list(u) if u else ['', '', '', '']) + [len(p)]); g.flush()
