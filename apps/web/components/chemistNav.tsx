import {
  ClipboardList,
  LayoutDashboard,
  Receipt,
  RotateCcw,
  ShoppingCart,
  Users,
} from "lucide-react";
import type { NavGroup } from "./AppShell";

export const CHEMIST_NAV_GROUPS: NavGroup[] = [
  {
    title: "Wholesale Ordering",
    items: [
      {
        label: "Dashboard & Catalog",
        href: "/chemist",
        icon: <LayoutDashboard size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Wholesale Cart",
        href: "/chemist/cart",
        icon: <ShoppingCart size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Order History",
        href: "/chemist/orders",
        icon: <ClipboardList size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
    ],
  },
  {
    title: "Account & Compliance",
    items: [
      {
        label: "Ledger & GST Invoices",
        href: "/chemist/ledger",
        icon: <Receipt size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Sales Returns",
        href: "/chemist/returns",
        icon: <RotateCcw size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
      {
        label: "Shop Team",
        href: "/chemist/team",
        icon: <Users size={16} strokeWidth={1.75} aria-hidden="true" />,
      },
    ],
  },
];
