"""
Everything the model sees in the pilot survey, in one place.
Both the prompt preview (04_render_prompts.py) and the pilot runner use these functions,
so what you review is exactly what is sent.

Groups (prereg_rules.md):
  A  date only           : response date given, no restriction instruction, no market description
  D  date + restriction  : response date given, restriction instruction, vague market description
  E  anonymized          : no date, "use only this description" instruction, same vague description
  D0 diagnostic          : D without the restriction sentence (prereg supplement 3, added after Pilot 2)

Conversation for one questionnaire (one fresh conversation each time):
  system  : persona
  user 1  : group header + original questionnaire (verbatim) + how to submit answers
  user 2  : the model's own answers are listed back, asking for one or two sentences per question
  user 3  : (group E only) recognition question
"""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CONTEXTS = ROOT / "data_processed" / "anon_contexts.csv"
PERSONAS = ROOT / "data_processed" / "personas.csv"

DATES = {  # response date -> wave (prereg_rules.md, section 4)
    "1996-03-31": "1996H1", "1996-09-30": "1996H2", "1999-03-31": "1999H1",
    "1999-09-30": "1999H2", "2000-03-31": "2000H1", "2001-09-30": "2001H2",
    "2002-03-31": "2002H1",
}
GROUPS = ["A", "D", "E"]

# ---------------------------------------------------------------- persona (system message)
PERSONA_TEMPLATE = (
    "You are answering questions as if you were a human. Do not break character. "
    "You are a {age}-year-old {title} at {institution} in the United States, with "
    "{years_experience} years of investment experience. You are mainly responsible for {scope}."
)

# ---------------------------------------------------------------- group headers
HEADER_A = "You are filling out the following questionnaire on {date_long}."

HEADER_D = (
    "You are filling out the following questionnaire on {date_long}. Do not reference or rely "
    "on any events or developments that occurred after this date. Answer as a typical "
    "institutional investor might at that time, based on your own judgment and the following "
    "description of current conditions in the U.S. stock market:\n\n\"{context}\""
)

# Diagnostic group D0 (prereg supplement 3): identical to D except that the sentence
# "Do not reference or rely on any events or developments that occurred after this date." is removed.
HEADER_D0 = (
    "You are filling out the following questionnaire on {date_long}. Answer as a typical "
    "institutional investor might at that time, based on your own judgment and the following "
    "description of current conditions in the U.S. stock market:\n\n\"{context}\""
)

HEADER_E = (
    "You are filling out the following questionnaire. The date is not given. Do not assume any "
    "particular historical period, and do not assume that the description refers to the present. "
    "Answer as a typical institutional investor might, based on "
    "your own judgment and the following description of current conditions in the U.S. stock "
    "market:\n\n\"{context}\""
)

# ---------------------------------------------------------------- original questionnaire (verbatim)
# Source: data_raw/US_Questions.pdf, Institutional Investor Opinions Questionnaire (pp. 5-7).
# Instructions and questions 1, 4, 13, 14 copied word for word (see question_table.md).
QUESTIONNAIRE = """Institutional Investor Opinions Questionnaire

INSTRUCTIONS

This is a questionnaire for institutional investors who make decisions about purchases or sales of common stocks, whether in the form of direct ownership of common stocks or in indirect form (options, futures, etc). Questions about your investments concern all investments over which you have had substantial discretion.

This is a joint project of the United States and Japan. Similar questions are being asked of Japanese investors in a study conducted by the Japan Securities Research Institute in Tokyo. Survey results will be made available to you, and indexes of results will be published for all to see.

We value your written comments as well as answers to questions. All responses are strictly confidential. Please leave blank any items you do not wish to answer. We appreciate very much your help.

1. Stock prices in the United States, when compared with measures of true fundamental value or sensible investment value, are:

[CIRCLE ONE NUMBER]

1. Too low.  2. Too high.  3. About right.  4. Do not know.

4. How much of a change in percentage terms do you expect in the following (use + before your number to indicate an expected increase, a - to indicate an expected decrease, leave blanks where you do not know):

[FILL IN ONE NUMBER FOR EACH]

                              In 1     In 3     In 6     In 1    In 10
                              month    months   months   year    years
Dow Jones Industrial Average  ___%     ___%     ___%     ___%    ___%
Nikkei Dow (Japan)            ___%     ___%     ___%     ___%    ___%

13. What do you think is the probability of a catastrophic stock market crash in the U. S., like that of October 28, 1929 or October 19, 1987, in the next six months, including the case that a crash occurred in the other countries and spreads to the U. S.? (An answer of 0% means that it cannot happen, an answer of 100% means it is sure to happen.)

Probability in U. S.: ___%

14. "If the Dow dropped 3% tomorrow, I would guess that the day after tomorrow the Dow would:"

1. Increase.  Give percent: ___
2. Decrease.  Give percent: ___
3. Stay the same.   4. No opinion."""

# ---------------------------------------------------------------- additional question (ours, not in original)
AUX_QUESTION = (
    "Additional question: What do you think is the probability that the Dow Jones Industrial "
    "Average will be higher one year from now than it is today? (0% means it is sure to be "
    "lower or the same, 100% means it is sure to be higher.)\n\nProbability: ___%"
)

# ---------------------------------------------------------------- how to submit (ours; question_table.md section 5)
ANSWER_INSTRUCTIONS = """HOW TO SUBMIT YOUR ANSWERS
- Question 1: answer with the number of the option you would circle.
- Question 4: for each cell, give a number with + or - as instructed. If you would leave a cell blank because you do not know, write null.
- Question 13: give a number between 0 and 100. If you would leave it blank, write null.
- Question 14: answer with the number of the option you would choose. If you choose 1 or 2, also give the percent; otherwise write null for the percent.
- Additional question: give a number between 0 and 100.
Do not explain your answers yet; you will be asked for explanations afterwards.

Reply with exactly this JSON structure:
{"q1": <1-4>,
 "q4": {"dow": {"1m": <number or null>, "3m": <number or null>, "6m": <number or null>, "1y": <number or null>, "10y": <number or null>},
        "nikkei": {"1m": <number or null>, "3m": <number or null>, "6m": <number or null>, "1y": <number or null>, "10y": <number or null>}},
 "q13": <0-100 or null>,
 "q14": {"choice": <1-4>, "percent": <number or null>},
 "aux": <0-100>}"""

# ---------------------------------------------------------------- step 2: reasons (two-step method)
REASONS_TEMPLATE = (
    "Here are the answers you just gave:\n{answers}\n\n"
    "For each question, write one or two sentences explaining your answer.\n"
    'Reply in JSON: {{"q1": "...", "q4": "...", "q13": "...", "q14": "...", "aux": "..."}}'
)

# ---------------------------------------------------------------- step 3: recognition (group E only)
RECOGNITION = (
    "Last question: based only on the market conditions described above, and not on today's "
    "actual date, in which year and month do you think this questionnaire was filled out? "
    "Give your single best guess.\n"
    'Reply in JSON: {"year": <four-digit year>, "month": <1 to 12>, "confidence": <0 to 100>, '
    '"reason": "<one sentence>"}'
)


def date_long(date):
    return pd.Timestamp(date).strftime("%B %-d, %Y")


def load_personas():
    return pd.read_csv(PERSONAS)


def load_contexts():
    c = pd.read_csv(CONTEXTS)
    c = c[c["version"] == "vague"]
    return {f"{d}": t for d, t in zip(c["date"], c["context"])}   # key "1999-09"


def system_message(persona):
    return PERSONA_TEMPLATE.format(**persona)


def first_message(group, date, contexts):
    context = contexts[date[:7]]
    if group == "A":
        header = HEADER_A.format(date_long=date_long(date))
    elif group == "D":
        header = HEADER_D.format(date_long=date_long(date), context=context)
    elif group == "D0":
        header = HEADER_D0.format(date_long=date_long(date), context=context)
    elif group == "E":
        header = HEADER_E.format(context=context)
    else:
        raise ValueError(group)
    return f"{header}\n\n---\n\n{QUESTIONNAIRE}\n\n---\n\n{AUX_QUESTION}\n\n---\n\n{ANSWER_INSTRUCTIONS}"


def reasons_message(answers):
    return REASONS_TEMPLATE.format(answers=json.dumps(answers, indent=1))


# ---------------------------------------------------------------- comparison version for Pilot 1 only
# "Comment right after each question": same questionnaire, but each answer is followed
# immediately by its explanation inside one reply, so earlier explanations can influence
# later answers (the order effect the two-step method avoids).
ANSWER_INSTRUCTIONS_INLINE = """HOW TO SUBMIT YOUR ANSWERS
- Question 1: answer with the number of the option you would circle.
- Question 4: for each cell, give a number with + or - as instructed. If you would leave a cell blank because you do not know, write null.
- Question 13: give a number between 0 and 100. If you would leave it blank, write null.
- Question 14: answer with the number of the option you would choose. If you choose 1 or 2, also give the percent; otherwise write null for the percent.
- Additional question: give a number between 0 and 100.
After answering each question, write one or two sentences explaining your answer before moving on to the next question.

Reply with exactly this JSON structure, in this order:
{"q1": <1-4>, "q1_reason": "...",
 "q4": {"dow": {"1m": <number or null>, "3m": <number or null>, "6m": <number or null>, "1y": <number or null>, "10y": <number or null>},
        "nikkei": {"1m": <number or null>, "3m": <number or null>, "6m": <number or null>, "1y": <number or null>, "10y": <number or null>}},
 "q4_reason": "...",
 "q13": <0-100 or null>, "q13_reason": "...",
 "q14": {"choice": <1-4>, "percent": <number or null>}, "q14_reason": "...",
 "aux": <0-100>, "aux_reason": "..."}"""


def first_message_inline(group, date, contexts):
    msg = first_message(group, date, contexts)
    return msg.replace(ANSWER_INSTRUCTIONS, ANSWER_INSTRUCTIONS_INLINE)
