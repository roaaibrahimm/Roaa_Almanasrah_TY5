"""Run project and official harness tests with private temporary state per run.

Examples, from repository root: python scripts/run_tests.py
From project/: python ../scripts/run_tests.py

Separate temp/cache directories avoid Windows ACL conflicts between the developer
and a sandbox account sharing the same TEMP/USERNAME environment variables.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="ty5-tests-") as directory:
        run = Path(directory)
        command = [
            sys.executable, "-m", "pytest",
            str(ROOT / "project/tests"), str(ROOT / "tools/harness/tests"),
            "--basetemp", str(run / "tmp"),
            "-o", f"cache_dir={run / 'cache'}",
            *sys.argv[1:],
        ]
        print(f"Python: {sys.executable}", flush=True)
        print("Using separate temporary files and pytest cache for this run.", flush=True)
        return subprocess.call(command, cwd=ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
