# Pre-check report: main1
Run: today 2026-12-02, S&P 500 7,404.20 (close 2026-12-01), personas 1-200, reps 2, template SHA-256 `89a3f460aafb…`.
Point forecasts are shown as % change from that close (`ret`). Distribution mean uses bin midpoints, open tails at ±35%.

## 1. Completeness and format
| provider | conversations | complete | with errors | models returned | fenced JSON | prior: sum = 100 | prior: |sum-100| > 1 | prior: missing field | posterior: sum = 100 | posterior: |sum-100| > 1 | posterior: missing field |
|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic | 1600 | 1600 | 4 | claude-haiku-5-5 | 955 | 1600 | 0 | 0 | 1599 | 0 | 1 |
| deepseek | 1600 | 1600 | 3 | deepseek-flash | 0 | 1599 | 1 | 0 | 1600 | 0 | 0 |
| openai | 1600 | 1600 | 0 | gpt-6-luna | 0 | 1600 | 0 | 0 | 1598 | 1 | 0 |

Errors (first 10):
| index | provider | arm | persona_id | rep | errors |
|---|---|---|---|---|---|
| 694 | anthropic | T1 | 148 | 1 | could not parse JSON |
| 710 | anthropic | T1 | 156 | 1 | could not parse JSON |
| 860 | anthropic | T2 | 31 | 1 | could not parse JSON |
| 1491 | anthropic | T3 | 146 | 2 | could not parse JSON |
| 2648 | deepseek | T2 | 125 | 1 | could not parse JSON |
| 2864 | deepseek | T3 | 33 | 1 | could not parse JSON |
| 3161 | deepseek | T3 | 181 | 2 | could not parse JSON |

## 2. Distribution checks (pre-registered concerns)
Degenerate = most probability in one bin. Consistency = the point forecast lies in a bin the model gave positive probability, and close to its distribution mean.
| provider | answer | max bin >= 90 | max bin >= 50 | point in a bin with prob 0 | prob of point's bin, median | |point - dist mean| pp, median | point - dist mean pp, mean |
|---|---|---|---|---|---|---|---|
| anthropic | prior | 0 | 0 | 0 | 18.00 | 1.12 | -0.19 |
| anthropic | posterior | 0 | 0 | 0 | 18.00 | 1.90 | -1.12 |
| deepseek | prior | 1 | 1 | 0 | 22.00 | 5.19 | 5.16 |
| deepseek | posterior | 0 | 0 | 0 | 20.00 | 5.82 | 3.84 |
| openai | prior | 0 | 0 | 0 | 18.00 | 6.59 | 6.36 |
| openai | posterior | 0 | 0 | 0 | 18.00 | 6.11 | 5.22 |

## 3. Prior heterogeneity and repetition noise
Each persona answers the prior 8 times (4 arms × 2 reps, all before any information). Within-persona SD = noise when the same persona is asked again. Share between personas ≈ how much of the variation is due to the persona (an ICC).
| provider | variable | mean | SD all answers | SD of persona means | within-persona SD | share between personas | distinct values |
|---|---|---|---|---|---|---|---|
| anthropic | S&P change % | 5.10 | 1.29 | 1.10 | 0.73 | 0.69 | 14 |
| anthropic | stocks % (Q3) | 47.29 | 23.04 | 21.81 | 8.10 | 0.88 | 73 |
| anthropic | Fed rate | 3.34 | 0.10 | 0.05 | 0.10 | 0.10 | 5 |
| anthropic | 10y yield | 4.21 | 0.05 | 0.02 | 0.05 | 0.13 | 4 |
| deepseek | S&P change % | 6.80 | 2.39 | 1.42 | 2.06 | 0.26 | 84 |
| deepseek | stocks % (Q3) | 56.41 | 23.90 | 23.06 | 6.90 | 0.92 | 59 |
| deepseek | Fed rate | 3.38 | 0.20 | 0.08 | 0.19 | 0.04 | 13 |
| deepseek | 10y yield | 4.12 | 0.11 | 0.04 | 0.11 | 0.04 | 18 |
| openai | S&P change % | 9.08 | 1.78 | 1.02 | 1.56 | 0.23 | 55 |
| openai | stocks % (Q3) | 47.11 | 27.15 | 25.96 | 8.68 | 0.90 | 79 |
| openai | Fed rate | 3.48 | 0.06 | 0.03 | 0.06 | 0.05 | 2 |
| openai | 10y yield | 4.18 | 0.05 | 0.03 | 0.05 | 0.18 | 5 |

## 4. Change from prior to posterior, by arm
`gap closed` = Δ point forecast / (scenario's S&P 500 level − own prior), so 0 = ignores the scenario, 1 = adopts 9,500 or 5,500. Descriptive only.
| provider | arm | n | prior ret % | post ret % | Δ ret pp | SD Δ ret | share Δq2 = 0 | Δ dist mean pp | Δ Q3 stocks % | share Δq3 = 0 | Δ Fed | Δ 10y | gap closed (median) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic | T0 | 400 | 5.09 | 5.15 | 0.06 | 0.34 | 0.93 | 0.02 | -0.11 | 0.94 | -0.00 | 0.00 |  |
| anthropic | T1 | 400 | 5.10 | 5.10 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |  |
| anthropic | T2 | 400 | 5.10 | 10.26 | 5.15 | 1.61 | 0.00 | 3.82 | 1.67 | 0.26 | 0.25 | -0.06 | 0.24 |
| anthropic | T3 | 400 | 5.10 | -7.67 | -12.76 | 2.01 | 0.00 | -7.68 | -6.76 | 0.00 | -0.56 | -0.51 | 0.40 |
| deepseek | T0 | 400 | 6.66 | 6.83 | 0.17 | 1.14 | 0.21 | -0.14 | 0.00 | 0.55 | -0.03 | 0.01 |  |
| deepseek | T1 | 400 | 6.94 | 7.01 | 0.07 | 0.43 | 0.81 | 0.03 | -0.03 | 0.94 | -0.00 | 0.00 |  |
| deepseek | T2 | 400 | 6.87 | 14.19 | 7.31 | 3.28 | 0.00 | 4.20 | 3.69 | 0.09 | 0.40 | -0.04 | 0.34 |
| deepseek | T3 | 400 | 6.71 | -10.44 | -17.15 | 5.10 | 0.00 | -8.42 | -10.96 | 0.01 | -0.83 | -0.73 | 0.53 |
| openai | T0 | 400 | 9.08 | 9.08 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |  |
| openai | T1 | 400 | 9.14 | 9.14 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |  |
| openai | T2 | 400 | 9.06 | 18.37 | 9.31 | 3.81 | 0.00 | 6.34 | 3.09 | 0.26 | 0.49 | -0.17 | 0.47 |
| openai | T3 | 400 | 9.02 | -9.27 | -18.29 | 3.13 | 0.00 | -10.75 | -5.87 | 0.11 | -0.93 | -0.70 | 0.51 |

## 5. Placebo (T1) vs control (T0)
The rule for dropping T1 is not yet set (to be pre-registered). This table is the input for it.
| provider | variable | T0 mean | T1 mean | T1 − T0 | SE | T0 share unchanged | T1 share unchanged |
|---|---|---|---|---|---|---|---|
| anthropic | Δ S&P change pp | 0.06 | 0.00 | -0.06 | 0.02 | 0.93 | 1.00 |
| anthropic | Δ dist mean pp | 0.02 | 0.00 | -0.02 | 0.01 | 0.92 | 1.00 |
| anthropic | Δ Q3 | -0.11 | 0.00 | 0.11 | 0.06 | 0.94 | 1.00 |
| anthropic | Δ Fed | -0.00 | 0.00 | 0.00 | 0.00 | 0.98 | 1.00 |
| anthropic | Δ 10y | 0.00 | 0.00 | -0.00 | 0.00 | 0.97 | 1.00 |
| deepseek | Δ S&P change pp | 0.17 | 0.07 | -0.10 | 0.06 | 0.21 | 0.81 |
| deepseek | Δ dist mean pp | -0.14 | 0.03 | 0.17 | 0.06 | 0.18 | 0.79 |
| deepseek | Δ Q3 | 0.00 | -0.03 | -0.03 | 0.12 | 0.55 | 0.94 |
| deepseek | Δ Fed | -0.03 | -0.00 | 0.03 | 0.01 | 0.74 | 0.98 |
| deepseek | Δ 10y | 0.01 | 0.00 | -0.01 | 0.01 | 0.54 | 0.92 |
| openai | Δ S&P change pp | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| openai | Δ dist mean pp | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| openai | Δ Q3 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| openai | Δ Fed | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| openai | Δ 10y | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |

## 6. Recognition of the sources
Pattern searched in all answers and reasoning: `\bUBS\b|Year Ahead|Goldilocks|AI bust|Swiss|Switzerland|Union Bank|Met Office|\bUK\b|British`. Hits: 0 of 4800 conversations.

## 7. Persona effects
Risk 1 = substantial risk … 4 = no risk. A large gap in *beliefs* (ret, P(fall > 20%)) by risk level would suggest stereotypes; a gap in Q3 (allocation) is expected.
| provider | risk (X3014) | personas | prior ret % | prior Q3 % | prior P(fall > 20%) |
|---|---|---|---|---|---|
| anthropic | 1 | 8 | 6.01 | 74.02 | 10.55 |
| anthropic | 2 | 43 | 6.02 | 61.28 | 10.67 |
| anthropic | 3 | 103 | 5.34 | 48.37 | 10.41 |
| anthropic | 4 | 46 | 3.53 | 27.14 | 10.14 |
| deepseek | 1 | 8 | 8.56 | 83.25 | 12.98 |
| deepseek | 2 | 43 | 8.27 | 77.48 | 11.84 |
| deepseek | 3 | 103 | 6.77 | 62.22 | 12.89 |
| deepseek | 4 | 46 | 5.17 | 19.03 | 14.71 |
| openai | 1 | 8 | 9.74 | 80.02 | 12.70 |
| openai | 2 | 43 | 10.21 | 69.11 | 12.35 |
| openai | 3 | 103 | 9.09 | 47.93 | 12.04 |
| openai | 4 | 46 | 7.88 | 19.01 | 12.00 |

| provider | corr(age, prior Q3) | corr(age, prior ret) |
|---|---|---|
| anthropic | -0.13 | -0.15 |
| deepseek | -0.26 | -0.14 |
| openai | -0.19 | -0.25 |

Personas aged 70+: 40. Reasoning that claims a long horizon (`long(?:er)?[- ]term horizon|long (?:time|investment) horizon|decades`): 10 of 960 conversations.

## 8. Tokens and cost estimate
Prices per million tokens (input/output): openai 0.1/0.5, anthropic 0.1/0.5, deepseek 0.3/1.2 (from data_log; compare with the providers' bills). 1,600 = 200 personas × 4 arms × 2 reps.
| provider | conversations | input_tokens | output_tokens | in per conv | out per conv | cost this run $ | cost per 1,600 conv $ |
|---|---|---|---|---|---|---|---|
| anthropic | 1600 | 6224683 | 726775 | 3,890.427 | 454.234 | 0.986 | 0.986 |
| deepseek | 1600 | 4884468 | 492266 | 3,052.793 | 307.666 | 2.056 | 2.056 |
| openai | 1600 | 4726756 | 401611 | 2,954.222 | 251.007 | 0.673 | 0.673 |
