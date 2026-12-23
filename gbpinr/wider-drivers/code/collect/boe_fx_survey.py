"""Pull rupee and pound rows from the Bank of England (FXJSC) half-yearly currency turnover survey tables.

Files: one xlsx per edition, named YYYY-MM.xlsx, from
https://www.bankofengland.co.uk/markets/london-foreign-exchange-joint-standing-committee
Average daily turnover, USD millions, London desks only, adjusted for double counting as published.
Usage: python3 boe_fx_survey.py XLSX_DIR OUT_CSV
"""
import sys, glob, os, re, csv, openpyxl
KIND = [('NON-DELIV', 'ndf'), ('NON DELIV', 'ndf'), ('NDF', 'ndf'), ('CURRENCY SWAP', 'currency_swap'), ('SWAP', 'fx_swap'),
        ('OPTION', 'option'), ('FORWARD', 'forward'), ('SPOT', 'spot')]
rows = []
for f in sorted(glob.glob(sys.argv[1] + '/2*.xlsx')):
    ed = os.path.basename(f)[:7]
    for s in openpyxl.load_workbook(f, data_only=True):
        if not re.match(r'(table )?1\.?[a-f]$', s.title.strip(), re.I): continue
        g = [[c for c in r] for r in s.iter_rows(values_only=True)]
        head = ' '.join(str(c) for r in g[:7] for c in r if c)
        hdr = next((r for r in g if any(str(c).strip().lower() == 'total' for c in r if c)), None)
        col = max(i for i, c in enumerate(hdr) if c and str(c).strip().lower() == 'total') if hdr else None
        kind = next((v for k, v in KIND if k in head.upper()), '?')
        for r in g:
            t = next((c.strip() for c in r if isinstance(c, str) and c.strip()), '')
            u = t.upper()
            if 'INR' in u or re.match(r'(USD VS GBP|GBP VERSUS ALL|GRAND TOTAL|TOTAL)', u):
                rows.append([ed, s.title, kind, t, int(str(r[col]).replace(',', '').strip()) if col is not None and str(r[col]).replace(',', '').strip().isdigit() else r[col] if col is not None else None])
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['survey', 'sheet', 'instrument', 'pair', 'usd_mn_per_day']); w.writerows(rows)
