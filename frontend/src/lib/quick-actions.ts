export interface QuickAction {
  href: string;
  label: string;
  hotkey?: string;
}

const ADMIN_ACTIONS: QuickAction[] = [
  { href: "/dashboard/pending-orders", label: "Pending orders", hotkey: "P" },
  { href: "/dashboard/retailer-verification", label: "Retailer verification", hotkey: "V" },
  { href: "/dashboard/deliveries", label: "Deliveries", hotkey: "D" },
  { href: "/dashboard/credit-limits", label: "Credit limits", hotkey: "C" },
  { href: "/dashboard/inventory", label: "Inventory", hotkey: "I" },
  { href: "/dashboard/reports", label: "Reports", hotkey: "R" },
  { href: "/dashboard/invoices", label: "Invoices", hotkey: "N" },
];

const WAREHOUSE_ACTIONS: QuickAction[] = [
  { href: "/dashboard/orders/pending", label: "Pending queue", hotkey: "P" },
  { href: "/dashboard/orders/picking", label: "Picking", hotkey: "K" },
  { href: "/dashboard/inventory/inward", label: "Inward GRN", hotkey: "G" },
  { href: "/dashboard/inventory", label: "Inventory", hotkey: "I" },
  { href: "/dashboard/batches", label: "Batches", hotkey: "B" },
  { href: "/dashboard/challans/create", label: "Challans", hotkey: "H" },
  { href: "/dashboard/expiry", label: "Expiry", hotkey: "E" },
];

/** Contextual rails for high-traffic module pages. */
export const MODULE_QUICK_ACTIONS: Record<string, QuickAction[]> = {
  inventory: [
    { href: "/dashboard/inventory/inward", label: "Inward GRN" },
    { href: "/dashboard/inventory/adjustments", label: "Adjustments" },
    { href: "/dashboard/expiry", label: "Expiry alerts" },
    { href: "/dashboard/inventory/low-stock", label: "Low stock" },
    { href: "/dashboard/batches", label: "Batches" },
  ],
  orders: [
    { href: "/dashboard/orders/pending", label: "Pending" },
    { href: "/dashboard/orders/picking", label: "Picking" },
    { href: "/dashboard/orders/packing", label: "Packing" },
    { href: "/dashboard/orders/packed", label: "Packed" },
    { href: "/dashboard/deliveries/assignments", label: "Assign delivery" },
  ],
  products: [
    { href: "/dashboard/products/create", label: "Add product" },
    { href: "/dashboard/categories", label: "Categories" },
    { href: "/dashboard/manufacturers", label: "Manufacturers" },
    { href: "/dashboard/inventory", label: "Inventory" },
  ],
  retailers: [
    { href: "/dashboard/retailers/create", label: "Add retailer" },
    { href: "/dashboard/retailer-verification", label: "Verification" },
    { href: "/dashboard/credit-limits", label: "Credit limits" },
    { href: "/dashboard/payments", label: "Outstanding" },
  ],
  invoices: [
    { href: "/dashboard/invoices/create", label: "Create invoice" },
    { href: "/dashboard/challans/create", label: "Create challan" },
    { href: "/dashboard/credit-notes", label: "Credit notes" },
    { href: "/dashboard/returns", label: "Returns" },
  ],
  deliveries: [
    { href: "/dashboard/deliveries/assignments", label: "Assignments" },
    { href: "/dashboard/deliveries/tracking", label: "Tracking" },
    { href: "/dashboard/deliveries/history", label: "History" },
    { href: "/dashboard/payments/collections", label: "Collections" },
  ],
};

const STAFF_ROLES_WITH_RAIL = new Set(["SUPER_ADMIN", "ADMIN", "WAREHOUSE"]);

export function roleSupportsQuickRail(role: string): boolean {
  return STAFF_ROLES_WITH_RAIL.has(role);
}

export function quickActionsForRole(role: string): QuickAction[] {
  if (role === "WAREHOUSE") return WAREHOUSE_ACTIONS;
  if (role === "ADMIN" || role === "SUPER_ADMIN") return ADMIN_ACTIONS;
  return [];
}
