# Study B: record of work

Every step of study B in date order: what was done, with which files, and what came out. Results are interpreted in `summary_B.md`. A file's SHA-256 is a fingerprint: if a file downloaded later has a different fingerprint, its content has changed.

---

## 2026-12-01 · Aim of study B

- Study A showed that LLM answers are far from human index levels and very similar to each other. Study B therefore does not try to predict human answers.
- Two aims: (1) measure how LLMs update their beliefs about the stock market after an optimistic and after a pessimistic piece of information, and whether the two updates differ in size; (2) build a working questionnaire, information material and analysis code that can later be used with human respondents.
- Lessons carried over from A: run cheap checks before the main study (how much priors differ between personas, how much repetitions differ); use a continuous number as the main outcome; give personas characteristics that differ within a group, and check whether they change the answers.

## 2026-12-01 · Source of the optimistic and pessimistic information

- **Requirement**: the optimistic and the pessimistic information should come from the same real report, so that source, date and credibility are the same.
- **Chosen source**: UBS Global Wealth Management CIO, "Year Ahead 2027: Sustaining resilience", published 18 November 2026 (press release: https://www.ubs.com/global/en/media/display-page-ndp/en-20261118-ubs-year-ahead-2027.html). The report has four scenarios with S&P 500 forecasts for December 2027: base case 8,200; "Goldilocks" (upside) 9,500; "The yield reset" (downside I) 7,000; "The AI bust" (downside II) 5,500. No probabilities are given.
- The numbers and wording were checked against the scenario table of the English report.
- **Used in the main study**: Goldilocks (9,500) and The AI bust (5,500). Both are driven mainly by AI, they are the two extremes, and they lie at roughly the same distance from the current level (about +28% and −26%). The base case is UBS's central forecast, not a shock; The yield reset is not about AI.
- An alternative (Morgan Stanley 2027 outlook) was not used: its bear case is driven by interest rates and inflation, not by AI.

## 2026-12-01 · How the scenarios are shown to the model

- First draft: one sentence with the S&P 500 forecast only. Changed to the full scenario, because real investors do not read a single number in isolation.
- Rules for the scenario text: (1) only UBS's own wording; (2) exactly the same format for both scenarios; (3) as little information as possible.
- Shown: the rows AI capex, Earnings expectations, Inflation and Economic growth from the UBS table, plus the five December 2027 forecasts (Fed policy rate, S&P 500, 10-year Treasury yield, EURUSD, gold), in the order of the UBS table (checked against the PDF).
- Not shown: the long "Outlook" paragraph (different length and focus in the two scenarios); "Market character" (e.g. "Equities outperform", which gives away the answer); "Catalysts / what to watch"; scenario names; the words upside and downside; the name UBS.
- The bank is called "a major international bank", so that what the model believes about UBS does not enter the results and the report is harder to recognise. The opening sentence says it is a *scenario*, not the bank's central forecast.
- **Consequence for interpretation**: the two scenarios are not mirror images. In the pessimistic one, the Fed rate falls to 2.00% and gold rises to 5,500; in the optimistic one, the Fed rate is 4.00% and gold 3,800. A difference in the reactions may come from these differences in content, not from "good news versus bad news" as such.
- Final text of groups T2 and T3 (`code/02_run_survey.py`):

```
Consider the following scenario from a major international bank's 2027 outlook, published in November 2026.
AI capex: {Exceeds expectations | Slows sharply}
Earnings expectations: {Stronger, broader and longer lasting | Fall sharply, led by AI sectors}
Inflation: {Inflation and inflation expectations ease | Eases}
Economic growth: {Strong = above trend | Severe slowdown}
December 2027 forecasts in this scenario:
Fed policy rate: {4.00% | 2.00%}
S&P 500: {9,500 | 5,500}
UST 10y yield: {4.00% | 3.00%}
EURUSD: {1.10 | 1.20}
Gold USD/oz: {3,800 | 5,500}
```

## 2026-12-01 · Placebo group T1

- **Why a placebo**: a model might change its answers just because it received *some* text, whatever the content (for example, lower all forecasts a little). Compared only with the control group, this would make the pessimistic effect look larger and the optimistic one smaller. The placebo group measures this "any information" effect.
- **Source**: Met Office, "Mauna Loa carbon dioxide forecast for 2027" (Wright, Betts, Jones, Knight, Sandford & Pope), published 6 November 2026. Same publication month and forecast year as the UBS report, purely numerical, unrelated to the stock market.
- Checked against the PDF (SHA-256 `f5549ad4…49dede3a`): annual average 2027 432.2 ppm; increase from 2026 3.51 ppm; May 435.1, September 429.3, December 432.7 ppm.
- Only the numbers are used, without the report's emotional wording ("highest in two million years") and without El Niño (which is linked to commodities and inflation). The PDF is Crown copyright and is not included in the repository.

## 2026-12-02 · Personas from the 2025 Survey of Consumer Finances

- **Source**: Board of Governors of the Federal Reserve System, "2025 Survey of Consumer Finances", DOI 10.17016/8799.1, https://www.federalreserve.gov/econres/scfindex.htm (released 9 October 2026).
- **Files**: Summary Extract Public Data `SCFP2025.csv` (SHA-256 `8f6de8f5…c43a8f8`; 21,800 rows = 4,360 households × 5 imputed versions; 362 variables); codebook `codebk2025.txt` (SHA-256 `ad79528c…e3679fcf`); Full Public Data Set `p25i6.dta` (SHA-256 `38926275…902ad`), used only for the risk-attitude question X3014. None of these files is included in the repository.
- **Reading check**: weighted median net worth 216,100 and median income 82,162, close to the published 215,900 and 82,200.
- **X3014 check**: the four answers of X3014 match the summary variables (X3014 = 1 is exactly YESFINRISK = 1; X3014 = 4 is exactly NOFINRISK = 1). `code/00_extract_scf_risk.py` keeps only the IDs and X3014 → `data_processed/scf2025_x3014.csv`.
- **Population**: households that own any stocks, directly or through funds and retirement accounts (HEQUITY = 1; 56% of households by weight). A broad definition keeps the personas varied.
- **Persona text** (`code/01_build_personas.py` → `data_processed/personas_B.csv`): age; married or living with a partner; number of children; work status; highest degree (codebook wording, e.g. "Master's degree"); income, financial assets, the part of them in stocks, and net worth (rounded to thousands, "about"); whether stocks are also held directly; willingness to take financial risk (the original four answer options of X3014); number of correct answers to the three SCF financial-literacy questions.
- **Not written in**: sex (in couples the SCF usually records the man as household head), race, self-rated financial knowledge, expectations about the economy (that is a belief, which the study measures).
- **Sampling**: 200 personas drawn with the survey weights, each household at most once; seed 20261202.
- **Check**: risk attitude 1/2/3/4 = 4% / 22% / 52% / 23% (population 3% / 24% / 53% / 20%); 0/1/2/3 correct answers = 1% / 14% / 25% / 60% (population 2% / 11% / 27% / 59%); 32% hold stocks directly (population 34%); age 19–93, median 49.
- Real combinations that look contradictory are kept as they are (e.g. "not willing to take any financial risks" with 69% of financial assets in stocks, mostly in retirement accounts).

## 2026-12-02 · Questionnaire

- **Order within one conversation**: persona (system message) → background → questions 1–5 (prior) → information (none in T0) → the same questions again (posterior) → one short explanation.
- **Background**: "Today is {date}. The S&P 500 index closed at {level} on {date}." The closing level on 1 December 2026 was 7,404.20.
- **Questions**:
  1. Probabilities for eight ranges of S&P 500 change by the end of December 2027 (from "falls by more than 30%" to "rises by more than 30%"), adding up to 100.
  2. S&P 500 level at the end of December 2027, one number (main outcome; same unit as the scenarios).
  3. Share of the household's financial assets the persona would want to hold in stocks over the next 12 months (0–100), to see whether a change in belief leads to a change in action.
  4. Fed policy rate at the end of December 2027.
  5. 10-year Treasury yield at the end of December 2027 (4 and 5 show whether the model takes in the interest-rate part of the scenarios).
- The distribution comes before the point forecast, so that the model does not simply put all probability in the range of its own point forecast.
- The posterior prompt is only "Please answer the following questions again.", without saying that answers may be changed.
- Answers are returned as JSON; the explanation is asked for only at the end, so that writing it cannot change the answers.
- A question on whether AI stocks are in a bubble was not included, because the word "bubble" may itself push answers down.

## 2026-12-02 · Models

- **Chosen**: GPT-6 Luna (OpenAI, `gpt-6-luna`, reasoning `none`), Claude Haiku 5.5 (Anthropic, `claude-haiku-5-5`, thinking disabled), DeepSeek V4.1 Flash (DeepSeek, `deepseek-flash`, thinking disabled). All three are cheap and allow thinking to be switched off completely, so the settings are the same. Other settings are the providers' defaults.
- **Considered and not used**: Google Gemini 3.8 Flash and Gemini 4 Hydrogen (thinking cannot be switched off; several times more expensive); Mistral Small 4 (kept as a fallback, not needed).
- **Code**: `common/llm_clients.py` (one function for all three providers; keys only from environment variables); `common/test_api.py`. Test calls to all three providers worked.

## 2026-12-02 · Survey script and smoke tests

- `code/02_run_survey.py`: one conversation = one persona × one group × one repetition × one model. The order of conversations is shuffled (seed 20261202) so that groups and models are mixed over time. Each finished conversation is saved at once to `data_raw/runs/<tag>.jsonl`; running the same command again skips finished conversations. The SHA-256 of all prompt texts and the run settings are saved in `<tag>.meta.json`. Tested with fake answers.
- **smoke1** (persona 1 × 4 groups × 3 models = 12 conversations): all answers readable, all distributions add up to 100, no mention of UBS. Directions plausible: T2 raised and T3 lowered the point forecast, but never all the way to 9,500 or 5,500.
- **Problem found**: Claude Haiku 5.5 uses "adaptive thinking" by default. Its visible answers had about 45 tokens, but it was billed 464–526 output tokens. The provider's documentation confirms that thinking is on by default and must be switched off explicitly. Claude's 4 conversations in smoke1 are therefore not valid.
- **Fix**: `thinking={"type": "disabled"}` added; a call is now recorded as an error if a thinking block is returned or the answer does not end normally (e.g. a refusal).
- **smoke2** (Claude only, 4 conversations): output tokens fell to about 90, matching the visible answers; no refusals. Smoke-test data are not used in any analysis.

## 2026-12-02 · Pre-check (precheck1)

- `code/03_precheck.py`: descriptive checks of the questionnaire itself (format, distributions, differences between personas, noise between repetitions, updates, placebo, recognition of the source, effect of persona characteristics, tokens and cost). No tests, no conclusions.
- **Run**: personas 1–20 × 4 groups × 2 repetitions × 3 models = 480 conversations; all completed, all readable. Report: `results/precheck1_report.md`.

**Results**
1. **Format**: all distributions add up to 100; no missing fields. Claude wrapped 84 of 160 answers in a code block, which is still read correctly.
2. **Distributions**: no range ever received 50% or more; no point forecast fell in a range with zero probability. OpenAI's and DeepSeek's point forecasts were about 5–7 percentage points higher than the mean of their own distributions (Claude about 1), so both measures are reported.
3. **Priors are almost the same for every persona** (the main problem, as in A): expected S&P 500 change Claude +5.1%, DeepSeek +7.0%, OpenAI +9.2%, with a spread between personas of only 1.1–1.5 points; 10–27 different values among 160 answers. Fed rate and 10-year yield were almost constant. In contrast, the stock share (question 3) differed a lot between personas: personas change actions, not beliefs.
4. **Consequence**: within a group, the distance between the scenario and the prior is almost the same for everyone, so the effect of that distance cannot be estimated within a group. Any difference between optimistic and pessimistic reactions can only be seen by comparing T2 with T3, and those two scenarios also differ in content.
5. **Updates** (description only): all three models moved towards both scenarios, but only part of the way. Median share of the way: T2 Claude 0.21, DeepSeek 0.32, OpenAI 0.49; T3 0.40, 0.50, 0.53. Question 3, the Fed rate and the 10-year yield also moved with the scenario.
6. **Placebo**: T1 and T0 were almost the same. OpenAI and Claude mostly repeated their priors exactly in both. DeepSeek changed its answer slightly more often in T0 (only 28% unchanged point forecasts) than in T1 (85%), but the average difference was about 0.
7. **Recognition of the source**: no answer mentioned UBS, Goldilocks, AI bust or Met Office. Four hits for "Mauna Loa" only repeated the placebo text; the word was removed from the search list.
8. **Personas**: risk attitude changed beliefs very little (risk level 2 about 2–3 points more optimistic than level 4) but changed the stock share a lot (level 4 about 15–24%, level 2 about 60–77%); age and stock share correlated at −0.24 to −0.31. 3 of 120 explanations from personas over 70 mentioned a "long time horizon".
9. **Cost**: about US$3.7 expected for the main study.

## 2026-12-02 · Decisions after the pre-check

- **Groups unchanged (T0–T3)**. Because priors are so similar, the difference between optimistic and pessimistic reactions is measured by comparing T2 and T3. To allow for the fact that the two scenarios lie at different distances from the prior, the main measure is the share of the way each forecast moves (change ÷ (scenario − prior)). Results must be described as reactions to *these* two scenarios, not to good and bad news in general. A version giving only the four S&P 500 numbers (9,500 / 8,200 / 7,000 / 5,500) could separate content from direction; it is left for later.
- **Placebo kept**: no threshold for dropping it had been set in advance, and setting one after seeing the results would not be clean. T0 is not a perfect "no change" baseline either (DeepSeek changed answers when simply asked again). Dropping T1 would have saved only about US$0.9.

## 2026-12-02 · Pre-registration

- `prereg_B.md` written after the pre-check and before the main study, at 17:30 Berlin time. Pre-check data are not used in the main analysis. The start time of the main study is recorded in `main1.meta.json`.
- **Main model**, for each model separately: change in point forecast = α + δ·(any information) + β₂·(T2 × distance) + β₃·(T3 × distance), where distance = scenario level − own prior. β₂ and β₃ are the shares of the way towards the optimistic and the pessimistic scenario. Null hypothesis β₃ = β₂; standard errors clustered by persona; Holm correction for three models.
- **Sample**: 200 personas × 4 groups × 2 repetitions × 3 models = 4,800 conversations.

## 2026-12-02 · Analysis code

- `code/04_analysis.py` written before the main data existed: data-quality rules, main model with Holm correction, pooled model, secondary analyses, five robustness checks (one with a bootstrap over personas, 2,000 draws) and exploratory tables. Uses only numpy and pandas. On fake data, coefficients and clustered standard errors are identical to those of the statsmodels package.

## 2026-12-02 · Main study (main1)

- **Run**: about 17:33–18:35 Berlin time; 4,800 of 4,800 conversations completed; 7 answers could not be read as JSON. As pre-registered, these conversations were excluded and not run again.
- **Tokens** (input / output): DeepSeek 4,884,468 / 492,266; Claude 6,224,683 / 726,775; OpenAI 4,726,756 / 401,611.
- One explanation ends in garbled characters, including a few Chinese characters. This is the model's own output; explanations are not used in the analysis, and the record is kept unchanged.
- **Two script errors on the real data, fixed without changing any calculation**:
  - `03_precheck.py` stopped at an unreadable answer (it had no point forecast; the pre-check had no such case). It now skips missing values. Tested on fake data with 7 broken answers.
  - `04_analysis.py` stopped because a variance came out as a tiny negative number from rounding (OpenAI repeated its priors exactly in T0 and T1, so some residuals were zero). The variance is now set to max(value, 0) before the square root. Tested on fake data with no change in T0 and T1.
- Outputs: `results/main1_report.md` (descriptive checks) and `results/main1_analysis.md` (pre-registered analysis).

## 2026-12-02 · Results of the main study

- **Data quality**: 9 conversations excluded (7 unreadable; 2 with distributions more than 1 point away from 100), at most 2 per model and group. One posterior distribution adding up to 99 or 101 was rescaled to 100, as pre-registered.
- **Main test**: for all three models the pessimistic share is larger than the optimistic one; Holm-corrected p < 0.001 in every case.

| Model | β₂ (optimistic) | β₃ (pessimistic) | β₃ − β₂ |
|---|---|---|---|
| Claude Haiku 5.5 | 0.218 | 0.416 | 0.198 |
| DeepSeek V4.1 Flash | 0.331 | 0.532 | 0.202 |
| GPT-6 Luna | 0.483 | 0.528 | 0.044 |

- δ (the effect of receiving any information) is about 0 for all three models: T1 does not differ from T0.
- Pooled model: β₂ 0.318, β₃ 0.503. Its δ (16 points) is not interpreted: the pooled model forces the same β on all three models, and the difference between them ends up in δ.
- **Robustness**: all five checks point the same way. Using only the first repetition, leaving out personas 1–20, or using T1 as the baseline changes almost nothing. Using the mean of the distribution instead of the point forecast, the gap remains (0.083 / 0.154 / 0.128 for Claude / DeepSeek / OpenAI). Median differences in the share of the way 0.160 / 0.195 / 0.041; bootstrap 95% intervals exclude 0.
- **Secondary results**: probability of a fall of more than 20% rose by 10–16 points in T3 but fell by only 3–4 points in T2. Stock share (question 3) fell by 6–11 points in T3 and rose by 2–4 points in T2.
- **Additional checks, not pre-registered**:
  - Fed rate, share of the way T2 / T3: Claude 0.39 / 0.42, DeepSeek 0.70 / 0.58, OpenAI 0.95 / 0.63. No "pessimistic is stronger" pattern; the asymmetry is in the stock-market forecasts.
  - The pessimistic scenario is 1.33 / 1.51 / 1.80 times as far from the prior as the optimistic one (Claude / DeepSeek / OpenAI), but the forecasts moved 2.48 / 2.35 / 1.96 times as many points. For Claude and DeepSeek, the larger move is much more than the larger distance explains; for OpenAI the two are close.
- **Exploratory**: in T3, the stock share fell more for young and risk-seeking personas (e.g. DeepSeek risk level 1: −14.6; level 4: −5.7), but level 4 started from a low share (about 19–27%), so it had less room to fall.
- **Limits that must accompany these results**: the two scenarios are not mirror images; standard errors are very small (0.003–0.01) because the models' answers are almost fixed, so the p-values show that the pattern repeats reliably for these models and prompts, not that it generalises; one setting per model (thinking off); priors almost the same for every persona.

## 2026-12-02 · Summary and figures

- `summary_B.md` written.
- `code/05_figures.py` → `figures/B_fig1_gap_closed.png` (β₂ and β₃ with 95% confidence intervals), `figures/B_fig2_distributions.png` (average eight-range distributions before and after the information), and the numbers behind them. Colours checked for colour-blind readers; every point has a value label.
- On the real data the confidence intervals became visible and the value labels overlapped them; the labels were moved and the subtitle corrected. The numbers in the figures match `main1_analysis.md`.

## 2026-12-02 · Actual cost

- From the providers' bills: OpenAI US$0.62; Anthropic US$1.09; DeepSeek CNY 4.00 (about US$0.6). Total for study B about US$2.3.
- Estimate from list prices: about US$4.1. Anthropic matched the estimate; OpenAI (estimate about US$0.75) and DeepSeek (estimate about US$2.3) were cheaper, probably because of discounts for repeated prompt text (caching) and, for DeepSeek, time-of-day prices. Not verified.
