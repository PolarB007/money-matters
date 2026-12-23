# GBP/INR events, forecasts and calendar (collected 2026-12-21)

Files
- events.csv: 116 dated events, 2006 to 2026, year by year. Columns: date, event, category, currency_affected, surprise, source_link. Every row has a page I opened. The surprise column is "unknown" throughout: no source I opened says whether an event was a surprise.
- events_checked.csv: the 66 candidate dates from the analysis thread's event_candidates.csv. Status: 28 confirmed, 5 corrected, 33 not found (not checked in this pass, or no source found). Corrections: Israel strikes Iran 12 June 2025; Bernanke taper 19 June 2013; Turkish lira 9 August 2018; US 25% tariff on India 31 July 2025; UK/US flash crash row narrowed to the flash crash.
- forecasts.csv: 6 published bank/institution views (ING, Goldman Sachs, Bank of America, OCBC, DBS).
- calendar.csv: 2027 scheduled dates for BoE, RBI (February only), FOMC, US CPI, UK CPI (one month only) and India CPI (three months only).
- big_moves.csv: the 25 weekly moves sent by the analysis thread. Causes are only partly researched (see the file); the remaining rows are being handled by a separate thread, as the coordinator asked. The percentages are the analysis thread's figures and I have not checked them against price data. Two rows were found to be misdated: the 3 April 2026 move matches a 20-23 April article, and the 3 July 2026 move matches a week ended 31 July.

Method
- Only pages I opened are used. Search snippets alone are not used.
- Secondary sites are marked in notes. Where a primary page was not opened (Goldman, BofA, RBI for February 2027, DBS), the row says so.
- Forecast values are as published. Nothing is converted or derived.
- Some dates are only given to the month (the 2013 RBI measures and FCNR window). Those rows say so.
- Wikipedia year pages were used for many 2009-2026 events. They are summaries and may omit events.

Coverage by year (events.csv): every year 2006-2026 has at least one row. Thin years: 2011 (one row: Libya), 2010 (two), 2015 (two), 2012 (three, mostly RBI and budget). Thin categories: pandemic (5 rows, almost all India 2021), india_policy_rate (1 row, 2012), budgets (UK 2009, 2025 spring statement, 2026 spring statement; Indian budget 2012 only; no Autumn Budget or later Indian budgets were checked).

Gaps
- Not sourced: most UK and Indian budgets; Brexit milestones after 2017 except 2020; most RBI repo changes (only 2012 and the 2013 measures); most 2011, 2014 and 2015 events; the 2020 pandemic WHO dates; the 2025 Autumn Budget; the US-China tariffs of 2018-2019; the 2018 IL&FS episode; the 2024 yen carry unwind; the 2024 UK election. The 33 "not found" rows in events_checked.csv are not yet sourced.
- Surprise column is empty for all rows.
- Categories: some candidate rows are tagged geopolitical_oil although they are not oil-linked (London and Mumbai attacks, Balakot, surgical strikes). They are kept as the analysis thread assigned them, with this note.
- Source not opened: Bloomberg 2026-07-20 (robots.txt), finin2min (site error), the420.in (site error), Crédit Agricole USD/INR 92 (site error).
- Conflicting dates: US-India trade deal is 2 Feb 2026 in Wikipedia 2026_in_India and framework 6-7 Feb per Business Today; both are listed.
- Some items are from 2026 news sites that cite each other; treat them as provisional until checked against the central bank or government release.

Forecasts gaps
- No GBP/INR bank forecast found. The search results for GBP/INR were automated forecasting sites, which were excluded.
- Only DBS has a qualitative view (no number).
- Citi, HSBC, UBS and Nomura were not searched.

Calendar gaps
- UK CPI: only the August 2027 release (15 Sep 2027) is checked. The other 2027 months are not.
- RBI: only February 2027 is checked. RBI's 2027-28 schedule is not yet published, per a secondary source.
- India CPI: three months from a PDF parse. The PDF's block headers are unclear, so check the dates against the MOSPI page.
- BLS and FOMC dates come from the official pages.

Update 2026-12-21 (second pass)
- events.csv now has 230 rows. Added: 20 UK budget dates (verified on Wikipedia budget pages; 2010 March/June, 2019, 2022 spring and 2026 autumn not checked), 33 Indian union budget dates (Wikipedia fiscal-year table), 56 RBI repo changes from 25 Jun 2008 to 4 Dec 2026 (secondary source helloaccounting.in; RBI originals not reached), and more UK election, Brexit, Indian politics and pandemic rows.
- Repo rows: the 2026 changes (7 Oct, 4 Dec) and 2008-2012 rows are from the secondary source only and have not been checked against RBI.
- events_checked.csv: 41 confirmed, 6 corrected (incl. BNP label), 19 not found.
- The WebFetch budget ran out at this point. Remaining work is listed in PROGRESS.md.

Update 2026-12-22 (resume pass)
- events.csv: 239 rows. Added Omicron (26 Nov 2021), India second wave (Mar 2021), US-China tariffs (22 Jan 2018, 6 Jul 2018, 10 May 2019), IL&FS default (27 Sep 2018), Brexit ministers' resignations (15 Nov 2018) and Commons rejection (15 Jan 2019), and the 2016 surgical strikes (28 Sep 2016).
- events_checked.csv: 44 confirmed, 10 corrected, 12 not found. Notable corrections: US-China first tariffs (page gives 22 Jan 2018 as first major, 6 Jul 2018 as the $34bn tranche), IL&FS default date (27 Sep), surgical strikes (28 Sep), India second wave (March 2021, not 15 Apr).
- Still not found: Johnson's 2022 resignation date, 2011-2022 RBI FX steps, the 2024 yen carry unwind.
