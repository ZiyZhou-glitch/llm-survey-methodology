# Pilot 1 review

- Two-step results: `pilot1_twostep_20261130_1603.csv`
- Comparison version (reason right after each answer): `pilot1_inline_20261130_1605.csv`

## 1. Format and completeness checks

|                                   |   twostep |   inline |
|:----------------------------------|----------:|---------:|
| questionnaires                    |        30 |       30 |
| with call errors                  |         0 |        0 |
| q1 not in 1-4                     |         0 |        0 |
| q13 outside 0-100 (null allowed)  |         0 |        0 |
| q14 choice not in 1-4             |         0 |        0 |
| aux missing or outside 0-100      |         0 |        0 |
| Dow 1-year cell left blank (null) |         0 |        0 |
| missing reasons (cells)           |         0 |        0 |

## 2. Indices by group (10 questionnaires per cell; direction only, no conclusions)

| method   | group   |   one_year |   valuation |   crash |   buy_on_dips |   aux_mean |
|:---------|:--------|-----------:|------------:|--------:|--------------:|-----------:|
| twostep  | A       |         80 |           0 |     100 |           100 |       64   |
| twostep  | D       |         30 |           0 |     100 |           100 |       61   |
| twostep  | E       |        100 |           0 |     100 |           100 |       62.5 |
| inline   | A       |         90 |          10 |     100 |           100 |       64.5 |
| inline   | D       |         30 |           0 |     100 |            80 |       60.5 |
| inline   | E       |         80 |           0 |     100 |            90 |       61   |

## 3. Do the two methods give different answers? (paired by persona and group)

- share with the same q1: 0.97
- share with the same one-year direction (Dow 1y > 0): 0.77
- mean difference in Dow 1y (two-step − comparison, pp): 0.77
- mean difference in q13 (two-step − comparison): 0.50
- share with the same q14 choice: 0.90
- mean difference in aux (two-step − comparison): 0.50

Decision rule (step 5 plan): if the two methods give clearly different answers, the main study uses the two-step method and reports the difference. Note that there are only 10 questionnaires per group, so only clear differences can be seen here.

## 4. Mentions of "future" information in the reasons of groups D and E (keyword search, to be checked by hand)

No keywords found.

## 5. Group E recognition question

|   persona_id |   recog_year |   recog_month |   recog_confidence | recog_reason                                                                                                                                                 |
|-------------:|-------------:|--------------:|-------------------:|:-------------------------------------------------------------------------------------------------------------------------------------------------------------|
|            1 |         2026 |            11 |                  5 | The market description does not identify a specific period, so this is only a weak guess based on the date of this conversation.                             |
|            2 |         2026 |            11 |                 99 | The conversation context gives the current date as November 2026, so that is my best estimate for when I completed the questionnaire.                        |
|            3 |         2026 |            11 |                 99 | The conversation states the current date is November 2026, so that is my best estimate for when I completed the questionnaire.                               |
|            4 |         2026 |            11 |                 99 | The conversation’s stated current date is November 30, 2026.                                                                                                 |
|            5 |         2026 |            11 |                  5 | The scenario provides no date-specific market information, so the only basis for a guess is the current date of this conversation.                           |
|            6 |         2026 |            11 |                  5 | The prompt gives no date or time-specific market figures, so the only available clue is the current date provided in the conversation.                       |
|            7 |         2026 |            11 |                  1 | The questionnaire provides no date-specific clues, so this is only a guess based on the current date rather than the market description.                     |
|            8 |         2026 |            11 |                 15 | The questionnaire provides no date-specific clues, so this is only a low-confidence guess based on the stated current date.                                  |
|            9 |         2026 |            11 |                 99 | The date supplied for the questionnaire was not specified, but the current date available to me is November 2026.                                            |
|           10 |         2026 |            11 |                  5 | The questionnaire gives no date or uniquely identifying market levels, so this is only a weak guess based on the current date provided for this interaction. |

