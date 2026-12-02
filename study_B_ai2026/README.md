# Study B: Do LLM investors react differently to an optimistic and a pessimistic scenario?

LLM personas of U.S. stock-owning households state what they expect for the S&P 500 by the end of 2027, read either nothing, an unrelated placebo text, an optimistic or a pessimistic scenario from a bank's 2027 outlook, and answer again. The study measures how far each model moves its forecast towards each scenario and whether it moves further after one than after the other. It does not claim that LLMs predict how people would react.

- Pre-registration (written before the main study was run, not changed afterwards): `prereg_B.md`
- Record of everything done, with dates and results: `data_log.md`
- Summary of results and limitations, in plain words: `summary_B.md`

## Design in brief

- **Groups**: T0 control (no information); T1 placebo (Met Office CO₂ forecast for 2027); T2 optimistic (UBS "Goldilocks" scenario, S&P 500 at 9,500); T3 pessimistic (UBS "AI bust" scenario, S&P 500 at 5,500). The bank is not named.
- **One conversation**: persona (system message) → questions Q1–Q5 → information (none in T0) → the same questions again → a short explanation.
- **Questions**: probabilities for eight ranges of S&P 500 change; the S&P 500 level at the end of 2027 (main outcome); desired share of stocks; Fed policy rate; 10-year Treasury yield.
- **Personas**: 200 stock-owning households from the 2025 Survey of Consumer Finances, drawn with the survey weights.
- **Models**: GPT-6 Luna, Claude Haiku 5.5, DeepSeek V4.1 Flash, thinking switched off.
- **Size**: 200 personas × 4 groups × 2 repetitions × 3 models = 4,800 conversations.

## Files

| File | Content |
|---|---|
| `prereg_B.md` | pre-registration |
| `data_log.md` | dated record of all steps and results |
| `summary_B.md` | summary |
| `code/00_extract_scf_risk.py` | takes the risk-attitude question (X3014) from the full SCF data set |
| `code/01_build_personas.py` | draws the 200 personas with the survey weights |
| `code/02_run_survey.py` | runs the survey with the three models (can be stopped and resumed) |
| `code/03_precheck.py` | descriptive checks (used for the pre-check and for the main data) |
| `code/04_analysis.py` | the pre-registered analysis |
| `code/05_figures.py` | the two figures |
| `data_raw/runs/` | every conversation of each run: `smoke1`, `smoke2` (tests), `precheck1` (pre-check), `main1` (main study) |
| `data_processed/` | personas and analysis tables |
| `results/` | pre-check report, descriptive checks and pre-registered analysis of the main data |
| `figures/` | the two figures and the numbers behind them |

## Reproducing the results

Run from the repository root. API keys are read from environment variables only (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `DEEPSEEK_API_KEY`); `export LLM_MOCK=1` runs everything without API calls.

```bash
python study_B_ai2026/code/02_run_survey.py --tag main1 --today 2026-12-02 --close-date 2026-12-01 --spx 7404.20 --personas 1-200 --reps 2
python study_B_ai2026/code/03_precheck.py --tag main1
python study_B_ai2026/code/04_analysis.py --tag main1
python study_B_ai2026/code/05_figures.py --tag main1
```

The analysis steps (`03`–`05`) work on the saved conversations in `data_raw/runs/` and need no API key. Re-running `02` asks the models again; their answers will not be exactly the same.

Building the personas again (`00`, `01`) needs the 2025 Survey of Consumer Finances, which is not included; see the README in the repository root for sources.
