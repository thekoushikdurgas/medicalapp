"""Schema spec part B: catalogue, inventory, procurement, orders."""
from ddl_dsl import T, enum, module

# ---------------------------------------------------------------------------------------------- catalogue (masters)
module("catalogue")
enum("product_status", "DRAFT ACTIVE DISCONTINUED")
enum("drug_schedule", "NONE H H1 X")
enum("supplier_status", "ACTIVE INACTIVE BLOCKED")
enum("scheme_type", "PERCENT_DISCOUNT BONUS_QUANTITY")
enum("scheme_status", "DRAFT ACTIVE ENDED")
T("suppliers", "mut", "Internal supplier records. There is no supplier login in V1 (FR-PRC-01).", [
    "code:text! u", "name:text!", "gstin:text", "pan:text", "drug_licence_no:text", "contact_name:text pii", "phone:text pii", "email:text pii",
    "address_line1:text", "city:text", "state_code:text", "payment_terms_days:int!=0 >=0", "status:text!='ACTIVE' @supplier_status",
], fr="FR-PRC-01", checks=["gstin_fmt|gstin IS NULL OR gstin ~ '^[0-9]{2}[A-Z0-9]{13}$'"], gql="Supplier")
T("manufacturers", "mut", "Product manufacturers / marketing companies.", [
    "name:text!", "status:text!='ACTIVE' @active_status",
], fr="FR-ORD-01", uniques=["lower(name)"], gql="Manufacturer")
T("brands", "mut", "Brands under a manufacturer (public brand information, FR-PUB-02).", [
    "manufacturer_id:uuid! ->manufacturers", "name:text!", "status:text!='ACTIVE' @active_status",
], fr="FR-ORD-01,FR-PUB-02", uniques=["manufacturer_id, lower(name)"], gql="Brand")
T("categories", "mut", "Product category tree.", [
    "parent_id:uuid ->categories", "name:text!", "slug:text! u", "sort_order:int!=0", "status:text!='ACTIVE' @active_status",
], fr="FR-ORD-01", gql="Category")
T("products", "mut", "Product master (FR-ORD-01). No clinical advice content is stored (DEC on PUB-KC).", [
    "sku:text! u", "name:text!", "generic_name:text", "manufacturer_id:uuid! ->manufacturers", "brand_id:uuid ->brands", "category_id:uuid! ->categories",
    "hsn_code:text!", "tax_rate_id:uuid! ->tax_rates", "pack_label:text #e.g. strip of 10", "units_per_pack:int!=1 >0", "mrp:money! >0",
    "min_dispatch_shelf_life_days:int!=0 >=0 #FR-INV-03: minimum remaining shelf life a batch needs to be allocated",
    "drug_schedule:text!='NONE' @drug_schedule", "requires_cold_chain:bool!=false", "barcode:text u", "image_storage_key:text", "description:text",
    "status:text!='DRAFT' @product_status",
], fr="FR-ORD-01,FR-ORD-02", checks=["hsn_fmt|hsn_code ~ '^[0-9]{4,8}$'"], indexes=["category_id, status", "manufacturer_id", "lower(name)"],
  alias="products", gql="Product")
T("product_prices", "mut", "Effective-dated trade price (price to retailer). Price is global in V1 (assumption A5). Never edited in place: close the old row, open a new one.", [
    "product_id:uuid! ->products", "trade_price:money! >0", "effective_from:ts!", "effective_to:ts", "created_by:uuid! ->users",
], fr="FR-ORD-01,FR-ORD-04", checks=["window|effective_to IS NULL OR effective_to > effective_from"],
  raw=["ALTER TABLE product_prices ADD CONSTRAINT ex_product_prices_no_overlap EXCLUDE USING gist "
       "(product_id WITH =, tstzrange(effective_from, coalesce(effective_to, 'infinity'::timestamptz)) WITH &&);"],
  alias="product_prices", gql="ProductPrice")
T("trade_schemes", "mut", "Offers: percent discount or bonus quantity, no stacking (OQ-07 default).", [
    "code:text! u", "name:text!", "scheme_type:text! @scheme_type", "product_id:uuid! ->products", "min_qty:int! >0 #buy quantity that triggers the scheme",
    "discount_pct:pct", "bonus_qty:int >0", "warehouse_id:uuid ->warehouses", "valid_from:ts!", "valid_to:ts", "status:text!='DRAFT' @scheme_status",
    "created_by:uuid! ->users",
], fr="FR-ORD-10", checks=["shape|(scheme_type='PERCENT_DISCOUNT' AND discount_pct > 0 AND discount_pct <= 100 AND bonus_qty IS NULL) OR "
                          "(scheme_type='BONUS_QUANTITY' AND bonus_qty > 0 AND discount_pct IS NULL)",
                          "window|valid_to IS NULL OR valid_to > valid_from"],
  indexes=["product_id, status, valid_from"], alias="product_schemes", gql="TradeScheme")
T("favourite_products", "link", "Chemist favourites for reorder (FR-ORD-09).", [
    "shop_id:uuid! ->>shops", "product_id:uuid! ->>products",
], fr="FR-ORD-09", pk=("shop_id", "product_id"), scope="shop")

# ---------------------------------------------------------------------------------------------- inventory
module("inventory")
enum("movement_type", "OPENING_BALANCE RECEIPT RESERVE RELEASE_RESERVATION DISPATCH RETURN_RESTOCK ADJUSTMENT_IN ADJUSTMENT_OUT "
                      "TRANSFER_OUT TRANSFER_IN QUARANTINE RELEASE_QUARANTINE WRITE_OFF")
enum("adj_reason", "DAMAGE EXPIRY THEFT COUNT_CORRECTION FOUND OTHER")
enum("adj_status", "PENDING_APPROVAL APPROVED REJECTED POSTED")
enum("quarantine_reason", "EXPIRY DAMAGE RECALL INSPECTION RETURN_INSPECTION")
enum("quarantine_status", "ACTIVE RELEASED DISPOSED")
enum("quarantine_outcome", "RELEASE DESTROY RETURN_TO_SUPPLIER")
enum("transfer_status", "DRAFT DISPATCHED RECEIVED RECEIVED_WITH_DISCREPANCY CANCELLED")
enum("audit_type", "CYCLE_COUNT FULL")
enum("audit_status", "OPEN COUNTING SUBMITTED APPROVED CLOSED CANCELLED")
T("stock_batches", "mut", "A manufacturer batch of a product (FEFO unit). Batch identity is product + batch number.", [
    "product_id:uuid! ->products", "batch_no:text!", "manufactured_on:date", "expiry_date:date!", "mrp:money >0", "supplier_id:uuid ->suppliers",
    "first_received_on:date!=current_date #FEFO tie-break after expiry",
], fr="FR-PRC-03,FR-INV-02,FR-INV-03", uniques=["product_id, batch_no"], indexes=["product_id, expiry_date, first_received_on, id", "expiry_date"],
  checks=["dates|manufactured_on IS NULL OR expiry_date > manufactured_on"], alias="batches,stock_batches", gql="StockBatch")
T("stock_balances", "mut", "Current quantities per warehouse and batch, maintained in the same transaction as the movement. Row lock target for allocation.", [
    "warehouse_id:uuid! ->warehouses", "batch_id:uuid! ->stock_batches", "product_id:uuid! ->products", "qty_on_hand:int!=0 >=0",
    "qty_reserved:int!=0 >=0", "qty_quarantined:int!=0 >=0",
], fr="FR-INV-02,FR-INV-03,FR-INV-04", pk=("warehouse_id", "batch_id"), checks=["commitment|qty_reserved + qty_quarantined <= qty_on_hand"],
  indexes=["warehouse_id, product_id", "batch_id"], scope="warehouse", alias="warehouse_inventory", gql="StockBalance")
T("stock_movements", "imm", "Append-only stock ledger (ADR-0110). Every quantity change is a row; corrections are new rows.", [
    "warehouse_id:uuid! ->warehouses", "batch_id:uuid! ->stock_batches", "product_id:uuid! ->products", "movement_type:text! @movement_type",
    "qty_delta:int!=0 #change to on-hand", "reserved_delta:int!=0", "quarantine_delta:int!=0", "on_hand_after:int! >=0", "reserved_after:int! >=0",
    "quarantined_after:int! >=0", "reference_type:text", "reference_id:uuid", "reason_code:text", "actor_user_id:uuid ->users", "correlation_id:uuid",
], fr="FR-INV-02,FR-INV-05", checks=["nonzero|qty_delta <> 0 OR reserved_delta <> 0 OR quarantine_delta <> 0"],
  indexes=["warehouse_id, batch_id, created_at", "reference_type, reference_id", "product_id, created_at"], scope="warehouse",
  alias="batch_stock_movements,stock_movements", gql="StockMovement")
T("stock_adjustments", "mut", "Manual stock changes with a reason code and approval (FR-INV-05).", [
    "adjustment_number:text! u", "warehouse_id:uuid! ->warehouses", "batch_id:uuid! ->stock_batches", "product_id:uuid! ->products",
    "direction:text! @adj_direction", "quantity:int! >0", "reason_code:text! @adj_reason", "note:text", "status:text!='PENDING_APPROVAL' @adj_status",
    "requested_by:uuid! ->users", "approved_by:uuid ->users", "approved_at:ts", "posted_movement_id:uuid ->stock_movements",
], fr="FR-INV-05", checks=["approver|approved_by IS NULL OR approved_by <> requested_by"], indexes=["warehouse_id, status"], scope="warehouse",
  alias="stock_adjustments", gql="StockAdjustment")
enum("adj_direction", "INCREASE DECREASE")
T("quarantine_holds", "mut", "Stock held out of sale (expiry, damage, recall, return inspection). Reduces available quantity via qty_quarantined.", [
    "warehouse_id:uuid! ->warehouses", "batch_id:uuid! ->stock_batches", "quantity:int! >0", "reason:text! @quarantine_reason", "status:text!='ACTIVE' @quarantine_status",
    "outcome:text @quarantine_outcome", "placed_by:uuid ->users", "closed_by:uuid ->users", "closed_at:ts", "note:text",
], fr="FR-INV-06,FR-RET-03", indexes=["warehouse_id, status"], scope="warehouse", gql="QuarantineHold")
T("stock_transfers", "mut", "Inter-warehouse transfer header (FR-INV-07).", [
    "transfer_number:text! u", "from_warehouse_id:uuid! ->warehouses", "to_warehouse_id:uuid! ->warehouses", "status:text!='DRAFT' @transfer_status",
    "created_by:uuid! ->users", "dispatched_at:ts", "received_at:ts", "received_by:uuid ->users", "note:text",
], fr="FR-INV-07", checks=["distinct|from_warehouse_id <> to_warehouse_id"], indexes=["from_warehouse_id, status", "to_warehouse_id, status"],
  scope="warehouse", alias="warehouse_transfers,stock_transfers", gql="StockTransfer", children=[("items", "stock_transfer_items", "transfer_id")])
T("stock_transfer_items", "mut", "Transfer lines per batch with dispatched and received quantities.", [
    "transfer_id:uuid! ->>stock_transfers", "batch_id:uuid! ->stock_batches", "product_id:uuid! ->products", "dispatched_qty:int! >0",
    "received_qty:int >=0", "discrepancy_reason:text",
], fr="FR-INV-07,FR-RET-05", uniques=["transfer_id, batch_id"], scope="warehouse", gql="StockTransferItem")
T("stock_audits", "mut", "Physical audit / cycle count session (FR-INV-08).", [
    "audit_number:text! u", "warehouse_id:uuid! ->warehouses", "audit_type:text! @audit_type", "zone_id:uuid ->warehouse_zones", "status:text!='OPEN' @audit_status",
    "started_by:uuid! ->users", "submitted_at:ts", "approved_by:uuid ->users", "approved_at:ts",
], fr="FR-INV-08", checks=["approver|approved_by IS NULL OR approved_by <> started_by"], indexes=["warehouse_id, status"], scope="warehouse", gql="StockAudit")
T("stock_audit_lines", "mut", "Expected (snapshot) and counted quantity per batch.", [
    "audit_id:uuid! ->>stock_audits", "batch_id:uuid! ->stock_batches", "product_id:uuid! ->products", "expected_qty:int! >=0", "counted_qty:int >=0",
    "adjustment_id:uuid ->stock_adjustments",
], fr="FR-INV-08", uniques=["audit_id, batch_id"], scope="warehouse", gql="StockAuditLine")
T("reorder_floors", "mut", "Low-stock floor per warehouse and product (FR-INV-09).", [
    "warehouse_id:uuid! ->warehouses", "product_id:uuid! ->products", "floor_qty:int! >=0", "target_qty:int >=0",
], fr="FR-INV-09", uniques=["warehouse_id, product_id"], checks=["target|target_qty IS NULL OR target_qty >= floor_qty"], scope="warehouse", gql="ReorderFloor")

# ---------------------------------------------------------------------------------------------- procurement
module("procurement")
enum("po_status", "DRAFT PENDING_APPROVAL APPROVED PARTIALLY_RECEIVED RECEIVED CANCELLED CLOSED")
enum("grn_status", "DRAFT POSTED CANCELLED")
enum("discrepancy_type", "SHORT EXCESS DAMAGED WRONG_ITEM NEAR_EXPIRY")
enum("discrepancy_status", "OPEN RESOLVED")
T("purchase_orders", "mut", "Purchase order (FR-PRC-02). Approver must differ from creator (AZ-10).", [
    "po_number:text! u", "supplier_id:uuid! ->suppliers", "warehouse_id:uuid! ->warehouses", "status:text!='DRAFT' @po_status", "order_date:date!=current_date",
    "expected_date:date", "currency:cur!='INR'", "subtotal:money!=0 >=0", "tax_total:money!=0 >=0", "grand_total:money!=0 >=0", "notes:text",
    "created_by:uuid! ->users", "approved_by:uuid ->users", "approved_at:ts",
], fr="FR-PRC-02", checks=["approver|approved_by IS NULL OR approved_by <> created_by", "total|grand_total = subtotal + tax_total"],
  indexes=["warehouse_id, status", "supplier_id, status"], scope="warehouse", gql="PurchaseOrder", children=[("items", "purchase_order_items", "purchase_order_id")])
T("purchase_order_items", "mut", "Ordered products and unit cost.", [
    "purchase_order_id:uuid! ->>purchase_orders", "product_id:uuid! ->products", "ordered_qty:int! >0", "received_qty:int!=0 >=0",
    "unit_cost:money! >=0", "tax_rate_id:uuid! ->tax_rates", "line_total:money! >=0",
], fr="FR-PRC-02", uniques=["purchase_order_id, product_id"], scope="warehouse", gql="PurchaseOrderItem")
T("goods_receipts", "mut", "Goods receipt (GRN). Posting creates batches, movements and a payable reference. Same supplier invoice cannot be posted twice.", [
    "grn_number:text! u", "purchase_order_id:uuid ->purchase_orders", "supplier_id:uuid! ->suppliers", "warehouse_id:uuid! ->warehouses",
    "supplier_invoice_no:text", "supplier_invoice_date:date", "status:text!='DRAFT' @grn_status", "received_by:uuid! ->users", "posted_at:ts",
    "import_job_id:uuid ->import_jobs",
], fr="FR-PRC-03,FR-PRC-04", uniques=["supplier_id, supplier_invoice_no where supplier_invoice_no IS NOT NULL AND status <> 'CANCELLED'"],
  indexes=["warehouse_id, status"], scope="warehouse", alias="goods_receipts,grn_receipts,supplier_invoices", gql="GoodsReceipt",
  children=[("items", "goods_receipt_items", "goods_receipt_id")])
T("goods_receipt_items", "mut", "Received lines per batch; accepted + rejected must equal received.", [
    "goods_receipt_id:uuid! ->>goods_receipts", "po_item_id:uuid ->purchase_order_items", "product_id:uuid! ->products", "batch_id:uuid! ->stock_batches",
    "received_qty:int! >0", "accepted_qty:int! >=0", "rejected_qty:int! >=0", "unit_cost:money >=0", "note:text",
], fr="FR-PRC-03,FR-PRC-05", checks=["split|accepted_qty + rejected_qty = received_qty"], uniques=["goods_receipt_id, batch_id"], scope="warehouse",
  alias="goods_receipt_items,supplier_invoice_items", gql="GoodsReceiptItem")
T("receipt_discrepancies", "mut", "Recorded differences between ordered, invoiced and received goods (FR-PRC-05).", [
    "goods_receipt_id:uuid! ->goods_receipts", "goods_receipt_item_id:uuid ->goods_receipt_items", "discrepancy_type:text! @discrepancy_type", "quantity:int! >0",
    "note:text", "status:text!='OPEN' @discrepancy_status", "resolved_by:uuid ->users", "resolved_at:ts", "resolution_note:text",
], fr="FR-PRC-05", indexes=["status, created_at"], scope="warehouse", gql="ReceiptDiscrepancy")

# ---------------------------------------------------------------------------------------------- orders
module("orders")
enum("cart_status", "OPEN CHECKED_OUT ABANDONED")
enum("quote_status", "ACTIVE EXPIRED CONSUMED")
enum("order_status", "PLACED CONFIRMED PICKING PACKED DISPATCHED DELIVERED PARTIALLY_DELIVERED FAILED_DELIVERY CANCELLED ON_HOLD")
enum("payment_mode", "CREDIT PREPAID PAY_ON_DELIVERY")
enum("order_item_status", "OPEN ALLOCATED SHORT CANCELLED")
enum("exception_type", "SHORT_STOCK CREDIT_HOLD ADDRESS_ISSUE PRICE_REVIEW OTHER")
enum("exception_status", "OPEN RESOLVED")
enum("reservation_status", "ACTIVE CONSUMED RELEASED EXPIRED")
enum("picklist_status", "OPEN IN_PROGRESS VERIFIED PACKED CANCELLED")
enum("pick_line_status", "PENDING PICKED SHORT VERIFIED")
T("carts", "mut", "Working basket of a shop. Holds no prices; prices come from the server quote (FR-ORD-03).", [
    "shop_id:uuid! ->shops", "created_by:uuid! ->users", "status:text!='OPEN' @cart_status",
], fr="FR-ORD-03", uniques=["shop_id where status='OPEN'"], scope="shop", gql="Cart", children=[("items", "cart_items", "cart_id")])
T("cart_items", "mut", "Product and quantity in a cart.", [
    "cart_id:uuid! ->>carts", "product_id:uuid! ->products", "quantity:int! >0",
], fr="FR-ORD-03", uniques=["cart_id, product_id"], scope="shop", gql="CartItem")
T("quotes", "mut", "Server-side price and credit quote, valid for a short time (FR-ORD-04). Client prices are never trusted (AZ-17).", [
    "shop_id:uuid! ->shops", "cart_id:uuid ->carts", "warehouse_id:uuid! ->warehouses", "currency:cur!='INR'", "subtotal:money! >=0", "discount_total:money! >=0",
    "tax_total:money! >=0", "round_off:money!=0", "grand_total:money! >=0", "available_credit:money", "credit_ok:bool!", "status:text!='ACTIVE' @quote_status",
    "expires_at:ts!", "pricing_snapshot:json", "created_by:uuid! ->users",
], fr="FR-ORD-04", checks=["total|grand_total = subtotal - discount_total + tax_total + round_off"], indexes=["shop_id, status, expires_at"], scope="shop", gql="Quote",
  children=[("lines", "quote_lines", "quote_id")])
T("quote_lines", "imm", "Priced lines of a quote.", [
    "quote_id:uuid! ->quotes", "product_id:uuid! ->products", "quantity:int! >0", "bonus_qty:int!=0 >=0", "unit_price:money! >=0", "scheme_id:uuid ->trade_schemes",
    "discount_amount:money!=0 >=0", "taxable_value:money! >=0", "tax_rate:rate! >=0", "tax_amount:money! >=0", "line_total:money! >=0",
], fr="FR-ORD-04", checks=["taxable|taxable_value = quantity * unit_price - discount_amount", "total|line_total = taxable_value + tax_amount"],
  uniques=["quote_id, product_id"], scope="shop", gql="QuoteLine")
T("orders", "mut", "Chemist order. Placement is idempotent per shop and placement key; totals are server computed (FR-ORD-05).", [
    "order_number:text! u", "shop_id:uuid! ->shops", "placed_by:uuid! ->users", "on_behalf:bool!=false", "on_behalf_reason:text", "warehouse_id:uuid! ->warehouses",
    "quote_id:uuid ->quotes", "status:text!='PLACED' @order_status", "payment_mode:text! @payment_mode", "currency:cur!='INR'", "subtotal:money! >=0",
    "discount_total:money!=0 >=0", "tax_total:money! >=0", "round_off:money!=0", "grand_total:money! >=0", "delivery_address_id:uuid! ->shop_addresses",
    "delivery_address_snapshot:json!", "placement_key:text!", "credit_check:json", "placed_at:ts!=now()", "confirmed_at:ts", "cancelled_at:ts", "cancel_reason:text",
    "notes:text",
], fr="FR-ORD-05,FR-ORD-06,FR-ORD-07", uniques=["shop_id, placement_key"],
  checks=["total|grand_total = subtotal - discount_total + tax_total + round_off", "behalf|NOT on_behalf OR on_behalf_reason IS NOT NULL",
          "cancel|status <> 'CANCELLED' OR (cancelled_at IS NOT NULL AND cancel_reason IS NOT NULL)"],
  indexes=["shop_id, placed_at desc", "warehouse_id, status, placed_at", "status"], scope="shop+warehouse", gql="Order",
  children=[("items", "order_items", "order_id"), ("statusHistory", "order_status_history", "order_id")])
T("order_items", "mut", "Order lines with quantities per stage. Price and tax are snapshotted.", [
    "order_id:uuid! ->>orders", "line_no:int! >0", "product_id:uuid! ->products", "ordered_qty:int! >0", "bonus_qty:int!=0 >=0", "allocated_qty:int!=0 >=0",
    "packed_qty:int!=0 >=0", "delivered_qty:int!=0 >=0", "unit_price:money! >=0", "scheme_id:uuid ->trade_schemes", "discount_amount:money!=0 >=0",
    "taxable_value:money! >=0", "tax_rate:rate! >=0", "tax_amount:money! >=0", "line_total:money! >=0", "status:text!='OPEN' @order_item_status",
], fr="FR-ORD-05,FR-ORD-06", uniques=["order_id, line_no"],
  checks=["taxable|taxable_value = ordered_qty * unit_price - discount_amount", "total|line_total = taxable_value + tax_amount",
          "stages|allocated_qty <= ordered_qty + bonus_qty AND packed_qty <= allocated_qty AND delivered_qty <= packed_qty"],
  indexes=["product_id"], scope="shop+warehouse", gql="OrderItem")
T("order_status_history", "imm", "Every order status change with actor and reason.", [
    "order_id:uuid! ->orders", "from_status:text @order_status", "to_status:text! @order_status", "actor_user_id:uuid ->users", "reason:text",
], fr="FR-ORD-06", indexes=["order_id, created_at"], scope="shop+warehouse", alias="order_status_history", gql="OrderStatusEvent")
T("order_exceptions", "mut", "Orders needing human attention (short stock, credit hold, address, price review) (FR-ORD-08).", [
    "order_id:uuid! ->orders", "exception_type:text! @exception_type", "status:text!='OPEN' @exception_status", "detail:text", "opened_by:uuid ->users",
    "resolved_by:uuid ->users", "resolved_at:ts", "resolution:text",
], fr="FR-ORD-08", indexes=["status, created_at", "order_id"], scope="shop+warehouse", gql="OrderException")
T("stock_reservations", "mut", "FEFO allocation: units reserved from a specific batch for an order line. Expires unless consumed (FR-INV-03, FR-INV-04).", [
    "order_item_id:uuid! ->order_items", "warehouse_id:uuid! ->warehouses", "batch_id:uuid! ->stock_batches", "product_id:uuid! ->products", "quantity:int! >0",
    "status:text!='ACTIVE' @reservation_status", "expires_at:ts", "released_reason:text",
], fr="FR-INV-03,FR-INV-04", indexes=["order_item_id", "warehouse_id, batch_id, status", "expires_at where status='ACTIVE'"], scope="warehouse",
  alias="order_allocations,batch_allocations,order_item_batches,stock_reservations", gql="StockReservation")
T("pick_lists", "mut", "Pick, verify and pack work for one order (FR-INV-10).", [
    "order_id:uuid! ->orders", "warehouse_id:uuid! ->warehouses", "status:text!='OPEN' @picklist_status", "assigned_to:uuid ->users", "started_at:ts",
    "verified_by:uuid ->users", "completed_at:ts",
], fr="FR-INV-10", uniques=["order_id where status <> 'CANCELLED'"], indexes=["warehouse_id, status"], scope="warehouse", gql="PickList",
  children=[("lines", "pick_list_lines", "pick_list_id")])
T("pick_list_lines", "mut", "Pick line per reservation with picked and verified quantities.", [
    "pick_list_id:uuid! ->>pick_lists", "reservation_id:uuid! ->stock_reservations u", "picked_qty:int!=0 >=0", "verified_qty:int!=0 >=0",
    "status:text!='PENDING' @pick_line_status", "short_reason:text",
], fr="FR-INV-10", checks=["qty|verified_qty <= picked_qty"], scope="warehouse", gql="PickListLine")
T("packages", "mut", "Cartons packed for an order.", [
    "order_id:uuid! ->orders", "package_no:int! >0", "barcode:text u", "weight_grams:int >0", "packed_by:uuid! ->users", "packed_at:ts!=now()",
], fr="FR-INV-10", uniques=["order_id, package_no"], scope="warehouse", alias="packing_cartons", gql="Package")
T("package_items", "link", "What is in each carton, by order line and batch.", [
    "package_id:uuid! ->>packages", "order_item_id:uuid! ->order_items", "batch_id:uuid! ->stock_batches", "quantity:int! >0",
], fr="FR-INV-10", pk=("package_id", "order_item_id", "batch_id"), scope="warehouse")
