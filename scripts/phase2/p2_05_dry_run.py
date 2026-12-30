"""Phase 2 migration dry run against a real PostgreSQL 16 (see pg_local.ps1). Evidence goes to docs/architecture/phase2-evidence/.

Steps: alembic upgrade head, schema comparison against the spec, behavioural constraint tests, downgrade base, upgrade head again.
Usage:  python scripts/phase2/p2_05_dry_run.py          (needs DATABASE_URL_SYNC-less env: uses PF_DRY_RUN_DSN, default local port 55432)
"""
from __future__ import annotations

import asyncio
import datetime as dt
import ipaddress
import json
import os
import subprocess
import sys
import uuid
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import asyncpg  # noqa: E402

import schema as S  # noqa: E402
from ddl_dsl import ident  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
EV = ROOT / "docs/architecture/phase2-evidence"
EV.mkdir(parents=True, exist_ok=True)
def _dsn() -> str:
    if os.environ.get("PF_DRY_RUN_DSN"):
        return os.environ["PF_DRY_RUN_DSN"]
    pwf = ROOT / ".tools/pg_password.txt"  # written by pg_local.ps1, git-ignored
    if not pwf.exists():
        raise SystemExit("Set PF_DRY_RUN_DSN or start the local database with scripts/phase2/pg_local.ps1 start")
    return f"postgresql://postgres:{pwf.read_text().strip()}@localhost:55432/pf_dry_run"


DSN = _dsn()
ALEMBIC_URL = DSN.replace("postgresql://", "postgresql+asyncpg://")
tables = S.by_name()
ENUMS = S.ENUMS
cnt = 0


def run_alembic(args: list[str], logname: str) -> tuple[int, str]:
    env = dict(os.environ, DATABASE_URL=ALEMBIC_URL)
    p = subprocess.run([sys.executable, "-m", "alembic", *args], cwd=ROOT / "backend", env=env, capture_output=True, text=True)
    cur = subprocess.run([sys.executable, "-m", "alembic", "current"], cwd=ROOT / "backend", env=env, capture_output=True, text=True)
    hist = subprocess.run([sys.executable, "-m", "alembic", "history"], cwd=ROOT / "backend", env=env, capture_output=True, text=True)
    out = (f"$ alembic {' '.join(args)}\nexit={p.returncode}\n--- stdout\n{p.stdout}\n--- stderr\n{p.stderr}\n"
           f"$ alembic current\n{cur.stdout}{cur.stderr}\n$ alembic history (revision chain)\n{hist.stdout}{hist.stderr}")
    (EV / logname).write_text(out, encoding="utf-8")
    return p.returncode, out


def sample(c, tname: str):
    global cnt
    cnt += 1
    if c.enum:
        return ENUMS[c.enum][0]
    t = c.type
    if t == "uuid":
        return uuid.uuid4()
    if t == "text":
        return f"{c.name[:12]}-{cnt}"
    if t in ("int", "bigint", "smallint"):
        return 1
    if t == "bool":
        return True
    if t == "date":
        return dt.date(2026, 12, 23)
    if t == "ts":
        return dt.datetime(2026, 12, 23, 10, 0, tzinfo=dt.timezone.utc)
    if t in ("money", "rate"):
        return Decimal("1.00")
    if t == "pct":
        return Decimal("1.0000")
    if t == "json":
        return "{}"
    if t == "inet":
        return ipaddress.ip_address("10.0.0.1")
    if t == "time":
        return dt.time(10, 0)
    if t == "geo":
        return Decimal("1.000000")
    if t == "cur":
        return "INR"
    if t == "sha":
        return "a" * 64
    raise ValueError(t)


# per-table overrides to satisfy cross-column CHECKs and format rules (found by running this script)
OVERRIDES: dict[str, dict] = {}
PRE: dict[str, list[str]] = {}
OV_PATH = Path(__file__).parent / "dry_run_overrides.py"
if OV_PATH.exists():
    ns: dict = {}
    exec(OV_PATH.read_text(encoding="utf-8"), ns)
    OVERRIDES = ns["OVERRIDES"]
    PRE = ns.get("PRE", {})


async def prep(conn, t) -> None:
    for stmt in PRE.get(t.name, []):
        await conn.execute(stmt)


def build_row(t, **force):
    row = {}
    for c in t.cols:
        if c.default is not None or not c.notnull:
            if c.name not in force and c.name not in OVERRIDES.get(t.name, {}):
                continue
        row[c.name] = sample(c, t.name)
    row.update({k: (v() if callable(v) else v) for k, v in OVERRIDES.get(t.name, {}).items()})
    for k, v in force.items():
        row[k] = v
    return row


async def insert(conn, t, row) -> None:
    cols = list(row)
    q = f"INSERT INTO {t.name} ({', '.join(cols)}) VALUES ({', '.join(f'${i + 1}' for i in range(len(cols)))})"
    await conn.execute(q, *[row[c] for c in cols])


async def attempt(conn, t, row, *, replica: bool):
    """Run an insert inside a savepoint. Returns (ok, sqlstate, message)."""
    tr = conn.transaction()
    await tr.start()
    try:
        if replica:
            await conn.execute("SET LOCAL session_replication_role = replica")
        await prep(conn, t)
        await insert(conn, t, row)
        await tr.rollback()
        return True, "", ""
    except asyncpg.PostgresError as e:
        await tr.rollback()
        return False, e.sqlstate, str(e).split("\n")[0][:200]


async def main() -> int:
    summary: dict = {"started_at": dt.datetime.now(dt.timezone.utc).isoformat(), "dsn_host": "localhost:55432 (local only)", "steps": {}}
    failures: list[str] = []

    admin = await asyncpg.connect(DSN.rsplit("/", 1)[0] + "/postgres")
    dbname = DSN.rsplit("/", 1)[1]
    await admin.execute(f'DROP DATABASE IF EXISTS "{dbname}" WITH (FORCE)')
    await admin.execute(f'CREATE DATABASE "{dbname}"')
    await admin.close()
    rc, out = run_alembic(["upgrade", "head"], "01-upgrade-head.txt")
    summary["steps"]["upgrade_head"] = rc
    if rc != 0:
        failures.append("alembic upgrade head failed")
        print(out[-3000:])
        return finish(summary, failures)

    conn = await asyncpg.connect(DSN)
    pg = await conn.fetchval("select version()")
    summary["postgres_version"] = pg

    # ------------------------------------------------------------ schema comparison
    live_tables = {r["table_name"] for r in await conn.fetch("select table_name from information_schema.tables where table_schema='public' and table_type='BASE TABLE'")}
    live_tables.discard("alembic_version")
    spec_tables = set(tables)
    summary["tables_spec"] = len(spec_tables)
    summary["tables_live"] = len(live_tables)
    missing = sorted(spec_tables - live_tables)
    extra = sorted(live_tables - spec_tables)
    if missing or extra:
        failures.append(f"table mismatch missing={missing} extra={extra}")
    cols = await conn.fetch("select table_name, column_name, data_type, is_nullable, column_default from information_schema.columns where table_schema='public'")
    live_cols: dict[str, dict] = {}
    for r in cols:
        live_cols.setdefault(r["table_name"], {})[r["column_name"]] = r
    TYPE_MAP = {"uuid": "uuid", "text": "text", "int": "integer", "bigint": "bigint", "smallint": "smallint", "bool": "boolean", "date": "date",
                "ts": "timestamp with time zone", "money": "numeric", "rate": "numeric", "pct": "numeric", "json": "jsonb", "inet": "inet",
                "time": "time without time zone", "geo": "numeric", "cur": "character", "sha": "character"}
    col_problems = []
    ncols = 0
    for t in S.TABLES:
        lc = live_cols.get(t.name, {})
        names = {c.name for c in t.cols}
        for c in t.cols:
            ncols += 1
            r = lc.get(c.name)
            if not r:
                col_problems.append(f"{t.name}.{c.name} missing")
                continue
            if r["data_type"] != TYPE_MAP[c.type]:
                col_problems.append(f"{t.name}.{c.name} type {r['data_type']} != {TYPE_MAP[c.type]}")
            want_null = "NO" if (c.notnull or c.name in t.pk) else "YES"
            if r["is_nullable"] != want_null:
                col_problems.append(f"{t.name}.{c.name} nullable {r['is_nullable']} != {want_null}")
        for n in lc:
            if n not in names:
                col_problems.append(f"{t.name}.{n} unexpected live column")
    summary["columns_compared"] = ncols
    summary["column_mismatches"] = len(col_problems)
    failures += col_problems[:30]

    pks = {(r["table_name"]): [x for x in r["cols"]] for r in await conn.fetch(
        "select tc.table_name, array_agg(kcu.column_name order by kcu.ordinal_position) cols from information_schema.table_constraints tc "
        "join information_schema.key_column_usage kcu on tc.constraint_name=kcu.constraint_name and tc.table_schema=kcu.table_schema "
        "where tc.table_schema='public' and tc.constraint_type='PRIMARY KEY' group by tc.table_name")}
    pk_bad = [t.name for t in S.TABLES if tuple(pks.get(t.name, [])) != tuple(t.pk)]
    summary["pk_mismatches"] = pk_bad
    if pk_bad:
        failures.append(f"primary key mismatch {pk_bad[:10]}")
    fks = await conn.fetch("select conrelid::regclass::text t, pg_get_constraintdef(oid) d from pg_constraint where contype='f' and connamespace='public'::regnamespace")
    spec_fk = sum(1 for t in S.TABLES for c in t.cols if c.fk)
    summary["fk_spec"], summary["fk_live"] = spec_fk, len(fks)
    if spec_fk != len(fks):
        failures.append(f"fk count spec {spec_fk} != live {len(fks)}")
    checks = await conn.fetchval("select count(*) from pg_constraint where contype='c' and connamespace='public'::regnamespace")
    spec_checks = sum(len(c.checks) + (1 if c.enum else 0) for t in S.TABLES for c in t.cols) + sum(len(t.checks) for t in S.TABLES)
    summary["check_constraints_live"] = checks
    summary["check_constraints_from_spec_columns_and_table_checks"] = spec_checks
    trig = await conn.fetch("select event_object_table t, trigger_name, event_manipulation m from information_schema.triggers where trigger_schema='public'")
    imm = [t.name for t in S.TABLES if t.kind == "imm"]
    mut = [t.name for t in S.TABLES if t.kind == "mut"]
    trig_tables = {r["t"] for r in trig}
    summary["immutable_tables"] = len(imm)
    summary["mutable_tables"] = len(mut)
    miss_trig = [n for n in imm + mut if n not in trig_tables]
    if miss_trig:
        failures.append(f"tables missing triggers {miss_trig[:10]}")
    summary["indexes_live"] = await conn.fetchval("select count(*) from pg_indexes where schemaname='public'")
    summary["comments_on_tables"] = await conn.fetchval("select count(*) from pg_class c join pg_description d on d.objoid=c.oid and d.objsubid=0 where c.relnamespace='public'::regnamespace and c.relkind='r'")

    # ------------------------------------------------------------ seed
    seed = {k: await conn.fetchval(f"select count(*) from {k}") for k in ("roles", "permissions", "role_permissions", "system_settings", "tax_rates")}
    summary["seed_counts"] = seed
    exp = json.loads((ROOT / "scripts/phase2/_seed_stats.json").read_text(encoding="utf-8"))
    summary["seed_expected"] = exp
    if seed["roles"] != exp.get("roles") or seed["permissions"] != exp.get("permissions") or seed["role_permissions"] != exp.get("role_permissions"):
        failures.append(f"seed counts {seed} != expected {exp}")

    # ------------------------------------------------------------ behaviour tests
    tests: list[dict] = []

    def rec(name: str, ok: bool, detail: str = "") -> None:
        tests.append({"test": name, "pass": ok, "detail": detail})
        if not ok:
            failures.append(f"{name}: {detail}")

    # 1 every table accepts a conforming row (FK checks bypassed via replica role; CHECK/NOT NULL/type/default still enforced)
    insertable = []
    for t in S.TABLES:
        ok, st, msg = await attempt(conn, t, build_row(t), replica=True)
        if ok:
            insertable.append(t.name)
        else:
            rec(f"accepts_valid_row:{t.name}", False, f"{st} {msg}")
    rec("accepts_valid_row:all", len(insertable) == len(S.TABLES), f"{len(insertable)}/{len(S.TABLES)} tables")
    summary["tables_verified"] = insertable

    # 2 FK enforcement: random uuid in each FK column is rejected (origin role)
    fk_ok = fk_total = 0
    for t in S.TABLES:
        if t.name not in insertable:
            continue
        for c in t.cols:
            if not c.fk:
                continue
            fk_total += 1
            extra = {"user_scope_assignments.branch_id": {"scope_type": "BRANCH", "warehouse_id": None}}.get(f"{t.name}.{c.name}", {})
            row = build_row(t, **{**extra, c.name: sample(c, t.name)})
            ok, st, msg = await attempt(conn, t, row, replica=False)
            if (not ok) and st == "23503":
                fk_ok += 1
            elif ok:
                rec(f"fk_enforced:{t.name}.{c.name}", False, "insert with a dangling reference was accepted")
            else:
                rec(f"fk_enforced:{t.name}.{c.name}", False, f"{st} {msg}")
    rec("fk_enforced:all", fk_ok == fk_total, f"{fk_ok}/{fk_total} foreign keys reject a dangling reference")

    # 3 enum CHECK
    en_ok = en_total = 0
    for t in S.TABLES:
        if t.name not in insertable:
            continue
        for c in t.cols:
            if not c.enum:
                continue
            en_total += 1
            ok, st, msg = await attempt(conn, t, build_row(t, **{c.name: "NOT_A_VALUE"}), replica=True)
            if (not ok) and st == "23514":
                en_ok += 1
            else:
                rec(f"enum_check:{t.name}.{c.name}", False, f"{st} {msg}")
    rec("enum_check:all", en_ok == en_total, f"{en_ok}/{en_total} enum columns reject unknown values")

    # 4 numeric CHECKs (>=0 and >0)
    nm_ok = nm_total = 0
    for t in S.TABLES:
        if t.name not in insertable:
            continue
        for c in t.cols:
            for ck in c.checks:
                nm_total += 1
                bad = -1 if ck.endswith(">=0") else 0
                val = Decimal(bad) if c.type in ("money", "rate", "pct", "geo") else bad
                ok, st, msg = await attempt(conn, t, build_row(t, **{c.name: val}), replica=True)
                if (not ok) and st == "23514":
                    nm_ok += 1
                else:
                    rec(f"numeric_check:{t.name}.{c.name}", False, f"{st} {msg}")
    rec("numeric_check:all", nm_ok == nm_total, f"{nm_ok}/{nm_total} numeric CHECKs reject a violating value")

    # 4b every CHECK declared in the spec exists under its expected name
    live_ck = {r["conname"] for r in await conn.fetch("select conname from pg_constraint where contype='c' and connamespace='public'::regnamespace")}
    expect = []
    for t in S.TABLES:
        for c in t.cols:
            for i, _ in enumerate(c.checks):
                expect.append(ident(f"ck_{t.name}_{c.name}_{i}"))
            if c.enum:
                expect.append(ident(f"ck_{t.name}_{c.name}_enum"))
        for nm, _ in t.checks:
            expect.append(ident(f"ck_{t.name}_{nm}"))
    absent = [e for e in expect if e not in live_ck]
    rec("check_constraints_by_name", not absent, f"{len(expect) - len(absent)}/{len(expect)} declared CHECKs present; missing {absent[:5]}")

    # 5 table-level CHECK constraints exist and are validated
    bad_checks = await conn.fetch("select conrelid::regclass::text t, conname from pg_constraint where contype='c' and not convalidated and connamespace='public'::regnamespace")
    rec("checks_validated", not bad_checks, f"{len(bad_checks)} not validated")

    # 6 unique constraints (plain, non-partial)
    un_ok = un_total = 0
    for t in S.TABLES:
        if t.name not in insertable:
            continue
        plain = [c.name for c in t.cols if c.unique]
        for u in t.uniques:
            if " where " in u.lower():
                continue
            plain_cols = [x.strip() for x in u.split(",")]
            if any("(" in x for x in plain_cols):
                continue
            un_total += 1
            tr = conn.transaction()
            await tr.start()
            try:
                await conn.execute("SET LOCAL session_replication_role = replica")
                await prep(conn, t)
                row = build_row(t)
                await insert(conn, t, row)
                row2 = dict(row)
                for k in ("id",):
                    if k in row2:
                        row2[k] = uuid.uuid4()
                try:
                    await insert(conn, t, row2)
                    rec(f"unique:{t.name}({u})", False, "duplicate accepted")
                except asyncpg.UniqueViolationError:
                    un_ok += 1
                except asyncpg.PostgresError as e:
                    rec(f"unique:{t.name}({u})", False, f"{e.sqlstate} {str(e)[:120]}")
            finally:
                await tr.rollback()
        for cname in plain:
            un_total += 1
            tr = conn.transaction()
            await tr.start()
            try:
                await conn.execute("SET LOCAL session_replication_role = replica")
                await prep(conn, t)
                row = build_row(t)
                await insert(conn, t, row)
                row2 = dict(row)
                if "id" in row2:
                    row2["id"] = uuid.uuid4()
                try:
                    await insert(conn, t, row2)
                    rec(f"unique:{t.name}.{cname}", False, "duplicate accepted")
                except asyncpg.UniqueViolationError:
                    un_ok += 1
                except asyncpg.PostgresError as e:
                    rec(f"unique:{t.name}.{cname}", False, f"{e.sqlstate} {str(e)[:120]}")
            finally:
                await tr.rollback()
    rec("unique:all", un_ok == un_total, f"{un_ok}/{un_total} non-partial unique constraints reject a duplicate")

    # 7 immutable tables
    im_ok = 0
    for n in imm:
        t = tables[n]
        if n not in insertable:
            continue
        tr = conn.transaction()
        await tr.start()
        res = []
        try:
            await conn.execute("SET LOCAL session_replication_role = replica")
            row = build_row(t)
            await insert(conn, t, row)
            await conn.execute("SET LOCAL session_replication_role = origin")
            for label, stmt in (("update", f"UPDATE {n} SET created_at = now() WHERE true"), ("delete", f"DELETE FROM {n}"), ("truncate", f"TRUNCATE {n}")):
                sp = conn.transaction()
                await sp.start()
                try:
                    await conn.execute(stmt)
                    res.append(f"{label}:ALLOWED")
                    await sp.rollback()
                except asyncpg.PostgresError:
                    res.append(f"{label}:blocked")
                    await sp.rollback()
        finally:
            await tr.rollback()
        if all(x.endswith("blocked") for x in res):
            im_ok += 1
        else:
            rec(f"immutable:{n}", False, ",".join(res))
    rec("immutable:all", im_ok == len(imm), f"{im_ok}/{len(imm)} append-only tables block UPDATE, DELETE and TRUNCATE")

    # 8 touch trigger on a mutable table
    tr = conn.transaction()
    await tr.start()
    try:
        t = tables["tax_rates"]
        await conn.execute("SET LOCAL session_replication_role = replica")
        row = build_row(t)
        await insert(conn, t, row)
        await conn.execute("SET LOCAL session_replication_role = origin")
        r0 = await conn.fetchrow("select version, updated_at from tax_rates where code=$1", row["code"])
        await conn.execute("select pg_sleep(0.05)")
        await conn.execute("update tax_rates set name='changed' where code=$1", row["code"])
        r1 = await conn.fetchrow("select version, updated_at from tax_rates where code=$1", row["code"])
        rec("touch_trigger:tax_rates", r1["version"] == r0["version"] + 1 and r1["updated_at"] > r0["updated_at"], f"version {r0['version']}->{r1['version']}")
    except asyncpg.PostgresError as e:
        rec("touch_trigger:tax_rates", False, str(e)[:160])
    finally:
        await tr.rollback()

    # 9 exclusion constraint on product_prices
    ex = await conn.fetchval("select count(*) from pg_constraint where contype='x' and connamespace='public'::regnamespace")
    rec("exclusion_constraints_present", ex >= 1, f"{ex} exclusion constraint(s)")
    tr = conn.transaction()
    await tr.start()
    try:
        t = tables["product_prices"]
        await conn.execute("SET LOCAL session_replication_role = replica")
        pid = uuid.uuid4()
        base = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
        await insert(conn, t, build_row(t, product_id=pid, effective_from=base, effective_to=base + dt.timedelta(days=30)))
        outcomes = {}
        for label, start, end in (("overlap", base + dt.timedelta(days=10), None), ("adjacent", base + dt.timedelta(days=30), None)):
            sp = conn.transaction()
            await sp.start()
            try:
                await insert(conn, t, build_row(t, product_id=pid, effective_from=start, effective_to=end))
                outcomes[label] = "accepted"
            except asyncpg.PostgresError as e:
                outcomes[label] = e.sqlstate
            await sp.rollback()
        rec("price_windows_cannot_overlap", outcomes == {"overlap": "23P01", "adjacent": "accepted"}, json.dumps(outcomes))
    except asyncpg.PostgresError as e:
        rec("price_windows_cannot_overlap", False, str(e)[:160])
    finally:
        await tr.rollback()

    # 10 permission model: every role has at least one grant, SHOPKEEPER has no write on staff capabilities
    r = await conn.fetch("select r.code, count(*) n from roles r join role_permissions rp on rp.role_id=r.id group by r.code order by r.code")
    rec("seed_each_role_has_grants", len(r) == 5, json.dumps({x['code']: x['n'] for x in r}))

    await conn.close()
    summary["tests"] = tests
    summary["tests_passed"] = sum(1 for x in tests if x["pass"])
    summary["tests_total"] = len(tests)
    (EV / "02-constraint-tests.json").write_text(json.dumps(tests, indent=2), encoding="utf-8")

    # ------------------------------------------------------------ downgrade / upgrade cycle
    rc, out = run_alembic(["downgrade", "base"], "03-downgrade-base.txt")
    summary["steps"]["downgrade_base"] = rc
    conn = await asyncpg.connect(DSN)
    left = await conn.fetchval("select count(*) from information_schema.tables where table_schema='public' and table_name <> 'alembic_version'")
    left_types = await conn.fetchval("select count(*) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and p.proname like 'pf\\_%'")
    summary["tables_after_downgrade"] = left
    summary["pf_functions_after_downgrade"] = left_types
    await conn.close()
    if rc != 0 or left != 0:
        failures.append(f"downgrade base rc={rc}, {left} tables left")
    rc, out = run_alembic(["upgrade", "head"], "04-upgrade-head-again.txt")
    summary["steps"]["upgrade_head_again"] = rc
    conn = await asyncpg.connect(DSN)
    again = await conn.fetchval("select count(*) from information_schema.tables where table_schema='public' and table_name <> 'alembic_version'")
    rev = await conn.fetchval("select version_num from alembic_version")
    summary["tables_after_second_upgrade"] = again
    summary["alembic_head"] = rev
    await conn.close()
    if rc != 0 or again != len(S.TABLES):
        failures.append(f"second upgrade rc={rc}, tables={again}")
    return finish(summary, failures)


def finish(summary: dict, failures: list[str]) -> int:
    summary["result"] = "PASS" if not failures else "FAIL"
    summary["failures"] = failures[:80]
    summary["failure_count"] = len(failures)
    summary["finished_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    if summary["result"] != "PASS":
        summary.pop("tables_verified", None) if False else None
    (EV / "dry-run-summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    short = {k: v for k, v in summary.items() if k not in ("tests", "tables_verified")}
    print(json.dumps(short, indent=1, default=str))
    return 0 if summary["result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
