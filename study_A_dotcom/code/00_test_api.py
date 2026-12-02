"""
Step 0: check that the API key, the model name and 'reasoning off' all work.
Run this before anything else. It makes ONE cheap call.

    python code/00_test_api.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llm_client import ask_json                       # noqa: E402
from llm_settings import MODEL, REASONING_EFFORT      # noqa: E402

r = ask_json(
    system="You are a helpful assistant.",
    user='Reply with exactly this JSON object: {"ok": true}',
    mock_answer=lambda rng: {"ok": True},
)

print(f"model requested : {MODEL} (reasoning_effort={REASONING_EFFORT})")
print(f"model returned  : {r['model_returned']}")
try:
    import openai, httpx, pydantic
    print(f"versions        : python {sys.version.split()[0]}, openai {openai.__version__}, "
          f"httpx {httpx.__version__}, pydantic {pydantic.__version__}")
except Exception as e:  # noqa: BLE001
    print(f"versions        : could not read ({e})")
print(f"answer          : {r['raw_text']}")
print(f"tokens          : prompt {r['prompt_tokens']}, completion {r['completion_tokens']}")

if r["error"]:
    print(f"\nERROR: {r['error']}")
    if r.get("traceback"):
        print("\n----- full error details -----")
        print(r["traceback"])
    print("Copy this error message and send it to Claude.")
    sys.exit(1)
print("\nOK: the API works with these settings.")
print("Write the 'model returned' line into data_log.md (it is the exact model version).")
