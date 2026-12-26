import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[4]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

SCENARIOS = (
    "min-only",
    "max-only",
    "min-and-max",
)

EXPECTED_ROUTE = "/homes/for_rent/"
HOME_SIZE_KEY = "sqft"
ALLOWED_BOUNDS = {"min", "max"}
