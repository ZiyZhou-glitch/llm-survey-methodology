# Methodological explorations of LLMs as survey respondents

Can large language models (LLMs) stand in for human respondents in economic survey experiments, and if so, under which conditions? This repository contains two pre-registered studies that probe this question with investor surveys. The financial settings (the dot-com bubble and a 2026 market outlook) are test cases; the aim is methodological: to find out what LLM "respondents" do well, where they fail, and which design choices matter.

| Study | Folder | Question | Status |
|---|---|---|---|
| A | `study_A_dotcom/` | Can LLM personas of institutional investors reproduce the Yale/Shiller stock-market confidence indices for 1996–2002? Does telling the model the date cause hindsight bias, and does anonymising the market description reduce it? | Pilot 2 and diagnostic completed (GPT-6 Luna). Re-run with two further models: prepared and pre-registered, **paused** |
| B | `study_B_ai2026/` | Do LLM personas of U.S. stock-owning households update their S&P 500 expectations asymmetrically after an optimistic versus a pessimistic scenario from a bank's 2027 outlook? | Completed (GPT-6 Luna, Claude Haiku 5.5, DeepSeek V4.1 Flash) |

## Main findings

**Study A** (GPT-6 Luna, 2,100 questionnaires; details in `study_A_dotcom/summary_A.md`)
- The LLM did not reproduce the human indices. Answers were highly homogeneous and often at the ceiling (one-year confidence close to 100% before the bubble and after the crash, versus 63% and 82% for humans).
- Being told a date near the peak made the model markedly more pessimistic (one-year confidence 40% with the date versus 85% for the same description without it), while its written reasons cited only valuation, not later events. Leakage showed up in answers, not in reasons.
- The model's stated probability that the Dow would be higher in a year barely moved (60–66% throughout); much of the swing in the index came from point forecasts flipping between about +5% and −5%.
- The OpenAI platform supplies the real current date to the model; Claude Haiku 5.5 and DeepSeek V4.1 Flash, asked the same way, did not know it.

**Study B** (three models, 4,800 conversations; details in `study_B_ai2026/summary_B.md`)
- After reading a scenario, all three models changed their forecast for the S&P 500 at the end of 2027 in the scenario's direction, but none went all the way to the scenario's number. They moved more after the pessimistic scenario. Average forecasts:

  | Model | Before the scenario | After the optimistic scenario (says 9,500) | After the pessimistic scenario (says 5,500) |
  |---|---|---|---|
  | Claude Haiku 5.5 | 7,780 | 8,160 (up 380: 22% of the way to 9,500) | 6,840 (down 950: 41% of the way to 5,500) |
  | DeepSeek V4.1 Flash | 7,910 | 8,460 (up 540: 34% of the way) | 6,630 (down 1,270: 53% of the way) |
  | GPT-6 Luna | 8,070 | 8,760 (up 690: 48% of the way) | 6,720 (down 1,350: 53% of the way) |

  How to read the first row: before the scenario, Claude expected about 7,780. The pessimistic scenario says 5,500, about 2,280 points lower. Claude lowered its forecast by about 950 points, so it went 41% of the way. Towards 9,500 it went only 22% of the way. (The pre-registered estimates, which also correct for the placebo, are almost the same; see `study_B_ai2026/summary_B.md`.) The two scenarios differ in content, so this describes the reaction to these two scenarios, not to bad news in general.
- The asymmetry also appeared in the probability of a fall of more than 20% and in the desired stock allocation, but not in the interest-rate forecasts.
- A placebo text (a CO₂ forecast) had no effect.

**Across both studies**
- Personas change what the model would *do* (stock allocation varies strongly with risk attitude and age) but hardly what it *believes* (prior expectations vary by about one percentage point across personas).
- Near-deterministic answers make standard errors tiny; p-values then indicate reproducibility, not importance.
- Model settings matter and are not always visible: Claude Haiku 5.5 thinks by default unless thinking is switched off explicitly, and only the OpenAI platform tells the model today's date.
- Different models can read the same question differently (for example the "percent" field in one Yale question).

## Repository structure

```
├── README.md            this file
├── LICENSE              MIT (code) and CC BY 4.0 (documents, data produced here)
├── common/              shared code: one interface to the three model APIs, a one-call API test
├── study_A_dotcom/      study A: pre-registration, log, code, results, summary
└── study_B_ai2026/      study B: pre-registration, log, code, results, figures, summary
```

Each study folder has its own `README.md`, pre-registration, `data_log.md` (dated record of what was done and what came out) and summary. Each pre-registration was written down before the data it covers were collected and was not changed afterwards; later additions were appended as dated supplements.


## Running the code

- Python 3.13 with `openai`, `anthropic`, `pandas`, `numpy`, `matplotlib`, `python-calamine`, `tabulate`.
- API keys are read from environment variables only: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `DEEPSEEK_API_KEY`. No key is stored in any file.
- Every script can run without API calls in test mode: `export LLM_MOCK=1`.
- The commands for each study are listed in its `README.md`.

## External data and sources

The following are used but **not included**, because their terms do not allow redistribution or because they are third-party documents. Download them into the folders given.

| Source | Used for | Where to put it |
|---|---|---|
| Yale School of Management, International Center for Finance: U.S. Stock Market Confidence Indices, https://yale-icf.github.io/ShillerUSConfidence/ | Study A: human benchmark (institutional investors) | `study_A_dotcom/data_raw/` |
| Robert J. Shiller, U.S. stock market data (`ie_data.xls`), http://www.econ.yale.edu/~shiller/data.htm | Study A: anonymised market descriptions | `study_A_dotcom/data_raw/` |
| Shiller, R. J. (1999), "Measuring Bubble Expectations and Investor Confidence", Cowles Foundation Discussion Paper 1212, https://cowles.yale.edu/sites/default/files/2022-08/d1212.pdf | Study A: wording check of the questionnaire | `study_A_dotcom/data_raw/` |
| Board of Governors of the Federal Reserve System (2026), 2025 Survey of Consumer Finances, DOI 10.17016/8799.1, https://www.federalreserve.gov/econres/scfindex.htm | Study B: household personas | `study_B_ai2026/data_raw/` |
| UBS Global Wealth Management, Year Ahead 2027 (November 2026), https://www.ubs.com/global/en/media/display-page-ndp/en-20261118-ubs-year-ahead-2027.html | Study B: scenario information (short verbatim entries from the scenario table, quoted with attribution) | not needed to run the code |
| Met Office, "Mauna Loa carbon dioxide forecast for 2027" (6 November 2026) | Study B: placebo information (five forecast figures) | not needed to run the code |

The Yale questionnaire items used in study A are quoted verbatim in `study_A_dotcom/code/survey.py` and `study_A_dotcom/question_table.md` so that the study can be reproduced; they remain the property of their authors. Figures in study A that show the human confidence index display half-yearly summary values only.

## Licence

Code: MIT. Documents and data produced in this project (LLM responses, derived tables, figures, reports): CC BY 4.0. Third-party material quoted here remains under its owners' terms.

## Author

Ziyang Zhou. Code and documentation were developed with the assistance of Claude (Anthropic).
