# GBP/INR market data

Retrieved 2026-12-21. Every CSV has a date column first and one column per series. Empty cell = no observation. Nothing is filled or estimated. Columns ending `_derived` are calculated from other columns.

## Sources
- FRED, St. Louis Fed: https://fred.stlouisfed.org/series/<ID> (H.10 exchange rates are the Fed's, noon New York buying rates)
- BIS policy rates: https://data.bis.org/topics/CBPOL ; BIS consumer prices: https://data.bis.org/topics/CPI
- Twelve Data (`_td`, market closes, via connector): https://twelvedata.com
- Alpha Vantage (Brent copy): https://www.alphavantage.co ; FMP (S&P 500): https://financialmodelingprep.com

## Files and columns
"Lag" = typical days from the period (or day) to first publication. **Lags are approximate, from general knowledge of release calendars, not checked for this pull.** For forecast tests use at least these, and note that FRED/BIS values are today's revised figures, not what was first published.

| File / column | Source ID | Units | Freq | First | Last | Lag |
|---|---|---|---|---|---|---|
| fx_daily usd_inr_h10 | FRED DEXINUS | INR per USD | daily | 1990-01-02 | 2026-12-18 | up to 7 (released Mondays) |
| fx_daily usd_per_gbp_h10 | DEXUSUK | USD per GBP | daily | 1990-01-02 | 2026-12-18 | up to 7 |
| fx_daily usd_per_eur_h10 | DEXUSEU | USD per EUR | daily | 1999-01-04 | 2026-12-18 | up to 7 |
| fx_daily usd_cny_h10 | DEXCHUS | CNY per USD | daily | 1990-01-02 | 2026-12-18 | up to 7 |
| fx_daily gbp_inr_h10_derived | DEXINUS x DEXUSUK | INR per GBP | daily | 1990-01-02 | 2026-12-18 | up to 7 |
| fx_daily gbp_inr_td, usd_inr_td | Twelve Data GBP/INR, USD/INR | INR per unit | daily close | 1990-01-02 | 2026-12-18 | same day |
| fx_daily gbp_usd_td, eur_usd_td | Twelve Data | USD per unit | daily close | 2003-12-01 | 2026-12-18 | same day |
| drivers_daily dollar_broad_fred | DTWEXBGS | index Jan 2006=100 | daily | 2006-01-02 | 2026-12-18 | up to 7 |
| drivers_daily dollar_major_old_fred (discontinued, different basket: do not splice unmarked) | DTWEXM | index Mar 1973=100 | daily | 1990-01-02 | 2019-12-31 | - |
| drivers_daily brent_usd_fred / _alphavantage (same EIA series; AV starts 1987, file starts 1990) | DCOILBRENTEU | USD/barrel | daily | 1990-01-02 | 2026-12-15 | about 3-7 |
| drivers_daily vix | VIXCLS | index points | daily | 1990-01-02 | 2026-12-18 | 1 |
| drivers_daily gold_usd_td | Twelve Data XAU/USD | USD/ounce | daily | 1990-01-02 | 2026-12-18 | same day |
| drivers_daily sp500 | FMP ^GSPC | index points | daily | 1990-01-02 | 2026-12-18 | same day |
| policy_rates uk_bank_rate, india_repo, us_fed_mid (middle of target range), euro_area | BIS WS_CBPOL D.GB/IN/US/XM | % a year | **change dates only** (carry forward) | 1990 (euro 1999) | BIS data to: GB 2026-12-14, IN 2026-10-19, US 2026-12-15, XM 2026-12-15 | same day as announced (BIS file itself is weekly) |
| policy_decisions_after_bis.csv | central bank pages / press | % | per decision | - | 2026-12-17 | - |
| yields_daily us_2y, us_10y, us_3m_tbill, us_fed_funds_effective, uk_sonia | DGS2, DGS10, DTB3, DFF, IUDSOIA | % | daily | 1990 (SONIA 1997) | 2026-12-18 (SONIA 12-17) | 1-2 |
| rates_monthly india_3m, uk_3m, us_3m | INDIR3TIB01STM, IR3TIB01GBM156N, IR3TIB01USM156N | %, monthly average | monthly | India 2011-11 | India 2026-11, UK **2026-01**, US 2026-11 | about 15-45 |
| rates_monthly india_10y, uk_10y, us_10y | INDIRLTLT01STM, IRLTLT01GBM156N, IRLTLT01USM156N | %, monthly average | monthly | India 2011-12 | 2026-11 | about 15-45 |
| cpi_monthly uk/india/us_cpi_index_bis | BIS WS_LONG_CPI, unit 628 | index 2010=100 | monthly | 1990-01 | UK 2026-10, IN 2026-09, US 2026-10 | UK ~20, US ~12, India ~12, plus BIS update delay (weeks) |
| cpi_monthly us_cpi_sa_fred, us_cpi_nsa_fred | CPIAUCSL, CPIAUCNS | index 1982-84=100 | monthly | 1990-01 | 2026-11 | ~12 |
| cpi_monthly uk/india_cpi_index_oecd (stale, for cross-check only) | GBRCPIALLMINMEI, INDCPIALLMINMEI | index 2015=100 | monthly | 1990-01 | 2025-03 | - |
| india_monthly fx_reserves_ex_gold_usd_mn | TRESEGINM052N | USD million, **excludes gold** | monthly | 1990-01 | 2026-10 | ~30-60 on FRED (RBI itself weekly, ~7) |
| india_monthly goods_exports_usd, goods_imports_usd, goods_balance_usd_derived | XTEXVA01INM667S, XTIMVA01INM667S | USD, seasonally adjusted, goods only | monthly | 1990-01 | 2026-10 | ~15 (official), ~45 on FRED |
| india_monthly share_price_index_oecd (stand-in for Nifty/Sensex) | SPASTT01INM661N | index 2015=100, monthly average | monthly | 1990-01 | 2026-11 | ~15-45 |

Monthly dates are the first day of the month they describe.

## Added: flows, RBI dollar dealing, gilts
| File / column | Source | Units | Freq | First | Last | Lag |
|---|---|---|---|---|---|---|
| rbi_dollar_monthly | RBI Handbook table "Sales and Purchases of US Dollar", many editions (https://rbi.org.in/Scripts/PublicationsView.aspx?id=<rbi_page_id>); Aug-Sep 2026 from RBI Bulletin (BS_ViewBulletin.aspx?Id=24594) | USD million, value-date basis; forward position is end-month, minus = sold forward | monthly | 2005-04 | 2026-09 (**May-Jul 2026 missing**) | about 50-55 (Sep data published 25 Nov) |
| fpi_equity_monthly fpi_net_equity_inr_crore | RBI Handbook "Net Investment by FIIs/FPIs" (NSDL data) | INR crore, **shares only, not bonds** | monthly | 2005-04 | 2026-06 | Handbook is annual; NSDL itself publishes daily |
| uk_gilts_daily uk_5y/10y_par_yield | Bank of England IUDSNPY, IUDMNPY (https://www.bankofengland.co.uk/boeapps/database/) | % | daily | 10y 1993-11, 5y later | 2026-12-17 | 1 |

Notes: later Handbook editions overwrite earlier ones, so values are revised figures. Where the handbook shows "-" the cell is empty (the derived net treats it as zero). RBI's later editions change March 2014 purchases/sales to 9462/9462 (earlier editions 8752/970): treat that month with caution. FPI editions before about 2018 are in INR billion and were multiplied by 100. One FPI row (2008-09 in one edition) failed its own total and was dropped in favour of other editions. Spot-check: months overlapping between editions were revised in places, notably FY2019-21 flows. The 2021 edition's FY2018-19 flows differ from the 2023 edition's; the 2023 ones are used.

## Added: news indexes, positions, other currencies, stress, economy
Lags are approximate, from general knowledge of release calendars.

| File / columns | Source | Units | Freq | First | Last | Lag |
|---|---|---|---|---|---|---|
| news_indexes_daily gpr_daily, _acts, _threats | Caldara-Iacoviello, data_gpr_daily_recent.dta, https://www.matteoiacoviello.com/gpr.htm | index of newspaper articles | daily | 2005-01-01 | 2026-12-21 (partial day) | updated periodically; allow about 7 |
| news_indexes_daily us_epu_daily | FRED USEPUINDXD | index | daily | 2005 | 2026-12-20 | 1-2 |
| news_indexes_monthly gpr, gpr_threats, gpr_acts, gpr_india, gpr_uk, gpr_us, gpr_china | same site, data_gpr_export.dta | index / share of articles (countries) | monthly | 2005-01 | 2026-11 | ~7 |
| news_indexes_monthly epu_us, epu_uk, epu_india, epu_global, trade_policy_uncertainty | FRED USEPUINDXM, UKEPUINDXM, INDEPUINDXM, GEPUCURRENT, EPUTRADE | index | monthly | 2005-01 | 2026-11 (trade 10) | ~10-40 |
| cftc_gbp_weekly noncomm_long/short, open_interest, noncomm_net_derived | CFTC legacy futures-only report, code 096742, https://publicreporting.cftc.gov/resource/6dca-aqww.json | contracts (GBP 62,500 each); date = Tuesday of position | weekly | 2005-01-04 | 2026-12-16 | 3 (Friday) |
| other_currencies_daily | FRED H.10 DEX* (names say the quote direction) | per column name | daily | 2004-01 | 2026-12-18 | up to 7 |
| financial_stress nfci_weekly, stlfsi4_weekly | FRED NFCI, STLFSI4 | index, 0 = average | weekly | 2004-01 | 2026-12-11 | ~5-7 |
| financial_stress us_high_yield_spread_pct | FRED BAMLH0A0HYM2 | % points | daily | **2023-12 only** (FRED limits this series) | 2026-12-18 | 1 |
| macro uk_goods_exports_usd / imports_usd | FRED XTEXVA01GBM667S / XTIMVA01GBM667S | USD, goods only | monthly | 2004-01 | 2026-10 | ~45 |
| macro uk_current_account_pct_gdp, india_current_account_pct_gdp | GBRB6BLTT02STSAQ, INDB6BLTT02STSAQ | % of GDP | quarterly | 2004 | **2024-10** (stale) | ~90 |
| macro uk_real_gdp_level, uk_real_gdp_qoq_pct | NGDPRSAXDCGBQ, NAEXKP01GBQ657S | national currency / % | quarterly | 2004 | 2026-07 | ~45-90 |
| macro uk_unemployment_pct | LRHUTTTTGBM156S | % | monthly | 2004-01 | 2026-08 | ~45 |
| macro india_real_gdp_level_nsa | NGDPRNSAXDCINQ | INR, not seasonally adjusted | quarterly | 2004-04 | 2026-07 | ~60-90 |
| macro india_gdp_old_oecd, india_industrial_production_index, india_current_account_old | NAEXKP01INQ652S, INDPROINDMISMEI, BPBLTT01INQ637S | as published | q / m | 2004 | **stale: 2023-07, 2023-01, 2011-04** | - |
| macro us_trade_balance_usd_mn | BOPGSTB | USD million | monthly | 2004-01 | 2026-10 | ~35 |
| india_bop_quarterly | RBI Handbook "Overall Balance of Payments - Quarterly - US Dollar", editions 2009-2026 (rbi_page_id) | USD million; date = first month of quarter; minus = deficit/outflow; private_transfer_receipts is mostly remittances | quarterly | 2004-04 | 2026-01 (Jan-Mar 2026) | ~90; revised figures. FPI equity/debt split only in recent years |

## Missing
- Daily Nifty/Sensex (not available on the free plans tried).
- UK retail sales; India industrial production after Jan 2023; high-yield spread before Dec 2023.
- India 2-year yields; monthly foreign flows into Indian bonds (quarterly split only, recent years); FPI after June 2026; RBI dollar dealing May-Jul 2026.
- India 3-month and 10-year before late 2011.

## Checks (2026-12-21)
- No duplicate dates.
- Gaps over 5 days: none in H10 GBP, INR, EUR; CNY 7; Brent 94 (mostly holidays); Twelve Data EUR/USD is missing most of August 2008; Twelve Data GBP/USD one 6-day gap (Jan 2008); VIX and S&P 500 closed after 11 Sep 2001.
- Weekend rows and the unfinished day 2026-12-21 were removed from Twelve Data.
- **Twelve Data EUR/USD has bad prints (e.g. +17% on 2008-12-08, -13% next day). Use H10.**
- Twelve Data USD/INR is often unchanged day to day in 1996-2002; H10 USD/INR likewise in 1992-94 (managed rate).
- GBP/USD x USD/INR against GBP/INR (Twelve Data, 5,995 days): median difference 0.15%, 99% within 1.5%, 11 days over 2% (largest 6.4% on 2016-06-24, the Brexit result: closes not taken at the same moment).
- Twelve Data against H10 GBP/INR: median 0.14%; 258 days over 2%, mostly 1992-93, when India ran two exchange rates (March 1992 to March 1993).
- Large moves kept as published: INR devaluation July 1991, March 1993, Brexit June 2016, oil April 2020.
- The GBP/INR H10 column is a cross by construction, so it is not an independent check.
- **Added 23 Dec 2026: `gbp_usd_td` is dated one trading day late from about late 2010 to mid 2025** (its daily moves match the Fed's pound rate of the day before: correlation 0.7 to 0.9 with the day before, 0.1 to 0.3 with the same day). `gbp_inr_td`, `usd_inr_td` and the Fed columns are dated correctly. No study in this project used `gbp_usd_td` for a result, only for the comparison above. Shares, VIX, gold, yields, gilts and oil were checked the same way and are dated correctly.
