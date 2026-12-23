"""Daily foreign trades in Indian government bonds from SEBI's trade file. python debt_trades.py FPIDebtData_31-mar-2025.xlsx
Source: https://www.sebi.gov.in/statistics/fpi-investment/trade-wise-debt-data-of-fpi.html
Codes 01 = market purchase, 04 = market sale (read from the data: net sales in March 2020 match the published outflow).
Government bonds only. Single trades above 5,000 crore rupees are left out: they are typing errors in the file (a quantity or rate 100 or 1,000 times too big)."""
import sys,openpyxl,pandas as pd
r=list(openpyxl.load_workbook(sys.argv[1],read_only=True)['Sheet1'].iter_rows(values_only=True)); d=pd.DataFrame(r[1:],columns=r[0])
d['k']=d['TR_TYPE(*)'].astype(str).str.strip(); d['date']=pd.to_datetime(d.TR_DATE); d['v']=pd.to_numeric(d['VALUE (in Rs)'])/1e7
d=d[d.k.isin(['01','04'])&(d.RFDD_INSTR_TYPE=='REG_DL_INSTR_GB')]; print('left out',(d.v>5000).sum()); d=d[d.v<=5000]
p=d.pivot_table(index='date',columns='k',values='v',aggfunc='sum').fillna(0); p.columns=['bought_inr_crore','sold_inr_crore']; p['net_inr_crore']=p.bought_inr_crore-p.sold_inr_crore; p['trades']=d.groupby('date').size()
p['2017-06-01':'2025-03-28'].round(2).to_csv('/mnt/project-files/gbpinr/wider-drivers/data/fpi_debt_daily.csv'); m=p.net_inr_crore.resample('MS').sum(); print(m['2020-01':'2020-05'].round().tolist(),m['2024-01':].round().tolist())
