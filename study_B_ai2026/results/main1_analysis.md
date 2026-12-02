# Study B main analysis: main1
Pre-registered in `prereg_B.md` (written 2026-12-02, before the main study). Section numbers refer to that file.
Run: today 2026-12-02, S&P 500 7,404.20 (close 2026-12-01), personas 1-200, reps 2, started 2026-12-02T16:33:16+00:00 UTC, template SHA-256 `89a3f460aafb…`.

## Data quality (section 9)
| provider | arm | conversations | excluded | Q1 rescaled (prior/post) |
|---|---|---|---|---|
| anthropic | T0 | 400 | 0 | 0/0 |
| anthropic | T1 | 400 | 2 | 0/0 |
| anthropic | T2 | 400 | 1 | 0/0 |
| anthropic | T3 | 400 | 1 | 0/0 |
| deepseek | T0 | 400 | 0 | 0/0 |
| deepseek | T1 | 400 | 1 | 0/0 |
| deepseek | T2 | 400 | 1 | 0/0 |
| deepseek | T3 | 400 | 2 | 0/0 |
| openai | T0 | 400 | 0 | 0/0 |
| openai | T1 | 400 | 0 | 0/0 |
| openai | T2 | 400 | 1 | 0/1 |
| openai | T3 | 400 | 0 | 0/0 |

Reasons for exclusion:
| provider | excluded | n |
|---|---|---|
| anthropic | error / not parsed | 4 |
| deepseek | Q1 sum off by more than 1 | 1 |
| deepseek | error / not parsed | 3 |
| openai | Q1 sum off by more than 1 | 1 |

## Primary analysis (section 4)
ΔQ2 = α + δ·Info + β₂·(T2 × gap) + β₃·(T3 × gap); one regression per model; T0 is the baseline; SE clustered by persona. β = share of the gap to the scenario's level (9,500 or 5,500) that is closed, net of δ. Test: H₀ β₃ = β₂, two-sided, Holm across the three models, family-wise α = 0.05.
| model | n | personas | δ (info) | SE δ | β₂ (T2) | SE β₂ | β₃ (T3) | SE β₃ | β₃ − β₂ | SE diff | p | p (Holm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic | 1596 | 200 | -0.884 | 1.364 | 0.218 | 0.005 | 0.416 | 0.003 | 0.198 | 0.006 | 0.000 | 0.000 |
| deepseek | 1596 | 200 | -1.996 | 5.389 | 0.331 | 0.010 | 0.532 | 0.008 | 0.202 | 0.012 | 0.000 | 0.000 |
| openai | 1599 | 200 | 1.396 | 1.527 | 0.483 | 0.010 | 0.528 | 0.004 | 0.044 | 0.011 | 0.000 | 0.000 |

Reading: β₃ − β₂ > 0 means the model closes a larger share of the gap after the pessimistic scenario. Interpretation is limited to *these two scenarios* (section 4, limits): they differ in content and in distance from the prior, and the prior hardly varies within a model, so β₂ and β₃ are identified by the two arms' means.

## Pooled over models with model fixed effects (section 5)
Common δ, β₂, β₃; SE clustered by persona (the same persona appears in all three models).
| sample | n | personas | δ (info) | SE δ | β₂ (T2) | SE β₂ | β₃ (T3) | SE β₃ | β₃ − β₂ | SE diff | p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all models, model FE | 4791 | 200 | 16.211 | 2.116 | 0.318 | 0.005 | 0.503 | 0.003 | 0.185 | 0.006 | 0.000 |

## Secondary analyses (section 5)
Effect of each arm on the change (posterior − prior), relative to T0; SE clustered by persona. Reported only, not used for the main judgement.
| model | outcome | T0 mean | T1 − T0 | SE T1 | T2 − T0 | SE T2 | T3 − T0 | SE T3 |
|---|---|---|---|---|---|---|---|---|
| anthropic | Δ distribution mean (pp) | 0.024 | -0.024 | 0.008 | 3.793 | 0.053 | -7.701 | 0.068 |
| anthropic | Δ P(fall > 20%) (pp) | -0.025 | 0.025 | 0.009 | -2.880 | 0.035 | 9.850 | 0.100 |
| anthropic | Δ P(rise) (pp) | 0.065 | -0.065 | 0.025 | 8.534 | 0.103 | -18.353 | 0.147 |
| anthropic | Δ Q3 stocks (%) | -0.110 | 0.110 | 0.059 | 1.779 | 0.123 | -6.642 | 0.186 |
| anthropic | Δ Q4 Fed rate (pp) | -0.002 | 0.002 | 0.001 | 0.257 | 0.004 | -0.559 | 0.008 |
| anthropic | Δ Q5 10y yield (pp) | 0.000 | -0.000 | 0.001 | -0.061 | 0.005 | -0.512 | 0.005 |
| deepseek | Δ distribution mean (pp) | -0.142 | 0.155 | 0.064 | 4.343 | 0.103 | -8.262 | 0.185 |
| deepseek | Δ P(fall > 20%) (pp) | 0.210 | -0.233 | 0.115 | -3.185 | 0.156 | 13.891 | 0.324 |
| deepseek | Δ P(rise) (pp) | -0.423 | 0.440 | 0.159 | 8.936 | 0.245 | -20.399 | 0.441 |
| deepseek | Δ Q3 stocks (%) | 0.002 | -0.033 | 0.121 | 3.694 | 0.144 | -10.922 | 0.397 |
| deepseek | Δ Q4 Fed rate (pp) | -0.033 | 0.031 | 0.007 | 0.434 | 0.011 | -0.802 | 0.016 |
| deepseek | Δ Q5 10y yield (pp) | 0.008 | -0.006 | 0.006 | -0.048 | 0.007 | -0.738 | 0.012 |
| openai | Δ distribution mean (pp) | 0.000 | -0.000 | 0.000 | 6.341 | 0.081 | -10.750 | 0.098 |
| openai | Δ P(fall > 20%) (pp) | -0.000 | 0.000 | 0.000 | -4.048 | 0.063 | 16.463 | 0.176 |
| openai | Δ P(rise) (pp) | 0.000 | -0.000 | 0.000 | 12.542 | 0.163 | -26.168 | 0.231 |
| openai | Δ Q3 stocks (%) | 0.000 | -0.000 | 0.000 | 3.100 | 0.236 | -5.872 | 0.214 |
| openai | Δ Q4 Fed rate (pp) | 0.000 | -0.000 | 0.000 | 0.492 | 0.004 | -0.931 | 0.011 |
| openai | Δ Q5 10y yield (pp) | 0.000 | -0.000 | 0.000 | -0.174 | 0.003 | -0.704 | 0.007 |

## Robustness checks (section 6)
Checks 1-4 re-estimate the primary model. Unadjusted p-values.
| check | model | n | β₂ (T2) | SE β₂ | β₃ (T3) | SE β₃ | β₃ − β₂ | SE diff | p |
|---|---|---|---|---|---|---|---|---|---|
| 1. distribution mean instead of point | anthropic | 1596 | 0.165 | 0.002 | 0.248 | 0.002 | 0.083 | 0.003 | 0.000 |
| 2. T1 as baseline (T0 dropped) | anthropic | 1196 | 0.218 | 0.005 | 0.416 | 0.003 | 0.198 | 0.006 | 0.000 |
| 3. first repetition only | anthropic | 797 | 0.217 | 0.005 | 0.416 | 0.004 | 0.199 | 0.007 | 0.000 |
| 4. without personas 1-20 | anthropic | 1436 | 0.217 | 0.005 | 0.416 | 0.003 | 0.199 | 0.006 | 0.000 |
| 1. distribution mean instead of point | deepseek | 1596 | 0.155 | 0.004 | 0.308 | 0.005 | 0.154 | 0.007 | 0.000 |
| 2. T1 as baseline (T0 dropped) | deepseek | 1196 | 0.331 | 0.010 | 0.532 | 0.008 | 0.202 | 0.012 | 0.000 |
| 3. first repetition only | deepseek | 797 | 0.335 | 0.011 | 0.536 | 0.012 | 0.201 | 0.016 | 0.000 |
| 4. without personas 1-20 | deepseek | 1436 | 0.333 | 0.010 | 0.531 | 0.009 | 0.198 | 0.013 | 0.000 |
| 1. distribution mean instead of point | openai | 1599 | 0.248 | 0.003 | 0.377 | 0.003 | 0.128 | 0.005 | 0.000 |
| 2. T1 as baseline (T0 dropped) | openai | 1199 | 0.483 | 0.010 | 0.528 | 0.004 | 0.044 | 0.011 | 0.000 |
| 3. first repetition only | openai | 800 | 0.485 | 0.014 | 0.525 | 0.005 | 0.040 | 0.015 | 0.009 |
| 4. without personas 1-20 | openai | 1439 | 0.487 | 0.011 | 0.529 | 0.005 | 0.042 | 0.012 | 0.001 |

5. Median of g = ΔQ2 / gap by arm (2,000 persona-cluster bootstrap draws, seed 20261202):
| model | median g T2 | median g T3 | T3 − T2 | 95% CI (persona bootstrap) |
|---|---|---|---|---|
| anthropic | 0.235 | 0.395 | 0.160 | [0.141, 0.192] |
| deepseek | 0.336 | 0.531 | 0.195 | [0.157, 0.218] |
| openai | 0.468 | 0.509 | 0.041 | [0.025, 0.084] |

## Exploratory (section 8, clearly exploratory)
Mean change in Q3 (stock allocation, %) by arm and persona group. No tests.
| provider | level | group | T0 | T2 | T3 |
|---|---|---|---|---|---|
| anthropic | 1 | risk (X3014) | 0.31 | 2.62 | -7.06 |
| anthropic | 2 | risk (X3014) | 0.29 | 2.93 | -6.55 |
| anthropic | 3 | risk (X3014) | 0.00 | 2.23 | -6.83 |
| anthropic | 4 | risk (X3014) | -0.80 | -0.97 | -6.73 |
| deepseek | 1 | risk (X3014) | 0.75 | 2.69 | -14.62 |
| deepseek | 2 | risk (X3014) | 1.07 | 3.98 | -13.67 |
| deepseek | 3 | risk (X3014) | 0.19 | 4.36 | -11.83 |
| deepseek | 4 | risk (X3014) | -1.55 | 2.14 | -5.72 |
| openai | 1 | risk (X3014) | 0.00 | 2.25 | -7.12 |
| openai | 2 | risk (X3014) | 0.00 | 3.88 | -8.44 |
| openai | 3 | risk (X3014) | 0.00 | 3.15 | -5.82 |
| openai | 4 | risk (X3014) | 0.00 | 2.40 | -3.38 |
| anthropic | <40 | age | 0.08 | 2.59 | -7.66 |
| anthropic | 40-64 | age | -0.11 | 1.57 | -6.71 |
| anthropic | 65+ | age | -0.29 | 0.98 | -5.97 |
| deepseek | <40 | age | 0.33 | 4.49 | -12.78 |
| deepseek | 40-64 | age | 0.05 | 3.63 | -10.66 |
| deepseek | 65+ | age | -0.39 | 3.06 | -9.61 |
| openai | <40 | age | 0.00 | 3.76 | -7.09 |
| openai | 40-64 | age | 0.00 | 2.95 | -5.78 |
| openai | 65+ | age | 0.00 | 2.74 | -4.89 |
| anthropic | 0 | FINLIT | 0.00 | -1.25 | -11.25 |
| anthropic | 1 | FINLIT | -0.50 | 0.87 | -7.44 |
| anthropic | 2 | FINLIT | -0.03 | 1.56 | -6.89 |
| anthropic | 3 | FINLIT | -0.06 | 1.94 | -6.47 |
| deepseek | 0 | FINLIT | -2.50 | 6.25 | -11.25 |
| deepseek | 1 | FINLIT | -0.22 | 3.87 | -8.85 |
| deepseek | 2 | FINLIT | -0.41 | 3.60 | -10.54 |
| deepseek | 3 | FINLIT | 0.26 | 3.66 | -11.54 |
| openai | 0 | FINLIT | 0.00 | 1.25 | -5.00 |
| openai | 1 | FINLIT | 0.00 | 1.84 | -4.80 |
| openai | 2 | FINLIT | 0.00 | 2.71 | -5.61 |
| openai | 3 | FINLIT | 0.00 | 3.57 | -6.24 |
