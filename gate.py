"""Local gate, run by the pre-push hook in place of GitHub Actions. Exits non-zero at the first failing step.

The fact check reads the three upstream checkouts from the untracked qa/paths.local.json
({"rankings": ..., "factory": ..., "canada": ...}) when it exists, else from sibling folders.
"""

import json
import subprocess
import sys
from pathlib import Path

PY = sys.executable
ROOT = Path(__file__).resolve().parent
STEPS = [
    [PY, "-m", "pytest", "-q"],
    [PY, "-m", "ruff", "check", "."],
    [PY, "-m", "ruff", "format", "--check", "."],
]
SIBLINGS = {"rankings": "MMA-Career-Rankings", "factory": "Optimization-Factory", "canada": "Canada-Data-Factory"}

local = ROOT / "qa" / "paths.local.json"
paths = json.loads(local.read_text(encoding="utf-8")) if local.exists() else {}
repos = [Path(paths.get(key, ROOT.parent / name)) for key, name in SIBLINGS.items()]
missing = [str(repo) for repo in repos if not (repo / ".git").exists()]
if missing:
    sys.exit(f"gate failed: no checkout at {', '.join(missing)}; set qa/paths.local.json")
STEPS.append([PY, "-I", "qa/facts.py", *map(str, repos), "--check"])

for s in STEPS:
    print("gate:", " ".join(s), flush=True)
    if subprocess.run(s, check=False).returncode:
        sys.exit(f"gate failed: {' '.join(s)}")
print("gate passed")
