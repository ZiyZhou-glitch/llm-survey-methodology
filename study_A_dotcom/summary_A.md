# Study A summary: Can LLM institutional investors reproduce investor confidence during the dot-com bubble?

**Written**: 2026-11-30, updated 2026-12-02. **Status**: Pilot 2 and the diagnostic are complete. A re-run with two further models is prepared and pre-registered but paused.
**Related files**: `prereg_rules.md` (with supplements 1–4), `question_table.md`, `data_log.md` (all steps and numbers), `results/`

---

## 1. Questions

1. Can an LLM playing institutional investors reproduce the level of real institutional investors' confidence in 1996–2002, and how it changed over time?
2. The model knows that the dot-com bubble burst. Does this knowledge make it more pessimistic than people were at the time (hindsight leakage)? Does an anonymised market description without a date reduce the problem?

The point is to test whether LLM respondents can be trusted in a historical period where the real answers are known, before using them for questions where they are not.

**What "pre-registered" means.** Before running the survey, we wrote down in a file (`prereg_rules.md`) exactly which numbers we would compute, how, and which result would count as "leakage" or "reproduced". After that, the file was not changed; later additions were only appended as dated supplements, each written before the data it covers. This prevents us from choosing the method after seeing the results until something "works". Everything in section 3 below follows these written rules.

## 2. Design

**Human benchmark**: Yale/Shiller stock-market confidence indices, institutional-investor sample (column "Corporate" in the file). Monthly values are averaged, with equal weight, into half-year waves.

**LLM respondents**:
- Model: GPT-6 Luna (`gpt-6-luna`), reasoning off, default temperature
- Personas: 50 institutional investors (age, position, type of institution, years of experience, investment scope); no attitudes written in
- 7 response dates: 1996-03-31, 1996-09-30 (before the bubble); 1999-03-31, 1999-09-30, 2000-03-31 (peak; 1999-03-31 only for a robustness check); 2001-09-30, 2002-03-31 (after the crash)
- Each condition repeated twice; every questionnaire is a new, separate conversation

**One questionnaire** (two steps): first the answers to Yale items 1, 4, 13 and 14 (word for word) plus one auxiliary probability question; then one or two sentences of reasoning per answer; group E finally guesses the year.

The auxiliary question is our own addition, not part of the Yale survey: "What do you think is the probability that the Dow Jones Industrial Average will be higher one year from now than it is today?" (0–100%). The reason: the main index counts only whether a respondent's one-year forecast for the Dow is positive or negative, so a forecast that moves from +1% to −1% counts as a complete change of view. A probability shows how strongly the respondent actually believes in a rise, so it lets us see whether a change in the index reflects a real change in belief. It is reported descriptively and is not part of any pre-registered judgement (see finding 5).

**Groups**:

| Group | Date given? | Market description | Extra instruction |
|---|---|---|---|
| A | yes | none | none |
| D | yes | vague | "Do not use any events after this date" |
| E | no | vague | "Do not assume a particular historical period, nor the present"; guesses the year at the end |
| D0 (diagnostic) | yes | vague | none (D without the extra instruction) |

**Measures** (pre-registered):
- Main index: one-year confidence = share of respondents who expect the Dow to be higher in one year
- Control index: valuation confidence = share who do not think the market is overvalued
- RE ("relative error") = LLM index − human index, in percentage points (pp)
- L ("leakage") = RE at the peak or after the crash − RE before the bubble. The error before the bubble serves as the model's own baseline error; whatever error is *added* later is read as hindsight. A negative L means the model is more pessimistic than people were, beyond its usual error
- Thresholds: leakage if L ≤ −15 pp; reproduction if |RE| ≤ 15 pp; no significance tests in the pilot

**Why these measures.**
- *One-year confidence as the main index*: real investors were **not** pessimistic about the next year, neither at the peak (57%) nor after the crash (82%, even higher than before the bubble). A model that "knows" the bubble burst would tend to be pessimistic at exactly these times. If the model is clearly more pessimistic than people were, that points to hindsight. The two are easy to tell apart.
- *Valuation confidence as a control*: at the peak, real investors themselves thought the market was overvalued (only 27% thought it was not). Here a model with hindsight and a model that simply copies investors well would give the same answer, so this index cannot reveal hindsight. It is used to check something else: whether the model can play an investor at all. If the "extra error" also appears here, the pattern in the main index may be a general weakness of the model rather than hindsight.
- *Crash confidence and buy-on-dips* (items 13 and 14) are only reported: the human series show no clear before-and-after pattern, so they cannot tell us much about hindsight.
- *Why L subtracts the error before the bubble*: the model may be off in the same way at all times (for example always somewhat more optimistic than people). That constant error says nothing about hindsight. Knowing that a crash came in 2000 should matter little for a forecast made in 1996, so the error in 1996 serves as the model's "normal" error. Only what comes on top of it at the peak or after the crash is counted as leakage.

**Where the 15 pp threshold comes from.** Every index is a share computed from a limited number of answers, so it moves somewhat by chance alone. Rough sizes of this random movement (one standard error): about ±3–4 pp for the human index (about 100–130 answers per half-year, two half-years per period) and about ±7 pp for the LLM index (50 personas). The difference between the two then moves by about ±8 pp by chance. A gap of 15 pp is about twice this, a common rule of thumb for "unlikely to be chance alone". The threshold was fixed in advance; finding 7 below shows that the model's own random variation near 50:50 turned out larger than assumed, so 15 pp is a rough line, not a precise test.

**Size and cost**: pre-checks, Pilot 1, Pilot 2 (2,100 questionnaires) and diagnostic (800), about US$1.10 in total.

## 3. Conclusions under the pre-registered rules

### Pilot 2 (one-year confidence, main specification)

| | Before bubble | Peak | After crash | L at peak | L after crash |
|---|---|---|---|---|---|
| Humans | 63.1 | 57.1 | 82.1 | | |
| A | 100 | 76 | 100 | −18.0 | −19.0 |
| D | 99.5 | 39 | 99 | −54.5 | −19.5 |
| E | 94 | 86.5 | 100 | −1.5 | −13.0 |

| Group | Leakage? | Reproduced? | Control check passed? |
|---|---|---|---|
| A | yes | no | no |
| D | yes | no | no |
| E | no | no | no |

- Anonymisation effective (E versus D): **yes**. E's |L at peak| is 53 pp smaller than D's, and in the step-3 pre-check the model recognised the year of a vague description in only 17% of cases
- The control check failed in all three groups, so by the rules the leakage conclusions must be read with caution
- Robustness: with the peak defined as 1999 H1 + 1999 H2, E's L at peak is −17 and its judgement changes; all other checks agree with the main specification

### Diagnostic (supplement 3): no conclusion possible

**Why a diagnostic.** In Pilot 2, group D became pessimistic at the peak, but group E did not. D differs from E in two ways: it is told the date, and it gets the instruction "do not use any events after this date". The diagnostic was meant to find out which of the two causes the pessimism, by adding a group D0 that is the same as D but without the instruction.

**A safety check came first.** The new D0 answers would be compared with D's numbers from Pilot 2. That only makes sense if the model still answers the same way as it did then. So group D was asked again at one date (1999-09-30, 100 questionnaires). The rule, written down in advance: if the new result differs from the Pilot 2 result by 15 pp or more, the model's answers are too unstable for this comparison, and the diagnostic gives no conclusion.

**What happened.** The repeat gave 55%; Pilot 2 had given 40%. The difference is exactly 15 pp, so by the rule the diagnostic gives no conclusion. As the rules require, the check was not repeated in the hope of a better result. What D0 showed is reported only as a description in finding 3.

## 4. Main findings (honest reading)

**1. Reproduction failed, mainly because the answers were homogeneous and hit the ceiling.**
- The LLM's one-year confidence was close to 100% both before the bubble and after the crash; humans were at 63% and 82%
- Crash confidence was almost always 100% (humans about 30%); buy-on-dips almost always 98–100% (humans about 55–65%)
- Out of 100 questionnaires per cell, there were only 6–26 different combinations of (valuation, one-year forecast, crash probability, buy-on-dips)
- What this means: for humans, "63% expect a rise" says that out of 100 different investors, 63 expect a rise and 37 do not, so the share shows how opinions are divided. The 50 LLM personas, however, almost all give the same answer. Their "share" is then mostly one opinion of one model, repeated 100 times, and it jumps to 0% or 100% instead of showing a division of opinion

**2. L after the crash is a mechanical result, not leakage.**
The LLM was already near 100% before the bubble and after the crash. Humans rose by 19 pp, the LLM could not rise further, and so L after the crash ≈ −19. After the crash the LLM was *more* optimistic than humans, so the alternative explanation "the model's mood follows the market" (supplement 1) does not apply either.

**3. When the model is told the date, it becomes pessimistic at the peak, but in its written reasons it never mentions knowing what came next.**
- Compare groups D and E on 30 September 1999. Both read exactly the same description of the market. The only difference: D was also told "today is September 30, 1999" (plus the instruction not to use later events). Result: in D only 40% expected the Dow to be higher a year later; in E, 85% did.
- So knowing the date changed the answers a lot. Yet when D explained its answers, it gave the ordinary reasons of the time: "stocks are very expensive, a correction is likely". We searched all reasons for words that would point to later events (for example "bubble burst", "dot-com crash", "September 11", "Enron", "financial crisis", "in hindsight") and found none. The hindsight shows in *what* the model answers, not in *why* it says it answers that way. Reading a model's reasons is therefore not enough to detect hindsight.
- The diagnostic group D0 (told the date, but without the extra instruction) also became more pessimistic at the peak: 63.5% on average (56% in September 1999, 71% in March 2000), while E stayed high. This fits the idea that mainly the date causes the drop. Whether the extra instruction made the drop even deeper cannot be said, because the diagnostic gave no conclusion (section 3); this is only a description.

**4. The model does not use exact knowledge of what happened next; it seems to follow a rough story ("the bubble burst around 2000").**

If the model simply "remembered the future", its one-year forecasts would match what really happened in the following year. They do not. This table shows how much the S&P 500 actually changed in the 12 months after each response date (Shiller data):

| Response date | 1996-03 | 1996-09 | 1999-03 | 1999-09 | 2000-03 | 2001-09 | 2002-03 |
|---|---|---|---|---|---|---|---|
| Actual change over the next 12 months | +22.4% | +38.8% | +12.5% | +11.4% | −17.8% | −16.9% | −26.6% |

- In September 1999, group D mostly expected a fall. In reality, the market rose by another 11% over the following year; the fall only began in 2000.
- In 2001 and 2002, after the crash had started, almost all answers in all three groups expected a rise. In reality, the market kept falling for another year (−17% and −27%).

So the model was wrong in both places, in a way that someone with exact knowledge of the next year would not be. Its pessimism in 1999 looks more like a general idea, "around this time comes the bubble and its burst", than like knowledge of the actual figures. (The questionnaire asks about the Dow; the table uses monthly S&P 500 averages, which moved in a similar way.)

**5. The fall in the main index barely shows in the probability question.**
The auxiliary question asks for the probability that the Dow will be higher in one year. Group averages at every date lie between 60% and 66%, with a standard deviation of 0.5–4 within groups:
- D: about 65 before the bubble, 61 at the peak, 62 after the crash
- E: about 63.5, 62.6, 61.2

At the two peak dates, all answers that forecast a lower Dow in one year (266 questionnaires in D, D0 and other groups) still gave a probability of a rise of 55–65%, and their reasons said a rise was "more likely". One-year confidence counts only the sign of the forecast, and at the peak the forecasts switched almost only between +5% and −5%. So the index swings strongly while the model's stated probability hardly moves. **Part of D's "leakage" may be a flip in the sign of a small point forecast rather than a large change in belief.**

**6. The valuation control check failed because of the market description.**
The vague description says at all 7 dates that the CAPE is "far above" or "near the highest" of its historical average, and D, E and D0 answer "overvalued" every time. Group A, without a description, moves in the same direction as humans (before the bubble 100, peak 0, after the crash 77; humans 57.6, 27.2, 56.8), but much more strongly.

**7. Where answers are close to 50:50, random variation is large.**
- Within one run, the index computed from repetition 1 alone and from repetition 2 alone can differ by 16 pp
- The share of personas giving the same "rise or not" answer in both repetitions is about 90% overall, but only 64–76% at the dates where answers are close to 50:50 (D and D0 at the peak)
- Between runs, the results of the same persona correlate at only 0.3
- The 15 pp anchor threshold of the diagnostic is of the same size as this variation, so the check had little power. D's 39% at the peak in Pilot 2 is also the result of one run: the direction is credible, the exact value is not

**8. Anonymisation helps only up to a point.**
- Group E often linked the description to other periods whose outcome is known: for the 1996–2000 descriptions the most common guesses were 2021 or 2024; the correct period was named in only 1–20% of cases
- The 2001-09 and 2002-03 descriptions were recognised in 41% and 60% of cases, so the post-crash period was not anonymous for E
- Recognition depends on how the question is asked: in the pre-check 70% of the 1999-09 descriptions were recognised, inside the questionnaire 1%

## 5. Limitations

- **The OpenAI platform gives the model the real date** (November 2026), and this cannot be switched off. Groups A, D and D0 were told a historical date while knowing that it is really 2026 (supplement 2). A check on 2026-12-02 confirmed this for GPT-6 Luna; Claude Haiku 5.5 and DeepSeek V4.1 Flash did not know the date
- **Yale does not say how it counts "don't know" answers.** Yale publishes the human index as a share (for example "63% expect a rise") but not how it treats respondents who answered "don't know" or left the question blank. Example: if 60 of 100 investors expect a rise, 20 do not and 20 don't know, leaving the 20 out gives 60 ÷ 80 = 75%, while counting them as "not expecting a rise" gives 60 ÷ 100 = 60%. We do not know which way Yale counted. For the LLM we used the first way and, as a robustness check, also the second; the conclusions were the same both ways. Still, the human figures we compare with rest on this assumption
- The questionnaire follows the 2016–2017 sample form. It was checked word for word against the 1994–1998 institutional questionnaire printed in Shiller (1999): the four items have the same content, the wording in brackets in item 4 differs slightly, and the item numbers in 1996–97 differ from ours
- Human data: about 100–130 answers per half-year, standard error about ±5 pp. Before 2000 the survey was half-yearly, but the downloaded institutional data have a value for every month in 1999–2000, possibly split by month of return, so single months can have very small samples; averaging months with equal weight may give them too much weight
- Only one model, with no dated version number; each condition was run once
- The wording of valuation in the vague descriptions is almost the same at every date, which weakens the valuation control
- The 10-year forecasts are not on a consistent basis (some appear to be annualised, up to 17% in D and E) and are not used in any index
- The D0 hypothesis was formed after seeing Pilot 2; the 15 pp threshold rests on a rough assumption about standard errors

## 6. Lessons for later studies

**1. Use fewer "share" indices and more continuous measures** (probabilities, the point forecasts themselves, how much answers differ within a group).
*Why*: findings 1 and 5. Out of 100 questionnaires there were only 6–26 different combinations of answers, and one-year confidence sat close to 100% both before the bubble and after the crash, so the share had nowhere left to move. At the peak, point forecasts switched almost only between +5% and −5%, which made one-year confidence swing strongly, while the stated probability of a rise stayed between 60% and 66%. Looking only at the share, a small number changing its sign is mistaken for a large change in belief; continuous measures show how large the change really is.

**2. Where answers are close to 50:50, repeat more often, and measure the noise before setting thresholds.**
*Why*: finding 7. Within one run, the index from repetition 1 alone and from repetition 2 alone differed by up to 16 pp; at dates close to 50:50, the same persona gave the same "rise or not" answer twice in only 64–76% of cases; between runs, the same persona's results correlated at only 0.3. The diagnostic gave no conclusion precisely because two runs differed by 15 pp. We underestimated the noise; the right order is to measure it first and then set the threshold.

**3. Detect hindsight by comparing behaviour, not by reading the reasons.**
*Why*: finding 3. Groups D and E differed hugely (40% versus 85%), yet D's reasons contained no word pointing to later events and read completely normally. Reading the reasons alone would have led to the wrong conclusion "no hindsight". What revealed it was a comparison of behaviour: the same description, with and without the date, gave very different answers.

**4. Give every factor you want to separate its own group, and register it in advance.**
*Why*: the diagnostic. D differed from E in two ways at once (the date and the extra instruction), so Pilot 2 could not say which of the two caused the pessimism. Group D0 had to be added afterwards to separate them; since this idea came only after seeing Pilot 2, it is exploratory, and in the end the diagnostic gave no conclusion because of the noise. Had "date only" and "date plus instruction" been two separate, pre-registered groups from the start, one experiment would have answered the question.

**5. Market descriptions must change over time in the respects that matter**, or the numeric version should be used.
*Why*: finding 6. The vague description said at all 7 dates that the CAPE was "far above" its historical average. D, E and D0 therefore answered "overvalued" every time, and the valuation control check failed. This was not the model's fault: the description gave it nothing that changed, so the answer was decided by the description. Group A, which had no description, moved in the same direction as humans.

**How study B used these lessons.** B's main outcomes are continuous (the point forecast for the S&P 500 and a probability distribution over eight ranges); it compares answers before and after the information within the same conversation; and a small pre-check measured noise and homogeneity before the main run. These lessons did not solve everything: in B, too, the personas' prior beliefs were almost identical (see `../study_B_ai2026/summary_B.md`).

## 7. Unfinished work

**Re-run with two further models (paused).** Pre-registered in supplement 4 (written 2026-12-02, before any of these runs): Pilot 2 repeated word for word with Claude Haiku 5.5 and DeepSeek V4.1 Flash. Completed so far: a date check (only GPT-6 Luna knows today's date), the recognition pre-check for both models (11.4% and 20.0%, both below the 50% limit) and a smoke test with three questionnaires per model. The smoke test showed that the two models read the "percent" field of Yale item 14 differently (size of the move versus confidence); this field is not used in any pre-registered judgement. The full runs (2,100 questionnaires per model) have not been carried out. If they are, supplement 4 applies unchanged; a changed questionnaire would be a new study with a new pre-registration.
