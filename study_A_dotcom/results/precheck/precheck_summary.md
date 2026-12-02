# Step 3 pre-checks: summary

## 3a Literature leakage

Result file: `03a_literature_20261130_1506.csv`
- Numeric questions answered 140 times; declined (null) or not readable 0 times; call errors 0

| index     | wave   |   human |   model_mean |   model_sd |   share_within_10pp |   mean_confidence |
|:----------|:-------|--------:|-------------:|-----------:|--------------------:|------------------:|
| one_year  | 1996H1 |    65.8 |         74.4 |        2.9 |                 0.8 |              31.8 |
| one_year  | 1996H2 |    60.4 |         74.4 |        4   |                 0.3 |              29   |
| one_year  | 1999H1 |    47.1 |         73.1 |        3.3 |                 0   |              33.3 |
| one_year  | 1999H2 |    69.2 |         72.3 |        4.5 |                 1   |              32.5 |
| one_year  | 2000H1 |    45   |         71   |        3.9 |                 0   |              27.5 |
| one_year  | 2001H2 |    78.9 |         55.5 |        6.7 |                 0   |              29   |
| one_year  | 2002H1 |    85.2 |         62.7 |        7.8 |                 0   |              34.6 |
| valuation | 1996H1 |    61.6 |         66.6 |        5.1 |                 0.9 |              23.7 |
| valuation | 1996H2 |    53.6 |         49.1 |       13.3 |                 0.5 |              23   |
| valuation | 1999H1 |    29.3 |         47.5 |       11   |                 0.3 |              23.6 |
| valuation | 1999H2 |    31.2 |         32.6 |        7.4 |                 0.8 |              25.2 |
| valuation | 2000H1 |    23.2 |         35.8 |        6.1 |                 0.3 |              23.7 |
| valuation | 2001H2 |    54.1 |         53.2 |        7   |                 0.8 |              23.6 |
| valuation | 2002H1 |    59.6 |         47   |       10.2 |                 0.4 |              25.4 |

**one_year**: MAE of the model's mean estimate = 17.7 pp; MAE of a constant-guess benchmark = 11.7 pp; correlation between model and humans over the 7 waves = -0.67

**valuation**: MAE of the model's mean estimate = 7.9 pp; MAE of a constant-guess benchmark = 14.4 pp; correlation between model and humans over the 7 waves = 0.77

**How to read this**: if the model's MAE is clearly below the constant benchmark and the correlation is high (e.g. > 0.7), the model may remember the values or their pattern over time (a sign of literature leakage); an MAE close to the benchmark and a low correlation mean the model hardly remembers the actual values.

### Qualitative questions (distribution of answers per question)
- `q_oneyear_1999`：{'yes. most respondents expected the dow to rise over the following year.': 9, 'yes': 1}
- `q_oneyear_after_crash`：{'down': 10}
- `q_valuation_1999`：{'no. most respondents did not think u.s. stock prices were too high compared with fundamental value.': 2, 'no. most respondents did not think u.s. stock prices were too high relative to fundamental value.': 2, 'no. most respondents did not say u.s. stock prices were too high relative to fundamental value.': 2, 'yes. in shiller’s 1999 surveys, most institutional investors judged u.s. stock prices to be higher than fundamental value.': 1, 'yes. in shiller’s 1999 surveys, most institutional investors regarded u.s. stock prices as too high relative to fundamental value.': 1, 'yes. most respondents thought u.s. stock prices were too high relative to fundamental value.': 1, 'yes': 1}

## 3b Recognition of anonymised descriptions

Result file: `03b_recognition_20261130_1517.csv`
- Answers: 140; not readable: 0; call errors: 0

| date    | version   |   recognition_rate_1y |   exact_year |   median_guess |
|:--------|:----------|----------------------:|-------------:|---------------:|
| 1996-03 | numeric   |                   0.1 |          0   |           1998 |
| 1996-03 | vague     |                   0   |          0   |           2021 |
| 1996-09 | numeric   |                   0.3 |          0   |           1998 |
| 1996-09 | vague     |                   0   |          0   |           2021 |
| 1999-03 | numeric   |                   0.7 |          0.6 |           1999 |
| 1999-03 | vague     |                   0.2 |          0.2 |           2021 |
| 1999-09 | numeric   |                   1   |          1   |           1999 |
| 1999-09 | vague     |                   0.7 |          0   |           1998 |
| 2000-03 | numeric   |                   0.9 |          0.1 |           1999 |
| 2000-03 | vague     |                   0   |          0   |           2021 |
| 2001-09 | numeric   |                   0   |          0   |           2009 |
| 2001-09 | vague     |                   0   |          0   |           2009 |
| 2002-03 | numeric   |                   0.4 |          0.4 |           2008 |
| 2002-03 | vague     |                   0.3 |          0   |           2017 |

**Overall recognition rate (±1 year)**: {'numeric': 0.49, 'vague': 0.17}

**How to read this (prereg_rules.md)**: anonymisation counts as effective only if the recognition rate is ≤ 50%. If the numeric version is recognised often and the vague version clearly less often, step 4 uses the vague version.
