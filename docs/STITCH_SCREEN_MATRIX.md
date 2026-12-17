# Stitch Screen Matrix (173 logical IDs)

> Generated: 2026-12-15 · **DR-TEC-02 = full stitch delivery** (173 IDs → App Router routes + drawers).
>
> **2026-12-16 DEMO-overlap pass:** shared routes (`/`, auth, `/dashboard`, products, inventory+bill import, orders drawers, deliveries POD SignaturePad, invoices cockpit, retailers KYC/credit, users admin, `/dashboard/reports` hub) lifted to live GraphQL→DB with no client demo data. Stitch BLOCKED IDs (SA-24/26, WH-12, DB-06) remain deferred.
>
> **2026-12-17 hybrid shell:** staff dashboards use left nav + center workbench + optional Quick Actions rail. Chemist and delivery keep two columns. SideDrawers stay the row-detail pattern.

| ID | Title | Route | Stitch slug | Role(s) | GraphQL (target) | Backend | UI | Browser |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PUB-01 | Landing page | `/` | `pub_01_landing_page` | Public | none | DONE | N/A | PASS |
| AUTH-01 | Splash / app loading | `/splash` | `mobile_auth_01_splash` | Public | me (session detect) | DONE | N/A | PASS |
| AUTH-02 | Onboarding | `/portals` | `mobile_auth_02_onboarding` | Public | login/register | DONE | N/A | PASS |
| AUTH-03 | Login | `/login` | `auth_03_login` | Public | login/me | DONE | DONE | PASS |
| AUTH-04 | Registration | `/register` | `auth_04_registration` | Public | registerShopkeeper | DONE | DONE | PASS |
| AUTH-05 | OTP verification | `/verify-account` | `auth_05_otp_verification` | Public | verifyContactOtp | DONE | DONE | PASS |
| AUTH-06 | Forgot password | `/forgot-password` | `auth_06_forgot_password` | Public | requestPasswordReset | DONE | DONE | PASS |
| AUTH-07 | Reset password | `/reset-password` | `auth_07_reset_password` | Public | resetPassword | DONE | DONE | PASS |
| AUTH-08 | Account activation | `/account-activation` | `auth_08_account_activation` | Public | chemist status guidance | DONE | N/A | PASS |
| AUTH-09 | Session expired | `/session-expired` | `auth_09_session_expired` | Public | clears local session | DONE | N/A | PASS |
| AUTH-10 | Access denied | `/access-denied` | `auth_10_access_denied` | Public | RBAC guidance | DONE | N/A | PASS |
| AUTH-11 | Logout confirmation | `/logout` | `mobile_auth_11_logout_confirmation` | Public | logout | DONE | DONE | PASS |
| COM-01 | Notifications inbox | `/dashboard/notifications` | `com_01_notifications_inbox` | All authenticated | myNotifications | DONE | DONE | PASS |
| COM-02 | Notification detail | `/dashboard/notifications/[id]` | `com_02_notification_detail` | All authenticated | notification/markNotificationRead | DONE | DONE | PASS |
| COM-03 | Activity timeline | `/dashboard/activity` | `com_03_activity_timeline` | All authenticated | activityTimeline | DONE | DONE | PASS |
| ACC-01 | Profile | `/dashboard/profile` | `acc_01_profile` | All authenticated | me | DONE | DONE | PASS |
| ACC-02 | Edit profile | `/dashboard/profile/edit` | `acc_02_edit_profile` | All authenticated | updateMyProfile | DONE | DONE | PASS |
| ACC-03 | Change password | `/dashboard/profile/password` | `acc_03_change_password` | All authenticated | changePassword | DONE | DONE | PASS |
| ACC-04 | App settings | `/dashboard/settings` | `acc_04_app_settings` | All authenticated | me | DONE | N/A | PASS |
| ACC-05 | Language selection | `/dashboard/settings/language` | `acc_05_language_selection` | All authenticated | device preference | DONE | N/A | PASS |
| ACC-06 | Device and permissions | `/dashboard/settings/permissions` | `acc_06_device_permissions` | All authenticated | browser permissions | DONE | N/A | PASS |
| SUP-01 | Help centre | `/help` | `sup_01_help_centre` | All | static | DONE | N/A | PASS |
| SUP-02 | Contact support | `/contact` | `sup_02_contact_support` | All | local inbox until ticketing API | DONE | PARTIAL | PASS |
| SUP-03 | Complaint / support ticket | `/support/tickets` | `sup_03_complaint_ticket` | All | local inbox until ticketing API | DONE | PARTIAL | PASS |
| LEG-01 | Privacy policy | `/privacy` | `leg_01_privacy_policy` | Public | none | DONE | N/A | PASS |
| LEG-02 | Terms and conditions | `/terms` | `leg_02_terms_and_conditions` | Public | none | DONE | N/A | PASS |
| SYS-01 | Maintenance screen | `/maintenance` | `sys_01_maintenance` | Public | /health | DONE | DONE | PASS |
| SYS-02 | Offline screen | `/offline` | `sys_02_offline` | Public | health guidance | DONE | N/A | PASS |
| SYS-03 | Update required | `/update-required` | `sys_03_update_required` | Public | client version guidance | DONE | N/A | PASS |
| SA-01 | Super Admin dashboard | `/dashboard/super-admin` | `sa_01_super_admin_dashboard` | SUPER_ADMIN | operationsDashboard/salesSummaryReport | DONE | DONE | PASS |
| SA-02 | Business overview | `/dashboard/super-admin/business` | `sa_02_business_overview` | SUPER_ADMIN | salesSummaryReport | DONE | DONE | PASS |
| SA-03 | Sales analytics | `/dashboard/super-admin/sales` | `sa_03_sales_analytics` | SUPER_ADMIN | salesSummaryReport | DONE | DONE | PASS |
| SA-04 | Purchase analytics | `/dashboard/super-admin/purchases` | `sa_04_purchase_analytics` | SUPER_ADMIN | purchaseOrders | DONE | DONE | PASS |
| SA-05 | Inventory overview | `/dashboard/super-admin/inventory` | `sa_05_inventory_overview` | SUPER_ADMIN | inventoryHealthReport | DONE | DONE | PASS |
| SA-06 | Expiry overview | `/dashboard/super-admin/expiry` | `sa_06_expiry_overview` | SUPER_ADMIN | expiryAlerts | DONE | DONE | PASS |
| SA-07 | Order monitoring | `/dashboard/super-admin/orders` | `sa_07_order_monitoring` | SUPER_ADMIN | orders | DONE | DONE | PASS |
| SA-08 | Delivery monitoring | `/dashboard/super-admin/deliveries` | `sa_08_delivery_monitoring` | SUPER_ADMIN | deliveries | DONE | DONE | PASS |
| SA-09 | Retailer directory | `/dashboard/super-admin/retailers` | `sa_09_retailer_directory` | SUPER_ADMIN | shopkeepers | DONE | DONE | PASS |
| SA-10 | Retailer details | `/dashboard/super-admin/retailers/[id]` | `sa_10_retailer_details` | SUPER_ADMIN | shopkeepers/chemistStatementReport | DONE | DONE | PASS |
| SA-11 | Staff directory | `/dashboard/users` | `sa_11_staff_directory` | SUPER_ADMIN | users | DONE | DONE | PASS |
| SA-12 | Staff details | `/dashboard/users/[id]` | `sa_12_staff_details` | SUPER_ADMIN | user | DONE | DONE | PASS |
| SA-13 | Create user | `/dashboard/users/create` | `sa_13_create_user` | SUPER_ADMIN | createUser | DONE | DONE | PASS |
| SA-14 | Role management | `/dashboard/users/roles` | `sa_14_role_management` | SUPER_ADMIN | updateUserRole | DONE | DONE | PASS |
| SA-15 | Permission management | `/dashboard/users/permissions` | `sa_15_permission_management` | SUPER_ADMIN | RBAC matrix (read-only) | DONE | N/A | PASS |
| SA-16 | Financial overview | `/dashboard/super-admin/finance` | `sa_16_financial_overview` | SUPER_ADMIN | customerOutstanding | DONE | DONE | PASS |
| SA-17 | Ledger overview | `/dashboard/ledger` | `sa_17_ledger_overview` | SUPER_ADMIN | payments | DONE | DONE | PASS |
| SA-18 | GST reports | `/dashboard/reports/gst` | `sa_18_gst_reports` | SUPER_ADMIN | salesSummaryReport | DONE | DONE | PASS |
| SA-19 | Audit logs | `/dashboard/audit` | `sa_19_audit_logs` | SUPER_ADMIN | activityTimeline | DONE | DONE | PASS |
| SA-20 | System settings | `/dashboard/system/settings` | `sa_20_system_settings` | SUPER_ADMIN | systemConfigs | DONE | DONE | PASS |
| SA-21 | Warehouse / branch management | `/dashboard/system/warehouses` | `sa_21_warehouse_branch_management` | SUPER_ADMIN | warehouses | DONE | DONE | PASS |
| SA-22 | Tax settings | `/dashboard/system/tax` | `sa_22_tax_settings` | SUPER_ADMIN | taxConfigurations | DONE | DONE | PASS |
| SA-23 | Notification settings | `/dashboard/system/notifications` | `sa_23_notification_settings` | SUPER_ADMIN | myNotifications | DONE | DONE | PASS |
| SA-24 | Integrations | `/dashboard/system/integrations` | `sa_24_integrations` | SUPER_ADMIN | blocked EmptyState | DONE | BLOCKED | PASS |
| SA-25 | System health | `/dashboard/system/health` | `sa_25_system_health` | SUPER_ADMIN | /health | DONE | DONE | PASS |
| SA-26 | Backup management | `/dashboard/system/backups` | `sa_26_backup_management` | SUPER_ADMIN | blocked EmptyState | DONE | BLOCKED | PASS |
| SA-27 | Security management | `/dashboard/system/security` | `sa_27_security_management` | SUPER_ADMIN | users/systemConfigs | DONE | DONE | PASS |
| OA-01 | Operations dashboard | `/dashboard` | `oa_01_operations_dashboard` | ADMIN | operationsDashboard/orders/shopkeepers | DONE | DONE | PASS |
| OA-02 | Order management | `/dashboard/orders` | `oa_02_order_management` | ADMIN | orders | DONE | DONE | PASS |
| OA-03 | Order details | `/dashboard/orders/[id]` | `oa_03_order_details` | ADMIN | order | DONE | DONE | PASS |
| OA-04 | Pending orders | `/dashboard/pending-orders` | `oa_04_pending_orders` | ADMIN | orders | DONE | DONE | PASS |
| OA-05 | Retailer directory | `/dashboard/retailers` | `oa_05_retailer_directory` | ADMIN | shopkeepers | DONE | DONE | PASS |
| OA-06 | Add retailer | `/dashboard/retailers/create` | `oa_06_add_retailer` | ADMIN | registerShopkeeper | DONE | DONE | PASS |
| OA-07 | Retailer verification | `/dashboard/retailer-verification` | `oa_07_retailer_verification` | ADMIN | shopkeepers/reviewChemist | DONE | DONE | PASS |
| OA-08 | Retailer details | `/dashboard/retailers/[id]` | `oa_08_retailer_details` | ADMIN | shopkeeper/chemistStatementReport | DONE | DONE | PASS |
| OA-09 | Credit limit management | `/dashboard/credit-limits` | `oa_09_credit_limit_management` | ADMIN | shopkeepers/updateChemistCreditLimit | DONE | DONE | PASS |
| OA-10 | Outstanding payments | `/dashboard/payments` | `oa_10_outstanding_payments` | ADMIN | customerOutstanding/payments | DONE | DONE | PASS |
| OA-11 | Staff directory | `/dashboard/staff` | `oa_11_staff_directory` | ADMIN | users | DONE | DONE | PASS |
| OA-12 | Add staff | `/dashboard/staff/create` | `oa_12_add_staff` | ADMIN | createUser | DONE | DONE | PASS |
| OA-13 | Staff details | `/dashboard/staff/[id]` | `oa_13_staff_details` | ADMIN | user | DONE | DONE | PASS |
| OA-14 | Delivery assignment | `/dashboard/deliveries` | `oa_14_delivery_assignment` | ADMIN | deliveries/assignDelivery | DONE | DONE | PASS |
| OA-15 | Delivery tracking | `/dashboard/deliveries/tracking` | `oa_15_delivery_tracking` | ADMIN | deliveries | DONE | DONE | PASS |
| OA-16 | Delivery history | `/dashboard/deliveries/history` | `oa_16_delivery_history` | ADMIN | deliveries | DONE | DONE | PASS |
| OA-17 | Product catalogue | `/dashboard/products` | `oa_17_product_catalogue` | ADMIN | products | DONE | DONE | PASS |
| OA-18 | Inventory overview | `/dashboard/inventory` | `oa_18_inventory_overview` | ADMIN | stockBatches | DONE | DONE | PASS |
| OA-19 | Expiry monitoring | `/dashboard/expiry` | `oa_19_expiry_monitoring` | ADMIN | expiryAlerts | DONE | DONE | PASS |
| OA-20 | Payment collection overview | `/dashboard/payments/collections` | `oa_20_payment_collection_overview` | ADMIN | payments | DONE | DONE | PASS |
| OA-21 | Sales reports | `/dashboard/reports/sales` | `oa_21_sales_reports` | ADMIN | salesSummaryReport | DONE | DONE | PASS |
| OA-22 | Purchase reports | `/dashboard/reports/purchases` | `oa_22_purchase_reports` | ADMIN | purchaseOrders | DONE | DONE | PASS |
| OA-23 | Stock reports | `/dashboard/reports/stock` | `oa_23_stock_reports` | ADMIN | inventoryHealthReport | DONE | DONE | PASS |
| OA-24 | GST reports | `/dashboard/reports/gst` | `oa_24_gst_reports` | ADMIN | salesSummaryReport | DONE | DONE | PASS |
| OA-25 | Notifications | `/dashboard/notifications` | `oa_25_notifications` | ADMIN | myNotifications | DONE | DONE | PASS |
| WH-01 | Warehouse dashboard | `/dashboard/warehouse` | `wh_01_warehouse_dashboard` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-02 | Product catalogue | `/dashboard/products` | `wh_02_product_catalogue` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-03 | Product details | `/dashboard/products/[id]` | `wh_03_product_details` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-04 | Add product | `/dashboard/products/create` | `wh_04_add_product` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-05 | Edit product | `/dashboard/products/[id]/edit` | `wh_05_edit_product` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-06 | Categories | `/dashboard/categories` | `wh_06_categories` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-07 | Manufacturers | `/dashboard/manufacturers` | `wh_07_manufacturers` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-08 | Inventory dashboard | `/dashboard/inventory` | `wh_08_inventory_dashboard` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-09 | Batch inventory | `/dashboard/batches` | `wh_09_batch_inventory` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-10 | Batch details | `/dashboard/batches/[id]` | `wh_10_batch_details` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-11 | Add batch | `/dashboard/batches/create` | `wh_11_add_batch` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-12 | Barcode scanner | `/dashboard/warehouse/scanner` | `wh_12_barcode_scanner` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | BLOCKED | BLOCKED | BLOCKED |
| WH-13 | Stock inward | `/dashboard/inventory/inward` | `wh_13_stock_inward` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-14 | Supplier purchase entry | `/dashboard/purchases/create` | `wh_14_supplier_purchase_entry` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-15 | Supplier directory | `/dashboard/suppliers` | `wh_15_supplier_directory` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-16 | Purchase details | `/dashboard/purchases/[id]` | `wh_16_purchase_details` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-17 | Stock adjustment | `/dashboard/inventory/adjustments` | `wh_17_stock_adjustment` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-18 | Stock audit | `/dashboard/inventory/stock-audit` | `wh_18_stock_audit` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-19 | Expiry management | `/dashboard/expiry` | `wh_19_expiry_management` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-20 | Low stock | `/dashboard/inventory/low-stock` | `wh_20_low_stock` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-21 | Stock movement | `/dashboard/inventory/movements` | `wh_21_stock_movement` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-22 | New orders queue | `/dashboard/orders/pending` | `wh_22_new_orders_queue` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-23 | Order details | `/dashboard/orders/[id]` | `wh_23_order_details` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-24 | FEFO allocation | `/dashboard/orders/[id]/allocate` | `wh_24_fefo_allocation` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-25 | Picking list | `/dashboard/orders/picking` | `wh_25_picking_list` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-26 | Picking verification | `/dashboard/orders/picking/[id]` | `wh_26_picking_verification` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-27 | Packing | `/dashboard/orders/packing` | `wh_27_packing` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-28 | Packed orders | `/dashboard/orders/packed` | `wh_28_packed_orders` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-29 | Delivery assignment | `/dashboard/deliveries/assignments` | `wh_29_delivery_assignment` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-30 | Delivery challan | `/dashboard/challans/create` | `wh_30_delivery_challan` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-31 | Challan details | `/dashboard/challans/[id]` | `wh_31_challan_details` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-32 | Challan returns | `/dashboard/challans/returns` | `wh_32_challan_returns` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-33 | GST invoice generation | `/dashboard/invoices/create` | `wh_33_gst_invoice_generation` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-34 | Invoice details | `/dashboard/invoices/[id]` | `wh_34_invoice_details` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-35 | Invoice PDF preview | `/dashboard/invoices/[id]/print` | `wh_35_invoice_pdf_preview` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-36 | Invoice returns | `/dashboard/returns` | `wh_36_invoice_returns` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-37 | Credit note | `/dashboard/credit-notes` | `wh_37_credit_note` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-38 | Advance payment entry | `/dashboard/payments/advance` | `wh_38_advance_payment_entry` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-39 | Payment collection | `/dashboard/payments` | `wh_39_payment_collection` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| WH-40 | Retailer ledger | `/dashboard/ledger` | `wh_40_retailer_ledger` | WAREHOUSE | products/stockBatches/warehouseQueue/purchaseOrders/goodsReceipts/invoices | PASS | PASS | PASS |
| DB-01 | Delivery dashboard | `/dashboard/deliveries/my-runs` | `mobile_db_01_delivery_dashboard` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-02 | Assigned deliveries | `/dashboard/deliveries/assigned` | `mobile_db_02_assigned_deliveries` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-03 | Delivery details | `/dashboard/deliveries/[id]` | `mobile_db_03_delivery_details` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-04 | Pickup verification | `/dashboard/deliveries/[id]/pickup` | `mobile_db_04_pickup_verification` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-05 | Pickup confirmation | `/dashboard/deliveries/[id]/pickup-confirm` | `mobile_db_05_pickup_confirmation` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-06 | Route map | `/dashboard/deliveries/routes` | `mobile_db_06_route_map` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | BLOCKED | BLOCKED | BLOCKED |
| DB-07 | Delivery stops | `/dashboard/deliveries/[id]/stops` | `mobile_db_07_delivery_stops` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-08 | Shop contact | `/dashboard/deliveries/[id]/contact` | `mobile_db_08_shop_contact` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-09 | In transit | `/dashboard/deliveries/[id]/in-transit` | `mobile_db_09_in_transit` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-10 | Arrival confirmation | `/dashboard/deliveries/[id]/arrive` | `mobile_db_10_arrival_confirmation` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-11 | Item verification | `/dashboard/deliveries/[id]/verify` | `mobile_db_11_item_verification` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-12 | POD signature | `/dashboard/deliveries/[id]/pod` | `mobile_db_12_pod_signature` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-13 | Shop stamp / photo | `/dashboard/deliveries/[id]/evidence` | `mobile_db_13_shop_stamp_photo` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-14 | Delivery confirmation | `/dashboard/deliveries/[id]/confirm` | `mobile_db_14_delivery_confirmation` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-15 | Failed delivery | `/dashboard/deliveries/[id]/failed` | `mobile_db_15_failed_delivery` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-16 | Cash collection | `/dashboard/deliveries/[id]/cash` | `mobile_db_16_cash_collection` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-17 | UPI collection | `/dashboard/deliveries/[id]/upi` | `mobile_db_17_upi_collection` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-18 | Collection summary | `/dashboard/deliveries/collections` | `mobile_db_18_collection_summary` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-19 | Handover summary | `/dashboard/deliveries/handover` | `mobile_db_19_handover_summary` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-20 | Delivery history | `/dashboard/deliveries/history` | `mobile_db_20_delivery_history` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| DB-21 | Delivery profile | `/dashboard/profile` | `mobile_db_21_delivery_profile` | DELIVERY | myDeliveries/confirmDeliveryPickup/submitProofOfDelivery | PASS | PASS | PASS |
| RS-01 | Chemist home | `/dashboard/chemist` | `mobile_rs_01_chemist_home` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-02 | Medicine catalogue | `/dashboard/catalogue` | `mobile_rs_02_medicine_catalogue` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-03 | Search results | `/dashboard/catalogue/search` | `mobile_rs_03_search_results` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-04 | Category listing | `/dashboard/catalogue/categories` | `mobile_rs_04_category_listing` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-05 | Medicine details | `/dashboard/catalogue/[id]` | `mobile_rs_05_medicine_details` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-06 | Trade price details | `/dashboard/catalogue/[id]/pricing` | `mobile_rs_06_trade_price_details` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-07 | Schemes and offers | `/dashboard/schemes` | `mobile_rs_07_schemes_and_offers` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-08 | Availability | `/dashboard/catalogue/[id]/availability` | `mobile_rs_08_availability` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-09 | Cart | `/dashboard/cart` | `mobile_rs_09_cart` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-10 | Quantity selection | `/dashboard/cart/quantity` | `mobile_rs_10_quantity_selection` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-11 | Order summary | `/dashboard/checkout` | `mobile_rs_11_order_summary` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-12 | Credit availability | `/dashboard/checkout/credit` | `mobile_rs_12_credit_availability` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-13 | Place order | `/dashboard/checkout/place` | `mobile_rs_13_place_order` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-14 | Order confirmation | `/dashboard/orders/confirmation` | `mobile_rs_14_order_confirmation` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-15 | My orders | `/dashboard/my-orders` | `mobile_rs_15_my_orders` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-16 | Order details | `/dashboard/my-orders/[id]` | `mobile_rs_16_order_details` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-17 | Live order tracking | `/dashboard/my-orders/[id]/tracking` | `mobile_rs_17_live_order_tracking` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-18 | Delivery tracking | `/dashboard/my-orders/[id]/delivery` | `mobile_rs_18_delivery_tracking` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-19 | Delivery confirmation | `/dashboard/my-orders/[id]/delivered` | `mobile_rs_19_delivery_confirmation` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-20 | Invoice list | `/dashboard/my-invoices` | `mobile_rs_20_invoice_list` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-21 | Invoice details | `/dashboard/my-invoices/[id]` | `mobile_rs_21_invoice_details` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-22 | Invoice download | `/dashboard/my-invoices/[id]/print` | `mobile_rs_22_invoice_download` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-23 | Payment history | `/dashboard/my-payments` | `mobile_rs_23_payment_history` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-24 | Outstanding balance | `/dashboard/my-account/outstanding` | `mobile_rs_24_outstanding_balance` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-25 | Credit limit details | `/dashboard/my-account/credit` | `mobile_rs_25_credit_limit_details` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-26 | Ledger | `/dashboard/my-account/ledger` | `mobile_rs_26_ledger` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-27 | Account statement | `/dashboard/my-account/statement` | `mobile_rs_27_account_statement` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-28 | Shop profile | `/dashboard/my-account/shop` | `mobile_rs_28_shop_profile` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-29 | Drug license details | `/dashboard/my-account/drug-license` | `mobile_rs_29_drug_license_details` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-30 | GSTIN details | `/dashboard/my-account/gstin` | `mobile_rs_30_gstin_details` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | LIVE | LIVE | PASS |
| RS-31 | Support / complaint | `/dashboard/support` | `mobile_rs_31_support_complaint` | SHOPKEEPER | products/orders/invoices/placeOrder/chemistStatementReport | PARTIAL | PARTIAL | PARTIAL |
