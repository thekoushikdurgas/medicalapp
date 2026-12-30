"""Load the schema spec in dependency order."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase0"))

import ddl_dsl  # noqa: E402,F401
import spec_a  # noqa: E402,F401
import spec_b  # noqa: E402,F401
import spec_c  # noqa: E402,F401
from ddl_dsl import ENUMS, MODULES, TABLES, by_name, validate_model  # noqa: E402,F401
