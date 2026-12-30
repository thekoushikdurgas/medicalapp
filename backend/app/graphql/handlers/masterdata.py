"""Catalogue, supplier and warehouse master-data operations (FR-ORD-01/02/09/10, FR-PUB-02, FR-PRC-01, FR-INV-01). Handlers are thin; rules live in services."""
from __future__ import annotations

from app.core.context import RequestContext
from app.db import tables as T
from app.graphql.handlers._common import one
from app.graphql.registry import field, operation
from app.services import catalogue, suppliers, warehouses


# --------------------------------------------------------------------------------------------------------------- catalogue
@operation("products")
async def products(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await catalogue.list_products(ctx, filter=filter, first=first, after=after)


@operation("categoriesAndManufacturers")
async def categories_and_manufacturers(ctx: RequestContext):
    return await catalogue.categories_and_manufacturers(ctx)


@operation("favouriteMedicines")
async def favourite_medicines(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await catalogue.list_favourites(ctx, filter=filter, first=first, after=after)


@operation("schemes")
async def schemes(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await catalogue.list_schemes(ctx, filter=filter, first=first, after=after)


@operation("publicCatalogue")
async def public_catalogue(ctx: RequestContext, search: str | None = None, first: int = 25, after: str | None = None):
    return await catalogue.public_catalogue(ctx, search=search, first=first, after=after)


@operation("upsertProduct")
async def upsert_product(ctx: RequestContext, input: dict):
    return await catalogue.upsert_product(ctx, input=input)


@operation("setProductPrice")
async def set_product_price(ctx: RequestContext, productId: str, tradePrice, effectiveFrom, idempotencyKey: str):
    return await catalogue.set_product_price(ctx, productId=productId, tradePrice=tradePrice, effectiveFrom=effectiveFrom)


@operation("upsertCategory")
async def upsert_category(ctx: RequestContext, input: dict):
    return await catalogue.upsert_category(ctx, input=input)


@operation("upsertManufacturer")
async def upsert_manufacturer(ctx: RequestContext, input: dict):
    return await catalogue.upsert_manufacturer(ctx, input=input)


@operation("setFavouriteProduct")
async def set_favourite_product(ctx: RequestContext, productId: str, favourite: bool):
    return await catalogue.set_favourite(ctx, productId=productId, favourite=favourite)


@operation("upsertScheme")
async def upsert_scheme(ctx: RequestContext, input: dict):
    return await catalogue.upsert_scheme(ctx, input=input)


# ---------------------------------------------------------------------------------------------------------------- suppliers
@operation("suppliers")
async def list_suppliers(ctx: RequestContext, filter=None, first: int = 25, after: str | None = None):
    return await suppliers.list_suppliers(ctx, filter=filter, first=first, after=after)


@operation("upsertSupplier")
async def upsert_supplier(ctx: RequestContext, input: dict):
    return await suppliers.upsert_supplier(ctx, input=input)


# --------------------------------------------------------------------------------------------------------------- warehouses
@operation("createWarehouse")
async def create_warehouse(ctx: RequestContext, input: dict, idempotencyKey: str):
    return await warehouses.create_warehouse(ctx, input=input)


@operation("updateWarehouse")
async def update_warehouse(ctx: RequestContext, id: str, input: dict):
    return await warehouses.update_warehouse(ctx, id=id, input=input)


@operation("warehousePolicies")
async def warehouse_policies(ctx: RequestContext, warehouseId: str | None = None):
    return await warehouses.list_policies(ctx, warehouseId=warehouseId)


@operation("updateWarehousePolicy")
async def update_warehouse_policy(ctx: RequestContext, warehouseId: str, input: dict):
    return await warehouses.update_policy(ctx, warehouseId=warehouseId, input=input)


# ------------------------------------------------------------------------------------------------------------ nested fields
# They load a parent that the root operation has already authorised, in a short transaction of their own.
_one = one


@field("Product", "manufacturer")
async def product_manufacturer(source: dict, ctx: RequestContext):
    return await _one(ctx, T.manufacturers, source["manufacturerId"])


@field("Product", "brand")
async def product_brand(source: dict, ctx: RequestContext):
    return await _one(ctx, T.brands, source.get("brandId"))


@field("Product", "category")
async def product_category(source: dict, ctx: RequestContext):
    return await _one(ctx, T.categories, source["categoryId"])


@field("Product", "taxRate")
async def product_tax_rate(source: dict, ctx: RequestContext):
    return await _one(ctx, T.tax_rates, source["taxRateId"])


@field("Brand", "manufacturer")
async def brand_manufacturer(source: dict, ctx: RequestContext):
    return await _one(ctx, T.manufacturers, source["manufacturerId"])


@field("Category", "parent")
async def category_parent(source: dict, ctx: RequestContext):
    return await _one(ctx, T.categories, source.get("parentId"))


@field("ProductPrice", "product")
async def price_product(source: dict, ctx: RequestContext):
    return await _one(ctx, T.products, source["productId"])


@field("TradeScheme", "product")
async def scheme_product(source: dict, ctx: RequestContext):
    return await _one(ctx, T.products, source["productId"])


@field("TradeScheme", "warehouse")
async def scheme_warehouse(source: dict, ctx: RequestContext):
    return await _one(ctx, T.warehouses, source.get("warehouseId"))


@field("WarehousePolicy", "warehouse")
async def policy_warehouse(source: dict, ctx: RequestContext):
    return await _one(ctx, T.warehouses, source["warehouseId"])


@field("Warehouse", "branch")
async def warehouse_branch(source: dict, ctx: RequestContext):
    return await _one(ctx, T.branches, source["branchId"])


@field("Warehouse", "gstRegistration")
async def warehouse_gst(source: dict, ctx: RequestContext):
    return await _one(ctx, T.gst_registrations, source["gstRegistrationId"])
