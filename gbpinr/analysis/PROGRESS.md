# GBP/INR deep study: progress (updated 22 Dec 2026, 02:55 UTC)


## Done
- Data (market-data/), events (events-forecasts/), hedging facts (analysis/hedging_facts.csv), swings (move-causes/moves.csv; 58 moves of 5% or more after the data fix below)
- code/features.py, model.py, second_look.py: 68 public-at-the-time columns; linear, trees, neural net, blend; refit yearly, tested 2012-2026. No reliable gain on direction. The size of moves is partly predictable.
- code/env.py, env_check.py, sim_forecast.py, calibrate.py, today.py: simulated market, its realism, its forecast score and range calibration, 40,000 futures from 21 Dec 2026
- code/split.py, drivers.py, events_test.py, trade.py: world/UK/India split, forces, event tests, 19 trading rules
- code/agent.py: convert-or-wait agent, one per test year 2012-2027 (results/agent/*.pkl). First objective (penalty on the worst tenth) gave all-now or all-later answers, so it was replaced by average + risk x variance, chosen from simulated results only, before real years were looked at
- code/evaluate.py, agent_timing.py, agent_today.py: scores on 729 real starts 2012-2025, timing test, plan from today. No version clearly beats equal instalments; timing adds nothing measurable; the agent does cut risk
- code/control.py: planted-pattern checks for the agent. Balanced agent against its calendar-only twin, 8 made-up histories each: no pattern 0.1 points better on average (-0.4 to 0.7), medium pattern 1.2 (clear in 5 of 8), strong pattern 2.1 (clear in 7 of 8), real record 0.4
- code/page_*.py: every dataset on the page

- Causes checked (move-causes/CHECK.md): every row compared with daily prices, 126 source pages reopened. The page shows 233 causes; those that pushed against the main move are labelled
- Data fix: seven one-day USD/INR misprints in the Fed H.10 record are left out (code/common.py, list BAD; one was already out before). None falls on a Wednesday, so the weekly data, simulated market, agent, ranges and planner did not change. Rerun with clean data: swings, split, event tests, model.py, second_look.py, trade.py
- After the fix: best trading rule is the linear model, 3.2% a year since 2012 (-0.3 to 6.6), 42% chance it is more than luck. No model reliably beats "no change"

## Left
- Nothing open in the analysis. The planner still uses example expenses, dates and interest rates until real ones are given

Run scripts with PYTHONPATH=<work>/code and CS_WORKDIR=<work>; inputs are copied to <work>/.cache/md and .cache/ev

