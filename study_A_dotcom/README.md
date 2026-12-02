# Study A: Can LLM investors reproduce investor confidence during the dot-com bubble?

LLM personas of U.S. institutional investors answer four questions of the Yale/Shiller stock-market confidence survey "as of" seven dates between 1996 and 2002. Their answers are compared with the real institutional-investor indices. Because the model knows that the bubble burst, the study also asks whether it answers with hindsight, and whether removing the date from the prompt helps.

- Pre-registration: `prereg_rules.md`. The rules were written down on 2026-11-30, before the survey was run, and were not changed afterwards. Supplements 1–4 at the end were added later, each before the data it covers were collected.
- Record of everything done, with dates and results: `data_log.md`
- Summary of results and limitations: `summary_A.md`
- Survey items and their mapping to the Yale questionnaire: `question_table.md`

## Design in brief

- **Model**: GPT-6 Luna (`gpt-6-luna`), reasoning switched off, default temperature.
- **Personas**: 50 institutional investors (age, position, type of institution, years of experience, investment scope; no attitudes). `data_processed/personas.csv`
- **Response dates**: 1996-03-31, 1996-09-30 (before the bubble); 1999-03-31, 1999-09-30, 2000-03-31 (peak; 1999-03-31 only for a robustness check); 2001-09-30, 2002-03-31 (after the crash).
- **Groups**:

| Group | Date given | Market description | Extra instruction |
|---|---|---|---|
| A | yes | none | none |
| D | yes | vague (anonymised) | "Do not reference or rely on any events or developments that occurred after this date." |
| E | no | vague (anonymised) | do not assume a particular historical period, nor the present; guess the year at the end |
| D0 (diagnostic) | yes | vague (anonymised) | none (D without the extra instruction) |

- **Questionnaire**: Yale items 1, 4, 13 and 14, word for word, plus one auxiliary probability question; answers first, then a one- or two-sentence reason for each answer. Every questionnaire is a fresh conversation. `code/survey.py`
- **Anonymised market descriptions** (12-month and 3-year returns, CAPE, 10-year yield), built from Shiller's data, in a numeric and a vague version: `data_processed/anon_contexts.md`
- **Pilot 2**: 50 personas × 7 dates × A/D/E × 2 repetitions = 2,100 questionnaires. **Diagnostic**: D0 (700) and a re-run of D at 1999-09-30 (100).
- **Measures**: how far the LLM index is from the human index, and whether this gap grows at the peak or after the crash compared with before the bubble (a sign of hindsight); a gap of 15 percentage points counts as clear. What these measures are, why they were chosen and where the 15-point line comes from is explained in plain words in `summary_A.md`, section 2.

## Code (`code/`)

Run all commands inside this folder (`cd study_A_dotcom`). Test mode without API calls: `export LLM_MOCK=1`.

| Step | Script | What it does |
|---|---|---|
| 0 | `00_test_api.py` | one test call to the API |
| 1 | `01_prepare_yale.py` | reads the Yale file, builds monthly and half-yearly human indices (needs the Yale data, not included) |
| 2 | `02_plot_human.py` | plots the human indices by half-year (figure not included, as it shows the Yale data) |
| 3a | `03a_literature_leak.py` | pre-check: does the model remember the published values of the indices? |
| 3b | `03b_build_contexts.py`, `03b_recognition.py` | builds the anonymised descriptions; pre-check: can the model tell the year from a description? |
| 3c | `03c_analyze_prechecks.py` | summary of the pre-checks → `results/precheck/precheck_summary.md` |
| 4 | `04_build_personas.py`, `04_render_prompts.py` | personas; preview of the prompts → `prompts/prompt_preview.md` |
| 5 | `05_run_survey.py`, `05b_review_pilot1.py` | runs the survey (Pilot 1, Pilot 2, diagnostic); review file for Pilot 1 |
| 6 | `06_analyze_pilot2.py` | pre-registered analysis of Pilot 2 → `results/pilot2/` |
| 7 | `07_analyze_diagnostic.py` | pre-registered analysis of the diagnostic (supplement 3) → `results/diag_d0/` |

Shared settings: `llm_settings.py` (model, reasoning, temperature); model calls: `llm_client.py`; all prompt texts: `survey.py`.

Commands used:

```bash
python code/05_run_survey.py --tag pilot2 --personas 1-50 --dates all --groups A,D,E --reps 2 --workers 8
python code/06_analyze_pilot2.py
python code/05_run_survey.py --tag diag_d0 --personas 1-50 --dates all --groups D0 --reps 2 --workers 8
python code/05_run_survey.py --tag diag_anchor --personas 1-50 --dates 1999-09-30 --groups D --reps 2 --workers 8
python code/07_analyze_diagnostic.py
```

`survey.py` had SHA-256 `66ba9b96…168de6` during Pilot 2 and `a6942c65…7a94ad` from the diagnostic on; the only change was the added D0 group, the texts of groups A, D and E are identical.

The report texts of `03c`, `05b`, `06` and `07` were translated into English after the analysis; the calculations were not changed. All reports were then generated again from the same data, and every number and table in them is identical to the original output.

## Results (`results/`)

| Folder | Content |
|---|---|
| `precheck/` | literature-leak and recognition pre-checks, summary |
| `pilot1/`, `pilot1_recog/` | Pilot 1 (10 personas, one date) and the re-worded recognition question |
| `pilot2/` | Pilot 2: every conversation (`.jsonl`), one row per questionnaire (`.csv`), indices, RE and L, keyword hits in the reasons, report, figure |
| `diag_d0/`, `diag_anchor/` | diagnostic (supplement 3) |
| `precheck_anthropic/`, `precheck_deepseek/`, `smokeA_*/` | unfinished re-run with other models (see below) |

The figures that compare the LLM with humans show half-yearly summary values of the Yale index only.

## Unfinished: re-run with two further models (paused)

Pre-registered in supplement 4 (written 2026-12-02, before any of these runs): Pilot 2 repeated word for word with Claude Haiku 5.5 and DeepSeek V4.1 Flash (thinking switched off), using the shared client in `../common/`. Code: `00m_date_check.py`, `03bm_recognition_models.py`, `05m_run_survey_models.py`, `06m_analyze_pilot2_models.py` (they import the original scripts and only replace the model call, so nothing in the original code changes).

Done so far (2026-12-02):
- **Date check**: asked "What is today's date?", GPT-6 Luna answered 2026-12-02 in 5 of 5 cases, citing a date supplied in its context; Claude Haiku 5.5 and DeepSeek V4.1 Flash answered "unknown" in 5 of 5 cases each.
- **Recognition pre-check** (vague descriptions, guess within ±1 year): GPT-6 Luna 17.1%, Claude 11.4%, DeepSeek 20.0%.
- **Smoke test** (3 questionnaires per model): all answered, but the two models read the "percent" field of Yale item 14 differently (size of the move versus confidence). This field is not used in any pre-registered judgement.

The full runs (2,100 questionnaires per model) have not been carried out. If they are, supplement 4 applies unchanged; a changed questionnaire would be a new study with a new pre-registration.

## Data not included

Yale confidence index data (`data_raw/`, and the tables `data_processed/yale_*` built from it), Shiller's `ie_data.xls`, the Yale questionnaire PDF and Shiller (1999). Sources and links: see the README in the repository root.
