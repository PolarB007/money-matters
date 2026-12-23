# Reading notes: AI / LLM forecasting papers (for the GBP/INR agent)

"Read: full text" below means: question-targeted pages of the paper's own PDF, not necessarily every page. Page numbers are PDF pages.

## Intraday USD/CAD with news-derived monetary-policy signals (Kodeih, Alnaggar, Cevik, 2026) https://arxiv.org/abs/2609.32773
- Read: full text
- What they did: Hourly USD/CAD, 2024-06-13 to 2026-06-12 (Yahoo), 927 policy news articles. GPT-4o-mini labels each hawkish/dovish/neutral/mixed; Extra Trees, XGBoost, LightGBM; rolling windows, 1-24h ahead.
- Compared against: no-change random walk and 3-point moving average (levels); majority-class and persistence (direction); rolling out-of-sample 85/15.
- Result: The random walk beats every ML model on levels at every horizon: NRMSE 1h 0.00549 (ML) vs 0.00065 (RW); 24h 0.00742 vs 0.00289 (Table II, p6). Direction accuracy 66.08 / 65.12 / 66.55 / 63.22% at 1/3/8/24h vs majority class 63.05 / 61.54 / 57.80 / 51.14 (Table IV, p7). Nominal 90% intervals cover only 53.72-63.23% before calibration (Table III, p6). Most useful single feature is "was there policy news this hour" (removing it lowers R2 by about 1.2 points, p8); raw article counts are redundant or harmful.
- Memory problem: GPT-4o-mini only labels article stance; the paper does not discuss whether it knew later outcomes (not found).
- Weak points: authors admit one pair, path-dependent ablation, no trading costs, no Diebold-Mariano or Clark-West test. Visible: weekend gaps are forward-filled, which creates flat hours; headline R2 of 0.84-0.92 is on price levels and means little next to the random walk.
- Use for us: feed "a central-bank item arrived / how many non-neutral ones lately" as features, not just a tone score. Never report level R2; always put the random walk beside it, and calibrate intervals separately.

## EUR/USD with LLMs and deep learning, "IUS" (Ding et al., 2024/2025) https://arxiv.org/abs/2408.13214
- Read: full text
- What they did: News from investing.com and forexempire.com (2016-2024), ChatGPT-4.0 filtering and scoring, fine-tuned RoBERTa features plus market data, Optuna-tuned Bi-LSTM for next-day close. Price model: 315 training days, 155 test days (April 2022 - January 2024).
- Compared against: Bi-LSTM, LSTM, GRU, random forest, XGBoost, GARCH, ARIMA. No random walk in the results table. Test period is after the training split.
- Result: MAE 0.003746 / RMSE 0.004982 vs GARCH 0.004282 / 0.005695 and ARIMA 0.004456 / 0.005718 (Table 4, p18). Plain ARIMA and GARCH beat every other deep and ML baseline. Text features alone are far worse: MAE 0.025406 vs 0.004270 for market features alone (Table 6, p20). Paper says it beats the best baseline by 10.69% MAE; Table 4 numbers against GARCH do not give that figure.
- Memory problem: ChatGPT-4.0 scored and labelled old news whose outcomes it may have seen; the text does not deal with it (only says train and test data are kept apart).
- Weak points: no random walk, no significance test. Table 7 (p21) shows one text-feature subset (MAE 0.003495) beating the proposed full set, and these choices were compared on the test period. Short test set.
- Use for us: do not trust a gain from news features unless it beats a random walk and survives a test set that was never used to choose features.

## What events matter for exchange rate volatility? (Martins and Lopes, 2024) https://arxiv.org/abs/2411.16244
- Read: full text
- What they did: 5-minute AUD returns 2017-2023; 117 US and Australian releases from Bloomberg's calendar; stochastic volatility model with time-of-day effects and spike-and-slab selection of events. Fit to 29 June 2022, rest out of sample. No LLM.
- Compared against: same model without events, plain SV, AR(1) on realised vol, HAR, GARCH, GJR-GARCH; out of sample.
- Result: Only 9 of the events have over 95% inclusion probability: FOMC rate decision, FOMC minutes, US payrolls, US CPI, US retail sales, RBA rate, AU employment, AU GDP, AU retail sales (p7). FOMC decision multiplies volatility about 5 times in the first 5 minutes (Figure 2, p8). Horse-race weight on their model 0.95-1.00 against each rival, Diebold-Mariano p = 0.00 (Table 1, p13). Portfolio Sharpe 0.81 vs 0.69 without events and 0.57 GARCH (Table 2, p14).
- Memory problem: not applicable.
- Weak points: two currencies-worth of countries only; 30-minute window only, nothing about weeks or months; uses that an event happened, not how surprising it was; no forecast MSE values are printed in the text read.
- Use for us: scheduled events are known in advance, so give the agent an event calendar with a short list of high-impact types (rate decisions, CPI, jobs, GDP, retail sales) and let the data prune the rest.

## Post-ECB conference volatility with LLM agents (Collodel, 2026) https://arxiv.org/abs/2508.13635
- Read: full text
- What they did: 293 ECB press conferences 1998-2026; Gemini 2.5 Flash plays 30 different traders reading each transcript, 10 runs each; the spread of their rate forecasts is the volatility signal (3m, 2y, 10y OIS).
- Compared against: readability, length, hedge words, uncertainty-word and hawk-dove counts; pre-meeting volatility. True out of sample only for conferences from January 2025 (after model cutoff).
- Result: Spearman correlation about 0.5 (0.53 at 2y) with next-day OIS range; text benchmarks 0.1-0.2 (p32). Out of sample 0.43 over 30 tenor-date points (p25). Regression R2: pre-meeting volatility alone 0.248, adding LLM spread 0.379 (Table 3, p30). Showing the model the last three meetings' volatility cuts pooled MAE from 0.045 to 0.033 (Table 2, p20); it fixes the level, not the ranking.
- Memory problem: yes for 1998-2024; told the model to use only information up to the date, one conference per call, search tools off, and a post-cutoff test.
- Weak points: only ten post-cutoff conferences (author admits); in-sample correlations may include memory; regression table is in-sample; missed the March 2026 war-driven jump because it reads only the transcript.
- Use for us: use disagreement across many differently-framed LLM calls as an uncertainty input, and anchor its size by showing recent realised volatility.

## Do LLMs chase trends? Look-ahead-free daily Nasdaq-100 forecasts (Liu, 2026) https://arxiv.org/abs/2612.04972
- Read: full text
- What they did: Five budget LLMs, all released before 2 Sep 2025, forecast NDX 1, 5 and 21 days ahead with 80% intervals every day to 23 Nov 2026 (32,527 forecasts). Price windows of 5/20/60 days; masked, named, and named plus time-gated news search.
- Compared against: no-change forecast, zero-centred volatility interval, buy-and-hold; all dates after model release.
- Result: 80% intervals cover 67%, 60%, 57% at 1/5/21 days. None of 135 cells beats a zero-centred volatility interval; 110 are significantly worse (p2). Out-of-sample R2 vs no-change is negative in 43 of 45 one-day cells and in every longer-horizon cell; direction at chance. Models extrapolate the latest move: positive loading in 41 of 45 cells, realised coefficient -0.083 (Table 2, p9). Memory half-life 1.8 trading days.
- Memory problem: solved by design: release-date gate, point-in-time prompt and tools, scramble test (randomise all later data, prompt must be byte-identical), leakage probes.
- Weak points: one index over 15 months, about 14 independent monthly outcomes, small models only (authors admit).
- Use for us: do not let an LLM set the centre or width of the range from a price list. Centre on zero change, take width from a volatility model, and use the LLM only for what numbers lack. Copy the scramble test.

## Lookahead bias in LLMs: measurement and mitigation (Engelberg et al., 2026) https://arxiv.org/abs/2612.05165
- Read: full text
- What they did: Survey of two fixes, shown on US stock returns predicted from news: "entity neutering" (strip identifying details from the text) and models trained only on text up to each year (ChronoBERT/ChronoGPT, 1999-2024).
- Compared against: raw text and unrestricted models (e.g. Llama 3.1), January 2008 - July 2023.
- Result: Chronological models give long-short Sharpe about 4.8 to 4.9, similar to Llama 3.1 (p14). At most 12% to 36% of the next-day gain could be lookahead (p11); upper bound rises from 27% in low-VIX to 56% in high-VIX periods (p17). Recall is far worse for aggregates: for the S&P 500, correlation of recalled and true returns is 0.76 daily and about 1.00 monthly (p19, citing Didisheim et al.). Instruction-tuned chronological model keeps at least 54% to 62% of predictability (p14).
- Memory problem: this is the subject. Bias is worse for market and macro aggregates, long horizons, recent or dramatic periods, and large models (p22).
- Weak points: authors say the "modest bias" finding is for daily single-stock news and may not carry to aggregate or monthly forecasts; the neutering gap also reflects lost information.
- Use for us: GBP/INR at 1-3 months is the worst case (aggregate, long horizon). Any backtest where a modern LLM reads old news proves nothing; score the LLM layer only on dates after its release.

## LLMs don't know what they know: temporal self-knowledge for backtesting (Qian et al., 2026) https://arxiv.org/abs/2611.06808
- Read: full text
- What they did: FinDendro, 2,226 dated US facts 1999-2026 (macro series including three dollar exchange rates, stock prices, Fed decisions) as multiple choice; GPT-5, DeepSeek-V3.2, GPT-4o, Llama-3.3-70B, Qwen, and small point-in-time models.
- Compared against: chance about 0.27, with controls for persistence; accuracy before vs after each model's measured knowledge boundary.
- Result: GPT-5 answers 76% correctly but claims to know 38%; answers 61% of those it says it does not know (p1, Table 4 p7). Telling it "answer as of a past date" cuts claims 0.39 to 0.01 while accuracy stays 0.76 to 0.75. Inside its window GPT-5 labels 99% of answers "prediction" at 0.82 accuracy, vs 0.39 after (Table 7, p11). Llama-3.3-70B's knowledge ends 2021Q2 although stated cutoff is December 2023. Point-in-time small models sit near chance on both sides (Table 8).
- Memory problem: the subject. Vendor cutoff, self-report and date instructions all fail to certify a clean test.
- Weak points: US only, multiple choice, one response per prompt; small point-in-time models too weak to be a control (authors admit).
- Use for us: never accept "I did not know that yet". Before scoring the LLM on any past window, probe it with dated GBP/INR, Bank of England and RBI facts and use only dates after it drops to chance.

## Fake date tests (Eliseev and Seleznev, Bank of Russia, 2026) https://arxiv.org/abs/2601.07992
- Read: full text
- What they did: Kimi-K2, Qwen3, DeepSeek-V3.1 forecast US Fed rate, CPI and GDP one year ahead, quarterly May 2005 - February 2025, 100 samples each; same numbers shown once with the true date and once with a 2030 date, with a strict "use nothing after this cutoff" order.
- Compared against: the two forecast distributions against each other (Kolmogorov-Smirnov permutation test).
- Result: all three models fail for all variables; largest p-value 0.008 with 10,000 permutations, rejected after Bonferroni (p19). Gaps are biggest around 2007-09 and 2020.
- Memory problem: the subject; strong prompt wording did not stop it.
- Weak points: authors admit passing would not prove a clean model; some date sensitivity is unrelated to memory (seasonality); three non-reasoning models.
- Use for us: run this cheap swap test on our own prompt; if real-date and fake-date probabilities differ, the historical score is contaminated.

## LLM trading agents earn beta, not alpha (Wang, 2026) https://arxiv.org/abs/2611.19530
- Read: full text
- What they did: Six models, 91 runs, 56 large US stocks, weekly decisions over 2020 crash, 2022 bear, 2026 rally; headlines shown only after publication minute; look-ahead replay check; four-factor regression.
- Compared against: SPY, equal weight, trend rule, random same-sector picks; some periods after training cutoff.
- Result: no run had a significant alpha; market and style exposure explains a median 78% of return; decision percentile 54 vs 50 for no skill (p1-2). News score rank correlation with next 5 days 0.004. Two seeds of one model end 5.2 points apart vs 8.7 between best and worst model. A headline rule earns 32.0 bp per trade when joined by calendar date and -6.7 bp when joined by publication time (p2). One cash rule in the prompt cut invested share by 30.3 points (p18).
- Memory problem: blind (masked) and named runs; GPT-5.6 Luna recalled 2022 moves with rank correlation 0.69 before cutoff, 0.25 after (p2-3).
- Weak points: one prompt, few seeds for some models, today's large caps (survivorship), ablations small (authors admit). Equities, not FX.
- Use for us: stamp every news item with publication time and use it only after that minute; run several samples; let code, not the LLM, hold the rules.

## FinForesight: backtesting deep-research systems (Liu et al., 2026) https://arxiv.org/abs/2611.01621
- Read: full text
- What they did: 1,119 questions on China, US, Hong Kong stocks (valuation, ranking, event direction, fundamentals), 8 models in 5 agent harnesses; compares pre-cutoff, post-cutoff and live periods, with date-filtered retrieval plus an LLM leak filter.
- Compared against: each period against the others; valuation scored against the cutoff price.
- Result: pre-training-era scores exceed post-cutoff by +0.0599 to +0.1108 on US event and fundamentals tasks; post-cutoff vs live gap only 0.0043 to 0.0267 once filtered (Table 4, p8). Return ranking scores sit at 0.44-0.50 (Table 1, p6). Rewording the prompt materially changes 16.83-23.67% of predictions, numeric tweaks 7.00-9.17% (p8). Finance-specific harness is not consistently better.
- Memory problem: cutoff-aware periods, point-in-time retrieval, second-model leak filter.
- Weak points: point-in-time web reconstruction is approximate (authors admit); live match shown only for a small one-week US test.
- Use for us: a filtered post-cutoff replay is a fair stand-in for live testing; average several wordings of each question.

## Reading the news without hindsight: NoLBERT topics and stock returns (Foley et al., 2026) https://arxiv.org/abs/2610.22745
- Read: full text
- What they did: 1.26 million articles 2012-2024, 1,000 largest US stocks; topic readers including an encoder pretrained only on 1976-1995 text; eight forecasters; fit 2013-2019, choose on 2020-2021, test 2022-2024.
- Compared against: price-only ensemble; LDA, MiniLM, FinBERT readers.
- Result: the single setup with the best validation score lost money at every frequency. Equal-weight mix of all readers and models with a 63-day attention window: monthly net Sharpe 1.12 (buffered 1.19) vs price-only 0.66 (0.53) (Table 3, p15), not significantly better than price-only. Same mix with 5-day window: 0.39. No single experiment survives false-discovery correction.
- Memory problem: old-text encoder, everything fitted before the test; some comparison readers were trained on later text.
- Weak points: 36 test months, only a true Sharpe about 1.7 or more would be detected reliably; hundreds of experiments; mixes formed after main runs (authors admit).
- Use for us: measure news "surprise" against the past quarter, not the past week; average many simple models instead of picking the validation winner.

## Thinking fast, trading late (Dehkordi et al., 2026) https://arxiv.org/abs/2611.03985
- Read: full text
- What they did: Models that return probabilities (one fine-tuned open model, three commercial) read masked news on S&P 500 stocks; validation July-December 2025, sealed test January-July 2026, plan frozen by hash, one unblinding.
- Compared against: price-only, vendor sentiment, simple text baselines, 100 random-signal portfolios; deflated Sharpe over 545 trials.
- Result: news readings match the overnight move (IC 0.074-0.077) but not the move after the open (about zero) (p3). Fine-tuned model IC 0.065 (t 3.6) in validation, 0.020 (t 1.7) on test. No strategy survives costs; largest deflated-Sharpe probability 0.024 (p19-20). Same-day news explains 0.25-0.82% of a stock's daily variance; stated probabilities are overconfident. 75 post-hoc conditions: 8 passed validation, 5 changed sign on test.
- Memory problem: names masked, but commercial models still identify the company in 62-74% of cases vs 28% baseline.
- Weak points: large caps only, seven-month test, one seed; commercial models released after the sample, so contamination cannot be ruled out (authors admit).
- Use for us: by the time we read a headline it is mostly priced; aim at the size of the coming move and at scheduled events, and freeze the test plan before looking.

## Regime-aware volatility forecasting via in-context learning (Asaad et al., 2026) https://arxiv.org/abs/2603.10299
- Read: full text
- What they did: gpt-4o-mini predicts next-day realised variance (squared return) from 7 days of history plus 5 worked examples chosen to match the current calm/turbulent regime; S&P 500, NASDAQ, EUR/USD; 70/30 split.
- Compared against: rolling mean, HAR, GARCH, GJR-GARCH; test split in time.
- Result: EUR/USD MAE / RMSE (x1e-4) 0.19 / 0.45 vs HAR 0.20 / 0.50 and GARCH 0.26 / 0.47; turbulent-day MAE 0.31 vs GARCH 0.52; calm-day MAE 0.17 vs HAR 0.07 (Table 1, p8). The "27% better" headline is S&P turbulent days only. Plain one-shot LLM is worst (0.37 / 0.63).
- Memory problem: not addressed; test dates and model cutoff are not stated in the text read.
- Weak points: no significance test; no QLIKE; turbulent days are defined by the realised outcome; likely memory exposure.
- Use for us: a bare LLM asked for a volatility number is worse than HAR/GARCH; showing it similar-regime past cases helps, but verify on post-cutoff dates against GARCH.

## Does training on future data pay? (Chen et al., 2026) https://arxiv.org/abs/2609.20554
- Read: full text
- What they did: Five time-series foundation models (Chronos, TimesFM) with a separately trained version per year-end cutoff; monthly excess returns of 14 equity markets, horizons 1-12 months.
- Compared against: same model trained only up to the forecast date; expanding historical average.
- Result: models trained on later data had HIGHER squared error in 18 of 20 US model-horizon cases; median certainty-equivalent return -1.77 points (US) and -2.14 (international) (p2). Point-in-time Chronos Tiny beats the historical average, out-of-sample R2 3.45% at 1 month (Table IA.2.1). Global training data gives mixed results.
- Memory problem: controlled by design (dated model versions).
- Weak points: equity indices only; effect depends on training data; authors stress exposure is still a violation even when it does not help.
- Use for us: for numeric models a time leak need not flatter results, so check both ways; a time-series foundation model is not automatically better than the historical average on monthly data.

## Approaching human-level forecasting with language models (Halawi et al., 2024) https://arxiv.org/abs/2402.18563
- Read: full text
- What they did: GPT-4 with news search, relevance filter, summaries, scratchpad prompts and a fine-tuned copy; 6 forecasts combined by trimmed mean. 914 test questions from five forecasting platforms, opened after 1 June 2023 (after model cutoff).
- Compared against: the human crowd and 0.5 (Brier 0.25); post-cutoff.
- Result: system Brier 0.179 vs crowd 0.149; average of system and crowd 0.146 (Table 3, p9). Bare models: best 0.208. When the crowd is unsure (0.3-0.7): 0.238 vs 0.240. With all three selection rules: 0.240 vs 0.247. Ensembling on validation: trimmed mean 0.1649, median 0.1651, mean 0.1656, single 0.1676 (Table 14, p31).
- Memory problem: test questions after cutoff; news search restricted by date.
- Weak points: hedges and rarely gives low probabilities; recalibration did not help; yes/no questions, mostly not finance; standard errors assume independence (authors).
- Use for us: the value is in retrieval and structured reasoning; combine several calls, and blend with a market or statistical prior instead of replacing it.

## ForecastBench (Karger et al., 2024, v5 2025) https://arxiv.org/abs/2409.19839
- Read: full text
- What they did: Standing benchmark of questions about the future only; dataset questions (FRED, Yahoo Finance, ACLED etc., horizons 7 days to 10 years) and prediction-market questions; superforecasters, public and many LLMs.
- Compared against: humans; impossible to leak because nothing had resolved.
- Result: overall Brier, human set: superforecasters 0.096, public 0.121, best LLM (Claude 3.5 Sonnet) 0.122, p<0.001 vs superforecasters (Table 18, p32). Dataset (time-series) questions: 0.118 / 0.153 / 0.138. Models given current values ("freeze values") rank at the top; adding news did not improve Claude 3.5 (0.122 to 0.127). Combination (joint-event) questions are much harder for LLMs: 0.130 vs 0.076.
- Memory problem: solved by design.
- Weak points: first round only, 200 human questions, 2024 models; newer models are not covered by this text.
- Use for us: give the model current values and base rates; be careful with joint scenarios ("A and B"), and log forecasts before outcomes exist.

## Programming Prescience: humans building forecasting bots (Dhawka, Wilson, Head, 2026) https://arxiv.org/abs/2611.12834
- Read: full text (question-targeted pages; the main findings pages only in part)
- What they did: interviews with 15 prize-winning builders of bots in an AI forecasting tournament (Fall 2025 and Spring 2026); binary, numeric and multiple-choice questions.
- Compared against: nothing; a qualitative study, not a performance test.
- Result: builders often added complexity that did not pay off and tested opportunistically and piecemeal (abstract). Backtests are "notoriously leaky": time-archived search copies had been edited and leaked (p7). One builder: evaluation needs at least 30-50, maybe 80-100+ questions, and about $1 per question (p7).
- Memory problem: raised by participants (leakage through search and archived pages).
- Weak points: 15 people; no scores linking design choices to accuracy in the text read.
- Use for us: keep the agent simple, add a part only if it improves a fixed test set of 80-100+ questions; judge on forward forecasts, not replayed search.

## Aggregating weaker LLMs for better forecasts (Peng et al., 2026) https://arxiv.org/abs/2609.33257
- Read: full text
- What they did: ForecastBench forecasts from 313 model configurations, rounds July 2024 to June 2026; combine 2-5 weaker models by fixed rules (mean, median, log-odds mean) or weights fitted on training data; 16 comparison groups, 1,121 weaker pairs.
- Compared against: the best single model in each group (chosen on test Brier score).
- Result: fitted linear pooling finds a weaker pair that matches or beats the best single model in 11 of 16 groups and is within 5% in all 16 (abstract). Stricter coverage, 9 groups: fitted linear 8/9, simple mean 4/9, log-odds mean 3/9 (Table 5, p26). More models do not consistently help. Example Finance group: Brier 0.210 best single vs 0.195 pair (Table 17, p40).
- Memory problem: ForecastBench questions were unresolved when forecast.
- Weak points: the pairs reported are picked using test scores (retrospective, authors), so real gains will be smaller; binary questions.
- Use for us: average two or three different models; once we have resolved forecasts, fit simple non-negative weights; do not expect gains from piling on models.

## LiveMacroEval: LLM nowcasts in real time (Zhao et al., 2026) https://arxiv.org/abs/2608.30110
- Read: full text
- What they did: GPT-5, Claude Sonnet 4.5 and two Qwen3 agents with web search nowcast 16 US indicators hourly before release; target months Nov 2025 to Mar 2026.
- Compared against: Bloomberg professional consensus, Federal Reserve regional nowcasts, auto-ARIMA; live.
- Result: GPT-5 ties the consensus (LiveMacro Score +0.004, not distinguishable, p6, Fig. 2); other agents slightly below consensus and above ARIMA, except Qwen3-80B which matches ARIMA. Accuracy varies widely by indicator.
- Memory problem: solved by design (before release).
- Weak points: few release events (authors); US only; custom scores.
- Use for us: the agent can use consensus numbers as its baseline for UK, US and India releases; do not expect it to beat consensus on the surprise.

## Statistical scenario analysis (Cai, Haugh, Li, 2026) https://arxiv.org/abs/2609.37273
- Read: full text
- What they did: give a prediction interval, not a point, for portfolio gain under each stress scenario; two methods (online conformal adjustment, ACSA; similarity-weighted history, KSA); S&P 500 option portfolios.
- Compared against: standard scenario tables and unconditional historical quantiles. Test is on SIMULATED data from a factor model calibrated to real data.
- Result: 90% target, skew portfolio: ACSA 89.8-89.9% coverage, KSA 90.0% with full state, width 28.0 vs 53.4 for the historical-residual baseline and 163.4 for raw historical quantiles; true-model width 27.2 (Table 5, p35). Standard point-scenario tables can badly understate risk.
- Memory problem: not an LLM paper.
- Weak points: simulated, one-day horizon, no FX; authors say kernel matching gets hard with many state variables; ACSA guarantees only average coverage, not coverage inside each scenario.
- Use for us: each GBP/INR scenario should carry a range, and the range width should be adjusted online from realised hits and misses (conformal); report coverage separately for turbulent periods.

## What the evidence supports
- Helps: an event calendar and volatility models. Size of moves around scheduled events is predictable in a way direction is not (AUD events 2411.16244: FOMC about 5x volatility in the first 5 minutes; only 9 events pass 95% inclusion).
- Helps: HAR/GARCH-type engines for volatility; a bare LLM number is worse (regime-aware 2603.10299: EUR/USD MAE 0.37 one-shot LLM vs 0.20 HAR).
- Helps: averaging runs or models (Halawi: trimmed mean 0.1649 vs single 0.1676; Aggregating weaker LLMs: 11 of 16 groups), and blending with a market or statistical prior (Halawi: blend 0.146 vs crowd 0.149).
- Helps: current values and base rates in the prompt (ForecastBench); retrieval plus structured reasoning (Halawi).
- Helps: LLM disagreement or text signals may add to uncertainty estimates (ECB 2508.13635: R2 0.248 to 0.379), not yet shown for FX.
- Helps: online interval recalibration from realised hits (statistical scenario analysis, simulated data only).
- Fails: beating the random walk on the level or direction of an exchange rate (USD/CAD 2609.32773).
- Fails: trusting raw intervals; they are usually too narrow (USD/CAD 90% intervals cover 54-63%; Nasdaq LLM 80% intervals cover 57-67%).
- Fails: trusting LLM backtests on dates inside training, or telling the model to pretend it is an earlier date (FinDendro 2611.06808: 0.82 vs 0.39; Fake date 2601.07992).
- Fails or fragile: LLM trading signals and the best validation pick (Agents 2611.19530; Thinking fast 2611.03985: IC 0.065 to 0.020).
- Untested in what was read: LLM big-move probabilities or scenarios for GBP/INR or any emerging-market pair at 1 week, 1 month and 3 months, evaluated live; whether news improves FX volatility or tail probabilities over calendar plus GARCH/HAR.
- So: score forward-only against simple baselines (historical frequency, GARCH/HAR) with Brier score and coverage, and add an LLM part only if it beats them.
