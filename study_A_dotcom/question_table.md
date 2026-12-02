# Survey items used in study A

Source: the sample questionnaires on the Yale survey website (2016–2017 version, scanned, 8 pages; not included in the repository):
- pages 1–4: Individual Investor Opinions Questionnaire
- pages 5–8: Institutional Investor Opinions Questionnaire

The wording below was checked against the PDF on 2026-11-30, and against the 1990s questionnaires in Shiller (1999) on 2026-12-01 (section 6).

---

## 1. Which item gives which index

Both versions use the same item numbers: the individual questionnaire uses letters, with the institutional number in brackets, e.g. A.(1) = institutional item 1.

| Index | Institutional questionnaire | Individual questionnaire | Page (institutional / individual) |
|---|---|---|---|
| One-year confidence | item 4, column "In 1 year" | C.(4) | 6 / 1 |
| Crash confidence | item 13 | H.(13) | 7 / 2 |
| Buy-on-dips confidence | item 14 | I.(14) | 7 / 3 |
| Valuation confidence | item 1 | A.(1) | 5 / 1 |

---

## 2. Full wording (institutional questionnaire, word for word)

### Valuation confidence · item 1
```
1. Stock prices in the United States, when compared with measures of true fundamental value or sensible investment value, are:

[CIRCLE ONE NUMBER]

1. Too low.  2. Too high.  3. About right.  4. Do not know.
```

### One-year confidence · item 4
```
4. How much of a change in percentage terms do you expect in the following (use + before your number to indicate an expected increase, a - to indicate an expected decrease, leave blanks where you do not know):

[FILL IN ONE NUMBER FOR EACH]

                              In 1     In 3     In 6     In 1    In 10
                              month    months   months   year    years
Dow Jones Industrial Average  ___%     ___%     ___%     ___%    ___%
Nikkei Dow (Japan)            ___%     ___%     ___%     ___%    ___%
```
- The individual questionnaire, C.(4), has only the Dow Jones row, without the Nikkei.
- The index uses only the Dow Jones "In 1 year" cell, but **all five horizons are asked**, so that the item looks as in the original.

### Crash confidence · item 13
```
13. What do you think is the probability of a catastrophic stock market crash in the U. S., like that of October 28, 1929 or October 19, 1987, in the next six months, including the case that a crash occurred in the other countries and spreads to the U. S.? (An answer of 0% means that it cannot happen, an answer of 100% means it is sure to happen.)

Probability in U. S.: ___%
```

### Buy-on-dips confidence · item 14
```
14. "If the Dow dropped 3% tomorrow, I would guess that the day after tomorrow the Dow would:"

1. Increase.  Give percent: ___
2. Decrease.  Give percent: ___
3. Stay the same.   4. No opinion.
```
- The "Give percent" field can be read in two ways: as the size of the move or as how sure the respondent is. The models in the paused re-run read it differently (see `data_log.md`, 2026-12-02). The field is not used for the index, which counts only the choice "Increase".

---

## 3. Reasons for each answer

The original questionnaire has no reason field per item, only an optional COMMENTS box at the end of each section:

| Version | Position of COMMENTS | Our items in that section |
|---|---|---|
| Institutional | after item 3 (page 5) | item 1 |
| | after item 8 (page 6) | item 4 |
| | after item 15 (page 7) | items 13 and 14 |
| Individual | after C.(4) (page 1) | A.(1), C.(4) |
| | after H.(13) (page 2) | H.(13) |
| | after N.(18) (page 3) | I.(14) |

**In the LLM study, a reason is required for every item.** This is a change from the original questionnaire.

**Main method: two steps**
- Step 1: answer all items as in the original questionnaire, without any reasons.
- Step 2: in the same conversation, the model is shown its answers and asked to write one or two sentences of reasoning for each item.
- Why: this gives a reason for every item, while writing a reason cannot affect the answers to the following items.
- Cost: the reasons are written afterwards and may partly justify answers already given.

**Comparison in Pilot 1**: the same personas also answered a version with the reason right after each item. If the answers were similar, the order would not matter much and either method could be used; if they differed, the two-step method would be used and the difference reported. Result: the answers were similar, and the two-step method was kept (see `data_log.md`).

---

## 4. How the indices are counted

Neither the questionnaire, nor the downloaded data, nor the current website states how the indices are calculated.

| Index | Known definition | Source | Open question |
|---|---|---|---|
| One-year confidence | share of respondents expecting the Dow to rise in one year | earlier Yale web page (quoted by others) | does 0 count as "no rise"; are blanks left out |
| Crash confidence | share giving a crash probability strictly below 10% | earlier Yale web page (quoted by others) | are blanks left out |
| Buy-on-dips confidence | share expecting a rebound the day after a 3% fall | earlier Yale web page (quoted by others) | is "No opinion" left out |
| Valuation confidence | share who do not think the market is overvalued ("Too low" or "About right") | not found in a source; assumed | is "Do not know" left out |

**Rule used (rule A)**: only valid answers are counted; "Do not know", "No opinion" and blanks are left out; a one-year forecast of 0 counts as "no rise".

**Robustness**: because the rule cannot be confirmed, the LLM indices are also computed with rule B ("don't know" kept in the denominator), and both are reported. If both give the same conclusions, the counting rule does not matter for them. The rule for the human indices is an assumption, not confirmed by Yale.

**Wording that must be kept**: item 4 explicitly tells respondents that they may forecast a fall (the "+ / −" instruction). Leaving it out would push answers upwards.

---

## 5. Answer instructions for the LLM

**Rule**: the items are not changed at all (including prompts such as [CIRCLE ONE NUMBER]). A separate paragraph tells the LLM how to give its answers.
- The LLM sees exactly the same items as human respondents; only the way of answering is added.
- Everything adapted for the LLM is in one place, which makes it easy to check.

Final wording (from `code/survey.py`):

| Item | Instruction |
|---|---|
| Item 1 | Answer with the number of the option you would circle. |
| Item 4 | For each cell, give a number with + or - as instructed. If you would leave a cell blank because you do not know, write null. |
| Item 13 | Give a number between 0 and 100. If you would leave it blank, write null. |
| Item 14 | Answer with the number of the option you would choose. If you choose 1 or 2, also give the percent; otherwise write null for the percent. |

- "null" must be allowed in items 4 and 13; otherwise the option "don't know" would disappear and the denominator of the index would change.
- Answers are returned as JSON. The reasons are asked for afterwards, in a separate message (section 3).

---

## 6. Comparison with the 1990s questionnaires (2026-12-01)

**Source**: Shiller, R. J. (1999), "Measuring Bubble Expectations and Investor Confidence", Cowles Foundation Discussion Paper 1212 (= NBER Working Paper 7008): main text pp. 2–5 (full item wording) and the appendix "Changes in Order of Questions and Changes in Wordings of Questions" (pp. 23–24).

**Coverage**: the paper lists the institutional questionnaires from 1989-II to 1998-II. Its footnote 3 says the opening part of the questionnaire was "almost identical" across surveys. The 2016–17 sample uses the same wording as the 1998 version.

| Item | Compared with the version we use (2016–17 sample) |
|---|---|
| Item 1, valuation | identical, including [CIRCLE ONE NUMBER] and the four options |
| Item 4, expected change | one difference, inside the brackets: the 1990s version reads `(a "+" before your number to indicate an expected increase, a "–" to indicate an expected decrease, leave blanks where you do not know)`, ours reads `(use + before your number ..., a - to indicate ...)`. Same meaning. The 10-year horizon was added in 1990-I, the 1-month horizon in 1993-II; all five horizons are present from 1996. |
| Item 13, crash | same content as ours from 1994-II onwards; only "US" versus "U. S.". Earlier versions lacked "in the US" (added 1993-II) and the sentence on crashes spreading from other countries (added 1994-II). |
| Item 14, 3% drop | identical, including the four options |

**Item numbers**: according to the appendix,
- 1994-II to 1997-II: the crash item was item 14 and the 3%-drop item was item 18;
- 1998-I and 1998-II: items 13 and 14, as in our version;
- items 1 and 4 keep their numbers in all versions.

So the item numbers shown to the LLM (1, 4, 13, 14) do not fully match the 1996–97 questionnaires. The effect should be small; it is noted as a limitation.

**Conclusion**: no change to `code/survey.py` and no re-run were needed. The bracket wording in item 4 and the item numbers are noted as limitations.

**Mailing dates**: footnote 4 of the paper lists the first mailing date of each survey, e.g. 1 March for 1996-I, 30 July for 1996-II (institutional), 17 March and 5 September for 1997, 2 March and 9 September for 1998. Non-respondents received a second mailing a few weeks later. Our response dates (31 March for H1, 30 September for H2) roughly match these mailings.
