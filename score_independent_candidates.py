from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def run(cmd: list[str]) -> None:
    print("$", " ".join(cmd))
    result = subprocess.run(cmd, cwd=Path.cwd(), text=True, capture_output=True)
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    if result.returncode:
        raise SystemExit(result.returncode)


def main() -> None:
    run([sys.executable, "run_dev.py"])
    run([sys.executable, "analyze_submission_diffs.py", "submission_018.csv", "submission_022.csv"])


if __name__ == "__main__":
    main()
