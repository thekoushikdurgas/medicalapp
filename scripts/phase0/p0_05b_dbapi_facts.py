"""Phase 0 / Step 5b: small derived facts used by docs/architecture/db-api-extraction.md."""
from __future__ import annotations

import json
import re
from collections import Counter

from common import ARCH_DIR, SRC_DIR, read_csv, read_text

t = read_csv(ARCH_DIR / "db-table-register.csv")
a = read_csv(ARCH_DIR / "api-operation-register.csv")
m = read_csv(ARCH_DIR / "screen-data-api-db-matrix.csv")
bulk = read_text(SRC_DIR / "bulk_data_table_preview" / "code.html")
documented = re.findall(r"name: '([a-z_]+)', domain: '[^']+', count: \d+, status: 'DOCUMENTED'", bulk)
api_tables = [r["table"] for r in t if r["api00_tables_read"] or r["api00_tables_write"]]
write_ops = [r for r in a if r["gql_type"] == "Mutation"]
critical = ("create", "record", "issue", "submit", "generate", "allocate", "receive", "reconcile", "import", "update")
facts = {
    "union_tables": len(t),
    "tables_by_source_count": dict(sorted(Counter(int(r["source_count"]) for r in t).items())),
    "tables_in_2plus_sources": sum(1 for r in t if int(r["source_count"]) >= 2),
    "api00_distinct_tables_referenced": len(api_tables),
    "bulk_documented_tables": documented,
    "matrix_rows": len(m),
    "matrix_rows_by_source": dict(Counter(r["source"].split("_")[0] for r in m)),
    "mutations_by_status": dict(Counter(r["status"] for r in write_ops)),
    "state_changing_mutations_without_idempotency_key": [r["name"] for r in write_ops if r["idempotency_key_in_inputs"] == "false" and r["name"].lower().startswith(critical)],
    "ops_used_in_screens": {r["name"]: int(r["used_in_data_gql_operation_screens"]) for r in a if int(r["used_in_data_gql_operation_screens"]) > 0},
    "ops_float_money": [r["name"] for r in a if r["money_float_in_signature"] == "true"],
}
(ARCH_DIR / "_db-api-facts2.json").write_text(json.dumps(facts, indent=1), encoding="utf-8")
print(json.dumps(facts, indent=1))
