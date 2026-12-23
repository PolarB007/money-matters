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
