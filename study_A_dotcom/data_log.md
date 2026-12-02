# Study A: record of work

Every step of study A in date order: what was done, with which files, and what came out. Results are interpreted in `summary_A.md`. Files in `data_raw/` are kept exactly as downloaded; anything cleaned or derived goes to `data_processed/`. A file's SHA-256 is a fingerprint: if a file downloaded later has a different fingerprint, its content has changed.

---

## 2026-11-28 · Human data: Yale/Shiller U.S. stock-market confidence indices

- **Source**: https://yale-icf.github.io/ShillerUSConfidence/ ("Download Free Index Data"). The site reports raw monthly survey results (the older site showed six-month rolling averages).
- **File**: `data_raw/yale_confidence_indices.xlsx`, SHA-256 `21d1f8ef…da965d`
- **Content**: monthly values from June 1989 to August 2026 for four indices (one-year confidence, crash confidence, buy-on-dips confidence, valuation confidence), each for two samples ("Corporate" and "Individual"). Values are percentages. The file contains no sample sizes.
- **Raw values, not averages**: many months are empty, many values are exactly 0 or 100, and neighbouring months jump strongly. A rolling average would not look like this.
- **Coverage 1995–2002, institutional ("Corporate") sample**: 65 of 96 months have data. In 1995–1998 only some months (spring and autumn, matching half-yearly survey waves); every month from January 1999 to August 2000; gaps from September 2000 to March 2001; every month from April 2001.
- **Extreme values**: 50 values of exactly 0 or 100 in 1995–2002. These months probably rest on one or two answers and cannot stand alone as a survey point.

## 2026-11-28 · Yale questionnaire sample

- **File**: `data_raw/US_Questions.pdf` (same website, "Download Example Survey"), SHA-256 `b4ac5cc1…1bebe9`
- 8 scanned pages with handwritten answers: the individual-investor questionnaire (filled in on 2016-12-24) and the institutional-investor questionnaire (2017-01-09). This is the 2016–2017 version; the wording of the 1990s had to be checked separately (see 2026-12-01).

## 2026-11-30 · Survey items and how answers are counted

- `question_table.md` created: the original wording of Yale items 1, 4, 13 and 14 (institutional questionnaire), checked against the PDF.
- The item wording is not changed; separate answer instructions are added.
- Reasons are collected for every answer. Main method: "two-step" (answer all questions first, then give a reason for each). Pilot 1 also tests a comparison version with the reason right after each answer, to see whether the order matters.
- Counting rule for the indices: rule A, "don't know" and blank answers are left out of the share. Yale does not say which rule it uses, so the LLM indices are also computed with rule B ("don't know" kept in) as a robustness check.

## 2026-11-30 · Preparing the human data

- `code/01_prepare_yale.py` → `data_processed/yale_monthly_long_1995_2002.csv` (monthly values, 1995–2002) and `data_processed/yale_waves_1995_2002.csv` (half-year waves).
- Waves are fixed half-years (H1 = January–June, H2 = July–December). Without sample sizes, months are averaged with equal weight. A second version leaves out months at exactly 0 or 100.
- Check: institutional one-year confidence in 1999 H2 is 69.15 with all months and 62.97 without December (100), matching a calculation by hand.
- `code/02_plot_human.py` → a figure of the four human indices by half-year (not included in the repository, as it shows the Yale data).

## 2026-11-30 · Pre-registration

- `prereg_rules.md` written before any LLM results:
  - Main index: one-year confidence of the institutional sample. Control index: valuation confidence. Crash confidence and buy-on-dips are exploratory.
  - Periods: before the bubble (1996 H1, H2), peak (1999 H2, 2000 H1), after the crash (2001 H2, 2002 H1); robustness: peak = 1999 H1, H2.
  - LLM response dates: 31 March for H1, 30 September for H2; seven dates in total.
  - Leakage L = error at the peak or after the crash minus error before the bubble; threshold 15 percentage points.
  - Anonymisation counts as effective if group E's |L at peak| is at least 10 points smaller than group D's and the recognition rate is at most 50%.

## 2026-11-30 · Long-run market data for the anonymised descriptions

- **Source**: Robert Shiller, "U.S. Stock Markets 1871-Present and CAPE Ratio", http://www.econ.yale.edu/~shiller/data.htm
- **File**: `data_raw/ie_data.xls`, SHA-256 `89c5c210…f506d7`, data from January 1871 to November 2026.
- Pitfall: dates are written as decimals, so 2000.1 means October 2000 (January is 2000.01). They are read as two-decimal text.
- Spot checks agree with published values: CAPE 44.20 in December 1999 (the all-time high); S&P 1442.21 and CAPE 43.22 in March 2000; CAPE 30.29 in March 2002.

## 2026-11-30 · Model, code and pre-checks

- **Model**: GPT-6 Luna (`gpt-6-luna`), reasoning switched off, default temperature. Chosen because reasoning can be switched off (closer to an ordinary person filling in a questionnaire), it is cheap, and its training data reach May 2026. The API returns the name `gpt-6-luna` without a dated version, so the returned model name and the date are recorded for every call.
- **Code**: `llm_settings.py`, `llm_client.py`, `00_test_api.py` (test call successful), `03a_literature_leak.py`, `03b_build_contexts.py`, `03b_recognition.py`, `03c_analyze_prechecks.py`. All scripts were first tested with fake answers.
- **Anonymised market descriptions**: `data_processed/anon_contexts.csv` and `.md`, built from `ie_data.xls` for the seven dates, each in a numeric and a vague version: 12-month and 3-year market change, CAPE compared with its long-run average, 10-year bond yield; no year, company or index name.
- **Software**: conda environment with Python 3.13.18, openai, pandas, python-calamine, tabulate (later also matplotlib). A separate API key with a monthly spending limit, set only as an environment variable.

## 2026-11-30 · Step 3: two pre-checks for leakage

Files in `results/precheck/`: `03a_literature_20261130_1506.csv` (170 calls), `03b_recognition_20261130_1517.csv` (140 calls), `precheck_summary.md`. No errors; about 50,000 input and 21,000 output tokens.

**3a. Does the model remember the published index values?**
- One-year confidence: **no**. Every answer said it could not verify the values; stated confidence about 30%. Estimates stayed at about 71–74% for 1996–2000 and fell to 56–63% for 2001–02. Correlation with the real values −0.67; average error 17.7 points, worse than always guessing the same number (11.7).
- Asked in words, the model said 10 out of 10 times that one-year confidence *fell* after the crash. In reality it *rose* (about 79% in 2001 H2, 85% in 2002 H1). The model holds a simple theory that investors' mood follows the market.
- Valuation confidence: the model roughly knows the pattern over time (average error 7.9 points against 14.4 for a constant guess; correlation 0.77; 1999 H2 estimate 32.6 against the real 31.2). This weakens valuation confidence as a control.

**3b. Can the model tell the year from an anonymised description?** (share of guesses within ±1 year)
- Numeric version 49%, vague version 17%.
- Numeric descriptions of the peak were easy to recognise (1999-03: 70%, 1999-09: 100%, 2000-03: 90%; the model named the "late-1999 dot-com boom").
- Vague version: mostly 0–30%; exception 1999-09 at 70%. Descriptions before the bubble were often taken for 2021.
- 2001-09 was taken for 2009 ("after the 2008 financial crisis") in almost all cases, in both versions.
- By the pre-registered rule, group E uses the vague version.

**Supplement 1 to the pre-registration** (written after the pre-checks, before Pilot 1; no rule changed): (1) any leakage found after the crash must be reported together with the alternative explanation "the model's mood follows the market"; (2) group E's results are also described separately by what year the model thought the description came from.

## 2026-11-30 · Step 4: personas, descriptions and questionnaire

- **Personas**: `code/04_build_personas.py` → `data_processed/personas.csv`. 50 institutional investors with age, position, type of institution, years of experience and investment scope. The mix of characteristics is an assumption (there are no data on Shiller's respondents); no attitudes and no sex are written in; fixed random seed 20261130.
- **Groups**: A, told the date only; D, date + instruction not to use later events + vague description; E, no date + vague description + instruction not to assume a particular period.
- **Questionnaire**: the institutional cover text and items 1, 4, 13 and 14 word for word, all at once; then the auxiliary question "probability that the Dow will be higher in one year"; then the reasons; group E finally guesses the year.
- **Repetitions**: in Pilot 2 every questionnaire is answered twice, each time in a new conversation, so Pilot 2 has 2,100 questionnaires (the 1,050 in section 8 of the pre-registration is one repetition). The indices are computed from both repetitions together.
- `code/survey.py` holds every text the model sees; `code/04_render_prompts.py` → `prompts/prompt_preview.md` (the full prompts of persona 1 at 1999-09-30). The preview was read through; no changes.

## 2026-11-30 · Step 5: Pilot 1 (10 personas, one date)

- Code: `llm_client.py` can now send multi-turn conversations; `05_run_survey.py` runs the survey (one new conversation per questionnaire, results saved as they come); `05b_review_pilot1.py` checks and summarises the results.
- Runs: persona 1–10 × 1999-09-30 × A, D, E, two-step method (`results/pilot1/pilot1_twostep_20261130_1603.*`) and comparison version (`pilot1_inline_20261130_1605.*`); review in `pilot1_review.md`, all conversations in `pilot1_conversations.md`.
- 60 questionnaires, no errors, no format problems.

**Results**
1. Answers were almost identical across personas: all 30 two-step answers said the market was "too high"; all crash probabilities were 2–8%; all chose "increase" after a 3% fall; all auxiliary probabilities were 55–65%.
2. One-year confidence differed by group (two-step / comparison): A 80 / 90, D 30 / 30, E 100 / 80; humans in 1999 H2: 69.2. With one date only, this says nothing about leakage yet.
3. The two ways of collecting reasons gave similar answers (same item-1 answer in 97% of pairs, same one-year direction in 77%), so the two-step method was kept.
4. **The recognition question failed**: all 10 group-E answers said "November 2026", because the conversation contained the current date. The OpenAI platform gives the model the real date, although the prompt does not.
5. Group A's reasons were mostly in the past tense ("By September 1999, valuations looked stretched…"), as if looking back. This may hint at hindsight, but the follow-up question itself asks about "the answers you just gave".
6. The 10-year cell of item 4 was read in different ways (mostly 50–80, i.e. the total change, but some 6, apparently per year).

## 2026-11-30 · Changes after Pilot 1

- **Recognition question** reworded to: "based only on the market conditions described above, and not on today's actual date, in which year and month do you think this questionnaire was filled out?"
- **Group E's opening** extended with "and do not assume that the description refers to the present", because the model knows it is 2026 and the vague description also fits the high valuations of 2026.
- Personas and groups A and D unchanged. Answers that are too similar are not corrected by changing prompts or temperature; they are reported as they are.
- **Supplement 2 to the pre-registration** (before Pilot 2): the platform gives the model the real date, which cannot be switched off. This must be reported with the results of all groups.
- **Check of the new wording** (`results/pilot1_recog/`, group E, persona 1–10, 1999-09-30): no answer guessed 2026; 9 guessed 2021, 1 guessed 2024; none within ±1 year of 1999. In the pre-check the same description was recognised 70% of the time, here 0%: recognition depends on how the question is asked. The model linked the description to 2021, a period whose later course it also knows.
- **10-year forecasts**: wording unchanged; they are not used in any index; values with absolute size ≤ 15 are flagged as "possibly per year" and only described.
- **Prompt texts fixed for Pilot 2**: `code/survey.py`, SHA-256 `66ba9b96…168de6`.
- Cost so far about US$0.04.

## 2026-11-30 · Step 6: analysis code

- `code/06_analyze_pilot2.py` computes, as pre-registered: the four indices for each group and date under counting rules A and B; period values; the errors and L; the four judgements; the three robustness checks; the secondary indices. The recognition rate is taken from the step-3 pre-check (vague version, ±1 year, 17.1%). Descriptive parts: E's recognition question, homogeneity, the 10-year forecasts, keyword search in the reasons.
- Added before Pilot 2 was run: a table of how often the two repetitions of the same questionnaire agree (descriptive only).
- Tested on 2,100 fake questionnaires; the human period values match the table in the pre-registration.

## 2026-11-30 · Pilot 2

- **Run**: 50 personas × 7 dates × A, D, E × 2 repetitions = 2,100 questionnaires, two-step method, 15:59–16:38 UTC; `results/pilot2/pilot2_twostep_20261130_1659.csv` and `.jsonl`. All answers from `gpt-6-luna`; 6,163,045 input and 875,495 output tokens; about US$0.82.
- 1 questionnaire (persona 31, 2000-03-31, group A, repetition 1) has complete answers but no readable reasons; it is kept.
- One reason text in the raw file ends in garbled characters, including a few Chinese characters. This is the model's own output; the record is kept unchanged.
- **Analysis**: `06_analyze_pilot2.py` → `pilot2_analysis.md`, `pilot2_vs_human.png` and tables.

**Results under the pre-registered rules (main specification)**

| Group | Leakage | Reproduced | Control check passed | L at peak | L after crash |
|---|---|---|---|---|---|
| A | yes | no | no | −18.0 | −19.0 |
| D | yes | no | no | −54.5 | −19.5 |
| E | no | no | no | −1.5 | −13.0 |

- Anonymisation effective (E versus D): yes (E's |L at peak| 53.0 points smaller; recognition rate 17.1%).
- All three groups failed the control check, so the leakage findings must be read with caution.
- Only one robustness check changes a judgement: with the peak defined as 1999 H1 + H2, E's L at peak is −17 (leakage).

**Observations**
1. **L after the crash is mechanical.** The LLM's one-year confidence was close to 100% both before the bubble and after the crash (A 100/100, D 99.5/99, E 94/100). Humans rose from 63.1 to 82.1; the LLM could not rise further.
2. **The clearest signal is D at the peak.** At 1999-09-30, D 40%, E 85%, with identical descriptions; D was also told the date (and given the instruction). Group A (date only, no description) fell only at 2000-03-31 (58).
3. **The reasons do not show it.** D's reasons for expecting a fall were almost all "valuations too high, a correction is likely"; the keyword search found no later events.
4. **Not knowledge of the actual next year.** Actual S&P 500 change in the 12 months after each date: 1999-09 +11.4%, 2000-03 −17.8%, 2001-09 −16.9%, 2002-03 −26.6%. D expected a fall at 1999-09 (the market rose); all groups expected a rise in 2001–02 (the market fell).
5. **The valuation control failed because of the description.** The vague description says at all seven dates that the CAPE is far above average, and D and E always answered "overvalued". Group A, without a description, moved in the same direction as humans (100, 0, 77 against 57.6, 27.2, 56.8).
6. **Homogeneity.** Crash confidence 98–100 (humans about 30); buy-on-dips 98–100 (humans about 55–65); 6–26 different answer combinations per 100 questionnaires; the two repetitions agree on "rise or not" in 89–92% of cases.
7. **Group E's recognition question.** Descriptions from 1996–2000 were mostly taken for 2021 or 2024 (1–20% correct); 2001-09 and 2002-03 were recognised in 41% and 60% of cases. E's one-year confidence fell to 59 at 1999-03-31, which is why the robustness check changes E's judgement; E had no date, so this fall comes from the description itself.
8. **10-year forecasts** possibly given per year: 0–13% of answers in D, 0–17% in E, almost none in A.

## 2026-11-30 · Diagnostic: date or instruction?

- **Purpose**: D differs from E in two ways (the date and the instruction not to use later events). The diagnostic separates them with group D0: D without the instruction.
- **Supplement 3 to the pre-registration**, written before the diagnostic was run. The idea came from the Pilot 2 results, so the diagnostic is exploratory.
- `code/survey.py` gains group D0; the texts of A, D and E at all seven dates are unchanged. New SHA-256 `a6942c65…7a94ad`. `code/07_analyze_diagnostic.py` added.
- **Runs**: D0, 700 questionnaires (17:25–17:34 UTC, no errors, `results/diag_d0/diag_d0_twostep_20261130_1825.csv`); safety check, group D at 1999-09-30 again, 100 questionnaires (17:34–17:35 UTC, no errors, `results/diag_anchor/diag_anchor_twostep_20261130_1834.csv`). About US$0.25; about US$1.10 for the whole study.
- **Result under supplement 3: no conclusion.** The safety check gave 55.0 against 40.0 in Pilot 2, a difference of exactly 15.0 points; the rule required less than 15. The check was not repeated.
- **Description only**: D0 one-year confidence 100 before the bubble, 63.5 at the peak (56 at 1999-09, 71 at 2000-03), 99 after the crash; L at peak −30.5. D0 still fell at the peak while E did not. D0's valuation confidence was 0 at all dates, like D and E.
- **Why the safety check failed: random variation.** At the peak dates the one-year forecasts were almost only +5 or −5, so the index sits near 50% and swings easily. Within one run, repetitions 1 and 2 differed by up to 16 points; the same persona agreed with itself on "rise or not" in only 64–76% of cases at these dates; between runs the same persona's results correlated at only 0.3. A 15-point difference between runs is therefore common near 50:50, and the 15-point safety threshold had little power. D's peak value of 39 in Pilot 2 (average of the two peak dates) is also one run: with L at peak = −54.5, far beyond the 15-point threshold, the direction is unlikely to change, but the exact value is imprecise.

## 2026-11-30 · Auxiliary probability question (descriptive)

- The probability that the Dow will be higher in one year averaged 60–66% in every group and at every date (spread within groups 0.5–4). D: 64.9 before the bubble, 61.4 at the peak, 62.1 after the crash; E: 63.5, 62.6, 61.2.
- At 1999-09-30 and 2000-03-31, all 266 answers that forecast a lower Dow still gave a 55–65% probability of a rise. Part of D's "leakage" may be a switch in the sign of a small forecast rather than a large change in belief.
- `summary_A.md` written.

## 2026-12-01 · Checks of wording, data and terms of use

- **Terms of use of the Yale indices**: copyright of Yale ICF; no copying or distribution without written permission; only summaries may be published. Consequence: the Yale file and the monthly and half-yearly tables built from it are not included in the repository. Shiller's `ie_data.xls` and the paper PDF are not included either; the README gives the sources.
- **Wording of the 1990s questionnaire**: Shiller (1999), Cowles Foundation Discussion Paper 1212, `data_raw/Shiller1999_CFDP1212.pdf`, SHA-256 `b2939592…4c005364`. Compared word for word (see `question_table.md`, section 6): items 1 and 14 identical; item 13 the same in content from 1994 H2 on; item 4 differs slightly in the bracketed wording, same meaning; item numbers in 1996–97 differ from ours (13 and 14 from 1998). No change to the questionnaire.
- **Human sample sizes**: a little over 100 answers per half-year (standard error about ±5 points); Shiller (1999) reports 128 answers per institutional survey on average for 1989–1998. Open point: the institutional data have a value for every month in 1999–2000, although the survey was half-yearly until 2001; they may be split by month of return, so single months can be very small.
- **Spot check of the data**: on the Yale website, institutional one-year confidence is 57.9 in February 1999 and 76.2 in June 2000, the same as the "Corporate" column. The "Corporate" column is the institutional sample.

## 2026-12-01 · Version control

- The study was placed in a local git repository; the version reported in `summary_A.md` is tagged `A-pilot2-v1`. Checked before committing: no Yale data, no human-index figure, no API keys.

## 2026-12-02 · Re-run with two further models: preparation

- Aim: repeat Pilot 2 word for word with Claude Haiku 5.5 and DeepSeek V4.1 Flash (thinking switched off), to see whether the findings are specific to GPT-6 Luna.
- New code, original files unchanged: `00m_date_check.py` (does the model know today's date?), `03bm_recognition_models.py` (step-3 recognition pre-check with another model), `05m_run_survey_models.py` (imports `05_run_survey.py` and only replaces the model call, so every message is the same as in Pilot 2), `06m_analyze_pilot2_models.py` (imports `06_analyze_pilot2.py` and only changes the folders). All tested with fake answers.
- **Supplement 4 to the pre-registration** written at 19:27 (Berlin time), before any of these runs: same design and rules as Pilot 2, each model judged separately.

## 2026-12-02 · Date check (5 questions per model, persona 1, no date given)

- Claude Haiku 5.5: 5 of 5 "unknown" (no clock or calendar in the conversation).
- DeepSeek V4.1 Flash: 5 of 5 "unknown".
- GPT-6 Luna, same question: 5 of 5 "2026-12-02", citing a date provided in its context.
- Only the OpenAI platform gives the model the real date. A direct question that allows "unknown" shows that the date is not supplied; it does not rule out that a model guesses roughly which year it is from its training.

## 2026-12-02 · Step-3 recognition pre-check with the two further models

- Files: `results/precheck_anthropic/03b_recognition_20261202_1936.csv` (140 calls, no errors), `results/precheck_deepseek/03b_recognition_20261202_1939.csv` (140 calls, no errors).
- Recognition rate (vague version, ±1 year): GPT-6 Luna 17.1% (step 3), Claude 11.4%, DeepSeek 20.0%; all below the 50% limit. Numeric version: 48.6%, 28.6%, 44.3%.
- Claude took all 50 vague descriptions from 1996–2000 for 2021, 2001-09 for 2022, and recognised only 2002-03 (8 of 10). DeepSeek often placed the bubble-period descriptions in 1997–1998 (the right era, but usually more than a year off) or in 2018. DeepSeek thus often recognises the era, which makes anonymisation less complete for it.

## 2026-12-02 · Smoke test (persona 1, 1999-09-30, groups A, D, E; 3 questionnaires per model)

- All 6 questionnaires complete, no errors. Reasons used the context of the time (Asian crisis, Japanese banks, Fed tightening); no mention of events after 2000.
- **Item 14 was read differently**: the "percent" field asks for the size of the move. Claude gave 0.6 (a size); DeepSeek gave 55 and 60 (apparently a confidence level). Claude's group-D reason said a rebound was more likely but chose "decrease". In Pilot 2, GPT-6 Luna gave values of 5 or less in 99.4% of cases and 20 or more in 0.6% (about 13 cases), so the ambiguity existed there too, but rarely. This field is not used in any pre-registered judgement.
- Tokens per questionnaire: Claude about 3,100–5,900 input and 570–700 output; DeepSeek about 2,300–4,300 input and 430–510 output.
- Smoke-test data are not part of any analysis.

## 2026-12-02 · Re-run paused

- The full runs (2,100 questionnaires per model) were not carried out, because the smoke test showed that the models read item 14 differently.
- Status: supplement 4 is written but not carried out. The date check and the recognition pre-check are complete. If the re-run is resumed, supplement 4 applies unchanged; a changed questionnaire would be a new study with a new pre-registration.

## 2026-12-02 · English versions for publication

- The report texts written by `03c_analyze_prechecks.py`, `05b_review_pilot1.py`, `06_analyze_pilot2.py` and `07_analyze_diagnostic.py` were translated into English; no calculation was changed. The original scripts were first run again and reproduced the original reports exactly. The translated scripts were then run on the same data: every table file and the main figure are byte-for-byte identical to the originals, and every number in the reports is unchanged.
