"""Settings and business rules that a person may want to change."""
import os
from pathlib import Path

ROOT = Path(__file__).parent
if (ROOT / ".env").exists():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

BASE_URL = os.environ.get("BASE_URL", "https://analyst-assessment-production.up.railway.app").rstrip("/")
CRM_TOKEN = os.environ.get("CRM_TOKEN", "")
DB_PATH = os.environ.get("DB_PATH", str(ROOT / "state.db"))

PARENT_NAME = "Bellhaven Senior Living (Parent Account)"

# Website wording -> CRM care_type
CARE_MAP = {
    "Short-Term Rehabilitation & Nursing": "Skilled Nursing",
    "Assisted Living": "Assisted Living",
    "Memory Support": "Memory Care",
}

# Tie-breaker when several accounts share an address and none is under Bellhaven.
# About page: Harborview's whole family joined in 2025, only "select" Cedar Trail sites in 2026.
ACQUIRED_PARENTS = ["Harborview Care Group", "Cedar Trail Communities"]

# Stop the run if the site suddenly shows far fewer locations than last time.
MIN_SHARE_OF_LAST_RUN = 0.8
