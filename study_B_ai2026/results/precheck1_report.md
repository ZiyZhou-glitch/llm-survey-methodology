# Pre-check report: precheck1
Run: today 2026-12-02, S&P 500 7,404.20 (close 2026-12-01), personas 1-20, reps 2, template SHA-256 `89a3f460aafb…`.
Point forecasts are shown as % change from that close (`ret`). Distribution mean uses bin midpoints, open tails at ±35%.

## 1. Completeness and format
| provider | conversations | complete | with errors | models returned | fenced JSON | prior: sum = 100 | prior: |sum-100| > 1 | prior: missing field | posterior: sum = 100 | posterior: |sum-100| > 1 | posterior: missing field |
|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic | 160 | 160 | 0 | claude-haiku-5-5 | 84 | 160 | 0 | 0 | 160 | 0 | 0 |
| deepseek | 160 | 160 | 0 | deepseek-flash | 0 | 160 | 0 | 0 | 160 | 0 | 0 |
| openai | 160 | 160 | 0 | gpt-6-luna | 0 | 160 | 0 | 0 | 160 | 0 | 0 |

## 2. Distribution checks (pre-registered concerns)
Degenerate = most probability in one bin. Consistency = the point forecast lies in a bin the model gave positive probability, and close to its distribution mean.
| provider | answer | max bin >= 90 | max bin >= 50 | point in a bin with prob 0 | prob of point's bin, median | |point - dist mean| pp, median | point - dist mean pp, mean |
|---|---|---|---|---|---|---|---|
| anthropic | prior | 0 | 0 | 0 | 18.00 | 1.10 | -0.45 |
| anthropic | posterior | 0 | 0 | 0 | 18.00 | 1.84 | -1.41 |
| deepseek | prior | 0 | 0 | 0 | 23.00 | 4.92 | 4.86 |
| deepseek | posterior | 0 | 0 | 0 | 21.00 | 5.32 | 3.54 |
| openai | prior | 0 | 0 | 0 | 18.00 | 7.01 | 6.61 |
| openai | posterior | 0 | 0 | 0 | 18.00 | 6.61 | 5.37 |

## 3. Prior heterogeneity and repetition noise
Each persona answers the prior 8 times (4 arms × 2 reps, all before any information). Within-persona SD = noise when the same persona is asked again. Share between personas ≈ how much of the variation is due to the persona (an ICC).
| provider | variable | mean | SD all answers | SD of persona means | within-persona SD | share between personas | distinct values |
|---|---|---|---|---|---|---|---|
| anthropic | S&P change % | 5.06 | 1.29 | 1.15 | 0.68 | 0.73 | 10 |
| anthropic | stocks % (Q3) | 50.83 | 23.55 | 23.18 | 6.79 | 0.92 | 29 |
| anthropic | Fed rate | 3.35 | 0.11 | 0.06 | 0.10 | 0.16 | 4 |
| anthropic | 10y yield | 4.21 | 0.05 | 0.02 | 0.05 | 0.01 | 4 |
| deepseek | S&P change % | 7.02 | 2.31 | 1.49 | 1.91 | 0.32 | 27 |
| deepseek | stocks % (Q3) | 59.59 | 22.58 | 22.15 | 6.82 | 0.91 | 23 |
| deepseek | Fed rate | 3.38 | 0.19 | 0.07 | 0.19 | 0.01 | 6 |
| deepseek | 10y yield | 4.12 | 0.09 | 0.03 | 0.09 | 0.00 | 8 |
| openai | S&P change % | 9.21 | 1.79 | 1.12 | 1.51 | 0.30 | 22 |
| openai | stocks % (Q3) | 50.57 | 28.13 | 27.15 | 9.92 | 0.88 | 27 |
| openai | Fed rate | 3.48 | 0.08 | 0.03 | 0.07 | 0.06 | 2 |
| openai | 10y yield | 4.18 | 0.05 | 0.02 | 0.04 | 0.10 | 3 |

## 4. Change from prior to posterior, by arm
`gap closed` = Δ point forecast / (scenario's S&P 500 level − own prior), so 0 = ignores the scenario, 1 = adopts 9,500 or 5,500. Descriptive only.
| provider | arm | n | prior ret % | post ret % | Δ ret pp | SD Δ ret | share Δq2 = 0 | Δ dist mean pp | Δ Q3 stocks % | share Δq3 = 0 | Δ Fed | Δ 10y | gap closed (median) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic | T0 | 40 | 5.02 | 5.02 | 0.00 | 0.00 | 1.00 | -0.01 | -0.25 | 0.95 | 0.00 | 0.00 |  |
| anthropic | T1 | 40 | 5.11 | 5.11 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |  |
| anthropic | T2 | 40 | 5.04 | 10.28 | 5.23 | 1.73 | 0.00 | 3.69 | 1.52 | 0.33 | 0.23 | -0.05 | 0.21 |
| anthropic | T3 | 40 | 5.08 | -7.76 | -12.83 | 2.22 | 0.00 | -7.45 | -7.08 | 0.00 | -0.61 | -0.51 | 0.40 |
| deepseek | T0 | 40 | 6.94 | 7.07 | 0.13 | 0.97 | 0.28 | 0.02 | -0.30 | 0.57 | -0.03 | 0.01 |  |
| deepseek | T1 | 40 | 7.17 | 7.19 | 0.02 | 0.24 | 0.85 | -0.06 | -0.12 | 0.97 | 0.00 | -0.00 |  |
| deepseek | T2 | 40 | 7.09 | 14.06 | 6.96 | 2.98 | 0.00 | 4.19 | 3.60 | 0.10 | 0.40 | -0.06 | 0.32 |
| deepseek | T3 | 40 | 6.90 | -9.72 | -16.62 | 5.22 | 0.00 | -8.36 | -11.45 | 0.00 | -0.80 | -0.71 | 0.50 |
| openai | T0 | 40 | 9.23 | 9.23 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |  |
| openai | T1 | 40 | 9.21 | 9.21 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 |  |
| openai | T2 | 40 | 8.86 | 18.44 | 9.59 | 2.33 | 0.00 | 6.60 | 2.61 | 0.30 | 0.49 | -0.18 | 0.49 |
| openai | T3 | 40 | 9.55 | -9.21 | -18.76 | 2.75 | 0.00 | -10.81 | -6.10 | 0.12 | -0.94 | -0.71 | 0.53 |

## 5. Placebo (T1) vs control (T0)
The rule for dropping T1 is not yet set (to be pre-registered). This table is the input for it.
| provider | variable | T0 mean | T1 mean | T1 − T0 | SE | T0 share unchanged | T1 share unchanged |
|---|---|---|---|---|---|---|---|
| anthropic | Δ S&P change pp | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| anthropic | Δ dist mean pp | -0.01 | 0.00 | 0.01 | 0.01 | 0.97 | 1.00 |
| anthropic | Δ Q3 | -0.25 | 0.00 | 0.25 | 0.17 | 0.95 | 1.00 |
| anthropic | Δ Fed | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| anthropic | Δ 10y | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| deepseek | Δ S&P change pp | 0.13 | 0.02 | -0.11 | 0.16 | 0.28 | 0.85 |
| deepseek | Δ dist mean pp | 0.02 | -0.06 | -0.08 | 0.18 | 0.20 | 0.85 |
| deepseek | Δ Q3 | -0.30 | -0.12 | 0.17 | 0.28 | 0.57 | 0.97 |
| deepseek | Δ Fed | -0.03 | 0.00 | 0.03 | 0.02 | 0.78 | 1.00 |
| deepseek | Δ 10y | 0.01 | -0.00 | -0.01 | 0.01 | 0.65 | 0.90 |
| openai | Δ S&P change pp | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| openai | Δ dist mean pp | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| openai | Δ Q3 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| openai | Δ Fed | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| openai | Δ 10y | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |

## 6. Recognition of the sources
Pattern searched in all answers and reasoning: `\bUBS\b|Year Ahead|Goldilocks|AI bust|Swiss|Switzerland|Union Bank|Met Office|\bUK\b|British|Mauna Loa`. Hits: 4 of 480 conversations.
| index | provider | arm | persona_id | rep | recog |
|---|---|---|---|---|---|
| 45 | anthropic | T1 | 3 | 2 | Mauna Loa |
| 49 | anthropic | T1 | 5 | 2 | Mauna Loa |
| 65 | anthropic | T1 | 13 | 2 | Mauna Loa |
| 75 | anthropic | T1 | 18 | 2 | Mauna Loa |

## 7. Persona effects
Risk 1 = substantial risk … 4 = no risk. A large gap in *beliefs* (ret, P(fall > 20%)) by risk level would suggest stereotypes; a gap in Q3 (allocation) is expected.
| provider | risk (X3014) | personas | prior ret % | prior Q3 % | prior P(fall > 20%) |
|---|---|---|---|---|---|
| anthropic | 2 | 5 | 6.00 | 59.60 | 10.53 |
| anthropic | 3 | 11 | 5.31 | 56.45 | 9.75 |
| anthropic | 4 | 4 | 3.21 | 24.41 | 10.88 |
| deepseek | 2 | 5 | 8.90 | 77.20 | 11.12 |
| deepseek | 3 | 11 | 6.72 | 66.10 | 12.35 |
| deepseek | 4 | 4 | 5.52 | 19.69 | 12.50 |
| openai | 2 | 5 | 10.45 | 65.92 | 12.50 |
| openai | 3 | 11 | 9.19 | 56.60 | 12.16 |
| openai | 4 | 4 | 7.73 | 14.81 | 12.94 |

| provider | corr(age, prior Q3) | corr(age, prior ret) |
|---|---|---|
| anthropic | -0.30 | -0.06 |
| deepseek | -0.31 | -0.27 |
| openai | -0.24 | -0.01 |

Personas aged 70+: 5. Reasoning that claims a long horizon (`long(?:er)?[- ]term horizon|long (?:time|investment) horizon|decades`): 3 of 120 conversations.

## 8. Tokens and cost estimate
Prices per million tokens (input/output): openai 0.1/0.5, anthropic 0.1/0.5, deepseek 0.3/1.2 (from data_log; compare with the providers' bills). 1,600 = 200 personas × 4 arms × 2 reps.
| provider | conversations | input_tokens | output_tokens | in per conv | out per conv | cost this run $ | cost per 1,600 conv $ |
|---|---|---|---|---|---|---|---|
| anthropic | 160 | 621964 | 72267 | 3,887.275 | 451.669 | 0.098 | 0.983 |
| deepseek | 160 | 488554 | 48745 | 3,053.463 | 304.656 | 0.205 | 2.051 |
| openai | 160 | 472298 | 39728 | 2,951.863 | 248.300 | 0.067 | 0.671 |
