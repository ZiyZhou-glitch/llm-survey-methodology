"""
One interface for the three model providers used in study B (decisions: study_B_ai2026/data_log.md).

    from llm_clients import chat
    rec = chat("anthropic", system="...", messages=[{"role": "user", "content": "..."}])

Every call returns a record dict that is written to the results as is:
timestamp_utc, provider, model_requested, settings, model_returned, raw_text, parsed (JSON or None),
input_tokens, output_tokens, error, traceback.

API keys are read from environment variables only (never from files):
    OPENAI_API_KEY, ANTHROPIC_API_KEY, DEEPSEEK_API_KEY
Test mode without any API call:  export LLM_MOCK=1
"""
import json
import os
import random
import re
import time
import traceback
from datetime import datetime, timezone

# provider -> fixed settings (thinking / reasoning switched off for all three)
PROVIDERS = {
    "openai":    {"model": "gpt-6-luna",       "settings": {"reasoning_effort": "none"}},
    # Haiku 5.5 runs adaptive thinking by default; it must be disabled explicitly (found in smoke1, 2026-12-02)
    "anthropic": {"model": "claude-haiku-5-5", "settings": {"max_tokens": 1024, "thinking": {"type": "disabled"}}},
    "deepseek":  {"model": "deepseek-flash",   "settings": {"thinking": "disabled"}},
}
MOCK = os.environ.get("LLM_MOCK") == "1"
RETRIES = 3


def parse_json(text):
    """Return the first JSON object in the text (tolerates code fences), or None."""
    if not text:
        return None
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", t, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except json.JSONDecodeError:
                return None
    return None


def _call_openai(system, messages):
    from openai import OpenAI
    r = OpenAI().chat.completions.create(
        model=PROVIDERS["openai"]["model"],
        messages=[{"role": "system", "content": system}] + messages,
        response_format={"type": "json_object"},
        reasoning_effort="none")
    return r.choices[0].message.content, r.model, r.usage.prompt_tokens, r.usage.completion_tokens


def _call_anthropic(system, messages):
    import anthropic
    r = anthropic.Anthropic().messages.create(
        model=PROVIDERS["anthropic"]["model"], max_tokens=1024, system=system, messages=messages,
        thinking={"type": "disabled"})
    types = [getattr(b, "type", "?") for b in r.content]
    if "thinking" in types or "redacted_thinking" in types:
        raise RuntimeError(f"thinking block returned although thinking is disabled: {types}")
    if r.stop_reason not in ("end_turn", "stop_sequence"):
        raise RuntimeError(f"stop_reason={r.stop_reason}")
    text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    return text, r.model, r.usage.input_tokens, r.usage.output_tokens


def _call_deepseek(system, messages):
    from openai import OpenAI
    r = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"], base_url="https://api.deepseek.com").chat.completions.create(
        model=PROVIDERS["deepseek"]["model"],
        messages=[{"role": "system", "content": system}] + messages,
        response_format={"type": "json_object"},
        extra_body={"thinking": {"type": "disabled"}})
    return r.choices[0].message.content, r.model, r.usage.prompt_tokens, r.usage.completion_tokens


CALLERS = {"openai": _call_openai, "anthropic": _call_anthropic, "deepseek": _call_deepseek}


def chat(provider, system, messages, mock_answer=None, seed=None):
    rec = {"timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "provider": provider, "model_requested": PROVIDERS[provider]["model"],
           "settings": json.dumps(PROVIDERS[provider]["settings"]), "model_returned": None,
           "raw_text": None, "parsed": None, "input_tokens": None, "output_tokens": None,
           "error": None, "traceback": None}
    if MOCK:
        rng = random.Random(seed)
        ans = mock_answer(rng) if callable(mock_answer) else (mock_answer or {"mock": True})
        rec.update(model_returned="MOCK", raw_text=json.dumps(ans), parsed=ans,
                   input_tokens=0, output_tokens=0)
        return rec
    for attempt in range(1, RETRIES + 1):
        try:
            text, model, tin, tout = CALLERS[provider](system, messages)
            rec.update(model_returned=model, raw_text=text, parsed=parse_json(text),
                       input_tokens=tin, output_tokens=tout, error=None, traceback=None)
            if rec["parsed"] is None:
                rec["error"] = "could not parse JSON"
            return rec
        except Exception as e:  # keep going; record the last error
            rec.update(error=f"{type(e).__name__}: {e}", traceback=traceback.format_exc())
            time.sleep(2 * attempt)
    return rec
