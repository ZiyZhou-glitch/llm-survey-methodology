"""
One function to call the model and get a JSON answer back.
Every call is a fresh conversation: nothing is remembered between calls.
"""

import json
import random
import re
import time
import traceback
from datetime import datetime, timezone

from llm_settings import MOCK, MODEL, REASONING_EFFORT, TEMPERATURE

_client = None


def _get_client():
    global _client
    if _client is None:
        from openai import OpenAI          # reads OPENAI_API_KEY from the environment
        _client = OpenAI()
    return _client


def _parse_json(text):
    try:
        return json.loads(text)
    except (TypeError, json.JSONDecodeError):
        match = re.search(r"\{.*\}", text or "", flags=re.S)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
    return None


def ask_json(system, user, mock_answer=None, seed=None):
    """
    Send one system + user message, expect a JSON object back.
    Returns a dict with the parsed answer and everything needed for the log.
    mock_answer: function(rng) -> dict, used only when LLM_MOCK=1.
    """
    return ask_messages([{"role": "system", "content": system},
                         {"role": "user", "content": user}],
                        mock_answer=mock_answer, seed=seed)


def ask_messages(messages, mock_answer=None, seed=None):
    """
    Same as ask_json, but takes the whole conversation so far
    (system, user, assistant, user, ...) and returns the next JSON answer.
    """
    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model_requested": MODEL,
        "reasoning_effort": REASONING_EFFORT,
        "temperature": TEMPERATURE,
        "model_returned": None,
        "raw_text": None,
        "parsed": None,
        "prompt_tokens": None,
        "completion_tokens": None,
        "error": None,
        "traceback": None,
    }

    if MOCK:
        rng = random.Random(seed)
        answer = mock_answer(rng) if mock_answer else {}
        record.update(model_returned="MOCK", raw_text=json.dumps(answer), parsed=answer,
                      prompt_tokens=0, completion_tokens=0)
        return record

    kwargs = dict(
        model=MODEL,
        messages=messages,
        response_format={"type": "json_object"},
    )
    if REASONING_EFFORT is not None:
        kwargs["reasoning_effort"] = REASONING_EFFORT
    if TEMPERATURE is not None:
        kwargs["temperature"] = TEMPERATURE

    for attempt in range(3):
        try:
            resp = _get_client().chat.completions.create(**kwargs)
            text = resp.choices[0].message.content
            record.update(
                model_returned=resp.model,
                raw_text=text,
                parsed=_parse_json(text),
                prompt_tokens=getattr(resp.usage, "prompt_tokens", None),
                completion_tokens=getattr(resp.usage, "completion_tokens", None),
                error=None,
            )
            if record["parsed"] is None:
                record["error"] = "could not parse JSON"
            return record
        except Exception as e:                      # network, rate limit, wrong parameter ...
            record["error"] = f"{type(e).__name__}: {e}"
            record["traceback"] = traceback.format_exc()
            time.sleep(3 * (attempt + 1))
    return record
