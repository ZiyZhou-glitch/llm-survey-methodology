"""
One small test call to a provider, to check the key, the package and the settings.

    python common/test_api.py anthropic      # or: openai / deepseek
"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llm_clients import PROVIDERS, chat  # noqa: E402

provider = sys.argv[1] if len(sys.argv) > 1 else "anthropic"
pkg = {"openai": "openai", "anthropic": "anthropic", "deepseek": "openai"}[provider]
try:
    print(f"package {pkg} version:", importlib.import_module(pkg).__version__)
except ImportError:
    sys.exit(f"package '{pkg}' is not installed in this environment: pip install {pkg}")

rec = chat(provider,
           system="You are a 45-year-old person living in the United States.",
           messages=[{"role": "user", "content":
                      'What is 2 + 2? Reply only in JSON: {"answer": <number>, "note": "<one short sentence>"}'}])
for k in ["provider", "model_requested", "settings", "model_returned", "input_tokens", "output_tokens",
          "raw_text", "parsed", "error"]:
    print(f"{k:16s} {rec[k]}")
if rec["traceback"]:
    print(rec["traceback"])
print("\nOK" if rec["parsed"] and not rec["error"] else "\nNOT OK - send this output to Claude")
