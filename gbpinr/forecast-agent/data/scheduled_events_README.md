# scheduled_events.csv (built 2026-12-22 by ../code/build_scheduled_events.py)

Columns: date (announcement day, local), type, area, event, source_link, note. Downloaded inputs are in sources/.

Caveat for the model test: the file holds dates as they happened, not as first scheduled. Shutdown-delayed US releases (2013, 2025, early 2026) and unscheduled rows (note says "unscheduled") were not known in advance. Drop unscheduled rows for the test.

## Rows per type per year
```
year boe ecb election fomc india_budget india_cpi rbi uk_budget uk_cpi us_cpi us_jobs
2006 12 12 0 8 1 0 3 2 0 12 12
2007 12 12 1 10 1 0 4 2 0 12 12
2008 12 12 1 10 1 0 7 2 0 12 12
2009 12 12 1 8 2 0 6 2 0 12 12
2010 12 12 2 8 1 0 8 3 0 12 12
2011 12 12 1 8 1 0 8 2 0 12 12
2012 12 12 1 8 1 0 8 2 9 12 12
2013 12 12 0 8 1 7 8 2 12 12 12
2014 12 12 3 8 2 12 6 2 12 12 12
2015 12 8 1 8 1 12 8 3 12 12 12
2016 11 8 3 8 1 12 6 2 12 12 12
2017 8 8 2 8 1 12 6 2 12 12 12
2018 8 8 1 8 1 12 6 2 12 12 12
2019 8 8 13 8 2 12 6 1 12 12 12
2020 10 8 2 10 1 11 7 1 12 12 12
2021 8 8 0 8 1 12 7 2 12 12 12
2022 8 8 3 8 1 12 7 4 12 12 12
2023 8 8 0 8 1 12 6 2 12 12 12
2024 8 8 3 8 2 12 6 2 12 12 12
2025 8 8 0 8 1 12 6 2 12 11 11
2026 8 8 3 8 1 12 6 2 12 12 12
2027 8 8 1 8 0 3 1 0 12 12 12
```

## Spot-checks against official pages
- US CPI and jobs: BLS 2008, 2013, 2025 schedules; every date matched. 2027 from BLS.
- UK CPI: ONS pages matched the public export for 2018-19 and 2026. The export also agrees on US CPI with the other US file.
- FOMC: 2012 page matched; 2027 from the Fed calendar. 2006-2026 lists agree with a second file (28licaris) wherever it has the date.
- BoE: 7 public-file errors found and corrected from BoE pages (2013-10, 2014-04, 2014-10, 2015-05, 06, 07; one file also had 2013-09 wrong). The files had used the meeting day, not the announcement day. All other non-Thursday rows are 2010-05-10 (Monday after the election, not re-checked) and unscheduled 2020-03-11 and 2008-10-08.
- Weekday and duplicate script: no duplicates. Remaining odd weekdays are holiday shifts, shutdown delays, unscheduled actions or weekend budgets.

## Gaps and doubts
- uk_cpi: 2006 to March 2012 missing. ONS FOI-2026-3796 has a spreadsheet of CPI publication dates 1981-2026 that could not be downloaded here; adding it closes the gap: https://www.ons.gov.uk/aboutus/transparencyandgovernance/freedomofinformationfoi/historicalukcpifirstreleasedatesandhistoricalconsensusinflationforecasts2004to2025
- india_cpi: nothing before June 2013; June 2020 missing. 2013-2025 come from one unofficial export, unchecked. 2027 only Jan-Mar.
- rbi: January 2006 review not found. 2027 only 5 Feb (FY2027-28 schedule not published). 2009-2015 dates mostly from a public file, not RBI. Nine off-cycle rows rest on a secondary repo-rate table.
- ecb: 2006-2026 from public files, not checked against ECB; unscheduled 2008 and 2020 ECB actions not included. 2027 official.
- boe: 2006-2012 not checked against BoE pages (both files agree and are Thursdays). 11 March 2020 date taken from a search-result document title.
- fomc: unscheduled rows are only those with statements found; swap-line-only announcements and 11 Oct 2019 are left out.
- uk_budget: no 2027 event set in sources; summer 2020 statements not sourced. 2023-11-22, 2022-10-17 and 2026-10-28 rest on a Commons Library page.
- india_budget: 2027 date not announced. Dates reused from the project's events.csv.
- election: 2027 Indian state and presidential elections have only months, so they are omitted. NI Assembly 2027 is only "expected", omitted. 2016-07-11 was not known in advance.
- uk_cpi 2027 from a secondary site (financecalendar.com); ONS pages confirmed Feb-May data releases.
- releases_actual_vs_estimate.csv was not created: the FMP connector here has no economic calendar. sources/in.csv and the UK export hold actual values only, no estimates.

## Sources
Official: federalreserve.gov, bls.gov, bankofengland.co.uk, ons.gov.uk, rbi.org.in, mospi.gov.in, ecb.europa.eu.
Public GitHub files: daniil-777/fx-regime-radar, jlbou/ebisu, 28licaris/stockalert, francescopinna03/Monetary_surprises_clone, twkchua/economic-data, henryrweiland/Central-Bank-Meeting-Dates, selvakumaranram/ai-trader-core, anshup7085-rgb/STOCK-MARKET-ANALYSIS.
Other: Wikipedia, Commons Library, Institute for Government, TheyWorkForYou, Al Jazeera, Newsonair, canada.ca, financecalendar.com, helloaccounting.in. Each row carries its own link.
