"""Phase 0 / Steps 3-4: classify the 981 catalogue items and build the canonical route manifest.

Inputs : docs/source-audit/catalogue-981-register.csv, _route-strings.json
Outputs: docs/source-audit/catalogue-item-classification.csv   (one row per CAT item)
         docs/requirements/canonical-route-manifest.csv        (one row per canonical entity)
         docs/requirements/_manifest-summary.json
Classification is heuristic and rule-based (rules are in this file); nothing is read from outside the source.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict

from common import AUDIT_DIR, REQ_DIR, read_csv, write_csv

CODE_RE = re.compile(r"^([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\b")
ROUTE_IN_TITLE = re.compile(r"\((/[^)\s]*)\)")
COUNT_IN_TITLE = re.compile(r"\((\d+)\s+(Routes|Views|Modules|Screens)")
ARCH_PREFIXES = {"API", "DB", "FLOW", "QA", "DOM", "REP", "FIN", "DATA"}

ROLE_BY_PREFIX = {
    "PUB": "PUBLIC_GUEST", "AUTH": "GUEST_AUTH", "MOB": "ALL_PLATFORM",
    "ACC": "SHARED_ACCOUNT", "COM": "SHARED_COMMS", "LEG": "SHARED_LEGAL", "SUP": "SUPPORT", "SYS": "SYSTEM", "SHR": "SHARED_ACCOUNT",
    "SA": "SUPER_ADMIN", "OA": "ADMIN", "WH": "WAREHOUSE", "SH": "SHOPKEEPER", "RET": "SHOPKEEPER", "RS": "SHOPKEEPER",
    "DEL": "DELIVERY", "DB": "DELIVERY", "DR": "DELIVERY",
}
SECTION_ROLE = {
    "04": "PUBLIC_GUEST", "05": "GUEST_AUTH", "06": "SHARED_ACCOUNT", "07": "SUPER_ADMIN", "08": "ADMIN",
    "09": "WAREHOUSE", "10": "SHOPKEEPER", "11": "DELIVERY",
}
ROUTE_PREFIX_DECISION = {  # see decision-log DEC-001
    "PUBLIC_GUEST": "/", "GUEST_AUTH": "/auth", "SHARED_ACCOUNT": "/account", "SHARED_COMMS": "/notifications",
    "SHARED_LEGAL": "/legal", "SUPPORT": "/support", "SYSTEM": "/system", "SUPER_ADMIN": "/super-admin", "ADMIN": "/admin",
    "WAREHOUSE": "/warehouse", "SHOPKEEPER": "/retail", "DELIVERY": "/delivery", "ALL_PLATFORM": "", "NONE": "",
}

WF_RULES = [  # (workflow, regex) first match wins; applied to lowercase title
    ("WF7_RETURNS", r"return|credit note|challan return|discrepancy"),
    ("WF1_ONBOARDING", r"shop & owner|business address|retailer (directory|details)|add retailer|onboarding|kyc|verification|verify|licen[cs]e|gstin|gst information|document upload|registration|register chemist|rejected|activation|application submitted"),
    ("WF2_CREDIT", r"credit (limit|availab|&|and)|utilization|credit limit|credit approval|outstanding balance"),
    ("WF3_PROCUREMENT", r"supplier|purchase|procure|grn|goods receipt|quotation|distributor|manufacturer record|inward|import"),
    ("WF6_DELIVERY", r"deliver|trip|pod\b|proof of|rider|courier|handover|dispatch|signature|recipient|route|navigation|pickup|stop|tracking|shift|duty|vehicle|in transit|arrival|stamp"),
    ("WF4_INVENTORY", r"batch|stock|inventory|expiry|fefo|low-stock|transfer|picking|packing|quarantine|warehouse|scanner|adjust|allocation"),
    ("WF8_FINANCE", r"challan|invoice|payment|ledger|outstanding|collection|utr|gst|finance|earning|statement|advance|receipt|cash|upi|reconcil|tax"),
    ("WF5_ORDERS_CATALOGUE", r"chemist home|manufacturers|cart|checkout|order|reorder|catalog|search|medicine|product|scheme|offer|favourite|recently|price|categor|brand|availability|quantity"),
    ("WF0_IDENTITY_ACCESS", r"chemist account|login|otp|password|session|profile|setting|permission|role|user|staff|team|splash|portal|logout|access denied|theme|language|device|organization|branch"),
    ("WF10_COMMS_SUPPORT_SYSTEM", r"announcement|broadcast|notification|support|help|ticket|faq|maintenance|offline|update required|privacy|terms|legal|policy|activity|search & notification|article|knowledge"),
    ("WF11_GOVERNANCE_REPORTING", r"integration|system health|backup|security management|live operations|control center|report|analytic|audit|dashboard|overview|workspace|policy|governance|bulk|seed"),
    ("WF9_PUBLIC_MARKETING", r"landing|about|how ordering|partner|contact|guest|404|500|shipping"),
]


def parse_title(title: str):
    t = title
    mobile_prefix = False
    m = re.match(r"^Mobile\s*(?:—|-)?\s*", t)
    if m:
        mobile_prefix, t = True, t[m.end():]
    code, bn = "", False
    cm = CODE_RE.match(t)
    suite = bool(re.match(r"^[A-Z]+-\d+\.\.\d+", t))
    if cm and not suite:
        code = cm.group(1)
        parts = code.split("-")
        if parts[0] == "BN" and len(parts) >= 3:
            bn, code, parts = True, "-".join(parts[1:]), parts[1:]
        if parts[0] == "MOB" and len(parts) >= 3:
            mobile_prefix, code = True, "-".join(parts[1:])
    return code, mobile_prefix, bn, suite


def clean_title(title: str) -> str:
    t = re.sub(r"^Mobile\s*(?:—|-)?\s*", "", title)
    t = re.sub(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\s*[·\-—:]?\s*", "", t)
    t = re.sub(r"\(/[^)]*\)", "", t)
    t = re.sub(r"\(EN / [^)]*\)", "", t)
    return re.sub(r"\s+", " ", t).strip(" ·-—")


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def role_for(code: str, title: str, section: str) -> str:
    sec = section[:2]
    t = title.lower()
    if code:
        pre = code.split("-")[0]
        if pre in ROLE_BY_PREFIX and pre != "MOB":
            return ROLE_BY_PREFIX[pre]
        if pre == "MOB":
            return "GUEST_AUTH"
    if re.match(r"^(sa)\b|super admin", t):
        return "SUPER_ADMIN"
    if re.match(r"^oa\b|operations admin", t):
        return "ADMIN"
    if re.match(r"^wh\b|warehouse", t):
        return "WAREHOUSE"
    if "public website" in t or "public & auth" in t:
        return "PUBLIC_GUEST"
    if "auth & chemist" in t:
        return "GUEST_AUTH"
    if "shopkeeper" in t or "retail" in t or "chemist" in t:
        return "SHOPKEEPER"
    if "delivery" in t or "rider" in t:
        return "DELIVERY"
    if "account" in t:
        return "SHARED_ACCOUNT"
    return SECTION_ROLE.get(sec, "NONE")


def workflow_for(title: str, role: str, cls: str) -> tuple[str, str]:
    if cls == "COMPOSITE_ROUTE_BOARD":
        return "MULTI_WORKFLOW", "composite_board"
    if cls not in ("SCREEN", "BENGALI_VARIANT", "WORKSPACE_HUB"):
        return "NON_WORKFLOW", "n/a"
    t = clean_title(title).lower()
    if role == "PUBLIC_GUEST":
        base = "WF9_PUBLIC_MARKETING"
        for wf, rx in WF_RULES:
            if wf in ("WF5_ORDERS_CATALOGUE",) and re.search(rx, t):
                return wf, "keyword_heuristic"
        if re.search(r"privacy|terms|policy|support|faq|404|500", t):
            return "WF10_COMMS_SUPPORT_SYSTEM", "keyword_heuristic"
        return base, "role_default"
    for wf, rx in WF_RULES:
        if re.search(rx, t):
            return wf, "keyword_heuristic"
    return "UNASSIGNED", "no_keyword_match"


def classify(r: dict) -> dict:
    title, n, section, node_type = r["title"], int(r["n"]), r["section"], r["node_type"]
    code, mob, bn, suite = parse_title(title)
    tl = title.lower()
    cls, sub = "SCREEN", ""
    if node_type == "text":
        cls = "NON_ROUTE_SECTION_HEADER"
    elif node_type == "design_system":
        cls = "NON_ROUTE_DESIGN_SYSTEM_MD"
    elif section.startswith("01"):
        cls = "DESIGN_KIT_BOARD"
    elif suite or "domain suite" in tl:
        cls = "DOMAIN_SUITE_BOARD"
    elif re.search(r"\((\d+)\s+(routes|views|modules|screens)", tl) or code.endswith(("-APP", "-PWA")) or "auth & chemist onboarding (19" in tl:
        cls = "COMPOSITE_ROUTE_BOARD"
    elif "dark mode" in tl and "family" in tl:
        cls = "THEME_VARIANT_BOARD"
    elif "responsive variant" in tl:
        cls = "RESPONSIVE_VARIANT_BOARD"
    elif tl.startswith("shell") or "application shell" in tl or "app shell" in tl or "forms, sheets" in tl:
        cls = "APP_SHELL_BOARD"
    elif re.search(r"bulk|seed data|sample data", tl):
        cls = "DATA_PROTOTYPE_BOARD"
    elif code and code.split("-")[0] in ARCH_PREFIXES and code.endswith("-00"):
        cls = "ARCH_QA_BOARD"
    elif re.search(r"test screens|error and state|screen graph|overlay|e2e|final acceptance|information architecture|master system|table detail|final stitch|project catalog|checklists", tl):
        cls = "ARCH_QA_BOARD"
    elif code and code.endswith("-00"):
        cls = "WORKSPACE_HUB"
    elif bn:
        cls = "BENGALI_VARIANT"
    role = role_for(code, title, section)
    if cls in ("NON_ROUTE_SECTION_HEADER", "NON_ROUTE_DESIGN_SYSTEM_MD", "DESIGN_KIT_BOARD", "ARCH_QA_BOARD", "DATA_PROTOTYPE_BOARD", "DOMAIN_SUITE_BOARD"):
        role = "NONE" if cls != "THEME_VARIANT_BOARD" else role
    wf, wf_basis = workflow_for(title, role, cls)
    route = (ROUTE_IN_TITLE.search(title) or [None, ""])[1] if ROUTE_IN_TITLE.search(title) else ""
    cnt = COUNT_IN_TITLE.search(title)
    claimed = int(cnt.group(1)) if cnt else ""
    return {
        "code": code, "mobile_prefix": mob, "bn": bn, "class": cls, "role": role, "workflow": wf, "wf_basis": wf_basis,
        "title_route": route, "claimed_count": claimed,
    }


def main() -> None:
    cat = read_csv(AUDIT_DIR / "catalogue-981-register.csv")
    rs = json.loads((AUDIT_DIR / "_route-strings.json").read_text(encoding="utf-8"))["per_folder"]

    items: list[dict] = []
    for r in cat:
        c = classify(r)
        device = r["device"]
        items.append({**r, **c, "device_norm": {"desktop": "desktop", "mobile": "mobile"}.get(device, "n/a"), "clean_title": clean_title(r["title"])})

    # ---- group screens by canonical key ----
    groups: dict[str, list[dict]] = defaultdict(list)
    for it in items:
        if it["class"] in ("SCREEN", "BENGALI_VARIANT", "WORKSPACE_HUB") and it["code"]:
            groups[it["code"]].append(it)

    entity_of: dict[str, str] = {}
    relation: dict[str, str] = {}
    entities: list[dict] = []

    def ids(rows): return "|".join(x["cat_id"] for x in rows)

    code_collisions, same_device_dups, pair_title_mismatch = [], [], []
    for code, rows in sorted(groups.items()):
        base = [x for x in rows if not x["bn"]]
        bnv = [x for x in rows if x["bn"]]
        by_dev: dict[str, list[dict]] = defaultdict(list)
        for x in base:
            by_dev[x["device_norm"]].append(x)
        eid = f"SCR-{code}"
        primaries: dict[str, dict] = {}
        alts: list[dict] = []
        for dev, lst in by_dev.items():
            lst_sorted = sorted(lst, key=lambda x: (0 if x["title_route"] else 1, int(x["n"])))
            primaries[dev] = lst_sorted[0]
            for extra in lst_sorted[1:]:
                alts.append(extra)
                same = norm(extra["clean_title"]) == norm(lst_sorted[0]["clean_title"])
                rel = "DUPLICATE_SAME_TITLE_SAME_DEVICE" if same else "CODE_COLLISION_DIFFERENT_TITLE_SAME_DEVICE"
                relation[extra["cat_id"]] = rel
                (same_device_dups if same else code_collisions).append(
                    {"entity": eid, "primary": lst_sorted[0]["cat_id"], "alt": extra["cat_id"], "primary_title": lst_sorted[0]["title"], "alt_title": extra["title"], "device": dev}
                )
        if "desktop" in primaries and "mobile" in primaries:
            if norm(primaries["desktop"]["clean_title"]) != norm(primaries["mobile"]["clean_title"]):
                pair_title_mismatch.append({"entity": eid, "desktop": primaries["desktop"]["title"], "mobile": primaries["mobile"]["title"]})
        for x in bnv:
            relation[x["cat_id"]] = "BENGALI_VARIANT_OF_" + eid
        for dev, x in primaries.items():
            relation[x["cat_id"]] = "PRIMARY"
        for x in rows:
            entity_of[x["cat_id"]] = eid
        main_row = primaries.get("desktop") or primaries.get("mobile") or (bnv[0] if bnv else rows[0])
        devs = sorted(set(primaries) | ({"bn"} if bnv else set()))
        role = main_row["role"]
        # prefer role of the row that is not misfiled
        sec_role = SECTION_ROLE.get(main_row["section"][:2], "")
        misfiled = bool(sec_role and role not in (sec_role, "NONE", "ALL_PLATFORM") and not (role.startswith("SHARED") or role in ("SUPPORT", "SYSTEM")))
        route_explicit = next((x["title_route"] for x in rows if x["title_route"]), "")
        folder_routes = sorted({r_ for x in rows for r_ in rs.get(x["matched_folder"], []) if r_ != "/graphql"})
        pref = ROUTE_PREFIX_DECISION.get(role, "")
        cls = "SCREEN"
        if main_row["class"] == "WORKSPACE_HUB":
            cls = "WORKSPACE_HUB"
        proposed = ""
        if not route_explicit and pref and role not in ("ALL_PLATFORM",):
            proposed = (pref.rstrip("/") + "/" + slug(main_row["clean_title"])).replace("//", "/")
        entities.append(
            {
                "entity_id": eid, "entity_class": cls, "screen_code": code, "title": main_row["clean_title"],
                "role": role, "workflow": main_row["workflow"], "workflow_basis": main_row["wf_basis"],
                "catalogue_section": main_row["section"], "section_role_mismatch": str(misfiled).lower(),
                "variants_present": "+".join(devs),
                "cat_ids_desktop": primaries["desktop"]["cat_id"] if "desktop" in primaries else "",
                "cat_ids_mobile": primaries["mobile"]["cat_id"] if "mobile" in primaries else "",
                "cat_ids_bengali": ids(bnv), "cat_ids_alternates": ids(alts),
                "source_folders": "|".join(sorted({x["matched_folder"] for x in rows if x["matched_folder"]})),
                "source_route_explicit": route_explicit,
                "source_route_strings_in_html": "|".join(folder_routes[:6]),
                "route_status": "SOURCE_EXPLICIT" if route_explicit else ("PROPOSED_FROM_SLUG" if proposed else "UNDEFINED"),
                "proposed_route": proposed, "implementation_status": "DOCUMENTED_ONLY",
                "folder_missing_in_extract": str(any(x["match_method"] == "NO_FOLDER" for x in rows)).lower(),
            }
        )

    # ---- non-screen entities ----
    for it in items:
        if it["class"] in ("SCREEN", "BENGALI_VARIANT", "WORKSPACE_HUB") and it["code"]:
            it["entity_id"] = entity_of[it["cat_id"]]
            it["relation"] = relation.get(it["cat_id"], "")
            continue
        eid = f"{'NRT' if it['class'].startswith(('NON','DESIGN','ARCH','DATA','DOMAIN','THEME','RESPONSIVE','APP_SHELL')) else 'CMP' if it['class']=='COMPOSITE_ROUTE_BOARD' else 'UNK'}-{int(it['n']):04d}"
        it["entity_id"], it["relation"] = eid, "PRIMARY"
        prototype = it["class"] not in ("COMPOSITE_ROUTE_BOARD",)
        entities.append(
            {
                "entity_id": eid, "entity_class": it["class"], "screen_code": it["code"], "title": it["clean_title"] or it["title"],
                "role": it["role"], "workflow": it["workflow"], "workflow_basis": it["wf_basis"], "catalogue_section": it["section"],
                "section_role_mismatch": "false", "variants_present": it["device_norm"], "cat_ids_desktop": it["cat_id"] if it["device_norm"] == "desktop" else "",
                "cat_ids_mobile": it["cat_id"] if it["device_norm"] == "mobile" else "", "cat_ids_bengali": "", "cat_ids_alternates": "",
                "source_folders": it["matched_folder"], "source_route_explicit": "",
                "source_route_strings_in_html": "|".join([x for x in rs.get(it["matched_folder"], []) if x != "/graphql"][:6]),
                "route_status": "NOT_A_ROUTE" if prototype else "COMPOSITE_REGISTRY",
                "proposed_route": "", "implementation_status": "DOCUMENTED_ONLY",
                "folder_missing_in_extract": str(it["match_method"] == "NO_FOLDER").lower(),
            }
        )

    # ---- code-less screens (none expected, but never drop) ----
    uncoded = [it for it in items if it["class"] == "SCREEN" and not it["code"]]

    # ---- candidate cross-code duplicates (identical normalized clean title, different entities, same role family) ----
    by_title: dict[str, list[dict]] = defaultdict(list)
    for e in entities:
        if e["entity_class"] in ("SCREEN", "WORKSPACE_HUB"):
            by_title[norm(e["title"])].append(e)
    title_dups = {t: [e["entity_id"] for e in v] for t, v in by_title.items() if len(v) > 1}

    # ---- route collisions (same effective route claimed by >1 entity) ----
    eff: dict[str, list[str]] = defaultdict(list)
    for e in entities:
        r_ = e["source_route_explicit"] or e["proposed_route"]
        if r_:
            eff[r_].append(e["entity_id"])
    for e in entities:
        r_ = e["source_route_explicit"] or e["proposed_route"]
        others = [x for x in eff.get(r_, []) if x != e["entity_id"]] if r_ else []
        e["route_collision_with"] = "|".join(others)
    route_collisions = {k: v for k, v in eff.items() if len(v) > 1}

    # ---- write ----
    cls_fields = ["cat_id", "n", "section", "title", "device", "kind", "class", "role", "workflow", "wf_basis", "code", "bn", "mobile_prefix", "entity_id", "relation", "title_route", "claimed_count", "matched_folder", "match_method"]
    write_csv(
        AUDIT_DIR / "catalogue-item-classification.csv", cls_fields,
        [{k: (str(it[k]).lower() if isinstance(it[k], bool) else it[k]) for k in cls_fields} for it in items],
    )
    ent_fields = list(entities[0].keys())
    entities.sort(key=lambda e: (e["entity_class"] != "SCREEN", e["role"], e["entity_id"]))
    write_csv(REQ_DIR / "canonical-route-manifest.csv", ent_fields, entities)

    composites = [
        {"cat_id": it["cat_id"], "title": it["title"], "claimed": it["claimed_count"], "device": it["device"]}
        for it in items if it["class"] == "COMPOSITE_ROUTE_BOARD"
    ]
    prefix_by_role = defaultdict(Counter)
    for e in entities:
        if e["source_route_explicit"]:
            prefix_by_role[e["role"]][e["source_route_explicit"].split("/")[1]] += 1
    summary = {
        "items": len(items),
        "items_by_class": dict(Counter(i["class"] for i in items)),
        "items_by_relation": dict(Counter(i["relation"].split("_OF_")[0] for i in items)),
        "entities": len(entities),
        "entities_by_class": dict(Counter(e["entity_class"] for e in entities)),
        "screen_entities_by_role": dict(Counter(e["role"] for e in entities if e["entity_class"] == "SCREEN")),
        "screen_entities_by_workflow": dict(Counter(e["workflow"] for e in entities if e["entity_class"] == "SCREEN")),
        "screen_entities_by_variants": dict(Counter(e["variants_present"] for e in entities if e["entity_class"] == "SCREEN")),
        "screen_entities_section_role_mismatch": [e["entity_id"] for e in entities if e["section_role_mismatch"] == "true"],
        "screen_entities_route_status": dict(Counter(e["route_status"] for e in entities if e["entity_class"] == "SCREEN")),
        "unassigned_workflow_screens": [e["entity_id"] + " " + e["title"] for e in entities if e["workflow"] == "UNASSIGNED"],
        "composite_boards": composites,
        "composite_claimed_total": sum(int(c["claimed"]) for c in composites if c["claimed"] != ""),
        "code_collisions_different_title": code_collisions,
        "duplicates_same_title_same_device": same_device_dups,
        "desktop_mobile_pair_title_mismatch": pair_title_mismatch,
        "cross_code_same_title_candidates": title_dups,
        "uncoded_screen_rows": [u["cat_id"] + " " + u["title"] for u in uncoded],
        "explicit_route_prefix_by_role": {k: dict(v) for k, v in prefix_by_role.items()},
        "route_collisions": route_collisions,
        "missing_folder_entities": [e["entity_id"] for e in entities if e["folder_missing_in_extract"] == "true"],
    }
    (REQ_DIR / "_manifest-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("composite_boards",)}, indent=1, ensure_ascii=False)[:9000])


if __name__ == "__main__":
    main()
