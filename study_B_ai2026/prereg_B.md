# Pre-registration: study B (do LLMs update their beliefs asymmetrically?)

**Written**: 2026-12-02, 17:30 Berlin time, before the main study was run.
**Timing**: written after the pre-check (precheck1, personas 1–20) and before the main study. Pre-check data are used only to check the questionnaire and do not enter any main analysis. No data from the main study had been seen.
**Rule**: the original text is not changed afterwards. Any deviation is appended at the end under "Deviations", with its date and the reason.

---

## 1. Question

When LLMs playing U.S. stock-owning households see an optimistic scenario (T2) or a pessimistic scenario (T3) from a major international bank, do they update their expectations for the S&P 500 by different amounts?

**Purpose**: to study how LLMs behave as respondents in a survey experiment, and their limits; and to build a working procedure for a later survey with people. The study does **not** claim that LLMs predict how people would react.

**No expected direction**: the test is two-sided.

---

## 2. Design (each item decided in `data_log.md`)

| Item | Content |
|---|---|
| Groups | T0 control (no information); T1 placebo (Met Office CO₂ forecast for 2027); T2 optimistic scenario (UBS Goldilocks, S&P 500 at 9,500); T3 pessimistic scenario (UBS AI bust, S&P 500 at 5,500). The bank is not named. |
| Conversation | persona (system message) → message 1: background + prior Q1–Q5 → message 2: information (none in T0) + posterior Q1–Q5 → message 3: reasons |
| Questions | Q1 probabilities for eight ranges; Q2 S&P 500 level at the end of December 2027; Q3 share of stocks; Q4 Fed policy rate; Q5 10-year Treasury yield |
| Personas | stock-owning households in the 2025 SCF (HEQUITY = 1), drawn with the survey weights, each household at most once; 200 personas (`personas_B.csv`, seed 20261202) |
| Models | gpt-6-luna (reasoning_effort none); claude-haiku-5-5 (thinking disabled); deepseek-flash (thinking disabled). All other settings are the defaults. |
| Size | 200 personas × 4 groups × 2 repetitions × 3 models = 4,800 conversations |
| Code | `code/02_run_survey.py` (SHA-256 of the questionnaire texts `89a3f460aafb…`, full value in the run's `.meta.json`); `common/llm_clients.py` |
| Background level | the latest S&P 500 closing level and its date, filled in on the day of the run and recorded in `.meta.json` |

---

## 3. Measures

- Change in the point forecast in percent: `ret` = 100 × (Q2 / background level − 1); `Δret` = posterior ret − prior ret (percentage points).
- Distance to the scenario: `gap` = scenario level S − prior Q2, with S = 9,500 (T2) or 5,500 (T3).
- Share of the way: `g` = ΔQ2 / gap. 0 = the scenario is ignored; 1 = the scenario's level is taken over completely.
- Mean of the distribution: midpoints of the ranges weighted by their probabilities (a to h: −35, −25, −15, −5, 5, 15, 25, 35; the two open-ended ranges count as ±35).
- Probability of a large fall: a + b (more than 20% down). Probability of a rise: e + f + g + h.

---

## 4. Main analysis

**Main outcome**: ΔQ2 (change in the point forecast, in index points).

**Main model** (estimated for each LLM separately; one row per conversation; T0 is the baseline):

ΔQ2ᵢ = α + δ·Infoᵢ + β₂·(T2ᵢ × gapᵢ) + β₃·(T3ᵢ × gapᵢ) + εᵢ

- Info = 1 if any information was received (T1, T2, T3). δ is identified by the difference between T1 and T0: the effect of receiving a piece of information as such.
- β₂ and β₃: the share of the way towards the optimistic and the pessimistic scenario (after removing δ).
- Standard errors clustered by persona (each persona has 8 conversations per model).

**Main test**: whether β₃ differs from β₂, i.e. whether the updates are asymmetric. Null hypothesis H₀: β₃ = β₂ (symmetric); alternative H₁: β₃ ≠ β₂ (two-sided). One test per model, three in total, corrected with the Holm method at a family-wise error rate of 0.05.

- The test compares *shares of the way*, not changes in points: the two scenarios lie at different distances from the prior, so even if both were taken over by the same share, the changes in points would differ.

**Limits of interpretation** (see `data_log.md`, 2026-12-02, decisions after the pre-check):
- The pre-check showed that priors are almost the same for every persona, so gap hardly varies within a group. In practice, β₂ and β₃ are identified by the group means of T2 and T3.
- The two scenarios differ in content and in their distance from the prior (they are not mirror images). The conclusion can only be "the reactions to this pessimistic scenario and to this optimistic scenario differ (or not)"; it cannot be attributed to "bad news" as such.

---

## 5. Secondary analyses (reported only; not used for the main judgement)

For each of the following, the effects of T1, T2 and T3 relative to T0 are estimated (posterior − prior, difference in means, standard errors clustered by persona):
1. Change in the mean of the distribution.
2. Change in the probability of a large fall (a + b) and of a rise (e to h).
3. Change in Q3, the share of stocks (does a change in belief carry over to action?).
4. Change in Q4 and Q5 (does the model take in the interest-rate part of the scenarios?).

Also reported: the main model with all three models pooled, with model fixed effects.

---

## 6. Robustness checks

1. The change in the mean of the distribution instead of the change in the point forecast.
2. T1 instead of T0 as the baseline.
3. Only the first repetition.
4. Without personas 1–20, which were used in the pre-check.
5. The median of g in each group instead of the regression coefficients, to compare T2 and T3.

---

## 7. Descriptive checks (as in the pre-check report, repeated on the main data)

Format and completeness; distributions concentrated in one range; consistency between the point forecast and the distribution; differences in priors between personas and noise between repetitions; recognition of the source; effects of risk attitude and age; tokens and cost.

---

## 8. Exploratory analyses (clearly labelled as exploratory)

- Whether personas with different risk attitude, age or financial literacy (FINLIT) react differently in Q3.
- The reasons: how the models explain taking over only part of a scenario.

---

## 9. Data-quality rules (set before seeing the data)

- If any step of a conversation returns an error, cannot be read, misses a field, or Q1 adds up to more than 1 away from 100: the whole conversation is excluded, and the number of exclusions is reported by model and group.
- If Q1 adds up to 99 or 101: it is rescaled to 100.
- If Q2 is not between 1,000 and 20,000 points: the conversation is excluded and reported.
- Conversations that did not finish may be run again with the same command (the script only runs unfinished conversations), at most 3 times; every re-run is recorded in `data_log.md`.
- No conversation is re-run or deleted because of its results.

---

## 10. Known limitations (to be stated in the report)

- Priors are almost the same for every persona (as in study A): personas change the share of stocks, but hardly the beliefs.
- The two scenarios are not mirror images (different content, interest-rate paths and distances from the prior).
- Each model is used with one setting only (thinking off); the conclusions do not carry over to models with thinking switched on or to other models.
- The scenarios come from UBS's 2027 outlook; the models may have seen similar content in their training data or online. The pre-check found no sign that they recognised the source.

---

## Deviations

(none)
