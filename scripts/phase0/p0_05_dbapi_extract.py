"""Phase 0 / Step 5: extract DB-table and API-operation facts from the source HTML (read-only).

Writes (docs/architecture/):
  api-operation-register.csv     one row per OPS entry in API-00 hub
  db-table-register.csv          union of table names, with per-source presence flags
  screen-data-api-db-matrix.csv  screen -> tables -> api ops from the domain suites (+ API-00 reverse index)
  _db-api-extraction.json        machine-readable facts for the report/validator
"""
from __future__ import annotations

import ast
import json
import re
from collections import Counter, defaultdict

from common import ARCH_DIR, SRC_DIR, read_text, write_csv

API_HUB = SRC_DIR / "api_00_api_graphql_architecture_hub" / "code.html"
DB_HUB = SRC_DIR / "db_00_database_erd_traceability_hub" / "code.html"
BULK = SRC_DIR / "bulk_data_table_preview" / "code.html"
GRAPH = SRC_DIR / "complete_database_api_screen_graph" / "code.html"

OP_FIELDS = ["domain", "name", "gql_type", "status", "auth_required", "roles", "desc", "inputs", "outputs", "tables_read", "tables_write", "routes", "screens", "errors"]


def parse_ops(txt: str) -> list[dict]:
    ops = []
    for line in txt.splitlines():
        s = line.strip()
        if not s.startswith("op('"):
            continue
        # s = "op('A', ... )," -> strip leading "op" + "(" and trailing ")"
        body = s[3:].rstrip(",").rstrip()
        assert body.endswith(")"), s[:80]
        body = body[:-1]
        body = re.sub(r",\s*true\s*,", ", True,", body)
        body = re.sub(r",\s*false\s*,", ", False,", body)
        vals = ast.literal_eval("(" + body + ",)")
        rec = dict(zip(OP_FIELDS, vals))
        ops.append(rec)
    return ops


def balanced_block(txt: str, start_pat: str) -> str:
    m = re.search(start_pat, txt)
    if not m:
        return ""
    i = txt.index("[", m.end() - 1) if "[" in txt[m.end() - 1 : m.end() + 3] else m.end()
    depth, j = 0, i
    while j < len(txt):
        c = txt[j]
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return txt[i : j + 1]
        j += 1
    return ""


def main() -> None:
    api_txt = read_text(API_HUB)
    ops = parse_ops(api_txt)
    names = [o["name"] for o in ops]

    # ---- API-00 hub stated metrics (verbatim facts) ----
    cov = dict(re.findall(r"\['([A-Za-z ]+)', (\d+), '#[0-9A-Fa-f]{6}'\]", api_txt))
    cov = {k: int(v) for k, v in cov.items()}
    badge = re.search(r"label: 'Operations Catalogue', badge: '(\d+)'", api_txt)

    # ---- data-gql-operation across all HTML (screen -> op) ----
    gql_by_folder: dict[str, set] = {}
    markers = Counter()
    geo = Counter()
    for d in sorted(p for p in SRC_DIR.iterdir() if p.is_dir()):
        f = d / "code.html"
        if not f.is_file():
            continue
        t = read_text(f)
        s = {x.strip() for v in re.findall(r'data-gql-operation="([^"]+)"', t) for x in v.split(",") if x.strip()}
        if s:
            gql_by_folder[d.name] = s
        for key, tok in [
            ("pf-state-loading", "pf-state-loading"), ("pf-state-empty", "pf-state-empty"), ("pf-state-error", "pf-state-error"),
            ("pf-graphql-client.js", "pf-graphql-client"), ("data-gql-*", "data-gql-"), ("pf-skip-link", "pf-skip-link"),
            ("pf-live-region", "pf-live-region"), ("styles/tokens.css", "styles/tokens.css"), ("pf-tw-compat.css", "pf-tw-compat"),
            ("MasterDatabaseCatalogue", "MasterDatabaseCatalogue"), ("Strawberry", "Strawberry"),
        ]:
            if tok in t:
                markers[key] += 1
        for key, rx in [
            ("Dhaka", r"Dhaka"), ("Rajshahi", r"Rajshahi"), ("BEFTN", r"BEFTN"), ("bKash", r"bKash|Nagad"), ("BDT_taka", r"৳|\bBDT\b"),
            ("rupee_sign", r"₹"), ("INR_word", r"\bINR\b"), ("West_Bengal", r"West Bengal"), ("Kolkata", r"Kolkata"), ("Siliguri", r"Siliguri"),
            ("GSTIN", r"GSTIN"), ("UPI", r"\bUPI\b"), ("UTR", r"\bUTR\b"), ("NEFT", r"\bNEFT\b"),
            ("district_id", r"district_id"), ("Float_money", r"(Amount|Inr|Price|Limit)\w*: Float"), ("Decimal_word", r"\bDecimal\b|NUMERIC\(\d+,\s*\d+\)"),
            ("sub_roles_7", r"7[- ]sub[- ]role"), ("PWA_word", r"\bPWA\b"), ("Android_word", r"Android"), ("Expo_word", r"\bExpo\b|React Native"),
            ("Tailwind_CDN_script", r"cdn\.tailwindcss\.com"),
        ]:
            if re.search(rx, t):
                geo[key] += 1

    op_use = Counter(op for s in gql_by_folder.values() for op in s)

    # ---- DB-00 hub ----
    db_txt = read_text(DB_HUB)
    db_tables_block = balanced_block(db_txt, r"const DB_TABLES = \[")
    db_hub_tables = re.findall(r"\{\s*name:\s*'([a-z_]+)',\s*domain:\s*'([^']+)'", db_tables_block)
    db_hub_ops = re.findall(r"ops:\s*\[([^\]]*)\]", db_tables_block)
    erd_block = balanced_block(db_txt, r"const ERD_DIAGRAMS = \[")
    erd_entities = sorted(set(re.findall(r"\{\s*name:\s*'([a-z_]+)',\s*cols:", erd_block)))
    trace_block = balanced_block(db_txt, r"const TRACE_ROWS = \[")
    trace_rows = re.findall(r"table:\s*'([a-z_]+)',\s*api:\s*'([A-Za-z]+)',\s*mode:\s*'([^']+)',\s*route:\s*'([^']+)',\s*screen:\s*'([^']+)'", trace_block)
    scen_block = balanced_block(db_txt, r"const SCENARIOS = \[")
    scen_tables = sorted(set(t for grp in re.findall(r"tables:\s*\[([^\]]*)\]", scen_block) for t in re.findall(r"'([a-z_]+)'", grp)))
    db_hub_claims = re.findall(r"(\d+)\s*(?:normalized\s+)?tables", db_txt[:200000], re.I)[:10]

    # ---- bulk 62-table registry ----
    bulk_txt = read_text(BULK)
    spec_block = balanced_block(bulk_txt, r"const TABLE_SPECS = \[")
    bulk_specs = re.findall(r"\{\s*name:\s*'([a-z_]+)',\s*domain:\s*'([^']+)',\s*count:\s*(\d+),\s*status:\s*'([A-Z_]+)'", spec_block)
    bulk_tables = [b[0] for b in bulk_specs]
    bulk_status = Counter(b[3] for b in bulk_specs)
    bulk_roles = re.search(r"const ROLES = \[([^\]]*)\]", bulk_txt)

    # ---- graph nodes ----
    graph_txt = read_text(GRAPH)
    node_rows = re.findall(r"\{ id: '([a-z_0-9]+)', layer: '([a-z]+)', label: '([^']+)'", graph_txt)
    graph_layers = Counter(n[1] for n in node_rows)
    graph_tables = [n[2] for n in node_rows if n[1] == "table"]

    # ---- domain-suite SCREENS (screen -> tables -> api) ----
    matrix: list[dict] = []
    suite_files = []
    for d in sorted(p for p in SRC_DIR.iterdir() if p.is_dir()):
        f = d / "code.html"
        if not f.is_file():
            continue
        t = read_text(f)
        if "const SCREENS = [" not in t:
            continue
        blk = balanced_block(t, r"const SCREENS = \[")
        chunks = [c for c in re.split(r"(?=\bcode:\s*')", blk)[1:]]
        n_ok = 0
        for ch in chunks:
            cm = re.match(r"code:\s*'([^']+)'", ch)
            tm = re.search(r"title:\s*'([^']*)'", ch)
            tbm = re.search(r"tables:\s*\[([^\]]*)\]", ch)
            am = re.search(r"apis:\s*\[(.*)", ch, re.S)
            if not (cm and tm and tbm):
                continue
            tb = re.findall(r"'([a-z_]+)'", tbm.group(1))
            ap = re.findall(r"name:\s*'([A-Za-z0-9_]+)',\s*(?:status|type):\s*'([A-Z_]+)'", am.group(1) if am else "")
            matrix.append(
                {
                    "source": d.name, "screen_code": cm.group(1), "screen_title": tm.group(1), "group": "",
                    "tables": "|".join(tb), "api_ops": "|".join(a[0] for a in ap), "api_status": "|".join(a[1] for a in ap),
                    "evidence": "SCREENS array in domain-suite HTML",
                }
            )
            n_ok += 1
        if n_ok:
            suite_files.append((d.name, n_ok))
    # reverse index from API-00 (op -> screens)
    for o in ops:
        for sc in o["screens"]:
            matrix.append(
                {
                    "source": "api_00_api_graphql_architecture_hub", "screen_code": sc, "screen_title": "", "group": o["domain"],
                    "tables": "|".join(sorted(set(o["tables_read"]) | set(o["tables_write"]))), "api_ops": o["name"], "api_status": o["status"],
                    "evidence": "OPS entry screens[] in API-00 hub",
                }
            )
    write_csv(ARCH_DIR / "screen-data-api-db-matrix.csv", ["source", "screen_code", "screen_title", "group", "tables", "api_ops", "api_status", "evidence"], matrix)

    # ---- register: API ops ----
    api_rows = []
    for o in ops:
        money_float = bool(re.search(r"(Amount|Inr|Price|Limit|Total|Balance)\w*:\s*Float", o["inputs"] + "," + o["outputs"]))
        api_rows.append(
            {
                "name": o["name"], "domain": o["domain"], "gql_type": o["gql_type"], "status": o["status"], "auth_required": str(o["auth_required"]).lower(),
                "roles": "|".join(o["roles"]), "tables_read": "|".join(o["tables_read"]), "tables_write": "|".join(o["tables_write"]),
                "routes": "|".join(o["routes"]), "screens": "|".join(o["screens"]), "errors": "|".join(o["errors"]),
                "money_float_in_signature": str(money_float).lower(),
                "idempotency_key_in_inputs": str("idempotency" in o["inputs"].lower()).lower(),
                "writes_audit_logs": str("audit_logs" in o["tables_write"]).lower(),
                "used_in_data_gql_operation_screens": op_use.get(o["name"], 0),
            }
        )
    write_csv(ARCH_DIR / "api-operation-register.csv", list(api_rows[0].keys()), api_rows)

    # ---- register: tables union ----
    api_tables_r = {t for o in ops for t in o["tables_read"]}
    api_tables_w = {t for o in ops for t in o["tables_write"]}
    suite_tables = {t for m in matrix if m["source"] != "api_00_api_graphql_architecture_hub" for t in m["tables"].split("|") if t}
    sources = {
        "db00_DB_TABLES": {t for t, _ in db_hub_tables}, "db00_ERD": set(erd_entities), "db00_SCENARIOS": set(scen_tables),
        "bulk_TABLE_SPECS": set(bulk_tables), "graph_table_nodes": set(graph_tables),
        "api00_tables_read": api_tables_r, "api00_tables_write": api_tables_w, "suites_SCREENS": suite_tables,
    }
    union = sorted(set().union(*sources.values()))
    tbl_rows = []
    for t in union:
        row = {"table": t}
        for k, v in sources.items():
            row[k] = "1" if t in v else ""
        row["source_count"] = sum(1 for v in sources.values() if t in v)
        tbl_rows.append(row)
    write_csv(ARCH_DIR / "db-table-register.csv", list(tbl_rows[0].keys()), tbl_rows)

    data = {
        "api_hub": {
            "ops_parsed": len(ops), "ops_unique_names": len(set(names)), "badge_claim": badge.group(1) if badge else None,
            "coverage_metrics_stated": cov, "by_status": dict(Counter(o["status"] for o in ops)), "by_type": dict(Counter(o["gql_type"] for o in ops)),
            "by_domain": dict(Counter(o["domain"] for o in ops)), "domains_declared": len(re.findall(r"'[A-Za-z ]+'", balanced_block(api_txt, r"const DOMAINS = \[")))
            , "roles_seen": sorted({r for o in ops for r in o["roles"]}),
            "ops_with_money_float": [r["name"] for r in api_rows if r["money_float_in_signature"] == "true"],
            "mutations_without_audit_logs_write": [o["name"] for o in ops if o["gql_type"] == "Mutation" and "audit_logs" not in o["tables_write"]],
            "ops_with_idempotency_key": [r["name"] for r in api_rows if r["idempotency_key_in_inputs"] == "true"],
            "public_ops": [o["name"] for o in ops if "PUBLIC" in o["roles"]],
        },
        "data_gql_operation": {
            "folders_with_data_gql_operation": len(gql_by_folder), "distinct_operation_names": len(op_use),
            "distinct_names_sample": sorted(op_use)[:200], "names_not_in_api00_OPS": sorted(set(op_use) - set(names)),
            "api00_ops_never_used_in_screens": sorted(set(names) - set(op_use)),
        },
        "html_markers_files": dict(markers), "html_geo_currency_tokens_files": dict(geo),
        "db_hub": {
            "DB_TABLES_count": len(db_hub_tables), "ERD_entities_count": len(erd_entities), "trace_rows": len(trace_rows),
            "scenario_tables_count": len(scen_tables), "domains": sorted({d for _, d in db_hub_tables}),
        },
        "bulk_registry": {"tables": len(bulk_tables), "unique": len(set(bulk_tables)), "by_status": dict(bulk_status), "roles_const": bulk_roles.group(1) if bulk_roles else None,
                          "domains": sorted({b[1] for b in bulk_specs})},
        "graph": {"layers": dict(graph_layers), "table_nodes": graph_tables},
        "suites": {"files": suite_files, "screen_rows": sum(n for _, n in suite_files)},
        "source_sets_sizes": {k: len(v) for k, v in sources.items()},
        "union_tables": len(union),
        "only_in_one_source": [r["table"] for r in tbl_rows if r["source_count"] == 1],
        "in_bulk_not_db00": sorted(sources["bulk_TABLE_SPECS"] - sources["db00_DB_TABLES"]),
        "in_db00_not_bulk": sorted(sources["db00_DB_TABLES"] - sources["bulk_TABLE_SPECS"]),
        "api_tables_not_in_bulk": sorted((api_tables_r | api_tables_w) - sources["bulk_TABLE_SPECS"]),
        "bulk_tables_without_api_reference": sorted(sources["bulk_TABLE_SPECS"] - (api_tables_r | api_tables_w)),
        "suite_tables_not_in_bulk": sorted(suite_tables - sources["bulk_TABLE_SPECS"]),
        "graph_tables_not_in_bulk": sorted(sources["graph_table_nodes"] - sources["bulk_TABLE_SPECS"]),
        "trace_rows": trace_rows,
    }
    (ARCH_DIR / "_db-api-extraction.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote _db-api-extraction.json;", len(ops), "ops;", len(union), "union tables;", len(matrix), "matrix rows")


if __name__ == "__main__":
    main()
