# News-reading GBP/INR forecast agent: progress

Ask (22 Dec 2026): an agent that reads news and events and says "this event raises the risk of a big move" and "here are the likely scenarios". Not a direction call. Go through the research first. Use credits efficiently, best output possible, resume after a credit stop.

## Plan
1. Research notes in research/ (papers on AI forecasting, news and volatility, look-ahead bias)
2. Design and test rules written down in DESIGN.md before any score is looked at
3. Data in data/: event calendar known in advance, daily news counts (GDELT), rates
4. Models and tests in code/ and results/: big-move risk at 1 week, 1 month, 3 months; does news or the calendar add anything to recent volatility
5. Live agent: reads the news, writes scenarios, saves the forecast in ledger/ before the outcome, scores old ones
6. Page updated

## Status
- 22 Dec 22:25 UTC: started; read earlier threads' notes and code
- 22 Dec 22:40 UTC: research notes done (research/notes_ai.md, notes_fx.md), scheduled event dates done (data/scheduled_events.csv). User allowed cdn.cboe.com, cdn-api.cboe.com, fred.stlouisfed.org in the environment
- Cboe no longer serves BPVIX, EVZ or EUVIX (403 AccessDenied). EVZ (euro option volatility) is on FRED from Nov 2007 to 11 Mar 2025 only: data/evz_fred.csv
- 23 Dec 01:15 UTC: news harvest (code/harvest_gdelt.py) restarted after a restart; daily files are in the container's .cache/gkg and .cache/ev, it skips days already done

- 23 Dec 01:45 UTC: news harvest finished. Event counts since 2006 (monthly files to Mar 2013, 4,989 daily files after), headlines for the same 4,989 days. The archive has no file for 24 days since April 2013, 18 of them 14 Jun to 1 Jul 2025
- 23 Dec 01:51 UTC: first live forecast saved in ledger/ (due 30 Dec 2026, 25 Jan and 25 Mar 2027)
- 23 Dec 01:57 UTC: page updated (section "The news agent", version 10). Run described in RUNBOOK.md
- The weekly run was tested from an empty working folder: it needs only this project folder
- Daily news summaries are kept in data/news_archive/ (two tar files) so that nobody has to download the archive again
- 23 Dec 02:41 UTC: moved to daily runs (weekdays, 12:23 London). Test repeated for every trading day, page version 12 shows those results (DESIGN.md, amendment 6). `weekly.py` renamed `daily.py`. First daily run: 24 Dec
