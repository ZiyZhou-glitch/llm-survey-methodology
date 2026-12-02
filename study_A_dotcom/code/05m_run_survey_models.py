"""
Study A, other models: re-run Pilot 2 exactly as before, but with Claude Haiku 5.5 or DeepSeek V4.1 Flash.
(prereg_rules.md, supplement 4)

Nothing in survey.py or 05_run_survey.py is changed: this script imports 05_run_survey.py and only
replaces the function that calls the model, so every message is word-for-word the same as in Pilot 2.
Model calls go through the shared client common/llm_clients.py (thinking switched off for all models).

    python study_A_dotcom/code/05m_run_survey_models.py --provider anthropic --tag pilot2_anthropic \
        --personas 1-50 --dates all --groups A,D,E --reps 2

Output: results/<tag>/<tag>_twostep_<timestamp>.jsonl and .csv (same columns as Pilot 2).
Keys: environment variables only (ANTHROPIC_API_KEY, DEEPSEEK_API_KEY). Test mode: LLM_MOCK=1.
"""
import importlib.util
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE))
sys.path.insert(0, str(CODE.parents[1] / "common"))
import llm_clients  # noqa: E402

spec = importlib.util.spec_from_file_location("run05", CODE / "05_run_survey.py")
run05 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run05)

provider = None


def ask_messages_other(messages, mock_answer=None, seed=None):
    """Same input and output as llm_client.ask_messages, but sent to `provider`."""
    system, rest = messages[0]["content"], messages[1:]
    rec = llm_clients.chat(provider, system, rest, mock_answer=mock_answer, seed=seed)
    return {"timestamp_utc": rec["timestamp_utc"], "model_returned": rec["model_returned"],
            "raw_text": rec["raw_text"], "parsed": rec["parsed"],
            "prompt_tokens": rec["input_tokens"], "completion_tokens": rec["output_tokens"],
            "error": rec["error"], "traceback": rec["traceback"]}


def main():
    global provider
    args = sys.argv[1:]
    if "--provider" not in args:
        sys.exit("--provider anthropic|deepseek|openai is required")
    i = args.index("--provider")
    provider = args[i + 1]
    if provider not in llm_clients.PROVIDERS:
        sys.exit(f"unknown provider {provider}")
    del args[i:i + 2]
    # route all model calls of 05_run_survey.py to the chosen provider
    run05.ask_messages = ask_messages_other
    run05.MODEL = llm_clients.PROVIDERS[provider]["model"]
    run05.REASONING_EFFORT = str(llm_clients.PROVIDERS[provider]["settings"])
    run05.TEMPERATURE = None
    run05.MOCK = llm_clients.MOCK
    sys.argv = [sys.argv[0]] + args
    run05.main()


if __name__ == "__main__":
    main()
