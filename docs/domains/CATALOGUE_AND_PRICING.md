# Catalogue and Pricing Domain

## Catalogue identity

A product/SKU represents a sellable medicine identity. Keep batch attributes out of the product master.

Suggested catalogue attributes:
- Generic/product name and brand.
- Manufacturer.
- Composition and strength.
- Dosage form and category.
- Pack size and unit of measure.
- HSN and configurable tax classification.
- Regulatory flags and prescription/schedule metadata where applicable.
- Active/inactive state and admin-controlled display priority.

## Search and discovery

Chemists should be able to search by product/brand, manufacturer, composition and category. Search results should show only approved catalogue data and customer-visible commercial terms.

## Pricing layers

Separate:
1. Catalogue reference data.
2. Supplier purchase offer / quote.
3. Warehouse landed or purchase cost.
4. Chemist-specific trade price and discount.
5. Promotional scheme and free quantity.
6. Tax configuration.

Do not leak purchase costs or margin through API fields, logs, exports or client caches.

## Price snapshots

At order submission, persist the applied unit price, discounts, scheme result, tax basis and rounding result as an order-line snapshot. Invoice generation must use the approved snapshot policy, not silently recalculate old orders using today's price.

## Governance

- Price changes require an authorized actor and audit event.
- Effective dates and approval status should be explicit.
- Admin display priority controls merchandising order, not product eligibility.
- Inactive, recalled or blocked products must not be orderable.
- Tax rates and drug classifications must be configured from verified sources, not hard-coded assumptions.
