# money-matters

A study of the pound-rupee exchange rate (GBP/INR): market data, code, test results and a daily record of risk forecasts.
Copied from a working project folder; first copy 23 December 2026.

This is research, not financial advice. The tests found no reliable edge in predicting the direction of GBP/INR. The size of moves is partly predictable.

## What is here

Everything is under `gbpinr/`, in the project folder's layout, because the code and notes refer to those paths.

| Folder | What it holds |
|---|---|
| `market-data/` | Exchange rates, interest rates, inflation, oil, stress and news indexes. Its README lists sources, units and publication delays |
| `events-forecasts/` | Dated events 2006-2026, published bank forecasts, calendar of coming dates |
| `move-causes/` | Large past moves and their sourced causes |
| `analysis/` | Forecast models, a simulated market, a convert-or-wait agent, trading rules, hedging facts |
| `next-day-agent/` | Test of whether the next day's move can be learned |
| `forecast-agent/` | Daily agent that estimates the risk of a big move: design, research notes, code, data, results |
| `wider-drivers/` | Tests of trading volume, bank shares, bonds, travel, festivals, deals and official money flows: rules, code, public data, results |
| `forecast-agent/ledger/` | Forecasts saved before their outcomes, and their scores |

Start with `PROGRESS.md` or `DESIGN.md` in each folder.

## What was left out

- **Personal conversion plan:** amounts, dates, price triggers, the bill-timing tests built around them, the agent's run instructions, and the project web page that shows them. References to these were also removed from the notes and from `forecast-agent/code/daily.py`.
- **Prices from paid services** (Twelve Data, FMP, Alpha Vantage): the `_td` columns, gold, S&P 500 and the Alpha Vantage Brent copy; `live_rates.csv`; and the rate columns in the forecast ledger. The market-data README still describes them.
- **From `wider-drivers/`:** daily fund and bank share prices (Twelve Data), daily pound-rupee futures volume (free from the National Stock Exchange of India, but not ours to republish), rupee trades from the US public trade record (free from DTCC; `code/collect/dtcc_trades.py` fetches them), and foreign buying by day (NSDL, downloaded by hand), and two copyrighted FRED series, NASDAQNQIN and BAA10Y, which you can download free from FRED.
- **News archive:** daily headlines (117 MB, over GitHub's 100 MB file limit) and event counts (67 MB), and the day's headline sheets. `forecast-agent/code/harvest_gdelt.py` downloads the archive from GDELT.
- **Copies of other people's GitHub files** used to build `scheduled_events.csv`. The built file is here, with source links.

## Running the code

Scripts expect the folder at `/mnt/project-files/gbpinr/`; change that path or link it to `gbpinr/` here. Code that needs a left-out file or column will not run until you supply it. Most scripts use Python with numpy, pandas and scipy; check the imports for the rest.
The `.pkl` files are Python pickles: open them only if you trust the source.

Data belong to their original publishers (Federal Reserve/FRED, BIS, RBI, Bank of England, CFTC, Cboe and others) and keep their terms.
