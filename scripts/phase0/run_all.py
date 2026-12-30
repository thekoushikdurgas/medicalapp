"""Re-run every Phase 0 extraction script in order, then the validator. Read-only against the source archive."""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
STEPS = [
    "p0_01_inventory.py", "p0_02_catalogue.py", "p0_03a_route_strings.py", "p0_03_manifest.py", "p0_03b_route_facts.py",
    "p0_05_dbapi_extract.py", "p0_05b_dbapi_facts.py", "p0_05c_coverage.py", "p0_06_css.py", "p0_06b_components.py",
    "p0_07_trace_tables.py", "p0_08_prior_claims.py", "p0_09_families_assets.py", "p0_99_validate.py",
]
for s in STEPS:
    t = time.time()
    r = subprocess.run([sys.executable, str(HERE / s)], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(f"{'OK  ' if r.returncode == 0 else 'FAIL'} {s} ({time.time() - t:.0f}s)")
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
        sys.exit(1)
print("run_all: all steps succeeded")
