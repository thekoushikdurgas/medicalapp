"""FR-ORD-01/02/09, FR-PUB-02: categories, manufacturers, products, trade prices, chemist browse, favourites, public catalogue. Real database."""
from __future__ import annotations

import uuid
from datetime import timedelta
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import select, update

from app.db import tables as T
from tests.catalogue_helpers import iso_now, make_category, make_manufacturer, make_product, product_input, refs, uid
from tests.conftest import code_of
from tests.shop_helpers import make_shop, query_all, query_one

pytestmark = pytest.mark.integration

PRODUCT = """id sku name genericName manufacturerId brandId categoryId hsnCode taxRateId packLabel unitsPerPack mrp minDispatchShelfLifeDays drugSchedule requiresColdChain barcode status version
  manufacturer{ id } brand{ id } category{ id } taxRate{ id rate }"""
UPSERT_PRODUCT = "mutation($i: ProductInput!){ upsertProduct(input:$i){ " + PRODUCT + " } }"
UPSERT_CATEGORY = "mutation($i: CategoryInput!){ upsertCategory(input:$i){ id parentId name slug sortOrder status version parent{ id } } }"
UPSERT_MAKER = "mutation($i: ManufacturerInput!){ upsertManufacturer(input:$i){ id name status version } }"
REFERENCE = "query{ categoriesAndManufacturers{ categories{ id status } manufacturers{ id status } brands{ id status manufacturer{ id } } } }"
SET_PRICE = "mutation($p: ID!, $t: Decimal!, $e: DateTime!, $k: String!){ setProductPrice(productId:$p, tradePrice:$t, effectiveFrom:$e, idempotencyKey:$k){ id productId tradePrice effectiveFrom effectiveTo createdBy product{ id } } }"
PRODUCTS = "query($f: ListFilter, $n: Int, $a: String){ products(filter:$f, first:$n, after:$a){ totalCount nodes{ id name status mrp } pageInfo{ hasNextPage endCursor } } }"
FAVOURITE = "mutation($p: ID!, $f: Boolean!){ setFavouriteProduct(productId:$p, favourite:$f) }"
FAVOURITES = "query($f: ListFilter){ favouriteMedicines(filter:$f, first: 50){ totalCount nodes{ id name } } }"
PUBLIC = "query($s: String, $n: Int, $a: String){ publicCatalogue(search:$s, first:$n, after:$a){ nodes{ id name genericName manufacturerName brandName categoryName packLabel } pageInfo{ hasNextPage endCursor } } }"


def key() -> str:
    return "cat-" + uuid.uuid4().hex


@pytest_asyncio.fixture(scope="module")
async def ref(db):
    return await refs(db)


# ------------------------------------------------------------------------------------------------------------------ categories
async def test_categories_tree_natural_key_and_cycles(api, db, world):
    wh = await api.token(world.users["wh1"])
    slug = "cat-" + uid().lower()
    root = (await api.call(UPSERT_CATEGORY, {"i": {"name": "Root " + slug, "slug": slug}}, token=wh))["data"]["upsertCategory"]
    assert root["status"] == "ACTIVE" and root["parentId"] is None
    again = (await api.call(UPSERT_CATEGORY, {"i": {"name": "Root " + slug, "slug": slug}}, token=wh))["data"]["upsertCategory"]
    assert again["id"] == root["id"] and again["version"] == root["version"]  # a retry finds the same category and changes nothing
    child = (await api.call(UPSERT_CATEGORY, {"i": {"name": "Child", "slug": slug + "-c", "parentId": root["id"], "sortOrder": 3}}, token=wh))["data"]["upsertCategory"]
    assert child["parent"]["id"] == root["id"] and child["sortOrder"] == 3
    cyc = await api.call(UPSERT_CATEGORY, {"i": {"id": root["id"], "name": "Root", "slug": slug, "parentId": child["id"]}}, token=wh)
    assert code_of(cyc) == "VALIDATION_FAILED" and cyc["errors"][0]["extensions"]["fields"][0]["code"] == "CYCLE"
    own = await api.call(UPSERT_CATEGORY, {"i": {"id": root["id"], "name": "Root", "slug": slug, "parentId": root["id"]}}, token=wh)
    assert code_of(own) == "VALIDATION_FAILED"
    assert code_of(await api.call(UPSERT_CATEGORY, {"i": {"name": "X", "slug": slug + "-x", "parentId": str(uuid.uuid4())}}, token=wh)) == "VALIDATION_FAILED"
    other = (await api.call(UPSERT_CATEGORY, {"i": {"name": "Other", "slug": slug + "-o"}}, token=wh))["data"]["upsertCategory"]
    assert code_of(await api.call(UPSERT_CATEGORY, {"i": {"id": other["id"], "name": "Other", "slug": slug}}, token=wh)) == "DUPLICATE"  # slug taken
    for bad in ({"name": "", "slug": "ok"}, {"name": "A", "slug": "Bad Slug"}, {"name": "A", "slug": "ok", "sortOrder": -1}):
        assert code_of(await api.call(UPSERT_CATEGORY, {"i": bad}, token=wh)) == "VALIDATION_FAILED", bad
    assert code_of(await api.call(UPSERT_CATEGORY, {"i": {"name": "A", "slug": "a-b"}}, token=await api.token(world.users["rider1"]))) == "FORBIDDEN"
    assert code_of(await api.call(UPSERT_CATEGORY, {"i": {"name": "A", "slug": "a-b"}}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"


async def test_category_with_active_products_cannot_be_deactivated(api, db, world, ref):
    wh = await api.token(world.users["wh1"])
    cat = await make_category(db, "In use " + uid())
    sub = await make_category(db, "Sub " + uid(), parent_id=cat)
    prod = await make_product(db, {**ref, "category": sub}, created_by=world.users["super"]["id"])
    row = await query_one(db, select(T.categories).where(T.categories.c.id == cat))
    inp = {"id": str(cat), "name": row["name"], "slug": row["slug"], "status": "INACTIVE"}
    assert code_of(await api.call(UPSERT_CATEGORY, {"i": inp}, token=wh)) == "VALIDATION_FAILED"  # active child category
    async with db.transaction() as c:
        await c.execute(update(T.products).where(T.products.c.id == prod["id"]).values(status="DISCONTINUED"))
        await c.execute(update(T.categories).where(T.categories.c.id == sub).values(status="INACTIVE"))
    assert (await api.call(UPSERT_CATEGORY, {"i": inp}, token=wh))["data"]["upsertCategory"]["status"] == "INACTIVE"


# -------------------------------------------------------------------------------------------------------- manufacturers, brands
async def test_manufacturer_natural_key_and_brands(api, db, world, ref):
    wh = await api.token(world.users["wh1"])
    name = "Cipla-like " + uid()
    m = (await api.call(UPSERT_MAKER, {"i": {"name": name, "brands": [{"name": "Alpha"}, {"name": "Beta"}]}}, token=wh))["data"]["upsertManufacturer"]
    again = (await api.call(UPSERT_MAKER, {"i": {"name": name.upper(), "brands": [{"name": "alpha"}, {"name": "Gamma"}]}}, token=wh))["data"]["upsertManufacturer"]
    assert again["id"] == m["id"]  # names are unique ignoring case; a retry does not duplicate
    brands = await query_all(db, select(T.brands).where(T.brands.c.manufacturer_id == uuid.UUID(m["id"])))
    assert sorted(b["name"] for b in brands) == ["Alpha", "Beta", "Gamma"]
    assert code_of(await api.call(UPSERT_MAKER, {"i": {"name": "X " + uid(), "brands": [{"name": "A"}, {"name": "a"}]}}, token=wh)) == "VALIDATION_FAILED"
    assert code_of(await api.call(UPSERT_MAKER, {"i": {"name": ""}}, token=wh)) == "VALIDATION_FAILED"
    other = (await api.call(UPSERT_MAKER, {"i": {"name": "Other " + uid()}}, token=wh))["data"]["upsertManufacturer"]
    assert code_of(await api.call(UPSERT_MAKER, {"i": {"id": other["id"], "name": name}}, token=wh)) == "DUPLICATE"
    foreign_brand = next(b for b in brands if b["name"] == "Beta")
    assert code_of(await api.call(UPSERT_MAKER, {"i": {"id": other["id"], "name": "Other", "brands": [{"id": str(foreign_brand["id"]), "name": "Hijack"}]}}, token=wh)) == "VALIDATION_FAILED"
    # a manufacturer with an active product cannot be deactivated
    inactive = {"id": str(ref["manufacturer"]), "name": (await query_one(db, select(T.manufacturers).where(T.manufacturers.c.id == ref["manufacturer"])))["name"], "status": "INACTIVE"}
    await make_product(db, ref, created_by=world.users["super"]["id"])
    assert code_of(await api.call(UPSERT_MAKER, {"i": inactive}, token=wh)) == "VALIDATION_FAILED"
    ref_view = (await api.call(REFERENCE, token=await api.token(world.users["admin_a"])))["data"]["categoriesAndManufacturers"]
    assert {b["manufacturer"]["id"] for b in ref_view["brands"]} >= {m["id"]}


# ---------------------------------------------------------------------------------------------------------- product lifecycle
async def test_product_create_validation_and_uniqueness(api, db, world, ref):
    wh = await api.token(world.users["wh1"])
    created = (await api.call(UPSERT_PRODUCT, {"i": product_input(ref, barcode="8901234567890")}, token=wh))["data"]["upsertProduct"]
    assert created["status"] == "DRAFT" and created["version"] == 1 and created["manufacturer"]["id"] == str(ref["manufacturer"]) and created["taxRate"]["rate"] == "12.00"
    assert created["drugSchedule"] == "NONE" and created["requiresColdChain"] is False and created["minDispatchShelfLifeDays"] == 0
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": product_input(ref, sku=created["sku"].lower())}, token=wh)) == "DUPLICATE"  # SKU is case-insensitive
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": product_input(ref, barcode="8901234567890")}, token=wh)) == "DUPLICATE"
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": product_input(ref, status="ACTIVE")}, token=wh)) == "VALIDATION_FAILED"
    bad = [{"hsnCode": "12"}, {"hsnCode": "ABCD"}, {"unitsPerPack": 0}, {"mrp": "0.00"}, {"mrp": "-1.00"}, {"mrp": "10.005"}, {"sku": "a"}, {"name": " "}, {"barcode": "ab"},
           {"manufacturerId": str(uuid.uuid4())}, {"categoryId": str(uuid.uuid4())}, {"taxRateId": str(uuid.uuid4())}, {"brandId": str(uuid.uuid4())}, {"minDispatchShelfLifeDays": -1}]
    for over in bad:
        assert code_of(await api.call(UPSERT_PRODUCT, {"i": product_input(ref, **over)}, token=wh)) == "VALIDATION_FAILED", over
    other_maker = await make_manufacturer(db)
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": product_input(ref, manufacturerId=str(other_maker))}, token=wh)) == "VALIDATION_FAILED"  # brand belongs to another maker
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": product_input(ref)}, token=await api.token(world.users["shop"]))) == "FORBIDDEN"
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": product_input(ref)})) == "UNAUTHENTICATED"
    inactive_cat = await make_category(db, status="INACTIVE")
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": product_input(ref, categoryId=str(inactive_cat))}, token=wh)) == "VALIDATION_FAILED"


async def test_activation_needs_an_administrator_and_a_price_in_force(api, db, world, ref):
    wh, admin = await api.token(world.users["wh1"]), await api.token(world.users["admin_a"])
    prod = (await api.call(UPSERT_PRODUCT, {"i": product_input(ref)}, token=wh))["data"]["upsertProduct"]
    act = {**product_input(ref, sku=prod["sku"]), "id": prod["id"], "expectedVersion": prod["version"], "status": "ACTIVE"}
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": act}, token=wh)) == "FORBIDDEN"  # warehouse staff draft; an administrator verifies
    no_price = await api.call(UPSERT_PRODUCT, {"i": act}, token=admin)
    assert code_of(no_price) == "VALIDATION_FAILED" and no_price["errors"][0]["extensions"]["fields"][0]["code"] == "PRICE_REQUIRED"
    assert "errors" not in await api.call(SET_PRICE, {"p": prod["id"], "t": "80.00", "e": iso_now(), "k": key()}, token=admin)
    ok = (await api.call(UPSERT_PRODUCT, {"i": act}, token=admin))["data"]["upsertProduct"]
    assert ok["status"] == "ACTIVE" and ok["version"] == prod["version"] + 1
    stale = await api.call(UPSERT_PRODUCT, {"i": {**act, "name": "Renamed"}}, token=admin)
    assert code_of(stale) == "VERSION_CONFLICT"
    cur = {**product_input(ref, sku=prod["sku"]), "id": prod["id"], "expectedVersion": ok["version"], "status": "ACTIVE"}
    assert (await api.call(UPSERT_PRODUCT, {"i": cur}, token=admin))["data"]["upsertProduct"]["version"] == ok["version"]  # no change: no new version
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": {k: v for k, v in cur.items() if k != "expectedVersion"}}, token=admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": {**cur, "sku": "OTHER-SKU"}}, token=admin)) == "VALIDATION_FAILED"  # SKU is immutable
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": {**cur, "status": "DRAFT"}}, token=admin)) == "INVALID_STATE_TRANSITION"
    # warehouse staff may fix descriptive data, but not commercial data, of an active product
    assert "errors" not in await api.call(UPSERT_PRODUCT, {"i": {**cur, "name": "Better name"}}, token=wh)
    v = (await query_one(db, select(T.products.c.version).where(T.products.c.id == uuid.UUID(prod["id"]))))["version"]
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": {**cur, "expectedVersion": v, "mrp": "120.00"}}, token=wh)) == "FORBIDDEN"
    assert code_of(await api.call(UPSERT_PRODUCT, {"i": {**cur, "expectedVersion": v, "hsnCode": "3003"}}, token=wh)) == "FORBIDDEN"
    low = await api.call(UPSERT_PRODUCT, {"i": {**cur, "expectedVersion": v, "mrp": "70.00"}}, token=admin)
    assert code_of(low) == "VALIDATION_FAILED" and low["errors"][0]["extensions"]["fields"][0]["code"] == "BELOW_TRADE_PRICE"
    assert (await api.call(UPSERT_PRODUCT, {"i": {**cur, "expectedVersion": v, "mrp": "120.00"}}, token=admin))["data"]["upsertProduct"]["mrp"] == "120.00"
    v += 1
    dis = (await api.call(UPSERT_PRODUCT, {"i": {**cur, "expectedVersion": v, "mrp": "120.00", "status": "DISCONTINUED"}}, token=admin))["data"]["upsertProduct"]
    assert dis["status"] == "DISCONTINUED"
    audit = [a["action"] for a in await query_all(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == uuid.UUID(prod["id"])).order_by(T.audit_logs.c.created_at))]
    assert audit[0] == "product.create" and audit.count("product.update") >= 3 and "product.price_set" in audit


# -------------------------------------------------------------------------------------------------------------------- prices
async def test_trade_prices_are_effective_dated_and_never_edited(api, db, world, ref):
    admin, sup, wh, shop = (await api.token(world.users["admin_a"]), await api.token(world.users["super"]), await api.token(world.users["wh1"]), await api.token(world.users["shop"]))
    prod = await make_product(db, ref, mrp="100.00", price=None)
    pid = str(prod["id"])
    k, e1 = key(), iso_now()
    first = (await api.call(SET_PRICE, {"p": pid, "t": "80.00", "e": e1, "k": k}, token=admin))["data"]["setProductPrice"]
    assert first["tradePrice"] == "80.00" and first["effectiveTo"] is None and first["createdBy"] == str(world.users["admin_a"]["id"]) and first["product"]["id"] == pid
    replay = await api.call(SET_PRICE, {"p": pid, "t": "80.00", "e": e1, "k": k}, token=admin)
    assert replay["data"]["setProductPrice"]["id"] == first["id"] and replay["extensions"]["idempotentReplay"] is True
    assert code_of(await api.call(SET_PRICE, {"p": pid, "t": "81.00", "e": e1, "k": k}, token=admin)) == "IDEMPOTENCY_KEY_REUSED"
    assert len(await query_all(db, select(T.product_prices).where(T.product_prices.c.product_id == prod["id"]))) == 1  # the replay wrote nothing
    second = (await api.call(SET_PRICE, {"p": pid, "t": "85.50", "e": iso_now(), "k": key()}, token=sup))["data"]["setProductPrice"]
    rows = await query_all(db, select(T.product_prices).where(T.product_prices.c.product_id == prod["id"]).order_by(T.product_prices.c.effective_from))
    assert len(rows) == 2 and rows[0]["trade_price"] == Decimal("80.00") and rows[0]["effective_to"] == rows[1]["effective_from"] and rows[1]["effective_to"] is None
    assert str(rows[1]["id"]) == second["id"]
    future = (await api.call(SET_PRICE, {"p": pid, "t": "90.00", "e": iso_now(timedelta(days=10)), "k": key()}, token=admin))["data"]["setProductPrice"]
    rows = await query_all(db, select(T.product_prices).where(T.product_prices.c.product_id == prod["id"]).order_by(T.product_prices.c.effective_from))
    assert [r["trade_price"] for r in rows] == [Decimal("80.00"), Decimal("85.50"), Decimal("90.00")] and rows[1]["effective_to"] == rows[2]["effective_from"]
    assert future["effectiveFrom"] > second["effectiveFrom"]
    # a price that starts before an existing future price would overlap it
    assert code_of(await api.call(SET_PRICE, {"p": pid, "t": "88.00", "e": iso_now(timedelta(days=5)), "k": key()}, token=admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(SET_PRICE, {"p": pid, "t": "88.00", "e": iso_now(), "k": key()}, token=admin)) == "VALIDATION_FAILED"
    for t, e in (("100.01", iso_now()), ("0.00", iso_now()), ("-1.00", iso_now()), ("1.005", iso_now()), ("80.00", iso_now(timedelta(days=-2))), ("80.00", iso_now(timedelta(days=400))),
                 ("80.00", "2030-01-01T00:00:00")):
        r = await api.call(SET_PRICE, {"p": pid, "t": t, "e": e, "k": key()}, token=admin)
        assert code_of(r) == "VALIDATION_FAILED", (t, e, r)
    assert code_of(await api.call(SET_PRICE, {"p": str(uuid.uuid4()), "t": "1.00", "e": iso_now(), "k": key()}, token=admin)) == "NOT_FOUND"
    assert code_of(await api.call(SET_PRICE, {"p": pid, "t": "80.00", "e": iso_now(), "k": key()}, token=wh)) == "FORBIDDEN"  # AZ: no price for warehouse staff
    assert code_of(await api.call(SET_PRICE, {"p": pid, "t": "80.00", "e": iso_now(), "k": key()}, token=shop)) == "FORBIDDEN"
    audit = await query_all(db, select(T.audit_logs).where(T.audit_logs.c.entity_id == prod["id"], T.audit_logs.c.action == "product.price_set").order_by(T.audit_logs.c.created_at))
    assert len(audit) == 3 and audit[1]["before_data"]["tradePrice"] == "80.00" and audit[1]["after_data"]["tradePrice"] == "85.50"
    r = await api.client.post("/graphql", json={"query": f'mutation{{ setProductPrice(productId:"{pid}", tradePrice: 80.5, effectiveFrom:"{iso_now()}", idempotencyKey:"float-key-0001"){{ id }} }}'},
                              headers={"Authorization": f"Bearer {admin}"})
    assert r.json()["errors"]  # money is never a float


# ----------------------------------------------------------------------------------------------------------------- browsing
async def test_staff_browse_filters_search_and_pagination(api, db, world, ref):
    admin = await api.token(world.users["admin_a"])
    tag = uid()
    made = [await make_product(db, ref, status=s, name=f"Zeta{tag} {i}", created_by=world.users["super"]["id"]) for i, s in enumerate(("ACTIVE", "ACTIVE", "DRAFT", "DISCONTINUED"))]
    r = await api.call(PRODUCTS, {"f": {"search": f"zeta{tag}"}, "n": 10}, token=admin)
    assert r["data"]["products"]["totalCount"] == 4 and {n["status"] for n in r["data"]["products"]["nodes"]} == {"ACTIVE", "DRAFT", "DISCONTINUED"}
    only = await api.call(PRODUCTS, {"f": {"search": f"zeta{tag}", "statuses": ["DRAFT"]}, "n": 10}, token=admin)
    assert [n["id"] for n in only["data"]["products"]["nodes"]] == [str(made[2]["id"])]
    page1 = (await api.call(PRODUCTS, {"f": {"search": f"zeta{tag}"}, "n": 3}, token=admin))["data"]["products"]
    page2 = (await api.call(PRODUCTS, {"f": {"search": f"zeta{tag}"}, "n": 3, "a": page1["pageInfo"]["endCursor"]}, token=admin))["data"]["products"]
    assert page1["pageInfo"]["hasNextPage"] is True and len(page2["nodes"]) == 1 and not page2["pageInfo"]["hasNextPage"]
    assert {n["id"] for n in page1["nodes"]} | {n["id"] for n in page2["nodes"]} == {str(m["id"]) for m in made}
    # a wildcard typed by the user is literal text, not a pattern
    wild = await api.call(PRODUCTS, {"f": {"search": "%"}, "n": 5}, token=admin)
    assert wild["data"]["products"]["totalCount"] == 0
    by_cat = await api.call(PRODUCTS, {"f": {"categoryId": str(ref["category"]), "manufacturerId": str(ref["manufacturer"])}, "n": 100}, token=admin)
    assert str(made[0]["id"]) in {n["id"] for n in by_cat["data"]["products"]["nodes"]}
    assert code_of(await api.call(PRODUCTS, {"f": {"search": "x" * 101}, "n": 5}, token=admin)) == "VALIDATION_FAILED"
    assert code_of(await api.call(PRODUCTS, {"f": None, "n": 101}, token=admin)) == "PAGE_SIZE_EXCEEDED"
    assert code_of(await api.call(PRODUCTS, {"f": None, "n": 5}, token=await api.token(world.users["rider1"]))) == "FORBIDDEN"
    assert code_of(await api.call(PRODUCTS, {"f": None, "n": 5})) == "UNAUTHENTICATED"
    assert (await api.call(PRODUCTS, {"f": {"search": f"zeta{tag}"}, "n": 10}, token=await api.token(world.users["wh3"])))["data"]["products"]["totalCount"] == 4  # the master is global


async def test_chemist_sees_active_products_only_and_only_when_allowed_to_trade(api, db, world, ref):
    tag = uid()
    act = await make_product(db, ref, name=f"Visible{tag}", created_by=world.users["super"]["id"])
    await make_product(db, ref, status="DRAFT", name=f"Hidden{tag}", created_by=world.users["super"]["id"])
    ok = await make_shop(db, kyc="VERIFIED", name="cb-ok", home_warehouse=world.w1)
    seen = (await api.call(PRODUCTS, {"f": {"search": tag}, "n": 10}, token=await api.token(ok["user"])))["data"]["products"]
    assert [n["id"] for n in seen["nodes"]] == [str(act["id"])]
    assert (await api.call(PRODUCTS, {"f": {"search": tag, "statuses": ["DRAFT"]}, "n": 10}, token=await api.token(ok["user"])))["data"]["products"]["totalCount"] == 1  # status filter is ignored for chemists
    draft = await make_shop(db, name="cb-draft")
    assert code_of(await api.call(PRODUCTS, {"f": None, "n": 5}, token=await api.token(draft["user"]))) == "KYC_NOT_VERIFIED"  # AZ-02
    assert code_of(await api.call(REFERENCE, token=await api.token(draft["user"]))) == "KYC_NOT_VERIFIED"
    held = await make_shop(db, kyc="VERIFIED", name="cb-hold", home_warehouse=world.w1, trade_hold=True)
    assert code_of(await api.call(PRODUCTS, {"f": None, "n": 5}, token=await api.token(held["user"]))) == "TRADE_HOLD"
    ref_view = (await api.call(REFERENCE, token=await api.token(ok["user"])))["data"]["categoriesAndManufacturers"]
    assert all(c["status"] == "ACTIVE" for c in ref_view["categories"]) and all(m["status"] == "ACTIVE" for m in ref_view["manufacturers"])


# --------------------------------------------------------------------------------------------------------------- favourites
async def test_favourites_belong_to_the_chemist_and_reflect_availability(api, db, world, ref):
    shop, other = await make_shop(db, kyc="VERIFIED", name="fv", home_warehouse=world.w1), await make_shop(db, kyc="VERIFIED", name="fv2", home_warehouse=world.w1)
    token, other_token = await api.token(shop["user"]), await api.token(other["user"])
    a = await make_product(db, ref, created_by=world.users["super"]["id"])
    b = await make_product(db, ref, created_by=world.users["super"]["id"])
    draft = await make_product(db, ref, status="DRAFT", created_by=world.users["super"]["id"])
    assert (await api.call(FAVOURITE, {"p": str(a["id"]), "f": True}, token=token))["data"]["setFavouriteProduct"] is True
    assert (await api.call(FAVOURITE, {"p": str(a["id"]), "f": True}, token=token))["data"]["setFavouriteProduct"] is True  # repeating is harmless
    await api.call(FAVOURITE, {"p": str(b["id"]), "f": True}, token=token)
    assert code_of(await api.call(FAVOURITE, {"p": str(draft["id"]), "f": True}, token=token)) == "NOT_FOUND"
    assert code_of(await api.call(FAVOURITE, {"p": str(uuid.uuid4()), "f": True}, token=token)) == "NOT_FOUND"
    assert {n["id"] for n in (await api.call(FAVOURITES, {"f": None}, token=token))["data"]["favouriteMedicines"]["nodes"]} == {str(a["id"]), str(b["id"])}
    assert (await api.call(FAVOURITES, {"f": None}, token=other_token))["data"]["favouriteMedicines"]["totalCount"] == 0
    assert (await api.call(FAVOURITE, {"p": str(a["id"]), "f": False}, token=token))["data"]["setFavouriteProduct"] is False
    await api.call(FAVOURITE, {"p": str(a["id"]), "f": False}, token=token)
    async with db.transaction() as c:
        await c.execute(update(T.products).where(T.products.c.id == b["id"]).values(status="DISCONTINUED"))
    assert (await api.call(FAVOURITES, {"f": None}, token=token))["data"]["favouriteMedicines"]["totalCount"] == 0  # discontinued items drop out of the list
    unv = await make_shop(db, name="fv-draft")
    assert code_of(await api.call(FAVOURITE, {"p": str(a["id"]), "f": True}, token=await api.token(unv["user"]))) == "KYC_NOT_VERIFIED"
    assert code_of(await api.call(FAVOURITE, {"p": str(a["id"]), "f": True}, token=await api.token(world.users["admin_a"]))) == "FORBIDDEN"


# ------------------------------------------------------------------------------------------------------------ public catalogue
async def test_public_catalogue_exposes_no_price_and_only_active_products(api, db, world, ref):
    tag = uid()
    act = await make_product(db, ref, name=f"Pub{tag} Active", created_by=world.users["super"]["id"])
    await make_product(db, ref, status="DRAFT", name=f"Pub{tag} Draft", created_by=world.users["super"]["id"])
    await make_product(db, ref, status="DISCONTINUED", name=f"Pub{tag} Old", created_by=world.users["super"]["id"])
    r = await api.call(PUBLIC, {"s": f"pub{tag}", "n": 10})  # no token at all
    nodes = r["data"]["publicCatalogue"]["nodes"]
    assert [n["id"] for n in nodes] == [str(act["id"])]
    assert nodes[0]["manufacturerName"] and nodes[0]["categoryName"] and nodes[0]["brandName"] and set(nodes[0]) == {"id", "name", "genericName", "manufacturerName", "brandName", "categoryName", "packLabel"}
    for forbidden in ("mrp", "tradePrice", "sku", "status"):  # the public type simply has no such field
        assert (await api.call("query{ publicCatalogue{ nodes{ " + forbidden + " } } }"))["errors"]
    assert code_of(await api.call(PUBLIC, {"s": "x" * 101, "n": 5})) == "VALIDATION_FAILED"
    assert code_of(await api.call(PUBLIC, {"s": None, "n": 101})) == "PAGE_SIZE_EXCEEDED"
    async with db.transaction() as c:
        await c.execute(update(T.categories).where(T.categories.c.id == ref["category"]).values(status="INACTIVE"))
    try:
        assert (await api.call(PUBLIC, {"s": f"pub{tag}", "n": 10}))["data"]["publicCatalogue"]["nodes"] == []  # inactive category hides its products
    finally:
        async with db.transaction() as c:
            await c.execute(update(T.categories).where(T.categories.c.id == ref["category"]).values(status="ACTIVE"))
    paged = await api.call(PUBLIC, {"s": f"pub{tag}", "n": 1})
    assert paged["data"]["publicCatalogue"]["pageInfo"]["hasNextPage"] is False
