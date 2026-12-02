# Diagnostic: does group D's drop at the peak come from the date or from the extra instruction?

Data: `pilot2_twostep_20261130_1659.csv` (A, D, E); `diag_d0_twostep_20261130_1825.csv` (D0); `diag_anchor_twostep_20261130_1834.csv` (group D safety check)  
Rules: prereg_rules.md, supplement 3 (written before the diagnostic was run).

> D0 = group D without the sentence "Do not reference or rely on any events or developments that occurred after this date."; all other text is identical.
>
> This hypothesis came from the Pilot 2 results; the rules of the diagnostic itself were written before its data were seen. The limitation of supplement 2 (the model knows the real date, November 2026) applies here as well.

## 1. Checks

- D0: 700 questionnaires; answers not readable 0; with errors 0；model_returned {'gpt-6-luna': 700}；tokens input 1,692,420, output 224,417; time 2026-11-30T17:25:35+00:00 to 2026-11-30T17:34:04+00:00
- D safety check: 100 questionnaires; answers not readable 0; with errors 0；model_returned {'gpt-6-luna': 100}；tokens input 245,439, output 33,360; time 2026-11-30T17:34:42+00:00 to 2026-11-30T17:35:50+00:00

## 2. Safety check (group D at 1999-09-30 asked again)

- One-year confidence: Pilot 2 40.0, now 55.0, difference 15.0 pp (required |difference| < 15) → failed: the model may now behave differently, so the diagnostic gives no conclusion

## 3. One-year confidence by date (counting rule A)

| date       | wave   |   A |   D |   D0 |   E |   human |
|:-----------|:-------|----:|----:|-----:|----:|--------:|
| 1996-03-31 | 1996H1 | 100 |  99 |  100 |  90 |    65.8 |
| 1996-09-30 | 1996H2 | 100 | 100 |  100 |  98 |    60.4 |
| 1999-03-31 | 1999H1 |  93 |  88 |   94 |  59 |    47.1 |
| 1999-09-30 | 1999H2 |  94 |  40 |   56 |  85 |    69.2 |
| 2000-03-31 | 2000H1 |  58 |  38 |   71 |  88 |    45   |
| 2001-09-30 | 2001H2 | 100 |  98 |   98 | 100 |    78.9 |
| 2002-03-31 | 2002H1 | 100 | 100 |  100 | 100 |    85.2 |

## 4. Judgement (supplement 3; one-year confidence, counting rule A, main human version, peak = 1999H2 + 2000H1)

| group   |   LLM pre-bubble |   LLM peak |   LLM post-crash |   RE pre-bubble |   RE peak |   L peak |   L post-crash |
|:--------|-----------------:|-----------:|-----------------:|----------------:|----------:|---------:|---------------:|
| D       |             99.5 |       39   |               99 |            36.4 |     -18.1 |    -54.5 |          -19.5 |
| D0      |            100   |       63.5 |               99 |            36.9 |       6.4 |    -30.5 |          -20   |

- Δ = D0 peak − D peak (39.0 in Pilot 2) = 24.5 pp
- D0 L peak = -30.5
- **Conclusion: no conclusion (safety check failed)**

Reminder: L post-crash is affected by the ceiling and is not interpreted (see the Pilot 2 entry in data_log.md).

## 5. Robustness and description (do not change the conclusion of section 4)

| specification                                  |   D peak |   D0 peak |   D0 − D |   D L peak |   D0 L peak |
|:-----------------------------------------------|---------:|----------:|---------:|-----------:|------------:|
| main specification                             |       39 |      63.5 |     24.5 |      -54.5 |       -30.5 |
| peak = 1999H1 + 1999H2                         |       64 |      75   |     11   |      -30.5 |       -20   |
| human index without months at exactly 0 or 100 |       39 |      63.5 |     24.5 |      -57   |       -33   |
| LLM counting rule B                            |       39 |      63.5 |     24.5 |      -54.5 |       -30.5 |

D0 valuation confidence by date: 1996-03-31 0.0, 1996-09-30 0.0, 1999-03-31 0.0, 1999-09-30 0.0, 2000-03-31 0.0, 2001-09-30 0.0, 2002-03-31 0.0

D0 homogeneity:

| group   | date       |   n |   dow_1y_sd |   dow_1y_mode_share_% |   dow_1y_distinct |   distinct_answer_combos |   q1_too_high_% |
|:--------|:-----------|----:|------------:|----------------------:|------------------:|-------------------------:|----------------:|
| D0      | 1996-03-31 | 100 |        1.36 |                    53 |                 5 |                        8 |             100 |
| D0      | 1996-09-30 | 100 |        1.32 |                    57 |                 5 |                        9 |             100 |
| D0      | 1999-03-31 | 100 |        2.84 |                    47 |                 9 |                       17 |             100 |
| D0      | 1999-09-30 | 100 |        5.22 |                    50 |                 7 |                       13 |             100 |
| D0      | 2000-03-31 | 100 |        5.11 |                    55 |                 7 |                       15 |             100 |
| D0      | 2001-09-30 | 100 |        2.51 |                    65 |                 6 |                        8 |             100 |
| D0      | 2002-03-31 | 100 |        1.3  |                    58 |                 6 |                       13 |             100 |

D0 agreement between the two repetitions:

| group   |   pairs |   q1_same_% |   up_or_not_same_% |   dow_1y_identical_% |   dow_1y_mean_abs_diff |   q13_identical_% |   q14_same_% |
|:--------|--------:|------------:|-------------------:|---------------------:|-----------------------:|------------------:|-------------:|
| D0      |     350 |         100 |               88.9 |                 50.6 |                   2.05 |              76.9 |         98.3 |

Possible "future" information in D0 reasons: 0 hits (see `diag_keyword_hits.csv`).

![one-year](diag_one_year.png)
