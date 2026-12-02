# Study B summary: Do LLM investors react differently to an optimistic and a pessimistic scenario?

**Written**: 2026-12-02. **Status**: main study and pre-registered analysis complete.
**Related files**: `prereg_B.md` (pre-registration), `data_log.md` (all steps, decisions and numbers), `results/main1_report.md` (descriptive checks), `results/main1_analysis.md` (pre-registered analysis), `figures/B_fig1_gap_closed.png`, `figures/B_fig2_distributions.png`

---

## 1. Question

LLMs play U.S. households that own stocks. Each first says what it expects for the S&P 500 by the end of 2027. It then reads either an optimistic or a pessimistic scenario from a large bank's 2027 outlook, and answers again. Does it react more strongly to one of the two?

The aim is to learn how LLM respondents update their beliefs, and to build a survey pipeline that could later be used with people. The study does **not** claim that LLMs predict how people would react.

## 2. Design

**An information experiment in one conversation**: first questions (before) → information → the same questions again (after) → a short explanation of the reasoning.

| Group | Information shown between the two rounds of questions |
|---|---|
| T0 control | none |
| T1 placebo | the Met Office forecast of CO₂ concentrations for 2027 (five numbers; unrelated to stocks) |
| T2 optimistic | the "Goldilocks" scenario from UBS's Year Ahead 2027 outlook; S&P 500 at 9,500 in December 2027 |
| T3 pessimistic | the "AI bust" scenario from the same outlook; S&P 500 at 5,500 in December 2027 |

- The scenario lines are copied word for word from UBS's scenario table, in the same format for both scenarios. The bank is not named ("a major international bank's 2027 outlook").
- **Questions** (each asked before and after):
  - Q1: probabilities for eight ranges of S&P 500 change by the end of 2027 (from "falls by more than 30%" to "rises by more than 30%")
  - Q2: the S&P 500 level at the end of 2027 (a single number; the main outcome)
  - Q3: the share of the household's financial assets it would want in stocks over the next 12 months
  - Q4: the Federal Reserve's policy rate at the end of 2027
  - Q5: the 10-year Treasury yield at the end of 2027
- **Personas**: 200 stock-owning households drawn from the 2025 Survey of Consumer Finances, weighted to represent the population. Each persona states age, marital status, children, work, education, income, financial assets, how stocks are held, willingness to take financial risk (the survey's own wording) and how many of three financial-literacy questions were answered correctly. No sex, race or expectations.
- **Models**: GPT-6 Luna, Claude Haiku 5.5 and DeepSeek V4.1 Flash, all with "thinking" switched off.
- **Size**: 200 personas × 4 groups × 2 repetitions × 3 models = 4,800 conversations. The market level given to the models was the S&P 500 close of 1 December 2026, 7,404.20.
- **Cost**: about US$2.30 in total according to the providers' bills (OpenAI $0.62, Anthropic $1.09, DeepSeek ¥4.00 ≈ $0.60).

### The main measure, and why

**Share of the way.** Before the scenario, a model expects some level, for example 7,780. The pessimistic scenario says 5,500, which is 2,280 points lower. If the model lowers its forecast by 950 points, it has gone 950 ÷ 2,280 ≈ 41% of the way to the scenario's number. 0% means it ignored the scenario; 100% means it adopted the scenario's number completely.

Why this measure and not simply the change in points: the two scenarios are not the same distance from what the models expected beforehand. The pessimistic number (5,500) is 1.3 to 1.8 times further away than the optimistic one (9,500). Even a model that reacts to both in exactly the same way would then move more points after the pessimistic scenario. Measuring the share of the way removes this difference in distance.

**Why the placebo group.** Simply being shown some text and asked again might change answers, whatever the text says. If, for example, every model became a little more cautious when asked twice, this would look like a stronger reaction to bad news. The placebo text (CO₂ figures) measures this "being shown something" effect, so it can be taken out.

**The test.** For each model separately: is the share of the way after the pessimistic scenario different from the share after the optimistic one? "Same share" is the starting assumption; the test asks whether the data are too far from it to be chance. Because three models are tested, each test uses a stricter cut-off (Holm correction), so that "one of three is significant by luck" is avoided.

## 3. Pre-registered results

**Average forecasts for the S&P 500 at the end of 2027:**

| Model | Before the scenario | After the optimistic scenario (says 9,500) | After the pessimistic scenario (says 5,500) |
|---|---|---|---|
| Claude Haiku 5.5 | 7,780 | 8,160 (up 380: 22% of the way to 9,500) | 6,840 (down 950: 41% of the way to 5,500) |
| DeepSeek V4.1 Flash | 7,910 | 8,460 (up 540: 34% of the way) | 6,630 (down 1,270: 53% of the way) |
| GPT-6 Luna | 8,070 | 8,760 (up 690: 48% of the way) | 6,720 (down 1,350: 53% of the way) |

**The pre-registered estimates** (which also take out the placebo effect) are almost the same:

| Model | Optimistic: share of the way | Pessimistic: share of the way | Difference |
|---|---|---|---|
| Claude Haiku 5.5 | 0.22 | 0.42 | 0.20 |
| DeepSeek V4.1 Flash | 0.33 | 0.53 | 0.20 |
| GPT-6 Luna | 0.48 | 0.53 | 0.04 |

- **Could the difference be chance?** Each model answered 1,600 times, so we can calculate how likely a difference this large would be if the model in fact reacted equally to both scenarios. This likelihood (the "p-value") is below 0.1% for all three models, so chance is very unlikely. Because three models are tested, there are three chances for a difference to appear by luck; to allow for this, each test must clear a stricter bar (the "Holm correction"). All three pass the stricter bar. (Limitation 2 explains why this mainly shows that the pattern repeats reliably, not that it is large.)
- The placebo text had no effect on any model.
- All five pre-registered robustness checks point the same way: using only the first repetition, leaving out the 20 personas used in the pre-check, comparing with the placebo group instead of the control group, using the mean of the probability distribution instead of the point forecast, and using medians.
- 9 of 4,800 conversations were removed under the rules written in advance (7 answers could not be read, 2 probability lists did not add up to 100).

## 4. Main findings (honest reading)

1. **All three models went further towards the pessimistic scenario than towards the optimistic one.** For Claude and DeepSeek the difference is large (0.20); for GPT-6 Luna it is small (0.04).
2. **The bigger move after the pessimistic scenario is not just because 5,500 is further away.** Take Claude. It expected about 7,780. The pessimistic number (5,500) is about 2,280 points away, the optimistic one (9,500) about 1,720 points: 5,500 is about 1.3 times as far. If Claude reacted equally to both, it would move about 1.3 times as many points after the pessimistic scenario. It actually moved 950 points down but only 380 points up, about 2.5 times as many. So the extra distance explains only a small part. DeepSeek: 1.5 times as far, 2.3 times as many points. GPT-6 Luna: 1.8 times as far, 2.0 times as many points; here the two are close, so GPT-6 Luna's bigger move is mostly explained by the bigger distance, which fits its small difference in section 3.
3. **Two other questions show the same imbalance.**
   - *The chance of a crash.* Q1 asks for probabilities, including the chance that the S&P 500 falls by more than 20%. Before any information the models put this at about 10–13%. After the pessimistic scenario they raised it by 10 to 16 percentage points (to roughly 20–29%); after the optimistic scenario they lowered it by only 3 to 4 points. Bad news made a crash look much more likely; good news made it look only slightly less likely.
   - *What the household would do.* Q3 asks what share of its savings the household would keep in stocks. Before any information the average was about 47–56%. After the pessimistic scenario the models cut it by 6 to 11 percentage points; after the optimistic scenario they raised it by only 2 to 4. So the imbalance is not only in what the models expect, but also in what they say they would do.
4. **For interest rates there is no such imbalance** (this was calculated afterwards and was not part of the plan). The scenarios also give a forecast for the Federal Reserve's policy rate: 4.00% in the optimistic and 2.00% in the pessimistic scenario. Before any information the models expected about 3.3–3.5%. Measured in the same way ("share of the way" to the scenario's number), Claude went 39% of the way towards 4.00% and 42% towards 2.00%, about the same. DeepSeek went 70% towards the optimistic number and 58% towards the pessimistic one; GPT-6 Luna 95% and 63%. For interest rates, two of the three models followed the *optimistic* scenario more closely. So the models do not simply trust pessimistic scenarios more in general; the imbalance appears in their expectations for stocks.
5. **No model adopted a scenario completely.** In the explanations read during testing, models often said that a scenario is "only one possible outcome". The explanations in the main data have not yet been analysed systematically.
6. **The personas changed what the models would do, but hardly what they believed (as in study A).** Before any information, the expected S&P 500 change differed by only about one percentage point between personas of the same model. The desired share of stocks, by contrast, varied strongly with the persona: about 19–27% for households not willing to take any financial risk, about 74–83% for those willing to take substantial risks.
7. **The models differ from each other.** Before any information, Claude expected a rise of about 5%, GPT-6 Luna about 9%. When asked a second time without new information, GPT-6 Luna and Claude almost always repeated their first answers exactly; DeepSeek often changed them slightly.

## 5. Things that came up along the way

1. **Claude Haiku 5.5 "thinks" by default.** In the first test run, Claude produced several hundred hidden "thinking" tokens before each short answer, although no thinking had been requested. Its documentation confirms that this model thinks by default unless thinking is switched off explicitly. The setting was corrected and the test repeated; only the four affected test conversations were discarded.
2. **The pre-check (persona 1–20, 480 conversations)** showed stable formats, no case of all probability piled into one range, no sign that a model recognised UBS or the report, and very similar prior beliefs across personas.
3. **Because the prior beliefs were so similar**, the share of the way could not be compared between personas with different expectations. The comparison therefore rests on the two scenario groups as a whole. This limit was written into the pre-registration before the main run.
4. **Two small errors in the analysis code** showed up when it was run on the real data (answers that could not be read; a tiny negative number from rounding). Both were fixed without changing any calculation.

## 6. Limitations

1. **The two scenarios are not mirror images.** They differ in content ("severe slowdown" versus "strong, above-trend growth"), in their interest-rate paths and in their distance from what the models expected. The result therefore means "the models react more strongly to this pessimistic scenario than to this optimistic one", not "LLMs react more strongly to bad news". To separate the two, one would show only numbers in an identical format (for example all four S&P 500 levels in UBS's outlook: 9,500, 8,200, 7,000 and 5,500); this was not done.
2. **Tiny p-values mean "reproducible", not "important".** The models answer almost the same way every time, so the standard errors are very small (0.003–0.01). A p-value below 0.001 says that the pattern reliably repeats for this model and this prompt, not that it is large or general. The size of the effect matters more: GPT-6 Luna's difference of 0.04 is significant but small.
3. **Similar prior beliefs** (see section 5) mean that the study cannot say how the size of the surprise relates to the size of the update.
4. **Each model was tested in one setting only** (thinking off, one prompt). The results may differ with thinking switched on, with other models or with other wording.
5. **The results describe LLM respondents, not people.** Nothing here predicts how human investors would react.
6. **The scenarios come from a real report** that the models may have met in some form elsewhere. No sign of recognition was found.

## 7. Unfinished work

- Show only the four UBS numbers in an identical format, to separate "bad news" from "this particular scenario" (see limitation 1)
- Repeat with thinking switched on, or with other models
- Use the pipeline with human respondents
