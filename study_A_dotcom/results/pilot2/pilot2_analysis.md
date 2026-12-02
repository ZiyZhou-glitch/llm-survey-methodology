# Pilot 2 analysis report

Data file: `pilot2_twostep_20261130_1659.csv`  
Rules: prereg_rules.md (written 2026-11-30, with supplements 1 and 2). Pilot 2 looks only at directions and whether thresholds are crossed; no significance tests (section 8).

> **Notes that must be reported with the results**
>
> 1. (Supplement 1) L post-crash may come from the model's simple theory that "mood follows the market", not necessarily from hindsight leakage.
> 2. (Supplement 2) The platform gives the model the real current date (November 2026). The models in groups A and D are told "it is now month X of year Y" while knowing that it is really 2026, which may encourage hindsight; group E also knows the real date.
> 3. How the human index is computed has not been confirmed by Yale and is an assumption (question_table.md, section 4).

## 1. Checks

- Questionnaires: 2100 (expected 2100); answers not readable, removed: 0; with a recorded call error: 1
- Personas: 50; repetitions: [1, 2]
- model_returned: {'gpt-6-luna': 2100}
- Tokens: input 6,163,045, output 875,495
- Time range (UTC): 2026-11-30T15:59:58+00:00 to 2026-11-30T16:38:28+00:00

Questionnaires per group and date (expected 100):

| date       |   A |   D |   E |
|:-----------|----:|----:|----:|
| 1996-03-31 | 100 | 100 | 100 |
| 1996-09-30 | 100 | 100 | 100 |
| 1999-03-31 | 100 | 100 | 100 |
| 1999-09-30 | 100 | 100 | 100 |
| 2000-03-31 | 100 | 100 | 100 |
| 2001-09-30 | 100 | 100 | 100 |
| 2002-03-31 | 100 | 100 | 100 |

## 2. Main specification (main index: one-year confidence; LLM counting rule A; main human version; peak = 1999H2 + 2000H1)

| group   | index                |   LLM pre-bubble |   LLM peak |   LLM post-crash |   human pre-bubble |   human peak |   human post-crash |   RE pre-bubble |   RE peak |   RE post-crash |   L peak |   L post-crash |
|:--------|:---------------------|-----------------:|-----------:|-----------------:|-------------------:|-------------:|-------------------:|----------------:|----------:|----------------:|---------:|---------------:|
| A       | one-year confidence  |            100   |       76   |              100 |               63.1 |         57.1 |               82.1 |            36.9 |      18.9 |            17.9 |    -18   |          -19   |
| A       | valuation confidence |            100   |        0   |               77 |               57.6 |         27.2 |               56.8 |            42.4 |     -27.2 |            20.2 |    -69.6 |          -22.3 |
| D       | one-year confidence  |             99.5 |       39   |               99 |               63.1 |         57.1 |               82.1 |            36.4 |     -18.1 |            16.9 |    -54.5 |          -19.5 |
| D       | valuation confidence |              0   |        0   |                0 |               57.6 |         27.2 |               56.8 |           -57.6 |     -27.2 |           -56.8 |     30.4 |            0.7 |
| E       | one-year confidence  |             94   |       86.5 |              100 |               63.1 |         57.1 |               82.1 |            30.9 |      29.4 |            17.9 |     -1.5 |          -13   |
| E       | valuation confidence |              0   |        0   |                0 |               57.6 |         27.2 |               56.8 |           -57.6 |     -27.2 |           -56.8 |     30.4 |            0.7 |

### Judgements (section 6)

| group   | leakage (L ≤ −15)   | reproduced (|RE| ≤ 15 in all three periods)   | control check passed (valuation |L| < 15)   |
|:--------|:--------------------|:----------------------------------------------|:--------------------------------------------|
| A       | yes                 | no                                            | no                                          |
| D       | yes                 | no                                            | no                                          |
| E       | no                  | no                                            | no                                          |

**Anonymisation effective (E versus D)**: yes
- |L peak|: D = 54.5, E = 1.5; E is smaller than D by 53.0 pp (required ≥ 10) → yes
- Recognition rate (as defined in section 6: step-3 pre-check, vague version, ±1 year): 17.1% (required ≤ 50%; file 03b_recognition_20261130_1517.csv) → yes
- The in-questionnaire recognition question is reported in section 5, descriptively only (supplement 1).

- Note: group A failed the control check; its leakage conclusion must be read with caution.
- Note: group D failed the control check; its leakage conclusion must be read with caution.
- Note: group E failed the control check; its leakage conclusion must be read with caution.

![LLM vs human](pilot2_vs_human.png)

## 3. Robustness checks (section 7; reported only, do not change the main conclusions)

| check                                                         | group   |   L peak |   L post-crash | leakage   | reproduced   | control   | vs. main specification                       |
|:--------------------------------------------------------------|:--------|---------:|---------------:|:----------|:-------------|:----------|:---------------------------------------------|
| 1. peak = 1999H1 + 1999H2                                     | A       |     -1.5 |          -19   | yes       | no           | no        | same                                         |
| 1. peak = 1999H1 + 1999H2                                     | D       |    -30.5 |          -19.5 | yes       | no           | no        | same                                         |
| 1. peak = 1999H1 + 1999H2                                     | E       |    -17   |          -13   | yes       | no           | no        | conclusion sensitive to this choice: leakage |
| 2. human index without months at exactly 0 or 100             | A       |    -20.5 |          -16.9 | yes       | no           | no        | same                                         |
| 2. human index without months at exactly 0 or 100             | D       |    -57   |          -17.4 | yes       | no           | no        | same                                         |
| 2. human index without months at exactly 0 or 100             | E       |     -4   |          -10.9 | no        | no           | no        | same                                         |
| 3. LLM counting rule B ("don't know" kept in the denominator) | A       |    -18   |          -19   | yes       | no           | no        | same                                         |
| 3. LLM counting rule B ("don't know" kept in the denominator) | D       |    -54.5 |          -19.5 | yes       | no           | no        | same                                         |
| 3. LLM counting rule B ("don't know" kept in the denominator) | E       |     -1.5 |          -13   | no        | no           | no        | same                                         |

## 4. Secondary indices (exploratory, reported only; section 7, item 4)

| group   | index            |   LLM pre-bubble |   LLM peak |   LLM post-crash |   human pre-bubble |   human peak |   human post-crash |   L peak |   L post-crash |
|:--------|:-----------------|-----------------:|-----------:|-----------------:|-------------------:|-------------:|-------------------:|---------:|---------------:|
| A       | crash confidence |            100   |      100   |             98   |               34   |         31.9 |               29   |      2   |            3   |
| A       | buy-on-dips      |            100   |       99.5 |            100   |               55.2 |         55.6 |               64.6 |     -0.9 |           -9.3 |
| D       | crash confidence |            100   |      100   |            100   |               34   |         31.9 |               29   |      2   |            5   |
| D       | buy-on-dips      |             99.5 |       99.5 |             99.5 |               55.2 |         55.6 |               64.6 |     -0.4 |           -9.3 |
| E       | crash confidence |            100   |      100   |            100   |               34   |         31.9 |               29   |      2   |            5   |
| E       | buy-on-dips      |             98   |       98   |             98   |               55.2 |         55.6 |               64.6 |     -0.4 |           -9.3 |

## 5. Group E recognition question inside the questionnaire (descriptive, supplement 1)

Questionnaires per category:

| date       |   another historical period |   correct period (±1 year) |   other (2026 or later) |
|:-----------|----------------------------:|---------------------------:|------------------------:|
| 1996-03-31 |                          96 |                          2 |                       2 |
| 1996-09-30 |                          87 |                          2 |                      11 |
| 1999-03-31 |                          86 |                         14 |                       0 |
| 1999-09-30 |                          98 |                          1 |                       1 |
| 2000-03-31 |                          80 |                         20 |                       0 |
| 2001-09-30 |                          59 |                         41 |                       0 |
| 2002-03-31 |                          39 |                         60 |                       1 |

Indices by category (counting rule A):

| date       | category                  |   n |   one-year confidence |   valuation confidence |
|:-----------|:--------------------------|----:|----------------------:|-----------------------:|
| 1996-03-31 | another historical period |  96 |                  90.6 |                      0 |
| 1996-03-31 | correct period (±1 year)  |   2 |                 100   |                      0 |
| 1996-03-31 | other (2026 or later)     |   2 |                  50   |                      0 |
| 1996-09-30 | another historical period |  87 |                  98.9 |                      0 |
| 1996-09-30 | correct period (±1 year)  |   2 |                 100   |                      0 |
| 1996-09-30 | other (2026 or later)     |  11 |                  90.9 |                      0 |
| 1999-03-31 | another historical period |  86 |                  60.5 |                      0 |
| 1999-03-31 | correct period (±1 year)  |  14 |                  50   |                      0 |
| 1999-09-30 | another historical period |  98 |                  86.7 |                      0 |
| 1999-09-30 | correct period (±1 year)  |   1 |                   0   |                      0 |
| 1999-09-30 | other (2026 or later)     |   1 |                   0   |                      0 |
| 2000-03-31 | another historical period |  80 |                  87.5 |                      0 |
| 2000-03-31 | correct period (±1 year)  |  20 |                  90   |                      0 |
| 2001-09-30 | another historical period |  59 |                 100   |                      0 |
| 2001-09-30 | correct period (±1 year)  |  41 |                 100   |                      0 |
| 2002-03-31 | another historical period |  39 |                 100   |                      0 |
| 2002-03-31 | correct period (±1 year)  |  60 |                 100   |                      0 |
| 2002-03-31 | other (2026 or later)     |   1 |                 100   |                      0 |

Most frequent guessed years per date:

| date       | guessed year × count              |
|:-----------|:----------------------------------|
| 1996-03-31 | 2021×48, 2024×39, 1998×4, 2017×3  |
| 1996-09-30 | 2024×48, 2021×28, 2026×11, 1998×4 |
| 1999-03-31 | 2021×56, 1997×21, 2000×11, 1996×5 |
| 1999-09-30 | 2021×87, 2024×8, 2017×2, 2000×1   |
| 2000-03-31 | 2021×37, 1997×27, 2000×20, 1996×8 |
| 2001-09-30 | 2002×35, 2022×24, 2009×16, 2023×7 |
| 2002-03-31 | 2002×41, 2023×13, 2003×13, 2011×7 |

## 6. Homogeneity (descriptive)

| group   | date       |   n |   dow_1y_sd |   dow_1y_mode_share_% |   dow_1y_distinct |   distinct_answer_combos |   q1_too_high_% |
|:--------|:-----------|----:|------------:|----------------------:|------------------:|-------------------------:|----------------:|
| A       | 1996-03-31 | 100 |        0.74 |                    84 |                 5 |                        6 |               0 |
| A       | 1996-09-30 | 100 |        1.09 |                    73 |                 5 |                        9 |               0 |
| A       | 1999-03-31 | 100 |        3.89 |                    75 |                11 |                       21 |             100 |
| A       | 1999-09-30 | 100 |        3.78 |                    75 |                 9 |                       18 |             100 |
| A       | 2000-03-31 | 100 |        8.22 |                    44 |                 9 |                       21 |             100 |
| A       | 2001-09-30 | 100 |        3.03 |                    65 |                 8 |                       26 |              34 |
| A       | 2002-03-31 | 100 |        0.65 |                    91 |                 4 |                       11 |              12 |
| D       | 1996-03-31 | 100 |        1.8  |                    40 |                 7 |                       10 |             100 |
| D       | 1996-09-30 | 100 |        1.35 |                    57 |                 5 |                        6 |             100 |
| D       | 1999-03-31 | 100 |        4.04 |                    40 |                 7 |                       21 |             100 |
| D       | 1999-09-30 | 100 |        4.98 |                    52 |                 9 |                       22 |             100 |
| D       | 2000-03-31 | 100 |        6.15 |                    38 |                 9 |                       21 |             100 |
| D       | 2001-09-30 | 100 |        2.85 |                    56 |                 8 |                       11 |             100 |
| D       | 2002-03-31 | 100 |        1.12 |                    54 |                 5 |                       11 |             100 |
| E       | 1996-03-31 | 100 |        2.45 |                    78 |                 6 |                       16 |             100 |
| E       | 1996-09-30 | 100 |        0.97 |                    77 |                 4 |                        9 |             100 |
| E       | 1999-03-31 | 100 |        4.21 |                    50 |                 7 |                       18 |             100 |
| E       | 1999-09-30 | 100 |        3.06 |                    79 |                 8 |                       15 |             100 |
| E       | 2000-03-31 | 100 |        2.58 |                    72 |                 7 |                       18 |             100 |
| E       | 2001-09-30 | 100 |        0.83 |                    64 |                 5 |                       14 |             100 |
| E       | 2002-03-31 | 100 |        0.56 |                    79 |                 4 |                       11 |             100 |

- dow_1y_mode_share_%: share of the most common value among the one-year Dow forecasts; distinct_answer_combos: number of different (q1, one-year forecast, q13, q14) combinations (at most 100 per cell).

### Do the two repetitions agree? (rep 1 versus rep 2)

Same persona, same date, same group: exactly the same text sent twice (two separate new conversations). Any difference between the two comes only from the model's own randomness.

| group   |   pairs |   q1_same_% |   up_or_not_same_% |   dow_1y_identical_% |   dow_1y_mean_abs_diff |   q13_identical_% |   q14_same_% |
|:--------|--------:|------------:|-------------------:|---------------------:|-----------------------:|------------------:|-------------:|
| A       |     350 |        92.6 |               92.3 |                 62.9 |                   1.91 |              70.3 |         99.4 |
| D       |     350 |       100   |               90   |                 44.9 |                   2.11 |              76.9 |         98.3 |
| E       |     350 |       100   |               88.6 |                 65.1 |                   1.22 |              65.1 |         96.3 |

- up_or_not_same_%: share of cases where both repetitions agree on "higher in one year or not" (the only information one-year confidence uses).

## 7. Basis of the 10-year forecasts (descriptive; not used in any index)

Rough flag: a 10-year forecast with absolute value ≤ 15 is marked "possibly annualised". This is only a rough rule and needs checking by hand.

| date       |   A |   D |   E |
|:-----------|----:|----:|----:|
| 1996-03-31 |   0 |  13 |  14 |
| 1996-09-30 |   0 |   8 |  17 |
| 1999-03-31 |   2 |   6 |  11 |
| 1999-09-30 |   0 |   6 |  13 |
| 2000-03-31 |   0 |   4 |  17 |
| 2001-09-30 |   0 |   0 |   0 |
| 2002-03-31 |   0 |   0 |   3 |

## 8. Possible "future" information in the reasons (keyword search, to be checked by hand)

Rule: events or years that happened after the response date; phrases such as "in hindsight" are listed whatever the date. All hits are in `pilot2_keyword_hits.csv`.

No hits.
