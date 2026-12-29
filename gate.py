"""Local gate, run by the pre-push hook in place of GitHub Actions. Exits non-zero at the first failing step."""
import subprocess
import sys
from pathlib import Path

PY = sys.executable
STEPS = [
    [PY, "-m", "pytest", "-q"],
    [PY, "-m", "ruff", "check", "."],
]

siblings = [Path(__file__).resolve().parents[1] / name for name in ("MMA-Career-Rankings", "Optimization-Factory")]
if all((repo / ".git").exists() for repo in siblings):
    STEPS.append([PY, "-I", "qa/facts.py", *map(str, siblings), "--check"])
else:
    print("SKIP: upstream fact comparison needs local MMA-Career-Rankings and Optimization-Factory checkouts")

for s in STEPS:
    print("gate:", " ".join(s), flush=True)
    if subprocess.run(s, check=False).returncode:
        sys.exit(f"gate failed: {' '.join(s)}")
print("gate passed")
