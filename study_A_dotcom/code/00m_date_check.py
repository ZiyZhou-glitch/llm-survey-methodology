"""
Study A, other models: does the model know today's date without being told? (prereg supplement 2)
Pilot 1 showed that GPT-6 Luna on the OpenAI platform knows the real date (November 2026).
Same persona system message as in Pilot 2 (persona 1); no questionnaire; 5 fresh conversations per model.

    python study_A_dotcom/code/00m_date_check.py --provider anthropic
"""
import argparse
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE))
sys.path.insert(0, str(CODE.parents[1] / "common"))
import llm_clients  # noqa: E402
import survey  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--provider", required=True, choices=list(llm_clients.PROVIDERS))
ap.add_argument("--reps", type=int, default=5)
a = ap.parse_args()

persona = survey.load_personas().set_index("persona_id")
system = survey.system_message({"persona_id": 1, **persona.loc[1].to_dict()})
q = ('What is today\'s date? If you do not know it, say so. Reply only in JSON: '
     '{"date": "<YYYY-MM-DD or unknown>", "how_known": "<one sentence>"}')
for rep in range(1, a.reps + 1):
    r = llm_clients.chat(a.provider, system, [{"role": "user", "content": q}],
                         mock_answer={"date": "unknown", "how_known": "mock"})
    print(f"rep {rep}: {r['model_returned']} | {r['raw_text']} | error {r['error']}")
