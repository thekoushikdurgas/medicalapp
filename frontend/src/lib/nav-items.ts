export type NavSectionId = "workspace" | "commerce" | "supply" | "admin" | "account";

export interface NavItem {
  href: string;
  label: string;
  roles: string[];
  section: NavSectionId;
  badge?: string;
}

export const NAV_SECTION_LABELS: Record<NavSectionId, string> = {
  workspace: "Workspace",
  commerce: "Commerce",
  supply: "Supply chain",
  admin: "Admin",
  account: "Account",
};

/** Role-filtered left nav — DEMO-style sections, root app routes. */
export const NAV_ITEMS: NavItem[] = [
  {
    href: "/dashboard",
    label: "Dashboard",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "SUPPLIER"],
    section: "workspace",
  },
  {
    href: "/dashboard/super-admin",
    label: "Super Admin",
    roles: ["SUPER_ADMIN"],
    section: "workspace",
  },
  {
    href: "/dashboard/warehouse",
    label: "Warehouse",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE"],
    section: "workspace",
  },
  {
    href: "/dashboard/chemist",
    label: "Chemist home",
    roles: ["SHOPKEEPER"],
    section: "workspace",
  },
  {
    href: "/dashboard/deliveries/my-runs",
    label: "My runs",
    roles: ["DELIVERY"],
    section: "workspace",
  },
  {
    href: "/dashboard/products",
    label: "Products",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"],
    section: "commerce",
  },
  {
    href: "/dashboard/catalogue",
    label: "Catalogue",
    roles: ["SHOPKEEPER"],
    section: "commerce",
  },
  {
    href: "/dashboard/orders",
    label: "Orders",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"],
    section: "commerce",
  },
  {
    href: "/dashboard/my-orders",
    label: "My orders",
    roles: ["SHOPKEEPER"],
    section: "commerce",
  },
  {
    href: "/dashboard/invoices",
    label: "Invoices",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "SHOPKEEPER"],
    section: "commerce",
  },
  {
    href: "/dashboard/my-invoices",
    label: "My invoices",
    roles: ["SHOPKEEPER"],
    section: "commerce",
  },
  {
    href: "/dashboard/inventory",
    label: "Inventory",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE"],
    section: "supply",
  },
  {
    href: "/dashboard/batches",
    label: "Batches",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE"],
    section: "supply",
  },
  {
    href: "/dashboard/deliveries",
    label: "Deliveries",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY"],
    section: "supply",
  },
  {
    href: "/dashboard/payments",
    label: "Payments",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE"],
    section: "supply",
  },
  {
    href: "/dashboard/retailers",
    label: "Retailers",
    roles: ["SUPER_ADMIN", "ADMIN"],
    section: "admin",
  },
  {
    href: "/dashboard/staff",
    label: "Staff",
    roles: ["SUPER_ADMIN", "ADMIN"],
    section: "admin",
  },
  {
    href: "/dashboard/reports",
    label: "Reports",
    roles: ["SUPER_ADMIN", "ADMIN"],
    section: "admin",
  },
  {
    href: "/supplier",
    label: "Supplier Portal",
    roles: ["SUPPLIER", "ADMIN", "SUPER_ADMIN"],
    section: "admin",
  },
  {
    href: "/dashboard/notifications",
    label: "Notifications",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "SUPPLIER"],
    section: "account",
  },
  {
    href: "/dashboard/my-account/ledger",
    label: "My ledger",
    roles: ["SHOPKEEPER"],
    section: "account",
  },
  {
    href: "/dashboard/profile",
    label: "Profile",
    roles: ["SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY", "SHOPKEEPER", "SUPPLIER"],
    section: "account",
  },
];

export function navItemsForRole(role: string): NavItem[] {
  return NAV_ITEMS.filter((item) => item.roles.includes(role));
}

export function groupedNavForRole(role: string): { section: NavSectionId; label: string; items: NavItem[] }[] {
  const items = navItemsForRole(role);
  const order: NavSectionId[] = ["workspace", "commerce", "supply", "admin", "account"];
  return order
    .map((section) => ({
      section,
      label: NAV_SECTION_LABELS[section],
      items: items.filter((i) => i.section === section),
    }))
    .filter((g) => g.items.length > 0);
}
