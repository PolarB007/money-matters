# Wider drivers of GBP/INR: design (written 23 Dec 2026, before any score was looked at)

Ask (the project owner, 23 Dec 2026): look at trade volumes and all other relevant numbers (deals, bonds, banks, travel, festivals, volumes), relate everything.

## Two separate questions
1. **Explains:** do the numbers move in the same four weeks as the rate? (describes the past, cannot be traded)
2. **Predicts:** does a number known today say anything about the next 1 week, 1 month (4 weeks) or 3 months (13 weeks)? For direction, and for the size of the move.

## Groups (fixed now)
volumes; Indian and UK banks; bond funds and credit; world money supply (Fed balance sheet and similar); energy and food import prices; travel; festivals and holidays; currency value after inflation (BIS); deals (event test); and, if the Reserve Bank of India tables can be had, rupee market turnover, forward premium, NRI deposits, overseas borrowing, money sent abroad, gold imports, bank credit.
Each input uses only what was published by the Tuesday before each Wednesday forecast. Monthly data get their publication lag.

## Tests
- Direction: per group, a ridge regression refitted each January on finished outcomes only, against "no change". Skill = reduction in squared error. Training from 2008
- Size: the live agent's width model (past moves, learned on 48 pairs) is the benchmark. A group is added on top of it. Skill = gain in log score, and in the Brier score of big-move odds (2%, 4%, 6%)
- Choosing years 2012 to 2019, final years 2020 to 2026. A group counts as holding up only if it gains in both periods and its final-years gain survives Holm adjustment over all groups and horizons for that question
- Uncertainty: block bootstrap, 13 weeks (26 for 3 months)
- Everything together: all new groups, and new groups plus the 68 old columns, same rules
- Known limit: ETF volumes start in 2007 to 2012 and are US-listed funds, a stand-in for currency volume. No free daily record of GBP/INR trading volume exists

## Amendment 1 (23 Dec 2026, after the first ten groups' scores, before the official tables were tested)
- Direction is also compared with "the past average move" (the drift learned up to each January). In 2020 to 2026 the pound rose against the rupee, so any model with a constant beats "no change" without knowing anything. A group's own contribution is its gain over the past average, and that is the number the rule uses
- Official groups added: rupee market turnover, forward premium, money into India (NRI deposits, direct investment, portfolio), money out of India, UK money flows. Monthly gold imports and daily foreign bond flows could not be had
- Also: same-month relation (how much each group explains), deal announcements (day windows) and festival weeks

## Amendment 2 (23 Dec 2026, after all group scores)
- Planted-pattern check of the group test, pound-rupee, 4 weeks ahead, final years: with no pattern it raises a false alarm 0% of the time, but an input that truly explains 20% of four-week moves is found only about 20% of the time (40%: 52 to 98%). So the group test guards well against false hope and is weak at finding moderate patterns
- Added a more sensitive check: every single input against the next 4 and 13 weeks over 2008 to 2026 in one go, with the chance level set by sliding each input against the rate by a random 1 to 17 years (500 times), and the bar set at the best of all inputs. It uses all years at once, so a pass would be a lead to test live, not proof

## Amendment 3 (23 Dec 2026, before any of these scores): gaps filled after the project owner asked
- New data: daily GBP/INR futures volume and open interest, National Stock Exchange of India files, Oct 2010 on (`gbpinr_futures_daily.csv`); monthly gold imports, Commerce Ministry TradeStat, HS 7108, 2017 on (`gold_imports_monthly.csv`); daily foreign trades in Indian debt, SEBI trade file, mid-2017 to Mar 2025 (`fpi_debt_daily.csv`)
- Futures get the same group tests as before (direction and size, 2012-2019 and 2020-2026). Volume and open interest are compared with their own past year, because an RBI rule of April 2024 cut this market sharply
- Gold and debt start too late for two separate periods. They get only the sliding-shift test of single inputs, on their own years, with the bar set at the best of all new inputs. A pass would be a lead, not proof
- Same-month relation: correlation with monthly moves, with the sliding-shift chance level
- Publication lags: futures same evening; gold 20 days after month end; debt trades 3 days
- Result: futures lose to the past average at 1, 4 and 13 weeks in both periods, and do not improve the agent's odds (best Brier +1.9%, 3 months, 2020-26, p 0.34). No single new input passes after counting 60 tests (lowest p 0.037). Same month: foreign bond buying goes with a stronger rupee (-0.30, p 0.024). The futures file's monthly totals match SEBI's published table for April to September 2025
- Data cleaning: three government-bond trades above 5,000 crore rupees were left out as typing errors in the file

## Amendment 4 (23 Dec 2026, written before any of these scores): the harder search
- New data: individual GBP/INR trades and daily USD/INR totals from the US public trade record (DTCC, CFTC rules), Jan 2025 on (`us_trades_*.csv`; older files are in cold storage); London bank turnover in GBP/INR from the Bank of England half-yearly survey (`boe_fx_survey_inr.csv`, pair shown from Oct 2023); foreign buying of freely open Indian government bonds by month, Jan 2025 on, 19 of 22 months (`fpi_far_monthly.csv`); announcement days for deals that had only a year or month
- About 100 weeks is far too short for the two-period test. Volume gets only the sliding-shift test: next 1 and 4 weeks, direction and size, volume against its own past 26 weeks, Holm over all of them. Also same-day and next-day links with the size of the move, daily. Trade records have no buyer or seller side
- London turnover has five points: described, not tested. Bond buying: same-month correlation only, chance level by random reordering
- Deals: same event test as before (2, 5 and 21 trading days, three sets) with all dated deals, Holm over the nine
- Result: no test of US-recorded volume passes (16 weekly tests, lowest p 0.29, Holm 1.0). Same day, dollar-rupee volume goes with bigger dollar-rupee moves (0.42, p 0.002, 473 days) and the link is gone the next day (0.06, p 0.25). Bond buying since 2025: -0.35 with dollar-rupee, p 0.15, 19 months. Deals: 76 usable of 83 dated, no set or window passes (lowest p 0.094, Holm 0.85), so the earlier "wrong way" 21-day result for rupee deals was chance
- Size of the direct market: US record 9.1m pounds a day on average (median 0.95m, 78 of 511 days with none) against $28bn of dollar-rupee. London survey, April 2026: $13m against $60bn a day
- Cleaning: dollar-rupee lines above $1bn left out (rupee amounts typed as dollars; the count is in the file). Very large trades are published with a capped size, so totals are low estimates. Deal dates come from release titles, filing names and article dates, so a few may be a day late
- Not tested: which way options lean (calls against puts), as two years is too short to judge it

## Amendment 5 (24 Dec 2026, written before any of these scores): foreign money day by day
- New data from the depository's (NSDL) own files, downloaded by hand: net foreign buying of Indian shares and bonds by day, 2 April to 30 November 2026, 162 days (`fpi_nsdl_daily.csv`), and by month for January to November 2026. The daily rows add up to the monthly totals. April 2025 to March 2026 is missing by day
- A reporting date covers trades up to the previous trading day, so the trade day is taken as the previous reporting date, and a flow counts as known on the evening of its reporting date
- Daily tests: shares, all bonds, freely open government bonds, and everything together, against dollar-rupee and pound-rupee. (a) link on the trade day, 8 tests; (b) the next 1 and 5 trading days after the figure is known, 16 tests. Chance level: shuffling blocks of 5 days, 10,000 times; Holm within (a) and within (b). With 162 days only links of about 0.25 or more can show up
- Longer record: the old series (government bonds, 2017 to March 2025) and the new one (all bonds) are measured differently, so each is divided by its own spread before joining. Buying over 1, 4 and 13 weeks against the next 4 and 13 weeks, both rates, sliding-shift test, Holm over 12
- Monthly buying of freely open bonds since January 2025: official figures replace the clearing-house ones for 2026, now 22 of 23 months
- Result: nothing passes. Trade day: money coming in goes with a stronger rupee, as expected, but weakly (-0.10 to -0.17, best Holm 0.30). Next days: shares and total flow lean towards a lower pound-rupee over the next 5 days (-0.26 and -0.27, p 0.036 and 0.029, Holm 0.50 and 0.46). That is a lead, not a finding: 16 tests on 8 months. Before looking at April 2025 to March 2026 by day, the rule is fixed: same two inputs, same 5 days, same sign, p below 0.025 each
- Longer record: 12 tests, lowest p 0.35. Monthly bonds since January 2025 with the official 2026 figures: -0.23 with dollar-rupee, p 0.30, 22 months, down from -0.35 on 19 months with mixed sources
- 24 Dec 2026: the daily files for April 2025 to March 2026 arrived (239 days; they add up to the official yearly totals). Scored first with the rule above, by `code/wd_nsdl_check.py`. Then, for description only: the same 24 daily tests on all 20 months, and the monthly bond link on 23 months
- Result of the fixed check, unseen year, next 5 days of pound-rupee: total flow -0.257 (p 0.002, passes); shares -0.187 (p 0.0253, misses the 0.025 bar by a hair). Strictly the rule asked for both, so the lead is half confirmed
- Stress checks, chosen after seeing that result, to try to break it (`code/wd_nsdl_stress.py`): (1) start one or two days later, since the figure appears in the evening; (2) longer blocks (10, 20 days) and sliding shifts for the chance level, since 5-day changes overlap; (3) take out the rate's own last 1 and 5 days, world shares, the fear index and the dollar; (4) other rate sources with other times of day; (5) leave out March 2026 and other extreme days, ranks instead of values; (6) month by month; (7) money: with a cut-off learned on the other period, wait 5 days after heavy buying, else convert at once, against always converting at once and always waiting
- Stress result: the five-day link keeps its sign in every check. All 20 months, total flow: -0.27; with blocks of 20 days p below 0.001; started one day later -0.22 (p 0.002); after removing past rate moves, shares and fear -0.26; market closes instead of noon rates -0.23; gone by days 6 to 10 (-0.07). Weak spots: April 2025 (-0.74) and March 2026 (-0.66), both crisis months, are the strongest; in the first eight months it is absent within months (-0.04); shares alone fade in the unseen year once past moves are removed (-0.08, p 0.30)
- Money: with cut-offs learned on the other period, "wait 5 days after heavy buying, otherwise convert now" saved between -0.01 and +0.11% against converting at once, every 90% range includes zero, and a single wait cost up to 2.7%. Not adopted. All 20 months: shares and total flow also go with a stronger rupee on the trade day (dollar-rupee -0.15, Holm 0.02)
- If older days arrive (April 2024 to March 2025 is next), the rule is: total flow only, five days starting one day after the figure, negative, p below 0.05 with 10-day blocks
