"""Hand-written GraphQL types that are not 1:1 with a table: scalars, API-only enums, payloads, reports and all input types.
Record types for tables with gql="..." and Connection types are generated from the schema spec."""

CUSTOM_SDL = r'''
scalar Decimal
scalar DateTime
scalar Date
scalar JSON

type PageInfo { endCursor: String hasNextPage: Boolean! }

enum SortDirection { ASC DESC }
enum ReviewDecision { APPROVE REJECT }
enum KycDecision { APPROVE REJECT ON_HOLD }
enum OfferResponse { ACCEPT DECLINE }
enum DashboardKind { OPERATIONS FINANCE INVENTORY DELIVERY RETAIL }
enum ReturnKind { CHALLAN INVOICE }
enum SyncEventType { MILESTONE VERIFICATION POD FAILED_DELIVERY COLLECTION }
enum SyncOutcome { APPLIED DUPLICATE REJECTED }

input ListFilter {
  ids: [ID!] search: String statuses: [String!] warehouseId: ID shopId: ID productId: ID userId: ID
  categoryId: ID manufacturerId: ID dateFrom: Date dateTo: Date
}

# ---------------------------------------------------------------- payloads and views
type AuthPayload {
  accessToken: String!
  accessTokenExpiresAt: DateTime!
  "Null for web clients: the refresh token is delivered as an HttpOnly cookie (ADR-0112)."
  refreshToken: String
  user: User!
  shop: Shop
  permissions: [String!]!
  mustChangePassword: Boolean!
}
type RegistrationPayload { challengeId: ID! shopId: ID! destinationMasked: String! }
type GrantedPermission { permission: Permission! scopeRule: ScopeRule! }
type RoleWithPermissions { role: Role! permissions: [GrantedPermission!]! groups: [PermissionGroup!]! }
type PermissionCatalogue { userId: ID! role: RoleCode! shopId: ID permissions: [GrantedPermission!]! scopes: [UserScopeAssignment!]! groups: [PermissionGroup!]! }
type UploadTarget { fileId: ID! method: String! uploadUrl: String! headers: JSON expiresAt: DateTime! }
type TradeAccessPolicy {
  shopId: ID! kycStatus: KycStatus! tradeHold: Boolean! holdReason: String
  canViewPrices: Boolean! canOrder: Boolean! canUseCredit: Boolean! blockedReasons: [String!]!
}
type LedgerPage {
  entries: [LedgerEntry!]! pageInfo: PageInfo!
  currentBalance: Decimal! reservedAmount: Decimal! creditLimit: Decimal availableCredit: Decimal paymentTermsDays: Int
  activeHolds: [CreditHold!]!
}
type CatalogueReference { categories: [Category!]! manufacturers: [Manufacturer!]! brands: [Brand!]! }
type PublicProduct { id: ID! name: String! genericName: String manufacturerName: String brandName: String categoryName: String packLabel: String }
type PublicProductConnection { nodes: [PublicProduct!]! pageInfo: PageInfo! }
type InventorySummary { product: Product! onHand: Int! reserved: Int! quarantined: Int! available: Int! nearExpiryQty: Int! }
type InventorySummaryConnection { nodes: [InventorySummary!]! pageInfo: PageInfo! }
type ReportColumn { key: String! label: String! type: String! }
type ReportTable { columns: [ReportColumn!]! rows: [JSON!]! generatedAt: DateTime! truncated: Boolean! }
type ReorderStatus { floor: ReorderFloor! product: Product! available: Int! belowFloor: Boolean! }
type ScopePolicy { warehouses: [Warehouse!]! branchIds: [ID!]! activeWarehouseId: ID }
type RiderDashboard {
  profile: RiderProfile offers: [TripOffer!]! currentTrip: DeliveryTrip earnings: [RiderEarning!]! totalAccrued: Decimal! totalPaid: Decimal!
}
type DeliveryMonitor { activeTrips: [DeliveryTrip!]! lateStops: [DeliveryStop!]! failedStops: [DeliveryStop!]! counts: JSON! }
type SyncResult { clientEventId: ID! outcome: SyncOutcome! errorCode: String message: String }
type DeliveryStatusEvent { orderId: ID! status: OrderStatus! stopStatus: StopStatus occurredAt: DateTime! }
type ReturnInspectionResult { returnKind: ReturnKind! salesReturn: SalesReturn challanReturn: ChallanReturn acceptedUnits: Int! }
type SettingsPayload { taxRates: [TaxRate!]! settings: [SystemSetting!]! }
type ClientConfig { maintenanceMode: Boolean! minimumAppVersion: String flags: JSON! }
type TrackingStatus { status: OrderStatus! stopStatus: StopStatus updatedAt: DateTime! estimatedAt: DateTime }
type MetricTile { key: String! label: String! value: Decimal! unit: String trend: Decimal }
type MetricPoint { x: String! y: Decimal! }
type MetricSeries { key: String! label: String! points: [MetricPoint!]! }
type DashboardMetrics { kind: DashboardKind! generatedAt: DateTime! tiles: [MetricTile!]! series: [MetricSeries!]! }
type ComponentHealth { name: String! ok: Boolean! detail: String checkedAt: DateTime! }
type SystemHealth {
  components: [ComponentHealth!]! recentJobs: [JobRun!]! outboxPending: Int! outboxOldestAgeSeconds: Int
  backupLastSuccessAt: DateTime securityEvents24h: JSON!
}

extend type User { roleCode: RoleCode! }
extend type Product { currentTradePrice: Decimal available: Int }
extend type Shop { creditAccount: CreditAccount currentCreditTerms: CreditTerms }
extend type Invoice { balance: InvoiceBalance }

# ---------------------------------------------------------------- inputs
input PermissionGrantInput { permissionId: ID! scopeRule: ScopeRule! }
input ScopeAssignmentInput { scopeType: ScopeType! branchId: ID warehouseId: ID }
input CreateUserInput {
  email: String phone: String displayName: String! roleCode: RoleCode! permissionGroupIds: [ID!] scopes: [ScopeAssignmentInput!]
}
input UpdateUserInput { expectedVersion: Int! displayName: String email: String phone: String roleCode: RoleCode permissionGroupIds: [ID!] }
input UpdateMyProfileInput { expectedVersion: Int! displayName: String email: String phone: String locale: Locale }
input InviteShopMemberInput { displayName: String! phone: String email: String }
input RegisterChemistInput {
  ownerName: String! phone: String! email: String password: String! shopLegalName: String! acceptedTermsVersion: String!
}
input ShopDraftInput { legalName: String tradeName: String gstin: String pan: String phone: String email: String }
input LicenceInput { licenceType: LicenceType! licenceNo: String! issuedOn: Date validUntil: Date isPrimary: Boolean }
input DeliveryAddressInput {
  id: ID shopId: ID addressType: AddressType! line1: String! line2: String landmark: String city: String! stateCode: String! pincode: String!
  latitude: Decimal longitude: Decimal isDefault: Boolean
}
input OnboardingStepInput {
  kycCaseId: ID! step: Int! expectedVersion: Int shop: ShopDraftInput licences: [LicenceInput!] addresses: [DeliveryAddressInput!]
}
input DocumentDecisionInput { kycDocumentId: ID! review: DocReview! note: String }
input ReviewKycInput { kycCaseId: ID! decision: KycDecision! reason: String documentDecisions: [DocumentDecisionInput!] }
input RiderDocumentInput { fileId: ID! documentType: RiderDocType! }
input RiderOnboardingInput {
  vehicleType: VehicleType! vehicleNumber: String drivingLicenceNo: String! homeWarehouseId: ID documents: [RiderDocumentInput!]!
}
input ShopProfileChangeInput { changeGroup: ChangeGroup! proposed: JSON! }
input ProductInput {
  id: ID expectedVersion: Int sku: String! name: String! genericName: String manufacturerId: ID! brandId: ID categoryId: ID! hsnCode: String!
  taxRateId: ID! packLabel: String unitsPerPack: Int! mrp: Decimal! minDispatchShelfLifeDays: Int drugSchedule: DrugSchedule
  requiresColdChain: Boolean barcode: String description: String status: ProductStatus
}
input CategoryInput { id: ID parentId: ID name: String! slug: String! sortOrder: Int status: ActiveStatus }
input BrandInput { id: ID name: String! status: ActiveStatus }
input ManufacturerInput { id: ID name: String! status: ActiveStatus brands: [BrandInput!] }
input SchemeInput {
  id: ID code: String! name: String! schemeType: SchemeType! productId: ID! minQty: Int! discountPct: Decimal bonusQty: Int warehouseId: ID
  validFrom: DateTime! validTo: DateTime status: SchemeStatus
}
input SupplierInput {
  id: ID expectedVersion: Int code: String! name: String! gstin: String pan: String drugLicenceNo: String contactName: String phone: String
  email: String addressLine1: String city: String stateCode: String paymentTermsDays: Int status: SupplierStatus
}
input PurchaseOrderItemInput { productId: ID! orderedQty: Int! unitCost: Decimal! taxRateId: ID! }
input PurchaseOrderInput {
  supplierId: ID! warehouseId: ID! expectedDate: Date notes: String submitForApproval: Boolean items: [PurchaseOrderItemInput!]!
}
input GoodsReceiptLineInput {
  productId: ID! batchNo: String! manufacturedOn: Date expiryDate: Date! mrp: Decimal receivedQty: Int! acceptedQty: Int! rejectedQty: Int!
  unitCost: Decimal poItemId: ID note: String
}
input SupplierPurchaseInput {
  warehouseId: ID! supplierId: ID! purchaseOrderId: ID supplierInvoiceNo: String! supplierInvoiceDate: Date!
  shelfLifeOverrideReason: String lines: [GoodsReceiptLineInput!]!
}
input ReceiptDiscrepancyInput { goodsReceiptId: ID! goodsReceiptItemId: ID discrepancyType: DiscrepancyType! quantity: Int! note: String }
input ZoneInput { code: String! name: String! zoneType: ZoneType! }
input WarehouseInput {
  expectedVersion: Int code: String! name: String! branchId: ID! gstRegistrationId: ID! stateCode: String! pincode: String addressLine1: String
  city: String phone: String status: WhStatus zones: [ZoneInput!] servicePincodes: [String!]
}
input WarehousePolicyInput {
  expectedVersion: Int! reservationTimeoutMinutes: Int nearExpiryDays: Int minReceiptShelfLifeDays: Int allowPartialFulfilment: Boolean
}
input StockAdjustmentInput {
  warehouseId: ID! batchId: ID! direction: AdjDirection! quantity: Int! reasonCode: AdjReason! note: String
}
input QuarantineInput { warehouseId: ID! batchId: ID! quantity: Int! reason: QuarantineReason! note: String }
input TransferItemInput { batchId: ID! quantity: Int! }
input StockTransferInput { fromWarehouseId: ID! toWarehouseId: ID! note: String items: [TransferItemInput!]! }
input TransferReceiptLineInput { batchId: ID! receivedQty: Int! discrepancyReason: String }
input StockCountInput { batchId: ID! countedQty: Int! }
input PickLineInput { reservationId: ID! pickedQty: Int! shortReason: String }
input PackageItemInput { orderItemId: ID! batchId: ID! quantity: Int! }
input PackageInput { barcode: String weightGrams: Int items: [PackageItemInput!]! }
input CreateOrderInput {
  quoteId: ID! paymentMode: PaymentMode! deliveryAddressId: ID! shopId: ID onBehalfReason: String notes: String acceptChangedTotals: Boolean
}
input AmendLineInput { orderItemId: ID! newQuantity: Int! }
input AmendOrderInput { expectedVersion: Int! reason: String! lines: [AmendLineInput!]! }
input AllocationInput { invoiceId: ID! amount: Decimal! }
input RecordPaymentInput {
  shopId: ID! amount: Decimal! method: PaymentMethod! utr: String chequeNo: String receivedOn: Date! source: PaymentSource!
  stopId: ID collectionClientEventId: ID allocations: [AllocationInput!] note: String
}
input TaxRateInput { id: ID code: String! name: String! rate: Decimal! effectiveFrom: Date! effectiveTo: Date }
input SettingInput { key: String! value: JSON! expectedVersion: Int }
input SettingsUpdateInput { taxRates: [TaxRateInput!] settings: [SettingInput!] reason: String! }
input AssignTripInput {
  warehouseId: ID! orderIds: [ID!]! riderUserId: ID plannedDate: Date! vehicleNumber: String offerExpiresInMinutes: Int
}
input MilestoneInput {
  tripId: ID! stopId: ID milestoneType: MilestoneType! latitude: Decimal longitude: Decimal occurredAt: DateTime! clientEventId: ID!
}
input VerifiedItemInput { orderItemId: ID! batchId: ID! qtyDelivered: Int! qtyRejected: Int! rejectReason: String }
input DeliveryVerificationInput {
  stopId: ID! recipientName: String! recipientRole: RecipientRole! itemsVerified: Boolean! discrepancyNote: String
  otpChallengeId: ID otpCode: String items: [VerifiedItemInput!]!
}
input CollectionInput { amount: Decimal! method: CollectionMethod! clientEventId: ID! }
input PodInput {
  stopId: ID! signatureFileId: ID photoFileId: ID! otpVerified: Boolean! deliveredAt: DateTime! latitude: Decimal longitude: Decimal
  evidenceSha256: String! clientEventId: ID! collection: CollectionInput
}
input SyncEventInput { clientEventId: ID! eventType: SyncEventType! payload: JSON! occurredAt: DateTime! }
input ReturnItemInput { lineId: ID! quantity: Int! batchId: ID }
input ChallanReturnInput { challanId: ID! stopId: ID reasonCode: ReturnReason! note: String items: [ReturnItemInput!]! }
input SalesReturnInput { invoiceId: ID! reasonCode: ReturnReason! note: String items: [ReturnItemInput!]! }
input LegacyReturnInput { kind: ReturnKind! challanId: ID invoiceId: ID reasonCode: ReturnReason! note: String items: [ReturnItemInput!]! }
input ApprovedReturnItemInput { salesReturnItemId: ID! approvedQty: Int! }
input DispositionItemInput { itemId: ID! receivedQty: Int! acceptedQty: Int! disposition: Disposition inspectionNote: String }
input DispositionInput { returnKind: ReturnKind! returnId: ID! items: [DispositionItemInput!]! }
input NotificationPreferenceInput { category: NotifCategory! channel: Channel! enabled: Boolean! }
input SupportTicketInput {
  category: TicketCategory! subject: String! body: String! priority: Priority shopId: ID relatedEntityType: String relatedEntityId: ID fileId: ID
}
input AnnouncementInput {
  id: ID title: String! body: String! status: AnnouncementStatus! startsAt: DateTime endsAt: DateTime branchId: ID warehouseId: ID audienceRoles: [RoleCode!]!
}
input PartnerEnquiryInput {
  enquiryType: EnquiryType! name: String! businessName: String email: String phone: String message: String! captchaToken: String
}
input LegalDocumentInput {
  id: ID docType: LegalType! docVersion: String! title: String! content: String! effectiveFrom: Date status: LegalStatus!
}
input OrganizationInput {
  expectedVersion: Int legalName: String! tradeName: String pan: String drugLicenceNo: String email: String phone: String website: String
  addressLine1: String addressLine2: String city: String stateCode: String pincode: String
}
input BranchInput {
  id: ID expectedVersion: Int code: String! name: String! status: ActiveStatus phone: String addressLine1: String city: String stateCode: String pincode: String
}
input GstRegistrationInput { id: ID gstin: String! stateCode: String! legalName: String! address: JSON isActive: Boolean }
'''
