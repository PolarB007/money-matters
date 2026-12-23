# Notes: exchange rate, news and volatility papers

"full text (selected pages)" means the PDF was open and read through a tool that returns the pages most relevant to set questions, not every page. Reference checks are listed near the end.

## Virtue or mirage? Complexity in exchange rate prediction (Kilic, 2025/2026, FEDS 2025-089r1) https://www.federalreserve.gov/econres/feds/files/2025089r1pap.pdf
- Read: full text (selected pages)
- What they did: 8 USD pairs incl. GBP, monthly, one month ahead. OLS vs ridge on 12,000 random Fourier features (z=1,000), monetary (4) and Taylor-rule (7) predictors, rolling windows of 12, 60, 120 months. Start and end years: not found in pages read.
- Compared against: driftless random walk (and drifting random walk as a check). Out of sample; Clark-West and Diebold-Mariano tests.
- Result: Table 1 (Taylor-rule), ridge-RFF out-of-sample R2 vs random walk at 60 months: AUD 0.011, CHF 0.007, JPY 0.015, GBP -0.007. At 12 months all negative (-0.016 to -0.077); GBP -0.042. At 120 months GBP -0.002. OLS R2 at 12 months from -4.49 (GBP) to -28.66 (JPY). Equal-weighted Sharpe "approaching 0.40" only without intercept at the longest window; with an intercept the mid and long window returns become insignificant (text, p.5).
- Memory problem: not an LLM paper.
- Weak points: gains sit in 3 currencies; mean R2 across currencies negative at every window; result depends on using unstandardised features. No volatility or tail results.
- Use for us: do not try to forecast GBP direction from macro fundamentals, however big the model. Shrink hard toward "no change".

## Exchange rate prediction with machine learning and a smart carry trade portfolio (Filippou, Rapach, Taylor, Zhou, 2021 draft) https://www.wu.ac.at/fileadmin/wu/d/ri/isk/VSFX_2021/Papers/Rapach_SmartCarry_07-02-2021.pdf
- Read: full text (selected pages; July 2021 author draft, the CEPR DP15305 link would not load)
- What they did: monthly USD rates, 14 countries, 70 predictors (10 country traits, 6 global variables incl. FX volatility, policy uncertainty, geopolitical risk, and interactions). Elastic net, deep net, their average. Out of sample 1995:01-2020:09, re-fit monthly.
- Compared against: no-change forecast. Out of sample.
- Result: Table 2 ensemble R2_OS: UK 3.12 (%), all countries 1.88; plain OLS UK -12.08, all -9.21. Table 3: smart carry Sharpe 0.90-0.94 vs 0.66 basic; after 2008:09, 0.62-0.74 vs 0.15. Table 4 with full bid-ask cost: 0.55-0.56 vs 0.26. Inflation and bill-yield gaps matter mainly when interacted with global FX volatility.
- Memory problem: not an LLM paper.
- Weak points: direction result for USD pairs, not GBP/INR; no INR; macro data vintage (real-time or revised) not found in pages read; conflicts with Kilic's weak GBP result under different predictors.
- Use for us: if any direction tilt is ever tried, it needs heavy shrinkage, pooling across currencies and global-volatility interactions. Global FX volatility is a key state variable.

## Exchange rate predictability (Rossi, 2013, JEL) https://econ-papers.upf.edu/papers/1369.pdf
- Read: full text (selected pages; February 2013 working version)
- What they did: review of the literature plus own out-of-sample re-test of many predictors, models and tests at monthly and quarterly frequency.
- Compared against: random walk without drift. Out of sample.
- Result: predictability "depends" on predictor, horizon, sample, model and test. Best: Taylor-rule and net foreign asset predictors, linear models, few parameters. PPP and monetary models fail below 2-3 years. Predictability is "occasional and short-lived" (Section 7 and conclusions). The driftless random walk is the toughest benchmark.
- Memory problem: not an LLM paper.
- Weak points: about the level/return, not volatility or tail risk; data end before 2013.
- Use for us: benchmark every claim against "no change", test on several windows, and expect any edge to come and go.

## Attention to the tail(s): global financial conditions and exchange rate risks (Eguren-Martin, Sokol, 2020, ECB WP 2387) https://ecb.europa.eu/pub/pdf/scpwps/ecb.wp2387~d5e26ab7b6.en.pdf
- Read: full text (selected pages)
- What they did: quantile regressions of monthly effective exchange rate changes on a global financial conditions index (common part of 43 countries' indices), 61 currencies incl. INR and GBP, April 1995 to June 2018.
- Compared against: a constant-only quantile (in-sample fit, R1). Out-of-sample test: not found in pages read.
- Result: Table 2, UK R1 at the 5% quantile 7.9, at 25% 2.2, at 50% 0.7, at 95% 0.2 (ordinary R2 2.2). Australia 5% quantile 16.5. Tight global conditions fatten depreciation tails for high-rate, current-account-deficit, low-reserve, weak net-foreign-asset currencies.
- Memory problem: not an LLM paper.
- Weak points: in-sample; 68% bands in figures; uses effective rates, not pairs; monthly averages.
- Use for us: global financial conditions (or VIX as a stand-in) should move the tails, separately for each side. For GBP the extra risk is on the sterling-down side. GBP/INR tails need both legs: India fits the "risky" traits more than the UK on rates (our inference, not the paper's).

## Does unusual news forecast market stress? (Glasserman, Mamaysky, 2016 OFR WP 16-04; JFQA 2019) https://www.financialresearch.gov/working-papers/files/OFRwp-2016-04_Does-Unusual-News-Forecast-Stress.pdf
- Read: full text (selected pages; 2016 working paper)
- What they did: 367,331 Thomson Reuters articles on 50 large financial firms, 1996-2014. "Unusualness" = entropy of 4-word phrases against a past rolling corpus, times sentiment. Targets: company implied/realised volatility and the VIX. Equities, not FX.
- Compared against: article-count model, then lagged implied/realised volatility and negative returns. Mostly in-sample; out-of-sample test: not found.
- Result: unusual-negative-news measure adds 0.22 to average cross-company R2 over the article-count baseline, vs about 0.14 negative sentiment and 0.09 negative entropy (Section 4). After lagged-volatility controls the extra R2 is "much smaller". One s.d. rise: next month implied vol +1.546, realised +2.428 points (Table 9/10 text). Effect on VIX peaks about four months out.
- Memory problem: not an LLM paper (training phrases come only from t-27 to t-4 months).
- Weak points: equities; in-sample; large gain shrinks once past volatility is known.
- Use for us: score news as "how unusual AND how negative", and always show what it adds over past volatility.

## News implied volatility and disaster concerns (Manela, Moreira, 2017, JFE) https://amoreira2.github.io/alan-moreira.github.io/NVIX_published.pdf
- Read: full text (selected pages)
- What they did: support vector regression of the VIX on 1- and 2-word phrases from Wall Street Journal front pages; trained 1996-2009, tested on 1986-1995, then extended back to 1890.
- Compared against: actual VIX (out-of-sample fit); other text measures (policy uncertainty index, word lists) for return prediction.
- Result: out-of-sample R2 about 0.19, RMSE 7.48 points (Table 1), against 91% in sample. One s.d. higher NVIX predicts 3.3 points higher annual excess stock return and 2.5 points higher disaster probability over a year (p.138). Stock-market words drive 51.75% of its variation, war 5.62%, government 2.75% (Table 8).
- Memory problem: not an LLM paper.
- Weak points: it re-creates the current VIX from text, it does not forecast VIX; US stocks only; test period precedes training period.
- Use for us: where an option-implied number exists, use it directly. Text is a stand-in only where none exists, and even then explains about a fifth of the variation.

## What triggers stock market jumps? (Baker, Bloom, Davis, Sammon, 2021, CEP DP1789) https://cep.lse.ac.uk/pubs/download/dp1789.pdf
- Read: full text (selected pages)
- What they did: human coders read next-day newspapers for about 6,200 daily jumps in 16 stock markets (US from 1900, UK from 1930, others from the 1980s), coding cause and clarity. Equities and US bonds, not FX.
- Compared against: regressions with past day, week and month volatility and jump size. In sample.
- Result: forecast volatility over the next two weeks is 2 points lower after a monetary-policy jump than after other jumps (p.2). A two s.d. drop in clarity goes with higher 5-day volatility by 10 (0.625 s.d.), no-controls column (Table 6 text). Non-US jumps traced to US news: 32% from 1980-2020 (conclusion). UK jumps: macro news 25.88%, monetary policy 8.51%, unknown 5.86% (Table 1, UK column as laid out in the extracted text).
- Memory problem: not an LLM paper.
- Weak points: explanations are journalists' after the fact; not forecasting jump timing; equity only.
- Use for us: after a big move, tag cause and clarity. Unclear cause = keep risk high longer; central bank cause = let it decay faster. Watch US news even for a GBP/INR model. (Transfer to FX is untested.)

## How news and its context drive risk and returns around the world (Calomiris, Mamaysky, 2019, JFE) https://business.columbia.edu/sites/default/files-efs/pubfiles/22335/Calomiris%20Mamaysky%20Merged.pdf
- Read: full text (selected pages; author preprint)
- What they did: Thomson Reuters news for 51 stock markets, 1996-2015; topic sentiment, topic frequency and unusualness; panel regressions for 1 and 12 month returns, volatility, drawdowns; rolling 60-month elastic net out of sample from 2003.
- Compared against: model with lagged volatility, returns, value, macro. In and out of sample.
- Result: monthly volatility R2 goes from 0.473 to 0.479 with news in developed markets (Table 9) and 0.374 to 0.376 in emerging (Table 10). Drawdown R2: developed 0.263 to 0.323 (Table 11), emerging 0.0616 to 0.121 (Table 12). Out-of-sample strategy alpha with news vs without: 8.816 vs 6.809 developed, 8.801 vs 3.271 emerging (Table 16; one-sided p 0.041 and 0.001). Out-of-sample volatility forecast score: not found. Currency results: not found (exchange rate is only a control).
- Memory problem: not an LLM paper.
- Weak points: authors say news effects changed after February 2007; equities; drawdown table horizon read from text as 12-month.
- Use for us: news adds almost nothing to next-month volatility once past volatility is in, but more to the chance of a deep fall over longer horizons. Judge news on tail/drawdown calls, not on volatility level.

## Micro effects of macro announcements (Andersen, Bollerslev, Diebold, Vega, 2003, AER) https://www.nber.org/papers/w8959
- Read: abstract only (the PDF would not load; the NBER page gave a summary of the abstract)
- What they did: six years of real-time quotes and survey expectations; USD against DEM, GBP, JPY, CHF, EUR.
- Compared against: not found.
- Result: surprises move rates at once; effect depends on timing; bad news moves more than good. Sizes and R2: not found.
- Memory problem: not an LLM paper.
- Weak points: not readable here; intraday, short sample.
- Use for us: score the surprise (actual minus expected), not the headline number. This is an intraday effect and says nothing about 1-week to 3-month odds.

## Media sentiment and currency reversals (Filippou, Taylor, Wang, 2024, JFQA 59(3):1401-1429) https://cambridge.org/core/services/aop-cambridge-core/content/view/84CEB4F2EEE1521C3C694F547AC35A0B/S0022109023000534a.pdf/media-sentiment-and-currency-reversals.pdf
- Read: abstract only (only the article landing page with abstract came through; the CEPR DP16049 copy would not load)
- What they did: 48 exchange rates, 1.2 million FX news articles, 35 years; buy low-sentiment and sell high-sentiment currencies.
- Compared against: other currency premia (per abstract). Out-of-sample: not found.
- Result: "strong positive and statistically significant returns and Sharpe ratios". Numbers: not found.
- Memory problem: not an LLM paper.
- Weak points: direction strategy across many currencies; no volatility result seen.
- Use for us: very positive or negative media tone about a currency may partly reverse, so do not extrapolate it into a direction call.

## The role of implied volatility in forecasting realized volatility and jumps in FX, stock and bond markets (Busch, Christensen, Nielsen, 2009 draft; J. Econometrics 2011) https://repec.econ.au.dk/repec/creates/rp/07/rp07_09.pdf
- Read: full text (selected pages; June 2009 version)
- What they did: monthly realized volatility from high-frequency data, HAR terms plus option implied volatility; FX, S&P 500, T-bonds. Which currency pair and sample years: not found in pages read.
- Compared against: HAR on past realized volatility. In sample and out of sample (24 rolling one-step forecasts).
- Result: Table 1 Panel A (FX): adjusted R2 26.0% for HAR only, 40.7% for implied only, 41.1% for both. Out-of-sample mean absolute error x100: 0.3376 HAR, 0.2938 implied only, 0.3124 both. Splitting out jumps: R2 26.9% but error worsens to 0.3774.
- Memory problem: not an LLM paper.
- Weak points: only 24 out-of-sample months; month horizon only; one FX market; standard options data needed.
- Use for us: if a GBP/INR (or GBP/USD and USD/INR) implied volatility quote can be had, use it first for the 1-month size of move. Adding more past-volatility terms made the FX forecast worse.

## A machine learning approach to volatility forecasting (Christensen, Siggaard, Veliyev, 2021 CREATES; J. Fin. Econometrics 2023) https://repec.econ.au.dk/repec/creates/rp/21/rp21_03.pdf
- Read: full text (selected pages; January 2021 working paper)
- What they did: next-day realized variance for 29 Dow stocks, 2001-2017; HAR vs ridge, lasso, elastic net, trees, neural nets; extra inputs incl. implied vol, VIX, rates, policy uncertainty. Stocks, not FX.
- Compared against: HAR (daily, weekly, monthly past variance). Out of sample.
- Result: MSE relative to HAR (Tables 2-3), 12 inputs: HAR-X 0.979, ridge 0.915, elastic net 0.910, random forest 0.906, neural nets 0.882-0.890. Past variance only: ridge 1.000, elastic net 0.999, random forest 1.020, neural net 0.951-0.972. In logs (Table 6), plain linear HAR-X with 12 inputs is 0.897, close to the best net 0.879.
- Memory problem: not an LLM paper.
- Weak points: one-day horizon only; big liquid stocks; neural nets not re-fit over time.
- Use for us: model log volatility with a linear HAR plus implied volatility first. Heavy ML buys only a little more, and we have far less data than this.

## Score-driven models for realized volatility: the HAR applied to FX (Harvey, Palumbo, 2023; HAR itself is Corsi 2009, not opened) https://iris.unive.it/retrieve/87c5fab6-d811-4030-8040-3e7a52199e8f/Score-driven%20models%20for%20realized%20volatility.pdf
- Read: full text (selected pages; J. Econometrics 237)
- What they did: realized volatility from 5-minute data, EUR/USD, EUR/GBP, GBP/USD, March 2002 to December 2013, plus stock indices; HAR and variants vs a fat-tailed score-driven model.
- Compared against: the HAR family and others. Out of sample 2008-2013 for FX, re-estimated each step on a 6-year window.
- Result: no single winner on point forecasts (Table 7). On tails the fat-tailed model does far better: e.g. GBP/USD 10% coverage test statistic 0.013 for the fat-tailed model vs 42.899 for HAR, 130.542 for HAR in logs (Table 8, smaller is better).
- Memory problem: not an LLM paper.
- Weak points: one-day-ahead only; results given as win counts, not error sizes; free FX data with gaps.
- Use for us: HAR is a sound baseline for the expected size of move, but its normal or log-normal errors get the tail odds wrong. Use fat-tailed (or empirical) errors for "how likely is a big move".

## Brexit tail risk implied by the SABR smile in EURGBP (Piiroinen, Roininen, Simon, 2020) https://arxiv.org/pdf/1912.05773
- Read: full text
- What they did: fit EURGBP option smiles (Refinitiv) around 2019 Brexit dates and read off a tail-risk indicator by expiry.
- Compared against: none. Descriptive, no out-of-sample test.
- Result: indicator typically 0% to 20%; on 10 April 2019, 1.40% at 1 week vs 8.75% at 6 months; after 19 October 2019 below 2% for expiries over two weeks.
- Memory problem: not an LLM paper.
- Weak points: one episode; no check that the indicator predicts anything.
- Use for us: around a dated political deadline, compare option prices across expiries to see which window the market fears. Do not treat the number as a tested probability.

## Event-related exchange-rate forecasts from betting quotes and option prices (Hanke, Poulsen, Weissensteiner, 2018) https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/eventrelated-exchangerate-forecasts-combining-information-from-betting-quotes-and-option-prices/0795AD815AC5A81FA427701F3A0C13FF
- Read: abstract only
- What they did: combine event odds from betting markets with the exchange-rate distribution from options; Brexit vote and 2016 US election.
- Compared against: not found in abstract.
- Result: forecasts were accurate once the outcome was known; numbers not found.
- Memory problem: not an LLM paper.
- Weak points: two events; accuracy claim is conditional on the outcome.
- Use for us: scenarios should be "probability of each outcome x size of move if it happens", with the two estimated separately.

## The price of political uncertainty: theory and evidence from the option market (Kelly, Pastor, Veronesi, 2014 draft; J. Finance 2016) https://bfi.uchicago.edu/wp-content/uploads/BFI-2014-01.pdf
- Read: full text (selected pages; January 2014 working paper)
- What they did: stock-index options in 20 countries (not currencies), mostly 2002-2012; 64 elections and 216 summit observations (271 events); compare options that span an event with neighbouring ones that do not.
- Compared against: neighbouring options, plus placebo tests. No forecast test.
- Result: implied volatility is 1.43 points higher per year (t = 4.43), about 5.1% dearer at-the-money puts; 5% and 10% out-of-the-money puts 9.6% and 16.0% dearer (intro, Table 3). Weak economy about 8% dearer vs about 1% when strong. 2012 Greek election: 6.7 points.
- Memory problem: not an LLM paper.
- Weak points: equities; pricing of risk, not proof the big move happens; India excluded.
- Use for us: a scheduled election or summit should raise the big-move odds for windows that contain it, by a modest base amount, more when the economy is weak and polls are close.

## Disentangling the impact of US monetary policy on Indian financial markets (Gupta, Sebastian, Pratap, Sonna, RBI Bulletin, 2026) https://www.rbi.org.in/Scripts/BS_ViewBulletin.aspx?Id=24590
- Read: report (web page, main results)
- What they did: 116 FOMC announcements 2010-2025; next-Indian-day move in USD/INR and India VIX; news split into monetary vs growth by the joint sign of US 2-year yield and S&P 500.
- Compared against: no forecast benchmark; in-sample event study.
- Result: rupee falls 1.43% per 100bp rise in US 2-year yield (s.e. 0.49, R2 0.06). Monetary news 1.59, growth news 0.56 (not significant). 2010s unconventional phase 4.15; conventional phase 1.00. India VIX: nothing significant.
- Memory problem: not an LLM paper.
- Weak points: low R2; some results depend on the classification threshold; authors' views, not RBI's.
- Use for us: the agent's scenario for a Fed day should key on the US 2-year surprise and whether it is policy or growth news. Expect small typical effects (a 10bp surprise is about 0.14% on USD/INR).

## Exchange rate volatility in emerging market economies (Nath, Rajput, Gopalakrishnan, RBI Bulletin, 2022) https://rbi.org.in/scripts/BS_ViewBulletin.aspx?Id=21209
- Read: report (web page text)
- What they did: descriptive study of rupee volatility since 2007: daily moves, implied and realized volatility, risk reversals, reserve use.
- Compared against: no model or test.
- Result: days beyond 1 standard deviation fell from 398 (2008-12) to 157 (later period). Term implied volatility was above 8% in 2009-2013 and not above 7% from 2016 to the article date. Reserve drawdown about $70bn (global crisis), $17bn (Covid), $56bn (to 29 July 2022).
- Memory problem: not an LLM paper.
- Weak points: staff views; descriptive only; charts not readable in text.
- Use for us: rupee volatility has regimes tied to RBI behaviour. Estimate odds from recent regime data, not a flat 2006-onward average, and track reserve changes as an input.

## Exchange rate and central bank intervention in India (Dua and co-author, 2017) https://consensus.app/papers/details/w:790801fe-8d93-4154-a406-ad0757424a07/
- Read: abstract only
- What they did: monthly data August 1996 to October 2016; simultaneous equations (GMM-IV) for rupee returns, volatility and RBI intervention.
- Compared against: not found; no forecast test described.
- Result: RBI intervention significantly lowers volatility; capital-flow volatility raises it; numbers not found.
- Memory problem: not an LLM paper.
- Weak points: in-sample; monthly; size of effect unknown to us.
- Use for us: include RBI intervention or reserve change and capital-flow swings as inputs for rupee risk.

## Factor-based quantile forecasting with textual data (Wei and co-authors, J. Applied Econometrics, 2026) https://consensus.app/papers/details/w:a251d1a1-57fc-41c7-87db-a6c8fa0e41e6/
- Read: abstract only
- What they did: attention inside a quantile factor model so text signals differ by quantile, target and horizon; exchange-rate returns and industrial production.
- Compared against: "strong benchmarks" and other quantile models, rolling and recursive schemes; details not found.
- Result: targeted text improves exchange-rate quantile forecasts; numbers not found. Two- and three-word phrases drive the gain. Fake news did not create false predictability.
- Memory problem: not discussed in abstract (not stated to use an LLM).
- Weak points: no open copy found; gain size, currencies and horizons unknown to us.
- Use for us: if we use news text, train the signal separately for each horizon and tail, and use phrases, not single words.

## Quantile forecasts of daily exchange rate returns from forecasts of realized volatility (Clements and co-authors, J. Empirical Finance, 2008) https://consensus.app/papers/details/w:b3ff0941-e41a-4815-b19d-179c0aaa2b80/
- Read: abstract only
- What they did: daily quantile (VaR) forecasts for five currencies; HAR and other volatility models; assumed vs empirical return distributions.
- Compared against: other volatility measures and distribution choices.
- Result: HAR gives better volatility and quantile forecasts for currencies with volatility shifts (e.g. Canadian dollar); empirical distribution of standardized returns can help. Numbers not found.
- Memory problem: not an LLM paper.
- Weak points: daily horizon; abstract only.
- Use for us: scale the empirical distribution of past standardized moves by the HAR volatility forecast to get big-move odds.

## Reference checks (verify_reference, run 2026-12-22)
The check covers that a work with this title, first author and year exists. It does not check our numbers.
- Verified: Rossi; Eguren-Martin and Sokol (match is a later journal version, DOI 10.1057/s41308-022-00160-0, listed year 2019; we read ECB WP 2387, 2020); Glasserman and Mamaysky (journal DOI 10.1017/s0022109019000127, listed year 2015); Baker et al. (10.3386/w28687); Calomiris and Mamaysky (NBER 10.3386/w24430, listed 2018); Andersen et al. (10.1257/000282803321455151, listed 2002); Filippou, Taylor, Wang (10.1017/s0022109023000534, listed 2023); Harvey and Palumbo; Christensen et al. (10.1093/jjfinec/nbac020, listed 2022); Piiroinen et al. (arXiv 1912.05773); Hanke et al.; Dua et al. (10.1353/jda.2018.0026, listed 2018); Wei et al. (10.1002/jae.70047); Clements et al. (10.1016/j.jempfin.2007.12.001).
- Year differs only: Manela and Moreira (record 2014, journal 2017); Busch et al. (record 2008 SSRN, journal 2011); Kelly, Pastor, Veronesi (record 2013 SSRN, journal 2016).
- Mismatch: FEDS 2025-089r1. Title matches (SSRN 10.2139/ssrn.7044797) but "Kilic" is not among the authors in that record. Check the author name against the PDF before citing.
- Not found: Filippou, Rapach, Taylor, Zhou under the 2021 draft title. A verified 2026 JFQA paper, "Economic Fundamentals and Short-Run Exchange Rate Prediction: A Machine-Learning Perspective" (10.1017/s0022109026103391), looks like its published form (our inference; only its abstract was seen). Cite that and re-check numbers, which here come from the draft.
- Not found: Gupta et al. (RBI Bulletin 2026); read directly on rbi.org.in.
- No match: Nath et al. (the checker returned an unrelated paper); read directly on rbi.org.in.
- Not opened: Corsi (2009) itself. Would not load: Pong et al. (2004); IMF WP 2022/209.

## What the evidence supports
- Past volatility is the base for the SIZE of a move. In one FX market, daily/weekly/monthly past volatility explained 26.0% (adjusted R2) of next-month volatility (Busch et al.). Model it in logs.
- Option-implied volatility is better where we can get it: 40.7% vs 26.0% at one month, with lower out-of-sample error (0.2938 vs 0.3376), but only 24 test months (Busch et al.).
- Extra inputs and ML help modestly: about 9-12% lower error than plain past-volatility models, one day ahead, on US stocks; a linear log model gets most of it (Christensen et al.). Not shown for FX at our horizons.
- Big-move odds need fat-tailed or empirical errors. Normal or log-normal HAR got tail coverage badly wrong on GBP/USD, one day ahead (Harvey and Palumbo).
- Tight global financial conditions fatten the downside tail of sterling and some other currencies at one month; UK fit at the 5% quantile 7.9 vs 0.2 at 95%. In-sample only (Eguren-Martin and Sokol).
- Scheduled elections and summits are priced as extra risk: implied volatility 1.43 points higher, more in weak economies. Stock options, and pricing rather than proven outcomes (Kelly et al.).
- News adds almost nothing to next-month volatility once past volatility is in (R2 0.473 to 0.479), but more to deep-fall risk over longer horizons (0.263 to 0.323 developed; 0.062 to 0.121 emerging). Stocks (Calomiris and Mamaysky).
- News that is both unusual and negative precedes higher volatility; much of the gain goes once past volatility is controlled. Stocks, mostly in-sample (Glasserman and Mamaysky).
- Central bank surprises move the rupee on the day, weakly on average: 1.43% per 100bp US 2-year yield, R2 0.06; monetary news matters, growth news not significantly (Gupta et al.).
- Rupee volatility shifts with RBI behaviour (Nath et al.; Dua et al., abstract only), so calibrate to the current regime.
- Direction does not work reliably: the random walk is very hard to beat (Rossi); GBP out-of-sample R2 -0.042 at a 12-month window (FEDS paper). The positive machine-learning result (UK 3.12%, Filippou et al.) is for dollar rates and needs heavy shrinkage and pooling.
- Not shown by anything read: GBP/INR itself, or tested big-move probabilities at 1 week and 3 months. We must back-test those ourselves against past-volatility-only.
