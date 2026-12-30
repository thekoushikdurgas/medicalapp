"""Schema spec part C: finance, delivery, returns, comms, governance."""
from ddl_dsl import T, enum, module

# ---------------------------------------------------------------------------------------------- finance
module("finance")
enum("payment_method", "CASH UPI NEFT IMPS RTGS CHEQUE")
enum("payment_status", "PENDING_CONFIRMATION CONFIRMED REJECTED")
enum("payment_source", "RIDER_COLLECTION SHOP_SUBMITTED ADMIN_ENTRY BANK_IMPORT")
enum("alloc_type", "INVOICE ADVANCE")
enum("ledger_entry_type", "OPENING_BALANCE INVOICE PAYMENT CREDIT_NOTE ADJUSTMENT REVERSAL")
enum("match_status", "MATCHED UNMATCHED AMBIGUOUS DUPLICATE")
T("challans", "imm", "Delivery challan issued at dispatch (FR-FIN-02). Immutable once issued.", [
    "challan_number:text! u", "order_id:uuid! ->orders", "shop_id:uuid! ->shops", "warehouse_id:uuid! ->warehouses", "issued_by:uuid! ->users",
], fr="FR-FIN-02", indexes=["order_id", "shop_id, created_at"], scope="shop+warehouse", alias="delivery_challans", gql="Challan",
  children=[("lines", "challan_lines", "challan_id")])
T("challan_lines", "imm", "Items on a challan by batch.", [
    "challan_id:uuid! ->challans", "order_item_id:uuid! ->order_items", "product_id:uuid! ->products", "batch_id:uuid! ->stock_batches",
    "batch_no:text!", "expiry_date:date!", "quantity:int! >0",
], fr="FR-FIN-02", indexes=["order_item_id"], scope="shop+warehouse", alias="challan_items", gql="ChallanLine")
T("invoices", "imm", "GST tax invoice (FR-FIN-01). Immutable; cancellation is a credit note. Parties are snapshotted.", [
    "invoice_number:text! u", "order_id:uuid! ->orders", "challan_id:uuid ->challans", "shop_id:uuid! ->shops", "warehouse_id:uuid! ->warehouses",
    "gst_registration_id:uuid! ->gst_registrations", "invoice_date:date!", "due_date:date", "seller_snapshot:json!", "buyer_snapshot:json!",
    "place_of_supply_state:text!", "is_interstate:bool!", "currency:cur!='INR'", "taxable_total:money! >=0", "cgst_total:money!=0 >=0", "sgst_total:money!=0 >=0",
    "igst_total:money!=0 >=0", "round_off:money!=0", "grand_total:money! >=0", "generated_by:uuid! ->users",
], fr="FR-FIN-01", checks=["total|grand_total = taxable_total + cgst_total + sgst_total + igst_total + round_off",
                          "tax_split|(is_interstate AND cgst_total = 0 AND sgst_total = 0) OR (NOT is_interstate AND igst_total = 0)"],
  indexes=["shop_id, invoice_date desc", "order_id", "warehouse_id, invoice_date"], scope="shop+warehouse", alias="invoices,gst_invoices", gql="Invoice",
  children=[("lines", "invoice_lines", "invoice_id")])
T("invoice_lines", "imm", "Invoice lines per batch with HSN and split tax.", [
    "invoice_id:uuid! ->invoices", "line_no:int! >0", "order_item_id:uuid ->order_items", "product_id:uuid! ->products", "batch_id:uuid ->stock_batches",
    "description:text!", "hsn_code:text!", "batch_no:text", "expiry_date:date", "quantity:int! >0", "unit_price:money! >=0", "discount_amount:money!=0 >=0",
    "taxable_value:money! >=0", "cgst_rate:rate!=0 >=0", "sgst_rate:rate!=0 >=0", "igst_rate:rate!=0 >=0", "cgst_amount:money!=0 >=0", "sgst_amount:money!=0 >=0",
    "igst_amount:money!=0 >=0", "line_total:money! >=0",
], fr="FR-FIN-01", uniques=["invoice_id, line_no"],
  checks=["taxable|taxable_value = quantity * unit_price - discount_amount",
          "total|line_total = taxable_value + cgst_amount + sgst_amount + igst_amount",
          "split|(igst_amount = 0 AND igst_rate = 0) OR (cgst_amount = 0 AND sgst_amount = 0 AND cgst_rate = 0 AND sgst_rate = 0)"],
  indexes=["product_id", "batch_id"], scope="shop+warehouse", alias="gst_invoice_lines", gql="InvoiceLine")
T("invoice_balances", "mut", "Settlement state per invoice, updated in the payment/credit-note transaction. Derived; reconciled against payment_allocations.", [
    "invoice_id:uuid! ->invoices", "shop_id:uuid! ->shops", "invoice_total:money! >=0", "amount_paid:money!=0 >=0", "amount_credited:money!=0 >=0",
], fr="FR-FIN-03,FR-FIN-06,FR-FIN-08", pk=("invoice_id",), checks=["settled|amount_paid + amount_credited <= invoice_total"],
  indexes=["shop_id"], scope="shop", gql="InvoiceBalance")
T("payments", "mut", "Money received from a shop. Retries with the same idempotency key return the same payment (FR-FIN-03).", [
    "payment_number:text! u", "shop_id:uuid! ->shops", "amount:money! >0", "currency:cur!='INR'", "method:text! @payment_method", "utr:text", "cheque_no:text",
    "received_on:date!", "source:text! @payment_source", "status:text!='PENDING_CONFIRMATION' @payment_status", "recorded_by:uuid! ->users",
    "confirmed_by:uuid ->users", "confirmed_at:ts", "idempotency_key:text!", "note:text",
], fr="FR-FIN-03,FR-FIN-04,FR-FIN-07", uniques=["shop_id, idempotency_key", "utr where utr IS NOT NULL AND status <> 'REJECTED'"],
  checks=["utr_required|method IN ('CASH','CHEQUE') OR utr IS NOT NULL", "cheque_required|method <> 'CHEQUE' OR cheque_no IS NOT NULL"],
  indexes=["shop_id, received_on desc", "status"], scope="shop", alias="payments,advance_payments", gql="Payment")
T("payment_allocations", "imm", "How a payment is applied: to an invoice or held as advance. Reversals are new rows.", [
    "payment_id:uuid! ->payments", "allocation_type:text! @alloc_type", "invoice_id:uuid ->invoices", "amount:money! >0", "reverses_allocation_id:uuid ->payment_allocations",
    "allocated_by:uuid ->users",
], fr="FR-FIN-03,FR-FIN-07", checks=["target|(allocation_type = 'ADVANCE') = (invoice_id IS NULL)"], indexes=["invoice_id", "payment_id"], scope="shop", gql="PaymentAllocation")
T("ledger_entries", "imm", "Per-shop financial ledger (FR-FIN-05). Debit increases what the shop owes. balance_after is computed under the credit_accounts lock.", [
    "shop_id:uuid! ->shops", "entry_type:text! @ledger_entry_type", "entry_date:date!", "debit:money!=0 >=0", "credit:money!=0 >=0", "balance_after:money!",
    "currency:cur!='INR'", "reference_type:text!", "reference_id:uuid!", "narration:text", "reverses_entry_id:uuid ->ledger_entries", "created_by:uuid ->users",
], fr="FR-FIN-05,FR-CRD-04", checks=["one_side|(debit > 0) <> (credit > 0)"], uniques=["reference_type, reference_id, entry_type"],
  indexes=["shop_id, created_at", "shop_id, entry_date"], scope="shop", gql="LedgerEntry")
T("utr_reconciliation_batches", "mut", "A bank statement import used to match payments by UTR (FR-FIN-04).", [
    "batch_no:text! u", "file_id:uuid! ->files", "status:text!='QUEUED' @job_status", "total_rows:int!=0 >=0", "matched_rows:int!=0 >=0",
    "unmatched_rows:int!=0 >=0", "created_by:uuid! ->users",
], fr="FR-FIN-04", gql="UtrReconciliationBatch")
T("utr_reconciliation_lines", "mut", "One statement line and its match result.", [
    "batch_id:uuid! ->>utr_reconciliation_batches", "utr:text!", "amount:money! >0", "bank_date:date", "match_status:text! @match_status", "payment_id:uuid ->payments",
    "note:text",
], fr="FR-FIN-04", indexes=["batch_id, match_status", "utr"], gql="UtrReconciliationLine")

# ---------------------------------------------------------------------------------------------- delivery
module("delivery")
enum("trip_status", "PLANNED OFFERED ASSIGNED HANDED_OVER IN_PROGRESS COMPLETED CANCELLED")
enum("offer_status", "OFFERED ACCEPTED DECLINED EXPIRED")
enum("stop_status", "PENDING ARRIVED DELIVERED PARTIALLY_DELIVERED FAILED RETURNED_TO_WAREHOUSE")
enum("milestone_type", "DEPARTED_WAREHOUSE TRIP_STARTED ARRIVED VERIFICATION_STARTED DELIVERED FAILED TRIP_COMPLETED")
enum("collection_status", "COLLECTED HANDED_OVER SETTLED DISPUTED")
enum("collection_method", "CASH UPI CHEQUE")
enum("handover_status", "PENDING CONFIRMED SHORT")
enum("recipient_role", "OWNER STAFF OTHER")
enum("earning_type", "TRIP_FEE BONUS DEDUCTION")
enum("earning_status", "ACCRUED PAID")
T("delivery_trips", "mut", "A rider's run for one warehouse (FR-DLV-01). Rider must be a verified rider once assigned.", [
    "trip_number:text! u", "warehouse_id:uuid! ->warehouses", "rider_user_id:uuid ->users", "status:text!='PLANNED' @trip_status", "planned_date:date!",
    "vehicle_number:text", "handover_confirmed_at:ts", "handover_confirmed_by:uuid ->users", "handover_note:text", "rider_acknowledged_at:ts", "started_at:ts", "completed_at:ts",
    "created_by:uuid! ->users",
], fr="FR-DLV-01,FR-DLV-03", checks=["rider|status IN ('PLANNED','OFFERED','CANCELLED') OR rider_user_id IS NOT NULL"],
  indexes=["warehouse_id, status, planned_date", "rider_user_id, status"], scope="warehouse+assigned", alias="delivery_trips,delivery_runs,deliveries,delivery_assignments",
  gql="DeliveryTrip", children=[("stops", "delivery_stops", "trip_id")])
T("trip_offers", "mut", "Offers of a trip to riders; at most one accepted offer per trip (FR-DLV-02).", [
    "trip_id:uuid! ->>delivery_trips", "rider_user_id:uuid! ->users", "status:text!='OFFERED' @offer_status", "offered_at:ts!=now()", "expires_at:ts!", "responded_at:ts",
], fr="FR-DLV-02", uniques=["trip_id, rider_user_id", "trip_id where status='ACCEPTED'"], indexes=["rider_user_id, status"], scope="assigned", gql="TripOffer")
T("delivery_stops", "mut", "One order on a trip with its address snapshot and outcome.", [
    "trip_id:uuid! ->>delivery_trips", "order_id:uuid! ->orders", "invoice_id:uuid ->invoices", "challan_id:uuid ->challans", "sequence:int! >0",
    "status:text!='PENDING' @stop_status", "address_snapshot:json!", "eta:ts", "arrived_at:ts", "completed_at:ts", "failure_reason:text",
], fr="FR-DLV-01,FR-DLV-04,FR-DLV-07", uniques=["trip_id, order_id", "trip_id, sequence"], indexes=["order_id"],
  checks=["failed|status <> 'FAILED' OR failure_reason IS NOT NULL"], scope="warehouse+assigned", alias="delivery_stops", gql="DeliveryStop",
  children=[("items", "delivery_stop_items", "stop_id")])
T("delivery_stop_items", "mut", "Dispatched, delivered and rejected quantity per order line and batch (partial deliveries, FR-DLV-05).", [
    "stop_id:uuid! ->>delivery_stops", "order_item_id:uuid! ->order_items", "batch_id:uuid! ->stock_batches", "qty_dispatched:int! >0",
    "qty_delivered:int!=0 >=0", "qty_rejected:int!=0 >=0", "reject_reason:text",
], fr="FR-DLV-05,FR-DLV-07", uniques=["stop_id, order_item_id, batch_id"], checks=["qty|qty_delivered + qty_rejected <= qty_dispatched"],
  scope="warehouse+assigned", gql="DeliveryStopItem")
T("delivery_milestones", "imm", "Append-only trip and stop events. client_event_id makes offline replay idempotent (FR-DLV-10).", [
    "trip_id:uuid! ->delivery_trips", "stop_id:uuid ->delivery_stops", "milestone_type:text! @milestone_type", "latitude:geo", "longitude:geo", "occurred_at:ts!",
    "client_event_id:uuid! u", "recorded_by:uuid! ->users",
], fr="FR-DLV-04,FR-DLV-10", indexes=["trip_id, occurred_at", "stop_id"], scope="warehouse+assigned", alias="delivery_events", gql="DeliveryMilestone")
T("delivery_verifications", "mut", "Recipient and item verification before proof of delivery (FR-DLV-05).", [
    "stop_id:uuid! ->delivery_stops u", "recipient_name:text! pii", "recipient_role:text! @recipient_role", "items_verified:bool!", "discrepancy_note:text",
    "otp_verified_at:ts", "verified_by:uuid! ->users",
], fr="FR-DLV-05", scope="warehouse+assigned", gql="DeliveryVerification")
T("proof_of_delivery", "imm", "Evidence that a stop was delivered. A stop cannot complete without it (AZ-09, OQ-08 default: signature or OTP, plus photo).", [
    "stop_id:uuid! ->delivery_stops u", "signature_file_id:uuid ->files", "photo_file_id:uuid! ->files", "otp_verified:bool!=false", "delivered_at:ts!",
    "latitude:geo", "longitude:geo", "evidence_sha256:sha!", "client_event_id:uuid! u", "submitted_by:uuid! ->users",
], fr="FR-DLV-06", checks=["proof|signature_file_id IS NOT NULL OR otp_verified"], scope="warehouse+assigned",
  alias="pod_records,proof_of_deliveries,proof_of_delivery", gql="ProofOfDelivery")
T("delivery_collections", "mut", "Money collected by a rider at a stop; becomes a payment (FR-DLV-08).", [
    "stop_id:uuid! ->delivery_stops", "trip_id:uuid! ->delivery_trips", "rider_user_id:uuid! ->users", "shop_id:uuid! ->shops", "amount:money! >0",
    "method:text! @collection_method", "status:text!='COLLECTED' @collection_status", "payment_id:uuid ->payments u", "collected_at:ts!", "client_event_id:uuid! u",
], fr="FR-DLV-08", indexes=["rider_user_id, status", "trip_id"], scope="assigned", gql="DeliveryCollection")
T("cash_handovers", "mut", "Rider hands collected cash to the warehouse; shortage is flagged, not hidden (FR-DLV-08).", [
    "warehouse_id:uuid! ->warehouses", "rider_user_id:uuid! ->users", "declared_amount:money! >=0", "received_amount:money >=0",
    "status:text!='PENDING' @handover_status", "confirmed_by:uuid ->users", "confirmed_at:ts", "note:text",
], fr="FR-DLV-08", indexes=["warehouse_id, status"], scope="warehouse+assigned", gql="CashHandover")
T("cash_handover_collections", "link", "Collections covered by a cash handover; a collection is handed over once.", [
    "handover_id:uuid! ->>cash_handovers", "collection_id:uuid! ->delivery_collections",
], fr="FR-DLV-08", pk=("collection_id",), indexes=["handover_id"], scope="warehouse+assigned")
T("rider_earnings", "mut", "Rider earning records for the earnings view (FR-DLV-11). Calculation rules are not defined yet (OQ-17).", [
    "rider_user_id:uuid! ->users", "trip_id:uuid ->delivery_trips", "earning_type:text! @earning_type", "amount:money! >=0", "status:text!='ACCRUED' @earning_status",
    "paid_at:ts", "note:text",
], fr="FR-DLV-11", indexes=["rider_user_id, created_at"], scope="assigned", gql="RiderEarning")

# ---------------------------------------------------------------------------------------------- returns
module("returns")
enum("cr_status", "REQUESTED RECEIVED INSPECTED CLOSED REJECTED")
enum("sr_status", "REQUESTED APPROVED REJECTED RECEIVED INSPECTED CREDITED CLOSED CANCELLED")
enum("return_reason", "DAMAGED EXPIRED WRONG_ITEM QUALITY SHORT_SHELF_LIFE NOT_ORDERED OTHER")
enum("disposition", "RESTOCK QUARANTINE WRITE_OFF RETURN_TO_SUPPLIER")
T("challan_returns", "mut", "Pre-invoice return of delivered goods against a challan. No GST credit note (DEC-011, ADR-0107).", [
    "return_number:text! u", "challan_id:uuid! ->challans", "stop_id:uuid ->delivery_stops", "shop_id:uuid! ->shops", "warehouse_id:uuid! ->warehouses",
    "status:text!='REQUESTED' @cr_status", "reason_code:text! @return_reason", "requested_by:uuid! ->users", "received_by:uuid ->users", "note:text",
], fr="FR-RET-01", indexes=["warehouse_id, status", "shop_id"], scope="shop+warehouse", gql="ChallanReturn", children=[("items", "challan_return_items", "challan_return_id")])
T("challan_return_items", "mut", "Returned quantity per challan line and batch with the inspection outcome.", [
    "challan_return_id:uuid! ->>challan_returns", "challan_line_id:uuid! ->challan_lines", "product_id:uuid! ->products", "batch_id:uuid! ->stock_batches",
    "quantity:int! >0", "disposition:text @disposition", "inspection_note:text",
], fr="FR-RET-01,FR-RET-03", uniques=["challan_return_id, challan_line_id"], scope="shop+warehouse", gql="ChallanReturnItem")
T("sales_returns", "mut", "Post-invoice return that ends in a GST credit note (FR-RET-02). Window defaults to 7 days from delivery (OQ-09).", [
    "return_number:text! u", "invoice_id:uuid! ->invoices", "shop_id:uuid! ->shops", "warehouse_id:uuid! ->warehouses", "status:text!='REQUESTED' @sr_status",
    "reason_code:text! @return_reason", "requested_by:uuid! ->users", "eligible_until:ts!", "approved_by:uuid ->users", "approved_at:ts", "rejection_reason:text",
    "inspected_by:uuid ->users", "note:text",
], fr="FR-RET-02,FR-RET-03", checks=["reject|status <> 'REJECTED' OR rejection_reason IS NOT NULL"], indexes=["shop_id, status", "warehouse_id, status", "invoice_id"],
  scope="shop+warehouse", alias="return_requests,invoice_returns", gql="SalesReturn", children=[("items", "sales_return_items", "sales_return_id")])
T("sales_return_items", "mut", "Requested, approved, received and accepted quantity per invoice line and batch.", [
    "sales_return_id:uuid! ->>sales_returns", "invoice_line_id:uuid! ->invoice_lines", "product_id:uuid! ->products", "batch_id:uuid ->stock_batches",
    "requested_qty:int! >0", "approved_qty:int >=0", "received_qty:int >=0", "accepted_qty:int >=0", "disposition:text @disposition", "inspection_note:text",
], fr="FR-RET-02,FR-RET-03", uniques=["sales_return_id, invoice_line_id"],
  checks=["flow|accepted_qty IS NULL OR (received_qty IS NOT NULL AND accepted_qty <= received_qty)",
          "approved|approved_qty IS NULL OR approved_qty <= requested_qty"], scope="shop+warehouse", alias="return_items,invoice_return_items,return_inspections",
  gql="SalesReturnItem")
T("credit_notes", "imm", "GST credit note against an invoice (FR-RET-04). Immutable; reversals are explicit documents.", [
    "credit_note_number:text! u", "sales_return_id:uuid! ->sales_returns u", "invoice_id:uuid! ->invoices", "shop_id:uuid! ->shops", "issue_date:date!",
    "is_interstate:bool!", "currency:cur!='INR'", "taxable_total:money! >=0", "cgst_total:money!=0 >=0", "sgst_total:money!=0 >=0", "igst_total:money!=0 >=0",
    "round_off:money!=0", "grand_total:money! >=0", "reason:text", "issued_by:uuid! ->users",
], fr="FR-RET-04", checks=["total|grand_total = taxable_total + cgst_total + sgst_total + igst_total + round_off",
                          "tax_split|(is_interstate AND cgst_total = 0 AND sgst_total = 0) OR (NOT is_interstate AND igst_total = 0)"],
  indexes=["shop_id, issue_date desc", "invoice_id"], scope="shop+warehouse", gql="CreditNote", children=[("lines", "credit_note_lines", "credit_note_id")])
T("credit_note_lines", "imm", "Credit note lines with split tax, tied to the original invoice line.", [
    "credit_note_id:uuid! ->credit_notes", "invoice_line_id:uuid! ->invoice_lines", "product_id:uuid! ->products", "batch_id:uuid ->stock_batches",
    "hsn_code:text!", "quantity:int! >0", "unit_price:money! >=0", "taxable_value:money! >=0", "cgst_amount:money!=0 >=0", "sgst_amount:money!=0 >=0",
    "igst_amount:money!=0 >=0", "line_total:money! >=0",
], fr="FR-RET-04", checks=["total|line_total = taxable_value + cgst_amount + sgst_amount + igst_amount"], uniques=["credit_note_id, invoice_line_id"],
  scope="shop+warehouse", alias="credit_note_items", gql="CreditNoteLine")

# ---------------------------------------------------------------------------------------------- comms
module("comms")
enum("notif_category", "ORDER DELIVERY KYC CREDIT PAYMENT STOCK SYSTEM ANNOUNCEMENT SUPPORT")
enum("channel", "IN_APP PUSH SMS EMAIL")
enum("delivery_status", "PENDING SENT FAILED SUPPRESSED")
enum("push_platform", "ANDROID IOS WEB")
enum("ticket_category", "ORDER DELIVERY PAYMENT KYC ACCOUNT TECHNICAL OTHER")
enum("ticket_status", "OPEN IN_PROGRESS WAITING_ON_CUSTOMER RESOLVED CLOSED")
enum("priority", "LOW NORMAL HIGH URGENT")
enum("enquiry_type", "PARTNER CONTACT OTHER")
enum("enquiry_status", "NEW CONTACTED CLOSED")
enum("announcement_status", "DRAFT PUBLISHED EXPIRED")
enum("legal_type", "TERMS PRIVACY REFUND_POLICY FAQ")
enum("legal_status", "DRAFT PUBLISHED ARCHIVED")
T("notifications", "mut", "In-app inbox item for one user (FR-COM-01). Visible only to its owner.", [
    "user_id:uuid! ->users", "category:text! @notif_category", "title:text!", "body:text!", "entity_type:text", "entity_id:uuid", "data:json", "read_at:ts",
], fr="FR-COM-01", indexes=["user_id, created_at desc", "user_id where read_at IS NULL"], scope="user", gql="Notification")
T("notification_preferences", "mut", "Per user, category and channel opt-in.", [
    "user_id:uuid! ->>users", "category:text! @notif_category", "channel:text! @channel", "enabled:bool!=true",
], fr="FR-COM-01,FR-COM-02", uniques=["user_id, category, channel"], scope="user", gql="NotificationPreference")
T("notification_deliveries", "mut", "Delivery attempts per channel for a notification (FR-COM-02). SMS and email stay disabled until providers exist (OQ-03).", [
    "notification_id:uuid! ->>notifications", "channel:text! @channel", "status:text!='PENDING' @delivery_status", "provider_ref:text", "attempts:int!=0 >=0",
    "last_error:text", "sent_at:ts",
], fr="FR-COM-02", indexes=["status, created_at"], scope="user", gql="NotificationDelivery")
T("push_devices", "mut", "Registered devices for push delivery.", [
    "user_id:uuid! ->>users", "platform:text! @push_platform", "token:text! u secret", "is_active:bool!=true", "last_seen_at:ts",
], fr="FR-COM-02", indexes=["user_id"], scope="user")
T("support_tickets", "mut", "Support ticket raised by a user (FR-COM-03).", [
    "ticket_number:text! u", "requester_user_id:uuid! ->users", "shop_id:uuid ->shops", "category:text! @ticket_category", "subject:text!", "status:text!='OPEN' @ticket_status",
    "priority:text!='NORMAL' @priority", "assigned_to:uuid ->users", "related_entity_type:text", "related_entity_id:uuid", "resolved_at:ts",
], fr="FR-COM-03", indexes=["requester_user_id, created_at desc", "status, priority", "assigned_to, status"], scope="user+shop", alias="support_enquiries",
  gql="SupportTicket", children=[("messages", "support_ticket_messages", "ticket_id")])
T("support_ticket_messages", "imm", "Thread of a ticket; internal notes are hidden from the requester.", [
    "ticket_id:uuid! ->support_tickets", "author_user_id:uuid! ->users", "body:text!", "is_internal:bool!=false", "file_id:uuid ->files",
], fr="FR-COM-03", indexes=["ticket_id, created_at"], scope="user+shop", gql="SupportTicketMessage")
T("partner_enquiries", "mut", "Public partner and contact submissions (FR-PUB-03). Rate limited and spam checked before insert.", [
    "enquiry_type:text! @enquiry_type", "name:text! pii", "business_name:text", "email:text pii", "phone:text pii", "message:text!", "status:text!='NEW' @enquiry_status",
    "client_ip_hash:text", "handled_by:uuid ->users",
], fr="FR-PUB-03", checks=["contact|email IS NOT NULL OR phone IS NOT NULL"], indexes=["status, created_at"], gql="PartnerEnquiry")
T("announcements", "mut", "Announcements by audience role and optional scope (FR-COM-04).", [
    "title:text!", "body:text!", "status:text!='DRAFT' @announcement_status", "starts_at:ts", "ends_at:ts", "branch_id:uuid ->branches", "warehouse_id:uuid ->warehouses",
    "created_by:uuid! ->users", "published_at:ts",
], fr="FR-COM-04", checks=["window|ends_at IS NULL OR starts_at IS NULL OR ends_at > starts_at"], indexes=["status, starts_at"], gql="Announcement")
T("announcement_audiences", "link", "Roles an announcement is shown to.", [
    "announcement_id:uuid! ->>announcements", "role_id:uuid! ->roles",
], fr="FR-COM-04", pk=("announcement_id", "role_id"))
T("legal_documents", "mut", "Versioned terms, privacy, refund policy and FAQ content (FR-PUB-05). One published version per type.", [
    "doc_type:text! @legal_type", "doc_version:text!", "title:text!", "content:text!", "effective_from:date", "status:text!='DRAFT' @legal_status", "published_by:uuid ->users",
], fr="FR-PUB-05", uniques=["doc_type, doc_version", "doc_type where status='PUBLISHED'"], gql="LegalDocument")
T("tracking_tokens", "mut", "Unguessable expiring tokens for public status-only delivery tracking (OQ-10 default).", [
    "order_id:uuid! ->orders", "token_hash:text! u secret", "expires_at:ts!", "revoked_at:ts",
], fr="FR-PUB-04", indexes=["order_id"], scope="shop")

# ---------------------------------------------------------------------------------------------- governance
module("governance")
enum("audit_outcome", "SUCCESS DENIED FAILED")
enum("security_event_type", "LOGIN_SUCCESS LOGIN_FAILURE LOCKOUT TOKEN_REUSE PASSWORD_CHANGE PASSWORD_RESET ROLE_CHANGE SCOPE_CHANGE SESSION_REVOKED OTP_FAILURE")
T("audit_logs", "imm", "Append-only audit trail written in the same transaction as the change (FR-GOV-01). PII in values is masked before insert.", [
    "actor_user_id:uuid ->users", "actor_role:text @role_code", "action:text!", "entity_type:text!", "entity_id:uuid", "warehouse_id:uuid ->warehouses",
    "shop_id:uuid ->shops", "outcome:text!='SUCCESS' @audit_outcome", "before_data:json", "after_data:json", "reason:text", "correlation_id:uuid", "ip_address:inet pii",
    "user_agent:text",
], fr="FR-GOV-01", indexes=["entity_type, entity_id, created_at", "actor_user_id, created_at", "warehouse_id, created_at", "shop_id, created_at", "action, created_at"],
  scope="warehouse+shop", gql="AuditLog")
T("security_events", "imm", "Authentication and privilege events for the security view (FR-GOV-06).", [
    "user_id:uuid ->users", "event_type:text! @security_event_type", "ip_address:inet pii", "user_agent:text", "detail:json",
], fr="FR-GOV-06,FR-IAM-01", indexes=["user_id, created_at", "event_type, created_at"], gql="SecurityEvent")
T("export_jobs", "mut", "Asynchronous report exports with row limits and expiring files (FR-GOV-03).", [
    "requested_by:uuid! ->users", "report_type:text!", "parameters:json!", "status:text!='QUEUED' @job_status", "file_id:uuid ->files", "row_count:int >=0",
    "error:text", "warehouse_id:uuid ->warehouses", "expires_at:ts",
], fr="FR-GOV-03", indexes=["requested_by, created_at desc", "status"], scope="warehouse", gql="ExportJob")
T("job_runs", "mut", "Background job execution log for the health view (FR-GOV-06).", [
    "job_name:text!", "status:text! @job_status", "started_at:ts!=now()", "finished_at:ts", "detail:json",
], fr="FR-GOV-06", indexes=["job_name, started_at desc"], gql="JobRun")
