# Progress
- 23 Dec 02:48 UTC: design written, data building started
- 23 Dec 02:56 UTC: datasets, models (tab.py, nets.py), runner (run.py), scoring (score.py), planted-pattern records (planted.py) written. Predictions are in the container's .cache/pred; run.py skips what is there. No score looked at yet
- 23 Dec 03:28 UTC: settings chosen on 2012-2019 and frozen (results/choosing.csv, chosen.json). queue_all.py is training 2020-2026, then the made-up records. Next: final.py (once), then planted results, page section
- 23 Dec 03:43 UTC: final check run once (results/final_2020_2026.csv). No direction edge: every method's points range includes 0, right on 48.6% to 51.6% of 1,741 days, best-of-eight luck 0.57. Size: LSTM 1.3% closer than the last-month rule (clear), 5% closer than "always the usual size"
- Timing trap and memorising checks done (results/checks_trap.csv, checks_memorising.csv). Planted-pattern runs in progress; then `checks.py planted`, page section (new dataset nextday, nextfacts, nextchecks), reply

## 04:11 UTC, 23 December 2026: finished
- Planted-pattern table complete (results/checks_planted.csv). Final results added to DESIGN.md.
- New section "Can an agent learn tomorrow's move? Not the direction" is on the GBP/INR page (page file version 13), with three data files: nextday, nextfacts, nextchecks.
- The page's drawing code was run against all its data at desktop and phone width with no errors, using stand-in colours. The live page itself was not opened.
- To rebuild: page_nextday.py, then page/build.py, then upload the three data files and page/index.html.
- Nothing is left running and nothing is scheduled.
