# Design and test rules (written 23 Dec 2026, 01:25 UTC, before any score of this agent was looked at)

## What the agent says
1. How likely a big move in GBP/INR is over 1 week, 1 month and 3 months (5, 21, 63 trading days), in either direction. Big = more than 2%, 4%, 6%.
2. Which dated events ahead raise that risk, and by how much.
3. Scenarios with probabilities that add to 100% and price ranges. Each is defined by numbers (what the pound and the rupee each did against the dollar), so it can be scored later.
It does not call direction. Centre of every range = today's rate.

## Layers, each tested against the one before it
All layers set the width of one bell curve with fat tails (Student t). r = h-day log change; log(width) = a + b'x.
- E0 always the same odds: width learned from all past data, no inputs
- E1 own past moves: size of moves over the last 5, 21, 63, 252 days. **The benchmark every news idea has to beat**
- E2 + calendar: known dates ahead (BoE, Fed, RBI, ECB, UK/US/India inflation, US jobs, budgets, elections). Each type gets a daily variance multiplier, shrunk towards the average type. Only dates known in advance; unscheduled rows dropped. No free coefficient: the multiplier enters as theory says
- E3 + market fear: VIX, US financial conditions
- E3i + option prices (EVZ, euro options): only to 11 Mar 2025, so tested separately on the days it exists
- E4 + news counts: GDELT news volume, tone and conflict for the UK, India, oil countries and India-Pakistan; policy uncertainty and geopolitical risk indexes; how unusual the week's headlines are
- E5 + headline words: a text model trained only on headlines from before each test date (from Apr 2013). It cannot remember the future because it is built from scratch each year
- E6 + AI reader: an AI reads the week's headlines with dates and price levels removed. It may still recognise the period, so a good score is an upper limit, not proof. Real proof comes only from the live record

## Test
- A forecast every Wednesday, using only what was public that day. Refit at the start of each year on earlier outcomes only (an outcome is used only once it is complete)
- Choosing: 2012 to 2019. Final check, looked at once: 2020 to 2026. Text layers: choosing 2016 to 2019
- A layer is kept if it improves the average log score over the three horizons in the choosing years, and in at least 2 of 3 horizons
- Scores: Brier score for the big-move odds (main, in plain terms), log score of the width (more sensitive), and whether stated odds match what happened
- Uncertainty: block bootstrap, blocks of 13 weeks (1 week, 1 month) or 26 weeks (3 months). Three horizons times the number of layers are many tests, so p-values are adjusted (Holm)
- Penalties chosen inside the training years only

## Live record
Every forecast is saved in ledger/ before the outcome, with E0 and E1 beside it, and scored when it matures. The AI reader's own number is saved separately, so its skill can be judged.

## Amendment 1 (23 Dec, 01:30 UTC), after seeing scores for 2012 to 2019 only
- On the choosing years E1 beat E0 only at 1 week (Brier 2.2% better, not clear), and the calendar (E2) and VIX (E3) did not help at any horizon. 2020 to 2026 has not been looked at
- One currency has too little history to learn from, so the width model is now also fitted on about 45 currency pairs together (each currency against the dollar, the pound and the rupee) and then applied to GBP/INR. Names: E1p, E2p, E3p, E3ip. Adds each pair's own long-run width as an input
- Same choosing rule. The calendar's effect is also tested on single days, where it should be strongest

## Amendment 2 (23 Dec, 01:40 UTC), still only 2012 to 2019 seen
- 418 overlapping weeks of one pair hold about 57 big weeks. That is too few to tell a real gain of 1-3% from luck, so choosing layers on GBP/INR alone would be choosing on noise
- Layers are now chosen on all 48 pairs together (same model, same dates), and GBP/INR is reported beside it. Uncertainty still comes from blocks of weeks, because pairs move together
- For the panel, "big" = beyond the 85th percentile of that pair's own past moves

## Amendment 3 (23 Dec, 01:35 UTC), still only 2012 to 2019 seen
- E1 (past moves) is adopted: on 48 pairs it beats fixed odds at 1 week and 1 month (Brier 4.5% and 3.4% better, p 0.0002 each); at 3 months 1.1% better, not clear
- E2 (calendar) does not help over whole weeks and months, because routine dates are diluted. On single days it does (31 pound and rupee pairs, all days: log score +0.31 per 100, p 0.003). So the calendar is kept for statements about one named day, with multipliers learned on those 31 pairs (penalty 0.002), and its single-day test is repeated on 2020 to 2026
- E3 and E3i are not adopted
- Bug fixed: with extra inputs the training sample changed and so did the "big move" cut-off, which made Brier comparisons between layers wrong. One cut-off per pair and year now, from all past data since 2001. Log scores were not affected
- E4 (event counts, 12 gauges, 18 pairs) made odds worse at all three horizons. A smaller version found afterwards (own-country volume and tone only) was slightly better at all three, none clear; it goes to the final check as a side test, marked as found by looking
- E4b (headline themes) and E5 (headline words) learn on top of the E1 width, on the 33 pairs with the pound or the rupee; the penalty is chosen on the last training year

## Amendment 4 (23 Dec, 01:50 UTC), after 2013 to 2019 scores of the AI reader, before any 2020 to 2026 score
- E4b (themes) helped a little at 1 week (p 0.06) and not at 1 or 3 months; E5 (words) added nothing. Neither is adopted
- E6: Sonnet 5.6 read 339 past weeks of headlines (Jul 2013 to Dec 2019, about 44 a week), dates and numbers removed, weeks shuffled, and gave odds of a big move at each horizon. It is the first news layer that ranked weeks better than past moves did. But it guessed the calendar year exactly in 97% of weeks, so it knows the period, and memory may explain some or all of it
- Memory check: the same model gets the dates only, no headlines, and is told to use everything it remembers. If dates alone do as well as headlines, the gain is memory
- Fixed for the final check: the blend is the plain average, in log-odds, of the past-moves odds (E1) and the AI reader's odds. No weight is tuned. Side tests: AI alone, themes at 1 week, own-country volume and tone
- The final check for the AI layer is still an upper limit, because the model may remember 2020 to 2026 too. Only the live record is clean proof

## Amendment 5 (23 Dec, 02:00 UTC), after the memory check on 2013 to 2019, before any 2020 to 2026 score
- With dates only and no news, the same AI model beat its own headline reading at every horizon, and named the direction of GBP/INR correctly 63% (1 week), 77% (1 month) and 80% (3 months) of the time. On big one-month moves it was right 98% of the time. It remembers the outcomes. So the headline reader's 5 to 8% gain cannot be credited to reading, and E6 is NOT adopted as a tested layer
- New clean test: run the dates-only check on 2020 to 2026 to find where the model's memory stops, then score headline reading only on weeks after that point. Rule fixed now: memory has stopped from the first quarter after which one-month direction from dates alone is not above 55% over all later weeks
- Final check for the statistical layers goes ahead as planned: E1 against E0 at each horizon, single-day calendar, and the side tests (themes at 1 week, own-country volume and tone)

## Final results (23 Dec 2026)
Tables: results/final_check.csv, final_check_simple_rules.csv, reliability_2020_2026.csv, calendar_days.csv, scenario_check.csv, side_test_news_counts.csv, past_situations.csv. Percentages are improvement in the Brier score of the big-move odds, with 95% ranges
- **What the live agent is:** E1 (past moves, learned on 48 pairs) for the odds; the calendar for single days; scenarios from the joint history of the pound and the rupee; a news reading for causes; the AI reader's odds beside it, on trial
- **GBP/INR 2020 to 2026, against always-same odds:** 1 week +14.3% (6.6 to 24.4), 1 month +6.9% (1.3 to 12.5), 3 months +6.2% (-0.2 to 12.4). Against the share of the last 5 years: +11.1% (3.2 to 22.5), +3.5% (-2.5 to 10.4), -4.0% (-13.5 to 9.0). Against the last year: +8.2% (-0.2 to 19.8), +5.9% (-2.7 to 16.5), +2.8% (-11.7 to 23.0)
- **48 pairs 2020 to 2026:** +6.0%, +4.6%, +2.4%, all clear. **GBP/INR 2012 to 2019 alone:** +1.6%, -0.9%, -0.3%, none clear
- **All 22 one-week odds of 20% or more** came in Mar-Apr 2020, one week in June 2022, and Sep 2022 to Jan 2023; 9 were followed by a big move. The other 15 of 24 big weeks had no strong warning, including all 5 in 2026. It recognises storms already under way, not first shocks
- **Too high on average:** said 9.8 / 11.5 / 16.1%, happened 6.6 / 8.1 / 7.1%
- **Calendar, single days 2020 to 2026:** 31 pairs log score +0.43 per 100 (p 0.0005); GBP/INR +0.66 (p 0.025)
- **Scenarios:** 1 month 2020 to 2026 Brier +2.4% (0.05 to 4.8); 3 months no gain
- **News counts:** nothing at any horizon in either period, small or large version
- **AI reader 2013 to 2019, like for like:** headlines alone +6.3 / +11.5 / +9.3% over E1, dates only and no news +9.6 / +19.8 / +22.6%. (Amendments 4 and 5 quote the blend with E1 for the headline reader, 5 to 8%, and the AI alone for the dates-only check. The blend for dates only is +7.2 / +12.8 / +16.3%.) Memory stops from the last quarter of 2026, too few weeks to test
- **Past situations:** none of nine changes the odds of a big move clearly. After Brent jumps 10% in a week the rupee is weaker against the dollar a week later 70% of the time (usual 53%)

## Amendment 6 (23 Dec 2026): daily runs, asked for by the project owner
- The agent now runs every weekday at 12:23 London time, except 25 December and 1 January. The model is unchanged
- `code/daily_check.py` repeats the 2020 to 2026 test with a forecast on every trading day (results/daily_check.csv, daily_reliability.csv). Same years as the first check, so it is a check of the schedule, not new evidence. Bootstrap blocks of 65 trading days, 130 for 3 months
- **Every trading day, against always-same odds:** 1 week +9.4% (4.3 to 15.1), 1 month +7.8% (2.6 to 13.2), 3 months +7.4% (0.9 to 13.1). Against the last 5 years: +7.1% (2.2 to 13.5), +3.7% (-2.2 to 11.1), -3.7% (-13.5 to 9.8). Against the last year: +7.0% (1.9 to 13.6), +5.4% (-2.7 to 15.8), +3.2% (-11.2 to 23.3)
- By weekday the 1-week gain runs from 6.5% (Thursdays) to 14.2% (Wednesdays), so the Wednesday result was on the lucky side. The page now shows the daily figures
- **2012 to 2019, every trading day:** +0.1%, -2.0%, -0.3%, none clear. No gain on GBP/INR alone in the choosing years
- One-week odds of 20% or more: 115 days, 35 followed by a big move, in three stretches (12 Mar to 12 May 2020, 16 Jun to 11 Jul 2022, 23 Sep 2022 to 3 Feb 2023). Under 10%: 49 of 1,071. Of 135 big-move days, 100 had no strong warning, including all 25 in 2026
- Said on average 9.8 / 11.5 / 16.1%, happened 7.8 / 7.2 / 7.0%
- The live record counts separate weeks, because daily forecasts overlap. The page lists the last five runs and the 30 latest results; the ledger keeps all of them
- `weekly.py` is now `daily.py`; `page_tests.py` writes the page's two test tables

## Not tested
- The live headline reading and the written causes: judgement, not a tested signal
- Costs of acting on a warning. The odds are not a trading signal and say nothing about direction
