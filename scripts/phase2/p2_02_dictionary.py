"""Phase 2 / Step 2: data dictionary, table register, ERDs and source-table mapping from the schema spec."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schema  # noqa: E402
from common import ARCH_DIR, read_csv, write_csv  # noqa: E402
from ddl_dsl import ENUMS  # noqa: E402

TABLES = schema.TABLES
NAMES = {t.name: t for t in TABLES}
evidence_path = ARCH_DIR / "phase2-evidence" / "dry-run-summary.json"
verified: set[str] = set()
if evidence_path.exists():
    ev = json.loads(evidence_path.read_text(encoding="utf-8"))
    if ev.get("result") == "PASS":
        verified = set(ev.get("tables_verified", []))

# ---------------------------------------------------------------- table register
reg = []
for t in TABLES:
    reg.append({
        "table": t.name, "module": t.module, "kind": {"mut": "mutable", "imm": "append-only", "link": "link"}[t.kind], "description": t.desc,
        "requirements": ";".join(t.fr), "scope": t.scope, "source_aliases": ";".join(t.alias),
        "columns": len(t.cols), "primary_key": ",".join(t.pk),
        "design_status": "APPROVED_PENDING_CONTRACT_REVIEW", "implementation_status": "IMPLEMENTED_NOT_VERIFIED",
        "verification": "VERIFIED_MIGRATION_DRY_RUN" if t.name in verified else "NOT_VERIFIED",
    })
write_csv(ARCH_DIR / "table-register-v1.csv", list(reg[0].keys()), reg)

# ---------------------------------------------------------------- dictionary csv
rows = []
for t in TABLES:
    for c in t.cols:
        key = "PK" if c.name in t.pk else ""
        if c.fk:
            key = (key + "," if key else "") + f"FK->{c.fk[0]}.{c.fk[1]}"
        rows.append({
            "table": t.name, "module": t.module, "column": c.name, "type": c.sql_type, "nullable": "NO" if c.notnull else "YES",
            "default": c.default or "", "key": key, "allowed_values": "|".join(ENUMS[c.enum]) if c.enum else "",
            "checks": "; ".join(c.checks), "unique": "YES" if c.unique else "", "personal_data": "YES" if c.pii else "",
            "never_exposed": "YES" if c.secret else "", "comment": c.comment,
        })
write_csv(ARCH_DIR / "data-dictionary.csv", list(rows[0].keys()), rows)

# ---------------------------------------------------------------- dictionary md
L = ["# Data dictionary v1 (Phase 2)", "",
     f"{len(TABLES)} tables in {len(schema.MODULES)} modules, generated from `scripts/phase2/spec_*.py` (single source for this file, the migrations, the ERDs and the GraphQL record types). "
     "Machine-readable: `data-dictionary.csv`, `table-register-v1.csv`.", "",
     "## Conventions", "",
     "- **Keys:** UUID primary keys (`gen_random_uuid()`), except link tables and shared-key tables where the primary key is the stated column list.",
     "- **Money:** `numeric(14,2)`; GST rate `numeric(5,2)`; percentages `numeric(7,4)`; quantities are whole units (`integer`, ADR-0115). Currency is a `char(3)` column constrained to `INR` on every monetary document (V1 is India only).",
     "- **Time:** `timestamptz` (UTC at rest); business dates are `date`. `created_at` on every table; `updated_at` and `version` on mutable tables (maintained by trigger `pf_touch_row`).",
     "- **Append-only tables:** UPDATE, DELETE and TRUNCATE raise an error (trigger `pf_forbid_change`). Corrections are new rows.",
     "- **Enumerations:** `text` with a `CHECK ... IN (...)` constraint (so adding a value is a small migration, not a type change).",
     "- **Scope columns:** `warehouse_id`, `shop_id`, `branch_id`. The scope column of each table is listed in its heading line; the policy layer must filter on it.",
     "- **Flags:** *PII* = personal data (masked in logs and audit values); *hidden* = never exposed through the API.",
     "- **Status:** every table is `IMPLEMENTED_NOT_VERIFIED` until the migration dry-run evidence marks it verified (see `table-register-v1.csv`). Business behaviour is not verified by Phase 2.", ""]
by_mod = defaultdict(list)
for t in TABLES:
    by_mod[t.module].append(t)
L += ["## Modules", "", "| Module | Tables |", "|---|---|"]
for m in schema.MODULES:
    L.append(f"| [{m}](#module-{m}) | {', '.join(t.name for t in by_mod[m])} |")
L.append("")
for m in schema.MODULES:
    L += [f"## Module {m}", ""]
    for t in by_mod[m]:
        kind = {"mut": "mutable", "imm": "append-only", "link": "link"}[t.kind]
        L += [f"### `{t.name}`", "",
              f"{t.desc}", "",
              f"*Kind:* {kind}. *Scope:* {t.scope}. *Requirements:* {', '.join(t.fr) or '-'}."
              + (f" *Source names collapsed here:* {', '.join(t.alias)}." if t.alias else ""), "",
              "| Column | Type | Null | Default | Key | Rules |", "|---|---|---|---|---|---|"]
        for c in t.cols:
            key = ("PK " if c.name in t.pk else "") + (f"FK {c.fk[0]}.{c.fk[1]}" if c.fk else "")
            rules = []
            if c.enum:
                rules.append("one of " + ", ".join(ENUMS[c.enum]))
            rules += c.checks
            if c.unique:
                rules.append("unique")
            if c.pii:
                rules.append("PII")
            if c.secret:
                rules.append("hidden")
            if c.comment:
                rules.append(c.comment)
            L.append(f"| {c.name} | {c.sql_type} | {'no' if c.notnull else 'yes'} | {(c.default or '').replace('|', '/')} | {key.strip()} | {'; '.join(rules).replace('|', '/')} |")
        extra = []
        for u in t.uniques:
            extra.append(f"unique ({u})")
        for nm, ex in t.checks:
            extra.append(f"check {nm}: `{ex}`")
        for ix in t.indexes:
            extra.append(f"index ({ix})")
        if extra:
            L += ["", "Constraints and indexes: " + "; ".join(extra) + "."]
        L.append("")
(ARCH_DIR / "data-dictionary.md").write_text("\n".join(L), encoding="utf-8")

# ---------------------------------------------------------------- ERDs
erd_dir = ARCH_DIR / "erd"
erd_dir.mkdir(exist_ok=True)
fk_rows = []
for t in TABLES:
    for c in t.cols:
        if c.fk:
            fk_rows.append({"from_table": t.name, "from_module": t.module, "column": c.name, "to_table": c.fk[0], "to_module": NAMES[c.fk[0]].module,
                            "nullable": "YES" if not c.notnull else "NO", "on_delete": c.fk[2]})
write_csv(ARCH_DIR / "foreign-key-register.csv", list(fk_rows[0].keys()), fk_rows)


def attr_lines(t):
    out = []
    for c in t.cols:
        tags = []
        if c.name in t.pk:
            tags.append("PK")
        if c.fk:
            tags.append("FK")
        if c.unique and "PK" not in tags:
            tags.append("UK")
        if tags or c.enum and c.name == "status":
            out.append(f"    {c.type} {c.name} {','.join(tags)}".rstrip())
    return out


for m in schema.MODULES:
    tabs = by_mod[m]
    ext = []
    edges = []
    for t in tabs:
        for c in t.cols:
            if c.fk:
                tgt = c.fk[0]
                if NAMES[tgt].module != m and tgt not in ext:
                    ext.append(tgt)
                uniq = c.unique or any(u.strip() == c.name for u in t.uniques) or t.pk == (c.name,)
                left = "||" if c.notnull else "|o"
                right = "o|" if uniq else "o{"
                edges.append(f'  {tgt} {left}--{right} {t.name} : "{c.name}"')
    L = [f"# ERD: module {m}", "", f"{len(tabs)} tables. Key columns only; the full column list is in `../data-dictionary.md`. Tables from other modules appear as references.", "",
         "```mermaid", "erDiagram"]
    for t in tabs + [NAMES[x] for x in ext]:
        L.append(f"  {t.name} {{")
        ls = attr_lines(t) or [f"    uuid {t.pk[0]} PK"]
        L += ls
        L.append("  }")
    L += edges
    L += ["```", ""]
    (erd_dir / f"{m}.md").write_text("\n".join(L), encoding="utf-8")

dep = defaultdict(set)
for r in fk_rows:
    if r["from_module"] != r["to_module"]:
        dep[r["from_module"]].add(r["to_module"])
L = ["# ERD overview: module dependencies", "",
     "An arrow `A --> B` means a table in A has a foreign key to a table in B. Migrations run in the order shown in `docs/architecture/migration-plan.md`.", "",
     "```mermaid", "flowchart LR"]
for a in schema.MODULES:
    for b in sorted(dep[a]):
        L.append(f"  {a} --> {b}")
L += ["```", "", "## Modules", ""] + [f"- [{m}]({m}.md) ({len(by_mod[m])} tables)" for m in schema.MODULES]
(erd_dir / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------------------------------------------------------------- source table mapping (all 110 source names)
src = read_csv(ARCH_DIR / "db-table-register.csv")
alias_to = {}
for t in TABLES:
    for a in t.alias:
        a = a.split("(")[0].strip()
        alias_to.setdefault(a, t.name)
EXTRA = {
    "api_keys": ("DROPPED", "", "No requirement; no integration clients in V1."),
    "brands": ("SAME", "brands", ""),
    "feature_flags": ("DROPPED", "", "No requirement. Client flags live in system_settings (FR-COM-05)."),
    "gst_registrations": ("SAME", "gst_registrations", ""),
    "notification_preferences": ("SAME", "notification_preferences", ""),
    "otp_tokens": ("MERGED", "otp_challenges", "Duplicate concept of otp_verifications."),
    "otp_verifications": ("MERGED", "otp_challenges", "Duplicate concept of otp_tokens."),
    "packing_cartons": ("MERGED", "packages", "Renamed."),
    "permissions": ("SAME", "permissions", ""),
    "refunds": ("DEFERRED", "", "No refund requirement; returns end in a credit note and ledger credit. Raise a change request if cash refunds are needed."),
    "security_events": ("SAME", "security_events", ""),
    "supplier_invoice_items": ("MERGED", "goods_receipt_items", "Supplier invoice data lives on the goods receipt (supplier_invoice_no/date); no separate supplier invoice document in V1."),
    "supplier_invoices": ("MERGED", "goods_receipts", "See supplier_invoice_items."),
    "supplier_quotations": ("DEFERRED", "", "No requirement for supplier quotations in V1."),
    "support_enquiries": ("SPLIT", "support_tickets;partner_enquiries", "Authenticated tickets and public enquiries have different rules."),
    "user_roles": ("MERGED", "users", "One role per user (DEC-003); role_id on users. Sub-roles use user_permission_groups."),
    "warehouse_settings": ("MERGED", "warehouse_policies", "Renamed."),
    "warehouse_zones": ("SAME", "warehouse_zones", ""),
    "warehouse_bins": ("SAME", "warehouse_bins", ""),
    "service_areas": ("MERGED", "service_area_pincodes", "Reduced to the pincode mapping that routing needs."),
    "audit_logs": ("SAME", "audit_logs", ""),
    "system_settings": ("SAME", "system_settings", ""),
    "retailer_kyc_documents": ("MERGED", "kyc_case_documents", ""),
    "pod_records": ("MERGED", "proof_of_delivery", "Three source spellings (pod_records, proof_of_deliveries, proof_of_delivery)."),
    "proof_of_deliveries": ("MERGED", "proof_of_delivery", ""),
    "delivery_pods": ("MERGED", "proof_of_delivery", ""),
    "delivery_profiles": ("MERGED", "rider_profiles", ""),
    "deliveries": ("MERGED", "delivery_trips;delivery_stops", "Trip header and per-order stop."),
    "delivery_assignments": ("MERGED", "delivery_trips;trip_offers", ""),
    "delivery_runs": ("MERGED", "delivery_trips", ""),
    "delivery_events": ("MERGED", "delivery_milestones", ""),
    "delivery_collections": ("SAME", "delivery_collections", ""),
    "advance_balances": ("MERGED", "payment_allocations;credit_accounts", "Advance is an ADVANCE allocation; balance is derived."),
    "advance_payments": ("MERGED", "payments;payment_allocations", ""),
    "credit_requests": ("MERGED", "credit_applications", ""),
    "credit_limits": ("MERGED", "credit_terms", ""),
    "shopkeeper_credit_reviews": ("MERGED", "credit_applications", "Review is part of the application (decided_by, second_approver_id)."),
    "tax_slabs": ("MERGED", "tax_rates", ""),
    "gst_tax_slabs": ("MERGED", "tax_rates", ""),
    "organization_branches": ("MERGED", "branches", ""),
    "refresh_sessions": ("MERGED", "user_sessions", ""),
    "stock_batches": ("SAME", "stock_batches", ""),
    "batches": ("MERGED", "stock_batches", ""),
    "warehouse_inventory": ("MERGED", "stock_balances", ""),
    "batch_stock_movements": ("MERGED", "stock_movements", ""),
    "stock_movements": ("SAME", "stock_movements", ""),
    "stock_reservations": ("SAME", "stock_reservations", ""),
    "order_allocations": ("MERGED", "stock_reservations", ""),
    "batch_allocations": ("MERGED", "stock_reservations", ""),
    "order_item_batches": ("MERGED", "stock_reservations", ""),
    "warehouse_users": ("MERGED", "users;user_scope_assignments", ""),
    "warehouse_staff": ("MERGED", "user_scope_assignments", ""),
    "warehouse_staff_assignments": ("MERGED", "user_scope_assignments", ""),
    "retailers": ("MERGED", "shops", ""),
    "retailer_profiles": ("MERGED", "shops", ""),
    "shopkeeper_profiles": ("MERGED", "shops;users", ""),
    "shopkeeper_documents": ("MERGED", "kyc_case_documents", ""),
    "shopkeeper_verifications": ("MERGED", "kyc_cases", ""),
    "shopkeeper_addresses": ("MERGED", "shop_addresses", ""),
    "return_requests": ("MERGED", "sales_returns", "Split from challan_returns (DEC-011)."),
    "return_items": ("MERGED", "sales_return_items", ""),
    "return_inspections": ("MERGED", "sales_return_items;challan_return_items", "Inspection fields live on the item rows."),
    "invoice_returns": ("MERGED", "sales_returns", ""),
    "invoice_return_items": ("MERGED", "sales_return_items", ""),
    "challan_items": ("MERGED", "challan_lines", ""),
    "credit_note_items": ("MERGED", "credit_note_lines", ""),
    "delivery_challans": ("MERGED", "challans", ""),
    "gst_invoices": ("MERGED", "invoices", ""),
    "gst_invoice_lines": ("MERGED", "invoice_lines", ""),
    "grn_receipts": ("MERGED", "goods_receipts", ""),
    "document_files": ("MERGED", "files", ""),
    "organizations": ("SAME", "organizations", ""),
    "trade_schemes": ("SAME", "trade_schemes", ""),
    "product_schemes": ("MERGED", "trade_schemes", ""),
    "warehouse_transfers": ("MERGED", "stock_transfers", ""),
    "utr_reconciliation_batches": ("SAME", "utr_reconciliation_batches", ""),
    "stock_audits": ("SAME", "stock_audits", ""),
    "user_sessions": ("SAME", "user_sessions", ""),
}
map_rows = []
unmapped = []
for r in src:
    n = r["table"]
    if n in EXTRA:
        disp, target, why = EXTRA[n]
    elif n in NAMES:
        disp, target, why = "SAME", n, ""
    elif n in alias_to:
        disp, target, why = "MERGED", alias_to[n], ""
    else:
        unmapped.append(n)
        continue
    for tgt in filter(None, target.split(";")):
        assert tgt in NAMES, (n, tgt)
    map_rows.append({"source_table": n, "source_count": r["source_count"], "disposition": disp, "canonical_tables": target, "reason": why})
if unmapped:
    print("UNMAPPED source tables:", unmapped)
write_csv(ARCH_DIR / "source-table-mapping.csv", list(map_rows[0].keys()), map_rows)
canon_in_source = {t for r in map_rows for t in r["canonical_tables"].split(";") if t}
new_tables = [t.name for t in TABLES if t.name not in canon_in_source]
print(f"tables={len(TABLES)} source={len(src)} mapped={len(map_rows)} unmapped={len(unmapped)} new_tables_not_in_source={len(new_tables)}")
(ARCH_DIR / "_new-tables-not-in-source.txt").write_text("\n".join(new_tables), encoding="utf-8")
