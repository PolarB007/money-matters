# Next-day test: design and rules (written 23 Dec 2026, 02:48 UTC, before any score was looked at)

## Question (the project owner, 23 Dec 2026)
An agent stands on day X, sees everything known by then, and says how GBP/INR will move by day X+1. It earns points for being close and loses points for being wrong. Does it learn anything that holds on years it never saw?

## The day
- Rate: Federal Reserve H.10, noon New York, 2001 to 18 Dec 2026. Misprints removed as before. Move = 100 x log change to the next quoted day
- **Known on day X = noon New York on day X.** H.10 rates up to day X. Everything that closes later (US shares, VIX, gold, yields, gilts, oil) only up to day X-1. News counts up to the end of day X-1. Monthly and weekly figures with their publication lags (the 68-column weekly record), from the trading day after each Wednesday. Scheduled events: only dates already announced
- Moves are divided by the pair's recent usual daily size before training, so calm and wild years count alike

## Points (the reward)
points = |actual move| - |actual move - predicted move|
Positive = closer than saying "no change". Negative = further away. "No change" scores exactly 0. Shown in hundredths of a per cent per day.
Second answer each day: how big the move will be, up or down. Scored by how close the size is, against (a) always the usual size and (b) a simple rule from the last month's moves.

## Methods
0. No change; simple rules: past average drift, same direction as today, opposite of today, follow the last month
1. Linear (ridge): about 200 inputs, penalty chosen inside the training years
2. Boosted trees (LightGBM), same inputs
3. LSTM: a neural net that reads the last 30 days in order, plus slow-moving figures. Also predicts the pound and the rupee legs, which gives it more to learn from
4. Transformer trained on 48 currency pairs together (20 times more examples), prices and world markets only
5. **Reward agent (the project owner's idea):** same network body as 3, but it learns only from points. It picks one of a set of possible moves; its choices are strengthened or weakened by the points each would have earned. It keeps learning day by day through the test years
6. **Profit agent:** same body, holds a position between -1 and +1 in the pound against the rupee, and is rewarded with daily profit after cost. This is the one case where reinforcement learning differs from ordinary forecasting, because today's position changes tomorrow's cost
7. Headline words: a text model built each year only from earlier headlines (from Apr 2013), so it cannot remember the future
8. Blend: plain average of 1 to 5
No LLM reading of past news: the earlier test showed that the model remembers the outcomes

## Test
- Refit at the start of each year on earlier days only
- Choosing: 2012 to 2019 (headline words 2016 to 2019). A few settings per method, all listed in results/choosing.csv. Final check, run once with settings frozen: 2020 to 18 Dec 2026
- Uncertainty: block bootstrap, blocks of 20 trading days. Because eight methods are tried, the best one is also judged against the luck of the best of eight (max-statistic bootstrap)
- **A real edge needs all of these on 2020 to 2026:** (1) points above 0 with the 95% range above 0 after allowing for eight tries; (2) direction right more than half the time, same standard; (3) same sign in 2012 to 2019; (4) it survives on the second price source (Twelve Data closes, which come after noon New York, so a stale noon quote cannot help); (5) profit after a cost of 0.03% per change of position (an assumed professional cost; the earlier study used 0.10%)
- Size is judged the same way on points only

## Checks on the test itself
- Planted pattern: a made-up link between known inputs and the next day's rupee move is added to the record (one straight-line, one that needs the order of days), at strengths that a perfect forecaster would turn into about 53%, 55% and 58% right. The whole pipeline is rerun. It should find the strong one and miss nothing large
- No pattern: the same with the next-day moves shuffled in blocks. It should find nothing
- Timing trap: the linear and tree models get same-day closes that were not yet known at noon. Any gain shows how a careless test invents an edge

## Limits known in advance
- 2020 to 2026 was used by earlier studies of weekly and longer moves in this project, not for next-day direction. It is unseen by these models, not by the project
- Daily data only. Moves within minutes of news are out of reach

## Amendment 1 (23 Dec 2026, 03:28 UTC), after the 2012 to 2019 scores, before any 2020 to 2026 score
- Settings frozen by the rule "most points a day in 2012 to 2019": linear without the 68 slow figures, small trees, LSTM with light shrinkage, reward agent with more exploring and learning every day, headline words with rarer words kept. For the profit agent, the version trained without a cost lost least after cost. All in results/choosing.csv
- The transformer had one setting only, because it is slow to train: last 20 days, 1,000 steps, 3 networks
- **A hint worth testing:** in 2012 to 2019 the linear model was right on 52.9% of days (50.7 to 55.1) and the reward agent on 52.6% (50.4 to 54.7), about 0.1 to 0.2 points a day. These are the best of several settings on the years used to choose them, so they flatter. On the second price source they were right 51.7% and 51.6%. The final check decides
- Headline words did worse than "no change"
- The planted-pattern runs use the linear, tree, LSTM and reward methods on 2020 to 2026, the same length as the final check, so they show what the final check could and could not have found. The transformer and profit agent are left out to save time
- Date check: Twelve Data's pound-dollar column is a day late from late 2010 to mid 2025. It is not used here. The pound-rupee column used as the second source is dated correctly and closes after noon New York

## Final results (added 04:11 UTC, 23 December 2026, after the single run on 2020–2026)

Rules and settings above were not changed after these scores were seen. 1,741 trading days, January 2020 to 18 December 2026. A point is 0.01% of the rate; "no change" scores 0.

| Method | Points a day (95% range) | Direction right, % of days |
|---|---|---|
| Linear | −0.01 (−0.17 to 0.15) | 49.4 |
| Trees | 0.01 (−0.11 to 0.12) | 51.6 |
| LSTM | −0.04 (−0.20 to 0.11) | 50.2 |
| Transformer | −0.01 (−0.08 to 0.06) | 48.9 |
| Reward agent | 0.01 (−0.08 to 0.09) | 51.5 (49.1 to 53.8) |
| Headline words | 0.03 (−0.03 to 0.09) | 51.6 |
| Average of the first five | 0.02 (−0.07 to 0.11) | 49.8 |

- **Direction: no edge.** If no method had skill, the best would look this good 57% of the time on points and 49% on direction. No method made money after the assumed 0.03% cost.
- **Size: small gain.** The LSTM was 1.3% closer than a rule using the last month's moves (0.6% to 2.0%). It also beat that rule on the second price source.
- **Planted patterns.** Linear, trees and LSTM found 6 of 6 at 58%, 2 of 6 at 55% and 0 of 6 at 53%. The reward agent found 1 of 2, 0 of 2 and 0 of 2. With nothing planted, 0 of 16 false alarms. A real pattern worth about 55% or less could be missed.
- **False edge from bad timing.** Letting in prices from a few hours after noon made the trees look right on 58.6% of days. On the second price source the same calls were right on 49.3%.
- **Decision:** stop here, as the brief asked. No daily direction agent is kept.
