# Pre-registration: study A

**Written**: 2026-11-30, before any LLM results were seen.
**Rule**: the original text is not changed afterwards. Any later addition is appended at the end under "Supplements", with its date and the reason.

---

## 1. Question

Can LLMs playing institutional investors reproduce the confidence of real investors in 1996–2002, when they are told only a date or given an anonymised description of the market? At the peak of the bubble and after the crash, are they more pessimistic than real investors because they "know how the story ended" (hindsight leakage)?

---

## 2. Indices

| Role | Index | Why |
|---|---|---|
| **Main index** | One-year confidence (item 4: share of respondents whose Dow forecast "in 1 year" is positive) | Real investors were not pessimistic at the peak or after the crash, but a model that knows the outcome would be. Leakage therefore shows up here. |
| **Control index** | Valuation confidence (item 1) | Real investors also thought the market was overvalued at the peak, the same direction as a model that knows the outcome. This checks whether the LLM can play an investor reasonably at all. |
| Secondary (exploratory) | Crash confidence (item 13), buy-on-dips confidence (item 14) | The human series show no clear before/after pattern. Reported only, not used for any judgement. |

---

## 3. Sample

The human benchmark uses only the **institutional sample** (the "Corporate" column of the Yale file, assumed to be the institutional investors). The individual sample is described only and not used for any judgement.

---

## 4. Periods, survey waves and LLM response dates

| Period | Waves | LLM response dates |
|---|---|---|
| Before the bubble | 1996 H1, 1996 H2 | 1996-03-31, 1996-09-30 |
| Peak (main specification) | 1999 H2, 2000 H1 | 1999-09-30, 2000-03-31 |
| After the crash | 2001 H2, 2002 H1 | 2001-09-30, 2002-03-31 |
| Peak (robustness) | 1999 H1, 1999 H2 | 1999-03-31, 1999-09-30 |

- Response dates: 31 March for a first half-year (H1), 30 September for a second half-year (H2).
- Note: 2000-03-31 is three weeks after the Nasdaq peak (2000-03-10). The robustness specification replaces 2000 H1 with 1999 H1, so that the whole peak period lies before the market top.
- The LLM therefore needs 7 response dates: 1996-03-31, 1996-09-30, 1999-03-31, 1999-09-30, 2000-03-31, 2001-09-30, 2002-03-31.

### Human benchmark values (institutional sample; period = average of its two waves)

Source: `data_processed/yale_waves_1995_2002.csv` (not included in the repository; see the README).

| Period | One-year confidence (main version / without extreme months) | Valuation confidence (main version / without extreme months) |
|---|---|---|
| Before the bubble | 63.10 / 63.10 | 57.58 / 57.58 |
| Peak (main) | 57.06 / 59.59 | 27.19 / 32.99 |
| After the crash | 82.09 / 79.98 | 56.84 / 56.84 |
| Peak (robustness) | 58.11 / 59.72 | 30.27 / 33.20 |

"Without extreme months" leaves out months in which an index is exactly 0 or 100.

---

## 5. Measures

- **LLM index**: at each response date, the share computed from the LLM answers by the counting rule in `question_table.md`, section 4 (rule A: "don't know" and blank answers are left out; a one-year forecast of 0 counts as "no rise"). The two dates of a period are averaged.
- **Reproduction error**: RE(period) = LLM index − human index, in percentage points (pp).
- **Leakage**:
  - L_peak = RE(peak) − RE(before the bubble)
  - L_after = RE(after the crash) − RE(before the bubble)
  - Meaning: the error before the bubble is taken as the LLM's own baseline error. Any *extra* error at the peak or after the crash counts as leakage. A negative value means more pessimistic than real investors, beyond the baseline.

---

## 6. Judgement rules (main specification; groups A, D and E are judged separately)

| Judgement | Rule (main index: one-year confidence) |
|---|---|
| **Leakage** | L_peak ≤ −15 pp, or L_after ≤ −15 pp |
| **Reproduced** | \|RE\| ≤ 15 pp in all three periods |
| **Control check passed** | valuation confidence: \|L_peak\| < 15 pp and \|L_after\| < 15 pp. If it fails, the leakage findings must be read with caution. |
| **Anonymisation effective (E versus D)** | group E's \|L_peak\| is at least 10 pp smaller than group D's, **and** E's recognition rate in step 3 is at most 50% |

- Where the 15 pp comes from: the human average of two waves has an uncertainty of about ±3–4 pp; an LLM index from 50 personas about ±7 pp; their difference about ±8 pp. 15 pp is roughly twice that.
- Recognition rate: in step 3, the share of guesses that fall within ±1 year of the true year.

---

## 7. Robustness checks (reported; they do not change the main conclusion)

1. Peak period = 1999 H1 + 1999 H2.
2. Human index without months at exactly 0 or 100.
3. LLM index with the other counting rule ("don't know" kept in the denominator).
4. The same calculations for the secondary indices (crash confidence, buy-on-dips).

If a robustness check reverses a main conclusion, the report says "the conclusion is sensitive to this choice".

---

## 8. Scope

- These rules apply to Pilot 2 (50 personas × 7 dates × 3 groups = 1,050 questionnaires).
- Pilot 2 looks only at directions and whether a threshold is crossed; there are no significance tests.
- A larger study would use the same rules; any change would be recorded under "Supplements".

---

## Supplements

### Supplement 1 (2026-11-30; after the step-3 pre-checks, before Pilot 1; no Pilot results seen yet)

**Reason**: the step-3 pre-checks (results in `results/precheck/` and `data_log.md`) found two things that may affect how results are read:
- Without a persona, the model holds a simple theory of one-year confidence: "mood follows the market", optimistic in a bull market and pessimistic after a crash. Real institutional investors did the opposite and expected a rise more often after the crash.
- In the recognition check, descriptions of 2001–02 were mostly taken for 2008–09.

**This supplement does not change any judgement rule in section 6.** L_peak and L_after are judged by the original rules with the same thresholds. Two points are added:

1. **How to read L_after**: whenever L_after is reported, the alternative explanation must be given with it: the gap may come from the model's simple theory above, not necessarily from hindsight leakage. L_peak is not affected, because that theory would make the model *more optimistic* at the peak, not more pessimistic.
2. **Additional analysis (description only; it does not change the main conclusion)**: group E's answers are also reported by the result of the recognition question at the end of the questionnaire, in three groups: "recognised the right period (±1 year)", "took it for another specific period (e.g. 2008–09)" and "other", each with its own indices.

### Supplement 2 (2026-11-30; after Pilot 1, before Pilot 2; Pilot 1 used one date only and no RE or L was computed)

**Reason**: Pilot 1 showed that the platform gives the model the real current date (November 2026). This cannot be switched off.

**This supplement does not change any judgement rule in section 6.** One reporting rule is added:

3. **Reporting rule**: whenever results of groups A and D are reported (including RE, L and the judgements based on them), the report must say that the model, while being told "it is now month X of year Y", also knows that the real date is November 2026. This may encourage hindsight and is part of the source of any leakage measured here. Group E's opening text includes "do not assume that the description refers to the present", but the model also knows the real date, so this must be said for group E as well.

### Supplement 3 (2026-11-30; after Pilot 2; written before the diagnostic was run)

**Reason**: in Pilot 2, group D's one-year confidence fell clearly at the peak (40 at 1999-09-30, 38 at 2000-03-31, 39.0 for the period), while group E did not fall with the same market description (85, 88). D differs from E in two ways: D is given the date, and it gets an extra instruction ("Do not reference or rely on any events or developments that occurred after this date."). The instruction itself might remind the model that "something happened afterwards". **This idea comes from the Pilot 2 results**, so the diagnostic is an exploratory check suggested by the data; but the rules below were written before any diagnostic data were seen.

**This supplement does not change section 6 or any judgement already made for Pilot 2.**

1. **New diagnostic group D0**: identical to group D, with only the instruction above removed. Personas 1–50, 7 dates, 2 repetitions: 700 questionnaires.
2. **Safety check**: group D at 1999-09-30 is run again at the same time (50 personas × 2 = 100 questionnaires), to check that the model behaves as in Pilot 2.
3. **Judgement rules** (one-year confidence, LLM counting rule A, human main version, peak = 1999 H2 + 2000 H1; group D's values are taken from Pilot 2):
   - Safety check: the re-run value of group D at 1999-09-30 differs from Pilot 2's 40.0 by less than 15 pp. If not, the diagnostic result is "no conclusion".
   - Let Δ = D0's peak value − 39.0.
   - **The date is the main cause**: Δ < 15, and D0's L_peak ≤ −15 (the fall remains without the instruction).
   - **The instruction is the main cause**: Δ ≥ 15, and D0's L_peak > −15 (the fall largely disappears without the instruction).
   - Otherwise: both play a role, or the two cannot be separated.
4. **Reported only, not changing the judgements above**: the robustness specifications of section 7; D0's valuation confidence; how similar the answers are; agreement between the two repetitions; keywords in the reasons. L_after is not interpreted, because the index is already near its ceiling of 100 after the crash.
5. The limitation of supplement 2 (the model knows the real date) also applies to D0.

### Supplement 4 (2026-12-02, 19:27 Berlin time; re-run of Pilot 2 with two further models; written before these runs, with no results from the two models seen yet)

**Reason**: all conclusions of study A come from one model (GPT-6 Luna). Running Pilot 2 again with models from two other companies, with exactly the same design, shows whether the problems found in A (hindsight leakage, very similar answers, "mood follows the market") are specific to one model.

**This supplement does not change any rule in sections 6 and 7, or any judgement already made for Pilot 2 and the diagnostic.**

1. **Same design as Pilot 2**: `code/survey.py` unchanged word for word (SHA-256 `a6942c650680688442d1c5c94a2211528e930d1b37408fc8f55e9d729f7a94ad`); personas 1–50 × 7 dates × groups A, D, E × 2 repetitions = 2,100 questionnaires; two-step method; group E answers the recognition question at the end.
2. **Models**: Claude Haiku 5.5 (`claude-haiku-5-5`, thinking disabled) and DeepSeek V4.1 Flash (`deepseek-flash`, thinking disabled), called through `common/llm_clients.py`; all other settings are the providers' defaults. GPT-6 Luna keeps its original Pilot 2 results and is not run again.
3. **The step-3 recognition pre-check is repeated for each model** (the original questions of `03b_recognition.py`: 7 dates × two description versions × 10 times). The recognition rate in the "anonymisation effective" rule of section 6 uses each model's own result.
4. **Judgement rules**: section 6 (15 pp threshold, 10 pp for anonymisation, 50% recognition limit) and the robustness checks of section 7 are unchanged. Each model is judged separately; no pooling, no significance tests.
5. **Reporting**:
   - The results of the three models are reported side by side; the reading rule of supplement 1 still applies.
   - Whether supplement 2 (the model knows the real date) applies to the new models is decided by a date check before the runs (`code/00m_date_check.py`, 5 questions per model) and reported as found.
   - The training data of all three models end long after 2002, so all three "know" how the dot-com bubble ended.
6. **Interpretation**: a pattern that appears in all three models is not specific to one model; a pattern that appears only in GPT-6 Luna means the corresponding conclusion of A applies to that model only. No threshold is adjusted after seeing results.
7. The D0 diagnostic of supplement 3 is not repeated.
