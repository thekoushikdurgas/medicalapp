"""Phase 1 / Step 3: role/permission matrix (capability level) + comparison with API-00 roles."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase0"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ARCH_DIR, REQ_DIR, read_csv, write_csv  # noqa: E402
from requirements_data import REQS  # noqa: E402

ROLES = ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "PUBLIC"]
# permission letters: R read, C create, U update, D deactivate, A approve/decide, X execute a domain action, '-' none
# scope suffix: (all) organisation-wide, (scope) caller's warehouse/branch/user scope, (own) own record/shop/trip/self
# fmt: off
CAPS = [
 # id, name, FR ids, (SA, OA, WH, DB, RS, PUB), ops
 ("CAP-01", "Sign in, OTP, session self-service", "FR-IAM-01,02,03,04,10", ("X(self)", "X(self)", "X(self)", "X(self)", "X(self)", "X"), ["loginWithCredentials", "verifyOtp", "refreshAccessToken", "activeSessions", "revokeSession"]),
 ("CAP-02", "Staff user administration", "FR-IAM-05", ("CRUD(all)", "CRU(scope; WAREHOUSE/DELIVERY only)", "-", "-", "-", "-"), ["users", "createUser"]),
 ("CAP-03", "Role and permission management", "FR-IAM-06", ("RUA(all)", "-", "-", "-", "-", "-"), ["rolesWithPermissions", "updateRolePermissions"]),
 ("CAP-04", "Warehouse/branch scope assignment", "FR-IAM-07", ("CRUD(all)", "CRU(scope)", "-", "-", "-", "-"), []),
 ("CAP-05", "Own profile, password, preferences", "FR-IAM-08", ("RU(self)", "RU(self)", "RU(self)", "RU(self)", "RU(self)", "-"), []),
 ("CAP-06", "Shop team members", "FR-IAM-09", ("-", "R(scope)", "-", "-", "CRD(own shop; owner only)", "-"), ["shopTeamMembers"]),
 ("CAP-07", "Chemist registration", "FR-ONB-01", ("-", "-", "-", "-", "-", "C"), []),
 ("CAP-08", "Onboarding data, documents, shop profile", "FR-ONB-02,03,07", ("R(all)", "R(scope)", "-", "-", "CRU(own)", "-"), []),
 ("CAP-09", "KYC review and decision", "FR-ONB-04", ("RA(all)", "RA(scope)", "-", "-", "R(own status)", "-"), ["retailers", "reviewRetailerKyc"]),
 ("CAP-10", "Rider onboarding and verification", "FR-ONB-06", ("A(all)", "A(scope)", "-", "CRU(self)", "-", "-"), []),
 ("CAP-11", "Credit application", "FR-CRD-01", ("R(all)", "R(scope)", "-", "-", "C(own; VERIFIED)", "-"), []),
 ("CAP-12", "Credit decision and limit", "FR-CRD-02", ("A(all; above threshold)", "A(scope; within threshold)", "-", "-", "-", "-"), ["updateRetailerCreditLimit"]),
 ("CAP-13", "Credit status view", "FR-CRD-03,04", ("R(all)", "R(scope)", "-", "-", "R(own)", "-"), []),
 ("CAP-14", "Supplier records", "FR-PRC-01", ("CRUD(all)", "CRUD(scope)", "R(scope)", "-", "-", "-"), ["suppliers"]),
 ("CAP-15", "Purchase orders", "FR-PRC-02", ("R(all)", "CRUA(scope; approver differs from creator)", "R(scope)", "-", "-", "-"), ["purchaseOrders"]),
 ("CAP-16", "Goods receipt, batch capture, import", "FR-PRC-03,04,05", ("R(all)", "R(scope); A(override)", "CX(scope)", "-", "-", "-"), ["createSupplierPurchase", "importSupplierPurchases", "addStockBatch"]),
 ("CAP-17", "Purchase reports", "FR-PRC-06", ("R(all)", "R(scope)", "-", "-", "-", "-"), []),
 ("CAP-18", "Warehouse and branch master and policy", "FR-INV-01", ("CRUD(all)", "RU(scope; staff assignment)", "R(scope)", "-", "-", "-"), ["warehouses", "createWarehouse", "warehousePolicies"]),
 ("CAP-19", "Stock, batches, expiry and low-stock views", "FR-INV-02,06,09,11", ("R(all)", "R(scope)", "R(scope)", "-", "-", "-"), ["warehouseInventorySummary", "batchesFefo"]),
 ("CAP-20", "FEFO allocation, picking, packing", "FR-INV-03,04,10", ("R(all)", "R(scope)", "X(scope)", "-", "-", "-"), ["allocateFefoAndPackOrder"]),
 ("CAP-21", "Stock adjustment and physical audit", "FR-INV-05,08", ("A(all)", "A(scope)", "CX(scope)", "-", "-", "-"), []),
 ("CAP-22", "Expiry quarantine actions", "FR-INV-06", ("R(all)", "R(scope)", "X(scope)", "-", "-", "-"), []),
 ("CAP-23", "Inter-warehouse transfers", "FR-INV-07; FR-RET-05", ("R(all)", "CR(scope)", "CX(scope: source and destination)", "-", "-", "-"), ["stockTransfers", "createStockTransfer", "receiveTransferReceipt"]),
 ("CAP-24", "Product, category and manufacturer master", "FR-ORD-01", ("CRUD(all)", "CRU(all products; no hard delete)", "CRU(product data; no price)", "-", "-", "-"), ["upsertProduct"]),
 ("CAP-25", "Catalogue browse with trade price", "FR-ORD-02,09; FR-ONB-05", ("R(all)", "R(all)", "R(no trade price)", "-", "R(own; VERIFIED)", "R(public subset; no price)"), ["products", "categoriesAndManufacturers", "favouriteMedicines"]),
 ("CAP-26", "Cart and checkout quote", "FR-ORD-03,04", ("-", "-", "-", "-", "CRUD(own; VERIFIED)", "-"), []),
 ("CAP-27", "Place order", "FR-ORD-05", ("-", "C(on behalf; reason)", "-", "-", "C(own; VERIFIED)", "-"), ["createOrder"]),
 ("CAP-28", "View orders and status", "FR-ORD-06", ("R(all)", "R(scope)", "R(scope)", "R(assigned stops only)", "R(own shop)", "-"), ["orders", "deliveryStatusUpdated"]),
 ("CAP-29", "Cancel or amend order", "FR-ORD-07", ("U(all)", "U(scope; reason)", "U(shortage lines; reason)", "-", "U(own; before picking)", "-"), []),
 ("CAP-30", "Order exception queue", "FR-ORD-08", ("R(all)", "RA(scope)", "RX(scope; stock causes)", "-", "-", "-"), []),
 ("CAP-31", "Schemes and offers", "FR-ORD-10", ("CRUD(all)", "CRUD(scope)", "R(scope)", "-", "R(eligible)", "-"), []),
 ("CAP-32", "Trip planning and rider assignment", "FR-DLV-01", ("R(all)", "CU(scope)", "CU(scope)", "R(own)", "-", "-"), ["assignDeliveryBoy"]),
 ("CAP-33", "Trip execution: offers, milestones, verification, POD", "FR-DLV-02..07,10,11", ("R(all)", "R(scope)", "X(handover; scope)", "X(assigned only)", "-", "-"), ["riderTripsAndEarnings", "submitDeliveryPod"]),
 ("CAP-34", "Collections at delivery and cash handover", "FR-DLV-08", ("R(all)", "R(scope)", "A(handover confirm; scope)", "C(own trip)", "-", "-"), []),
 ("CAP-35", "Delivery monitoring and SLA", "FR-DLV-09", ("R(all)", "R(scope)", "R(scope)", "-", "R(own orders)", "-"), []),
 ("CAP-36", "Sales return request, inspection, approval", "FR-RET-02", ("A(all)", "A(scope)", "X(inspect; scope)", "-", "C(own invoices)", "-"), ["returnRequests", "createReturnRequest"]),
 ("CAP-37", "Challan (pre-invoice) return", "FR-RET-01", ("R(all)", "R(scope)", "CX(scope)", "C(on own trip)", "-", "-"), []),
 ("CAP-38", "Return disposition", "FR-RET-03", ("R(all)", "R(scope)", "X(scope)", "-", "-", "-"), []),
 ("CAP-39", "Credit note issue and view", "FR-RET-04", ("A(all)", "A(scope)", "R(scope)", "-", "R(own)", "-"), ["issueCreditNote"]),
 ("CAP-40", "Invoice and challan generation", "FR-FIN-01,02", ("R(all)", "CR(scope)", "CR(scope)", "-", "R(own)", "-"), ["generateGstInvoice", "generateDeliveryChallan"]),
 ("CAP-41", "Payment recording and advances", "FR-FIN-03,07", ("R(all)", "C(scope)", "C(scope; offline payments)", "C(own trip)", "C(own; initiate and record)", "-"), ["recordPayment"]),
 ("CAP-42", "Bank/UTR reconciliation", "FR-FIN-04", ("A(all)", "A(scope)", "X(scope)", "-", "-", "-"), ["reconcilePaymentUtr"]),
 ("CAP-43", "Ledger, statements, outstanding and collections reports", "FR-FIN-05,06,08", ("R(all)", "R(scope)", "R(scope)", "-", "R(own)", "-"), ["retailerLedger", "paymentCollectionReports"]),
 ("CAP-44", "GST reports", "FR-FIN-09", ("R(all)", "R(scope)", "-", "-", "-", "-"), ["gstSummaryReport"]),
 ("CAP-45", "Tax and numbering settings", "FR-FIN-10", ("U(all)", "R(all)", "-", "-", "-", "-"), ["updateTaxAndSystemSettings"]),
 ("CAP-46", "Public pages and partner enquiry", "FR-PUB-01..05", ("R", "R", "R", "R", "R", "RC(enquiry)"), ["submitPartnerEnquiry"]),
 ("CAP-47", "Notifications inbox and preferences", "FR-COM-01,02,05", ("RU(self)", "RU(self)", "RU(self)", "RU(self)", "RU(self)", "-"), ["notificationsInbox"]),
 ("CAP-48", "Support tickets and help", "FR-COM-03", ("R(all)", "RU(scope)", "C(own); R(own)", "C(own); R(own)", "C(own); R(own)", "C(contact form)"), ["helpAndSupportTickets"]),
 ("CAP-49", "Announcements", "FR-COM-04", ("CRUD(all)", "CRUD(scope)", "R(audience)", "R(audience)", "R(audience)", "-"), []),
 ("CAP-50", "Audit log", "FR-GOV-01", ("R(all)", "R(scope)", "-", "-", "-", "-"), ["auditLogs"]),
 ("CAP-51", "Dashboards", "FR-GOV-02", ("R(all)", "R(scope)", "R(scope)", "R(own)", "R(own)", "-"), []),
 ("CAP-52", "Reports and exports", "FR-GOV-03", ("CR(all)", "CR(scope)", "CR(scope; stock/ops)", "-", "-", "-"), []),
 ("CAP-53", "System, credit-policy and SLA settings", "FR-GOV-04", ("RU(all)", "R(limited)", "-", "-", "-", "-"), []),
 ("CAP-54", "Organisation, branch and company profile", "FR-GOV-05", ("CRUD(all)", "R(scope)", "R(own warehouse)", "-", "-", "R(public fields)"), ["organizationProfile"]),
 ("CAP-55", "Health, integrations, backup status, security view", "FR-GOV-06", ("R(all)", "-", "-", "-", "-", "-"), []),
 ("CAP-56", "Bulk seed import (non-production only)", "FR-GOV-07", ("X(non-prod only)", "-", "-", "-", "-", "-"), ["bulkSeedImport"]),
]
# fmt: on

fr_ids = {f.id for f in REQS}
errs = []
for cid, name, frs, perms, ops in CAPS:
    for fr in frs.replace("..", ",").split(","):
        pass
rows = []
for cid, name, frs, perms, ops in CAPS:
    r = {"capability_id": cid, "capability": name, "requirements": frs}
    r.update({role: p for role, p in zip(ROLES, perms)})
    r["api00_operations"] = ";".join(ops)
    rows.append(r)
write_csv(REQ_DIR / "role-permission-matrix.csv", list(rows[0].keys()), rows)

# ---- compare with API-00 declared roles
api = read_csv(ARCH_DIR / "api-operation-register.csv")
op_cap = {o: c[0] for c in CAPS for o in c[4]}
missing_map = [o["name"] for o in api if o["name"] not in op_cap]
div = []
cap_roles = {c[0]: {ROLES[i] for i, p in enumerate(c[3]) if p != "-"} for c in CAPS}
for o in api:
    c = op_cap[o["name"]]
    api_roles = {r for r in o["roles"].split("|") if r}
    mat = cap_roles[c]
    more_api = sorted((api_roles - mat) - {"PUBLIC"})
    more_mat = sorted((mat - api_roles) - ({"PUBLIC"} if "PUBLIC" not in api_roles else set()))
    div.append({"operation": o["name"], "capability": c, "api00_roles": o["roles"], "matrix_roles": "|".join(r for r in ROLES if r in mat),
                "api00_grants_extra": "|".join(more_api), "matrix_grants_extra": "|".join(more_mat),
                "verdict": "SAME" if not more_api and not more_mat else "DIFFERENT"})
write_csv(REQ_DIR / "api00-roles-vs-matrix.csv", list(div[0].keys()), div)
same = sum(1 for d in div if d["verdict"] == "SAME")
print(f"capabilities: {len(CAPS)}; ops mapped: {len(op_cap)} (unmapped: {missing_map}); ops identical to API-00 roles: {same}/{len(div)}")

# ---- markdown
S = ["# Role and permission matrix (Phase 1)", "",
     "Status: `APPROVED` (owner approval 2026-12-23). Data: `role-permission-matrix.csv` (capability level) and `api00-roles-vs-matrix.csv` (comparison with the roles API-00 declares). Generated by `scripts/phase1/p1_04_rbac.py`.", "",
     "Phase 2 refines this to one row per operation; the capability rows here are the contract for that refinement. The backend policy layer is authoritative (NFR-SEC-02): a screen that hides a button is not a control.", "",
     "## Legend", "",
     "- Letters: **R** read, **C** create, **U** update, **D** deactivate (no hard delete of business records), **A** approve or decide, **X** execute a domain action, `-` no access.",
     "- Scope: `(all)` organisation-wide; `(scope)` the caller's assigned warehouse/branch/user scope; `(own)` the caller's own record, shop, trip or self.",
     "- PUBLIC means unauthenticated or guest; its row is the only thing reachable without a token (FR-IAM-10).",
     "- Five roles only. Sub-role names from the source are permission groups under a role (DEC-003).", "",
     "## Capability matrix", "",
     "| ID | Capability | FRs | SUPER_ADMIN | ADMIN | WAREHOUSE | DELIVERY | SHOPKEEPER | PUBLIC |", "|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    S.append(f"| {r['capability_id']} | {r['capability']} | {r['requirements']} | " + " | ".join(r[x] for x in ROLES) + " |")
S += ["", "## Comparison with the roles declared in API-00", "",
      f"{same} of {len(div)} operations have exactly the same role set in API-00 and this matrix; the others differ as listed in `api00-roles-vs-matrix.csv`. Differences are inputs to the Phase 2 operation catalogue (DEC-007), not errors:", ""]
S += ["| Operation | API-00 roles | Matrix roles | API-00 grants extra | Matrix grants extra |", "|---|---|---|---|---|"]
for d in div:
    if d["verdict"] == "DIFFERENT":
        S.append(f"| `{d['operation']}` | {d['api00_roles']} | {d['matrix_roles']} | {d['api00_grants_extra'] or '-'} | {d['matrix_grants_extra'] or '-'} |")
S += ["", "Rule applied when they differ: the matrix follows the approved workflows and business rules; API-00 text is evidence, not authority.", "",
      "## Mandatory authorisation test scenarios (inputs to Phase 3 and Phase 6)", "",
      "Each scenario must fail closed (authorisation error, no data, audit event) and is a required automated test.", "",
      "| ID | Scenario | Requirement |", "|---|---|---|"]
SC = [
 ("AZ-01", "SHOPKEEPER of shop A requests an invoice, order, ledger line or return of shop B (direct id and list filters).", "FR-FIN-08, FR-ORD-06"),
 ("AZ-02", "SHOPKEEPER with KYC not VERIFIED calls catalogue-with-price, cart, quote, createOrder.", "FR-ONB-05"),
 ("AZ-03", "SHOPKEEPER team member edits shop KYC data, credit data or another member.", "FR-IAM-09"),
 ("AZ-04", "WAREHOUSE user of warehouse A reads, searches, counts or exports stock, orders, ledger of warehouse B.", "FR-INV-11"),
 ("AZ-05", "WAREHOUSE user writes a receipt, adjustment or transfer referencing warehouse B.", "FR-IAM-07"),
 ("AZ-06", "ADMIN creates or edits an ADMIN or SUPER_ADMIN account; ADMIN assigns scope outside own scope.", "FR-IAM-05, FR-IAM-07"),
 ("AZ-07", "Any user edits own role or scope; SUPER_ADMIN removes own SUPER_ADMIN permission.", "FR-IAM-05, FR-IAM-06"),
 ("AZ-08", "DELIVERY reads or updates a trip, stop, POD or collection not assigned to them.", "FR-DLV-04, FR-DLV-06"),
 ("AZ-09", "DELIVERY completes a stop without valid POD; unverified rider is assigned a trip.", "FR-DLV-06, FR-DLV-01"),
 ("AZ-10", "A reviewer approves their own shop or a purchase order they created.", "FR-ONB-04, FR-PRC-02"),
 ("AZ-11", "ADMIN approves a credit limit above the threshold without SUPER_ADMIN.", "FR-CRD-02"),
 ("AZ-12", "Unauthenticated call to every operation outside the PUBLIC allow-list.", "FR-IAM-10"),
 ("AZ-13", "Update or delete of ledger, audit, stock movement, issued invoice or credit note rows by the application database role.", "FR-FIN-05, FR-GOV-01"),
 ("AZ-14", "Order placement replay with same key and different payload; payment replay with same key.", "FR-ORD-05, FR-FIN-03"),
 ("AZ-15", "Signed document URL used after expiry or by a different user; KYC or POD file requested without role.", "NFR-SEC-04"),
 ("AZ-16", "`bulkSeedImport` called in a production configuration.", "FR-GOV-07"),
 ("AZ-17", "Client sends price, available credit, role, scope or warehouse id that contradict server data (must be ignored or rejected).", "FR-ORD-02, FR-CRD-03"),
]
for a in SC:
    S.append(f"| {a[0]} | {a[1]} | {a[2]} |")
(REQ_DIR / "role-permission-matrix.md").write_text("\n".join(S) + "\n", encoding="utf-8")
write_csv(REQ_DIR / "authorization-test-scenarios.csv", ["id", "scenario", "requirements"], [{"id": a[0], "scenario": a[1], "requirements": a[2]} for a in SC])
