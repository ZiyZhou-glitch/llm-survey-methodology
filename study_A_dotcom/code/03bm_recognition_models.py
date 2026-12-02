"""
Study A, other models: the step-3 recognition pre-check (03b_recognition.py) with another model.
Needed because prereg section 6 ("anonymisation effective") uses this model's own recognition rate.
Nothing in 03b_recognition.py is changed; this script only swaps the model call and the output folder.

    python study_A_dotcom/code/03bm_recognition_models.py --provider anthropic

Output: results/precheck_<provider>/03b_recognition_<timestamp>.csv (same columns as step 3)
"""
import argparse
import importlib.util
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE))
sys.path.insert(0, str(CODE.parents[1] / "common"))
import llm_clients  # noqa: E402

spec = importlib.util.spec_from_file_location("rec03b", CODE / "03b_recognition.py")
rec = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rec)

ap = argparse.ArgumentParser()
ap.add_argument("--provider", required=True, choices=list(llm_clients.PROVIDERS))
a = ap.parse_args()


def ask_json_other(system, user, mock_answer=None, seed=None):
    r = llm_clients.chat(a.provider, system, [{"role": "user", "content": user}],
                         mock_answer=mock_answer, seed=seed)
    return {"raw_text": r["raw_text"], "parsed": r["parsed"], "error": r["error"],
            "model_requested": r["model_requested"], "model_returned": r["model_returned"],
            "reasoning_effort": r["settings"], "temperature": None,
            "prompt_tokens": r["input_tokens"], "completion_tokens": r["output_tokens"],
            "timestamp_utc": r["timestamp_utc"]}


rec.ask_json = ask_json_other
rec.MOCK = llm_clients.MOCK
rec.OUT_DIR = rec.ROOT / "results" / f"precheck_{a.provider}"
rec.main()
