"""
Study A, other models: analyse a re-run of Pilot 2 with exactly the code and rules of 06_analyze_pilot2.py
(prereg_rules.md sections 5-7 and supplement 4). Nothing in 06_analyze_pilot2.py is changed; this script
only points its output folder to the re-run's folder, so the original Pilot 2 results are not overwritten.

    python study_A_dotcom/code/06m_analyze_pilot2_models.py --tag pilot2_anthropic

Reads the newest results/<tag>/<tag>_twostep_*.csv and the model's own recognition pre-check in
results/precheck_<provider>/ (from 03bm_recognition_models.py); writes pilot2_analysis.md etc. into results/<tag>/.
"""
import argparse
import importlib.util
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE))
spec = importlib.util.spec_from_file_location("ana06", CODE / "06_analyze_pilot2.py")
ana06 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ana06)

ap = argparse.ArgumentParser()
ap.add_argument("--tag", required=True, help="e.g. pilot2_anthropic")
ap.add_argument("--mock", action="store_true")
a = ap.parse_args()
folder = ana06.ROOT / "results" / a.tag
files = sorted(p for p in folder.glob(f"{a.tag}_twostep_*.csv") if ("MOCK_" in p.name) == a.mock)
if not files:
    sys.exit(f"no {a.tag}_twostep_*.csv in {folder}")
ana06.DIR = folder
# prereg section 6 uses the model's own step-3 recognition rate: results/precheck_<provider>/
ana06.PRECHECK = ana06.ROOT / "results" / f"precheck_{a.tag.split('_', 1)[1]}"
if not list(ana06.PRECHECK.glob("03b_recognition_*.csv")):
    sys.exit(f"run 03bm_recognition_models.py first: nothing in {ana06.PRECHECK}")
sys.argv = [sys.argv[0], "--file", str(files[-1])]
ana06.main()
