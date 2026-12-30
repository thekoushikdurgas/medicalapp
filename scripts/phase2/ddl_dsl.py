"""Compact schema DSL for Phase 2. One definition feeds the data dictionary, ERDs, SQL migrations and GraphQL record types.

Column spec:  "name:type[!] [flags...] [#comment]"
  type   uuid text int bigint smallint bool date ts money rate pct json inet time geo cur sha   (see TYPES)
  !      NOT NULL
  =X     default (raw SQL, e.g. =0  =true  ='ACTIVE'  =now())
  ->t    FK to t(id) ON DELETE RESTRICT     ->>t   ON DELETE CASCADE      ->t.c   FK to t(c)
  @name  CHECK (col IN (...)) from ENUMS    >=0  >0  CHECK on the column
  u      single-column UNIQUE      ix  index      pii  personal data      secret  never exposed through the API
Table kinds: mut (id, created_at, updated_at, version + triggers), imm (id, created_at; UPDATE/DELETE/TRUNCATE blocked),
             link (explicit pk, created_at).  Pass pk=(...) to replace the generated id.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

TYPES = {
    "uuid": "uuid", "text": "text", "int": "integer", "bigint": "bigint", "smallint": "smallint", "bool": "boolean",
    "date": "date", "ts": "timestamptz", "money": "numeric(14,2)", "rate": "numeric(5,2)", "pct": "numeric(7,4)",
    "json": "jsonb", "inet": "inet", "time": "time", "geo": "numeric(9,6)", "cur": "char(3)", "sha": "char(64)",
}
GQL_TYPES = {
    "uuid": "ID", "text": "String", "int": "Int", "bigint": "Int", "smallint": "Int", "bool": "Boolean", "date": "Date",
    "ts": "DateTime", "money": "Decimal", "rate": "Decimal", "pct": "Decimal", "json": "JSON", "inet": "String",
    "time": "String", "geo": "Decimal", "cur": "String", "sha": "String",
}

ENUMS: dict[str, list[str]] = {}
MODULES: list[str] = []
TABLES: list["Table"] = []


def enum(name: str, values: str) -> None:
    ENUMS[name] = values.split()


def ident(name: str) -> str:
    if len(name) <= 63:
        return name
    return name[:54] + "_" + hashlib.sha1(name.encode()).hexdigest()[:8]


@dataclass
class Col:
    name: str
    type: str
    notnull: bool = False
    default: str | None = None
    fk: tuple[str, str, str] | None = None  # table, column, on delete
    enum: str | None = None
    checks: list[str] = field(default_factory=list)
    unique: bool = False
    index: bool = False
    pii: bool = False
    secret: bool = False
    comment: str = ""
    generated: bool = False

    @property
    def sql_type(self) -> str:
        return TYPES[self.type]


@dataclass
class Table:
    module: str
    name: str
    kind: str
    desc: str
    cols: list[Col]
    pk: tuple[str, ...]
    fr: tuple[str, ...] = ()
    checks: list[tuple[str, str]] = field(default_factory=list)
    uniques: list[str] = field(default_factory=list)
    indexes: list[str] = field(default_factory=list)
    raw: list[str] = field(default_factory=list)
    alias: tuple[str, ...] = ()
    scope: str = "global"
    gql: str | None = None
    children: list[tuple[str, str, str]] = field(default_factory=list)  # (field, child_table, fk_col)

    def col(self, name: str) -> Col:
        for c in self.cols:
            if c.name == name:
                return c
        raise KeyError(f"{self.name}.{name}")


def parse_col(spec: str) -> Col:
    comment = ""
    if "#" in spec:
        spec, comment = spec.split("#", 1)
        comment = comment.strip()
    toks = spec.split()
    name, rest = toks[0].split(":", 1)
    m = re.match(r"^([a-z]+)(!?)(=.*)?$", rest)
    if not m or m.group(1) not in TYPES:
        raise ValueError(f"bad column spec {spec}")
    typ, notnull = m.group(1), m.group(2) == "!"
    c = Col(name, typ, notnull, comment=comment)
    if m.group(3):
        c.default = m.group(3)[1:]
    for t in toks[1:]:
        if t.startswith("=>"):
            raise ValueError(spec)
        if t.startswith("="):
            c.default = t[1:]
        elif t.startswith("->>"):
            tab, _, col = t[3:].partition(".")
            c.fk = (tab, col or "id", "CASCADE")
        elif t.startswith("->"):
            tab, _, col = t[2:].partition(".")
            c.fk = (tab, col or "id", "RESTRICT")
        elif t.startswith("@"):
            c.enum = t[1:]
        elif t in (">=0", ">0"):
            c.checks.append(f"{name} {t}")
        elif t == "u":
            c.unique = True
        elif t == "ix":
            c.index = True
        elif t == "pii":
            c.pii = True
        elif t == "secret":
            c.secret = True
        else:
            raise ValueError(f"unknown flag {t} in {spec}")
    return c


def module(name: str) -> None:
    MODULES.append(name)


def T(name: str, kind: str, desc: str, cols: list[str], *, fr: str = "", pk: tuple[str, ...] | None = None,
      checks: list[str] | None = None, uniques: list[str] | None = None, indexes: list[str] | None = None,
      raw: list[str] | None = None, alias: str = "", scope: str = "global", gql: str | None = None,
      children: list[tuple[str, str, str]] | None = None) -> Table:
    assert MODULES, "call module() first"
    parsed = [parse_col(c) for c in cols]
    std: list[Col] = []
    if kind in ("mut", "imm") and pk is None:
        std.append(Col("id", "uuid", True, "gen_random_uuid()"))
        pk = ("id",)
    elif pk is None:
        raise ValueError(f"{name}: link tables need pk")
    tail = [Col("created_at", "ts", True, "now()")]
    if kind == "mut":
        tail += [Col("updated_at", "ts", True, "now()"), Col("version", "int", True, "1")]
    for c in parsed:
        if c.name in pk:
            c.notnull = True
    cks = []
    for ck in checks or []:
        nm, _, expr = ck.partition("|")
        cks.append((nm.strip(), expr.strip()))
    t = Table(MODULES[-1], name, kind, desc, std + parsed + tail, tuple(pk), tuple(x.strip() for x in fr.split(",") if x.strip()),
              cks, uniques or [], indexes or [], raw or [], tuple(a.strip() for a in alias.split(",") if a.strip()), scope, gql,
              children or [])
    TABLES.append(t)
    return t


def by_name() -> dict[str, Table]:
    return {t.name: t for t in TABLES}


def validate_model() -> list[str]:
    errs: list[str] = []
    seen: dict[str, Table] = {}
    for t in TABLES:
        if t.name in seen:
            errs.append(f"duplicate table {t.name}")
        names = [c.name for c in t.cols]
        if len(names) != len(set(names)):
            errs.append(f"{t.name}: duplicate column")
        for c in t.cols:
            if c.fk:
                tab, col, _ = c.fk
                tgt = seen.get(tab) or (t if tab == t.name else None)
                if tgt is None:
                    errs.append(f"{t.name}.{c.name}: FK target {tab} not defined earlier")
                    continue
                try:
                    tc = tgt.col(col)
                except KeyError:
                    errs.append(f"{t.name}.{c.name}: FK column {tab}.{col} missing")
                    continue
                if tc.type != c.type and not (tc.type == "uuid" and c.type == "uuid"):
                    errs.append(f"{t.name}.{c.name}: type {c.type} != {tab}.{col} {tc.type}")
            if c.enum and c.enum not in ENUMS:
                errs.append(f"{t.name}.{c.name}: unknown enum {c.enum}")
        for p in t.pk:
            if p not in names:
                errs.append(f"{t.name}: pk column {p} missing")
        seen[t.name] = t
    return errs


# ---------------------------------------------------------------- DDL rendering
def _lit(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def split_top(expr: str) -> list[str]:
    out: list[str] = []
    depth = 0
    cur = ""
    for ch in expr:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def _cols_of(expr: str) -> list[str]:
    return [p.split()[0] for p in split_top(expr)]


def render_table(t: Table) -> tuple[list[str], list[str]]:
    """Return (create statements, post statements: triggers, comments)."""
    lines: list[str] = []
    cons: list[str] = []
    for c in t.cols:
        s = f"  {c.name} {c.sql_type}"
        if c.notnull:
            s += " NOT NULL"
        if c.default is not None:
            s += f" DEFAULT {c.default}"
        lines.append(s)
    cons.append(f"  CONSTRAINT {ident('pk_' + t.name)} PRIMARY KEY ({', '.join(t.pk)})")
    for c in t.cols:
        if c.fk:
            tab, col, od = c.fk
            cons.append(f"  CONSTRAINT {ident(f'fk_{t.name}_{c.name}')} FOREIGN KEY ({c.name}) REFERENCES {tab} ({col}) ON DELETE {od}")
        if c.enum:
            vals = ", ".join(_lit(v) for v in ENUMS[c.enum])
            cons.append(f"  CONSTRAINT {ident(f'ck_{t.name}_{c.name}_enum')} CHECK ({c.name} IN ({vals}))")
        for i, ck in enumerate(c.checks):
            cons.append(f"  CONSTRAINT {ident(f'ck_{t.name}_{c.name}_{i}')} CHECK ({ck})")
        if c.unique:
            cons.append(f"  CONSTRAINT {ident(f'uq_{t.name}_{c.name}')} UNIQUE ({c.name})")
        if c.type == "sha":
            cons.append(f"  CONSTRAINT {ident(f'ck_{t.name}_{c.name}_hex')} CHECK ({c.name} ~ '^[0-9a-f]{{64}}$')")
        if c.type == "cur":
            cons.append(f"  CONSTRAINT {ident(f'ck_{t.name}_{c.name}_inr')} CHECK ({c.name} = 'INR')")
    for nm, expr in t.checks:
        cons.append(f"  CONSTRAINT {ident(f'ck_{t.name}_{nm}')} CHECK ({expr})")
    post: list[str] = []
    for u in t.uniques:
        body, _, where = u.partition(" where ")
        cols = split_top(body)
        nm = ident("uq_" + t.name + "_" + "_".join(re.sub(r"\W+", "", x) for x in cols))
        stmt = f"CREATE UNIQUE INDEX {nm} ON {t.name} ({', '.join(cols)})"
        if where:
            stmt += f" WHERE {where}"
        post.append(stmt + ";")
    for ix in t.indexes:
        body, _, where = ix.partition(" where ")
        cols = split_top(body)
        nm = ident("ix_" + t.name + "_" + "_".join(re.sub(r"\W+", "_", x).strip("_") for x in cols))
        stmt = f"CREATE INDEX {nm} ON {t.name} ({', '.join(cols)})"
        if where:
            stmt += f" WHERE {where}"
        post.append(stmt + ";")
    fk_ix_done = {tuple(_cols_of(i.partition(' where ')[0])[:1]) for i in t.indexes}
    fk_ix_done |= {tuple(_cols_of(u.partition(' where ')[0])[:1]) for u in t.uniques}
    fk_ix_done.add((t.pk[0],))
    for c in t.cols:
        if (c.fk or c.index) and (c.name,) not in fk_ix_done and not c.unique:
            post.append(f"CREATE INDEX {ident(f'ix_{t.name}_{c.name}')} ON {t.name} ({c.name});")
    post += t.raw
    if t.kind == "mut":
        post.append(f"CREATE TRIGGER {ident('trg_' + t.name + '_touch')} BEFORE UPDATE ON {t.name} FOR EACH ROW EXECUTE FUNCTION pf_touch_row();")
    elif t.kind == "imm":
        post.append(f"CREATE TRIGGER {ident('trg_' + t.name + '_immutable')} BEFORE UPDATE OR DELETE ON {t.name} FOR EACH ROW EXECUTE FUNCTION pf_forbid_change();")
        post.append(f"CREATE TRIGGER {ident('trg_' + t.name + '_no_truncate')} BEFORE TRUNCATE ON {t.name} FOR EACH STATEMENT EXECUTE FUNCTION pf_forbid_change();")
    post.append(f"COMMENT ON TABLE {t.name} IS {_lit(t.desc)};")
    for c in t.cols:
        if c.comment:
            post.append(f"COMMENT ON COLUMN {t.name}.{c.name} IS {_lit(c.comment)};")
    create = f"CREATE TABLE {t.name} (\n" + ",\n".join(lines + cons) + "\n);"
    return [create], post
