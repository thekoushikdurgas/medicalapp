# Values that satisfy cross-column CHECKs and format rules for the generic "valid row" dry-run test. Executed by p2_05_dry_run.py.
import uuid
from decimal import Decimal

U = uuid.uuid4
D = Decimal

OVERRIDES = {
    "gst_registrations": {"gstin": "27AAAAA0000A1Z5", "state_code": "27"},
    "service_area_pincodes": {"pincode": "560001"},
    "users": {"email": "a@example.test"},
    "user_scope_assignments": {"scope_type": "WAREHOUSE", "warehouse_id": U},
    "number_series": {"financial_year": "2026-27"},
    "shop_addresses": {"pincode": "560001", "state_code": "KA"},
    "products": {"hsn_code": "3004"},
    "stock_movements": {"qty_delta": 1},
    "goods_receipt_items": {"received_qty": 1, "accepted_qty": 1, "rejected_qty": 0},
    "quote_lines": {"line_total": D("2.00")},
    "orders": {"grand_total": D("2.00")},
    "order_items": {"line_total": D("2.00")},
    "payment_allocations": {"allocation_type": "INVOICE", "invoice_id": U},
    "ledger_entries": {"debit": D("1.00")},
    "proof_of_delivery": {"otp_verified": True},
    "partner_enquiries": {"email": "p@example.test"},
}
# statements executed inside the (rolled back) test transaction before the row is inserted
PRE = {"roles": ["DELETE FROM role_permissions", "DELETE FROM roles"]}
