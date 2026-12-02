"""
Model settings shared by every LLM script in this project.
Change them here only, so that every step uses the same model.

Decision 2026-11-30: main model = GPT-6 Luna with reasoning switched off.
"""

import os

MODEL = "gpt-6-luna"        # the model name you see in your OpenAI account
REASONING_EFFORT = "none"   # reasoning switched off
TEMPERATURE = None          # None = model default; record it if you change it
N_REPS = 10                 # repetitions per question in the pre-checks

# Test mode: set the environment variable LLM_MOCK=1 to run every script
# without calling the API (fake answers, only to check that the code works).
MOCK = os.environ.get("LLM_MOCK") == "1"
