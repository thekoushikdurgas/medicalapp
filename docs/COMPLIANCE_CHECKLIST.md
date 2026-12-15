# Compliance Checklist — Pharmacy Fantasy

> **Important Notice:** This document is an engineering compliance checklist grounded in `docs/domains/COMPLIANCE_CONSIDERATIONS.md`, `docs/DECISION_REGISTER.md`, and the implemented `backend/` codebase. It is **not** legal, pharmaceutical, or tax advice. **All Indian statutory items below must be reviewed and approved by qualified Indian pharmaceutical compliance and GST/tax professionals before commercial production launch.**

---

## 1. Indian GST, E-Invoice & E-Way Bill Items (Requires Qualified Indian Tax/GST Approval)

| Area | Current Codebase State | Required Pre-Production Compliance Sign-Off |
|---|---|---|
| **GST Slabs & HSN Mapping** | `backend/app/utils/gst.py` computes `cgst_pct`/`sgst_pct` from configured inputs (no hardcoded 2.5% statutory rate). `Product` has `hsn_code`, `sgst_rate`, `cgst_rate`. | **Requires CA / GST Counsel Sign-Off (`DR-FIN-06`):** Verify HSN-to-GST slab mappings (`0%`, `5%`, `12%`, `18%`, `28%`), effective-date versioning, and intra-state (`CGST+SGST`) vs. inter-state (`IGST`) state-code rules. |
| **Invoice Rounding & Free Goods** | `gst.py` uses `Decimal` `ROUND_HALF_UP` to `0.01`. | **Requires CA / GST Counsel Sign-Off (`DR-FIN-06`):** Confirm line-level vs. invoice-level rounding (paise vs. nearest Rupee) and GST treatment of promotional `free_quantity` / bonus units. |
| **E-Invoicing (IRN / QR)** | Not implemented in V1 (`DR-CMP-03`). | **Requires CA / GST Counsel Sign-Off (`DR-CMP-03`):** Confirm whether entity turnover triggers mandatory NIC/IRP e-invoicing (IRN + QR code) at launch. |
| **E-Way Bill (> ₹50,000)** | Not implemented in V1 (`DR-CMP-03`). | **Requires CA / GST Counsel Sign-Off (`DR-CMP-03`):** Confirm West Bengal intra-state & inter-state E-Way Bill thresholds and whether automated NIC/GSP API generation is required at launch. |
| **Credit Notes & GSTR-1** | `returns_service.py` creates `InvoiceReturn` / credit notes and reverses ledger balance. | **Requires CA / GST Counsel Sign-Off:** Verify statutory credit-note numbering, GSTR-1 / GSTR-3B export format, and time-limit rules for tax adjustments. |

---

## 2. Drug Licence & Pharmaceutical Regulatory Items (Requires Qualified Indian Pharma Compliance Approval)

| Area | Current Codebase State | Required Pre-Production Compliance Sign-Off |
|---|---|---|
| **Wholesaler, Chemist & Supplier Licences** | `ShopkeeperProfile` stores `drug_license_no` and `gstin` (nullable strings); `register_shopkeeper` sets `ShopkeeperStatus.PENDING` (`schema.py`). | **Requires Pharma Compliance Counsel Sign-Off (`DR-CMP-01`, `DR-CMP-04`):** Confirm mandatory licence forms (`Form 20B` / `21B` wholesale/retail), mandatory expiry-date tracking, scan retention, and automatic order/PO blocking on expired licences. |
| **Schedule H, H1 & Controlled Substances** | Not enforced in `Product` / `Order` / `Invoice` workflows (`DR-OPS-03`). | **Requires Pharma Compliance Counsel Sign-Off (`DR-OPS-03`):** Define configurable drug schedule classifications (`H`, `H1`, `X`/narcotics), mandatory statutory register fields (prescriber/buyer DL/batch/qty), and access restrictions. |
| **Batch Traceability & Recalls** | `StockBatch` tracks `batch_number`, `expiry_date`, `is_quarantined`, `is_recalled`; `inventory_service.py` blocks quarantined/recalled/expired batches from FEFO. | **Requires QA / Pharma Compliance Sign-Off (`DR-OPS-03`):** Validate recall freeze workflow and customer/order impact tracing report. |
| **Returns Quarantine** | `returns_service.py` defaults returned stock to quarantine rather than auto-restocking. | **Requires QA / Pharma Compliance Sign-Off (`DR-OPS-02`):** Define mandatory physical inspection checklist and authorized QA/Admin sign-off before restocking. |
| **Statutory Record Retention** | Append-only `StockMovement`, `LedgerEntry`, `AuditEvent` models exist. | **Requires Legal & Tax Counsel Sign-Off (`DR-CMP-02`):** Confirm statutory retention period (e.g., 7–8 financial years) and archival/legal-hold policy. |
