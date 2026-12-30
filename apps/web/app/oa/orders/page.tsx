"use client";

import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import {
  BarChart3,
  ClipboardList,
  CreditCard,
  Inbox,
  LayoutDashboard,
  RefreshCw,
  Search,
  Truck,
  X,
} from "lucide-react";
import type { OrderStatus } from "../../../../../packages/contracts/src/index";
import { AppShell, type NavGroup } from "../../../components/AppShell";
import { fetchRiderProfiles, type RiderProfileItem } from "../../../lib/admin";
import { ApiClientError } from "../../../lib/api";
import type { AuthPayload } from "../../../lib/auth";
import {
  assignDeliveryBoy,
  fetchDeliveryMonitor,
  fetchOaOrders,
  type DeliveryMonitorResult,
  type OrderListItem,
} from "../../../lib/governance";
import { fetchWarehouses, type WarehouseItem } from "../../../lib/warehouse";

const OA_NAV_GROUPS: NavGroup[] = [
  {
    title: "Operations",
    items: [
      { label: "Operations Dashboard", href: "/oa", icon: <LayoutDashboard size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Order Management", href: "/oa/orders", icon: <ClipboardList size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Credit Limit Management", href: "/oa/credit", icon: <CreditCard size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Delivery Riders", href: "/oa/riders", icon: <Truck size={16} strokeWidth={1.75} aria-hidden="true" /> },
      { label: "Reports & Metrics", href: "/oa/reports", icon: <BarChart3 size={16} strokeWidth={1.75} aria-hidden="true" /> },
    ],
  },
];

const ORDER_TABS: Array<{ key: string; label: string }> = [
  { key: "", label: "All Orders" },
  { key: "PACKED", label: "Ready / Packed" },
  { key: "ON_HOLD", label: "Credit / Exception Hold" },
  { key: "DISPATCHED", label: "In Transit" },
  { key: "DELIVERED", label: "Delivered" },
];

function formatInr(value: string | number): string {
  const num = typeof value === "number" ? value : Number(value);
  if (Number.isNaN(num)) return `₹${value}`;
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
}

function orderStatusBadgeClass(status: string): string {
  switch (status) {
    case "DELIVERED":
      return "pf-badge pf-badge--success";
    case "DISPATCHED":
      return "pf-badge pf-badge--primary";
    case "PACKED":
    case "CONFIRMED":
      return "pf-badge pf-badge--info";
    case "ON_HOLD":
      return "pf-badge pf-badge--warning";
    case "CANCELLED":
      return "pf-badge pf-badge--danger";
    default:
      return "pf-badge pf-badge--neutral";
  }
}

function OaOrdersContent({ session }: { session: AuthPayload }) {
  const [warehouses, setWarehouses] = useState<WarehouseItem[]>([]);
  const [riders, setRiders] = useState<RiderProfileItem[]>([]);
  const [selectedWhId, setSelectedWhId] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("PACKED");
  const [searchQuery, setSearchQuery] = useState("");
  const [orders, setOrders] = useState<OrderListItem[]>([]);
  const [monitor, setMonitor] = useState<DeliveryMonitorResult | null>(null);
  const [selectedOrderIds, setSelectedOrderIds] = useState<string[]>([]);
  const [inspectedOrder, setInspectedOrder] = useState<OrderListItem | null>(null);

  const [riderUserId, setRiderUserId] = useState("");
  const [plannedDate, setPlannedDate] = useState(new Date().toISOString().slice(0, 10));
  const [vehicleNumber, setVehicleNumber] = useState("");

  const [loading, setLoading] = useState(true);
  const [assigning, setAssigning] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const loadData = useCallback(
    async (overrideWh?: string, overrideStatus?: string) => {
      setLoading(true);
      setErrorMessage(null);
      try {
        const [whList, riderData] = await Promise.all([
          warehouses.length > 0 ? Promise.resolve(warehouses) : fetchWarehouses(session.accessToken),
          riders.length > 0 ? Promise.resolve(riders) : fetchRiderProfiles(session.accessToken).then((r) => r.nodes),
        ]);
        if (warehouses.length === 0) setWarehouses(whList);
        if (riders.length === 0) setRiders(riderData);

        const activeWh = overrideWh !== undefined ? overrideWh : selectedWhId || whList[0]?.id || "";
        if (overrideWh === undefined && !selectedWhId && activeWh) setSelectedWhId(activeWh);

        const activeStatus = overrideStatus !== undefined ? overrideStatus : statusFilter;
        const statuses = activeStatus ? [activeStatus as OrderStatus] : null;
        const [orderList, mon] = await Promise.all([
          fetchOaOrders(statuses, activeWh || null, session.accessToken),
          fetchDeliveryMonitor(activeWh || null, session.accessToken),
        ]);
        setOrders(orderList);
        setMonitor(mon);
        setSelectedOrderIds([]);
      } catch (err) {
        setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to load orders and delivery monitor.");
      } finally {
        setLoading(false);
      }
    },
    [riders, selectedWhId, session.accessToken, statusFilter, warehouses]
  );

  useEffect(() => {
    void loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const filteredOrders = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    if (!q) return orders;
    return orders.filter(
      (ord) =>
        ord.orderNumber.toLowerCase().includes(q) ||
        (ord.shop?.legalName || "").toLowerCase().includes(q) ||
        (ord.shop?.code || "").toLowerCase().includes(q)
    );
  }, [orders, searchQuery]);

  function toggleOrderSelection(orderId: string) {
    setSelectedOrderIds((prev) =>
      prev.includes(orderId) ? prev.filter((id) => id !== orderId) : [...prev, orderId]
    );
  }

  function handleTabChange(nextStatus: string) {
    setStatusFilter(nextStatus);
    void loadData(selectedWhId, nextStatus);
  }

  async function handleAssignTrip(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);

    const whId = selectedWhId || orders[0]?.warehouseId || "";
    if (!whId) {
      setErrorMessage("Select a warehouse before assigning a delivery trip.");
      return;
    }
    if (selectedOrderIds.length === 0) {
      setErrorMessage("Select at least one order to assign to a delivery trip.");
      return;
    }

    setAssigning(true);
    try {
      const trip = await assignDeliveryBoy(
        {
          warehouseId: whId,
          orderIds: selectedOrderIds,
          riderUserId: riderUserId || null,
          plannedDate,
          vehicleNumber: vehicleNumber.trim() || null,
        },
        session.accessToken
      );
      setStatusMessage(`Trip ${trip.tripNumber} (${trip.status}) created for ${selectedOrderIds.length} order(s).`);
      setVehicleNumber("");
      await loadData();
    } catch (err) {
      setErrorMessage(err instanceof ApiClientError ? err.message : "Unable to assign delivery boy.");
    } finally {
      setAssigning(false);
    }
  }

  if (loading) {
    return (
      <section aria-label="Loading orders and monitor" aria-busy="true" className="pf-state-panel">
        <div className="pf-state-panel__skel-stack">
          <div className="pf-skel-bar pf-skel-bar--title" />
          <div className="pf-skel-bar pf-skel-bar--full" />
          <div className="pf-skel-bar pf-skel-bar--lg" />
        </div>
      </section>
    );
  }

  if (errorMessage && orders.length === 0 && !monitor) {
    return (
      <section role="alert" className="pf-state-panel pf-state-error-panel">
        <h2 className="pf-state-panel__title">Unable to Load Orders</h2>
        <p className="pf-state-panel__desc">{errorMessage}</p>
        <button type="button" className="pf-btn pf-btn--danger" onClick={() => void loadData()}>
          <RefreshCw size={15} strokeWidth={1.75} aria-hidden="true" />
          <span>Retry</span>
        </button>
      </section>
    );
  }

  return (
    <div className="pf-section-stack">
      {errorMessage && (
        <div role="alert" className="pf-alert pf-alert--danger">
          <span>{errorMessage}</span>
        </div>
      )}
      {statusMessage && (
        <div role="status" className="pf-alert pf-alert--success">
          <span>{statusMessage}</span>
        </div>
      )}

      {monitor && (
        <section className="pf-kpi-grid pf-kpi-grid--4" aria-label="Delivery Monitor KPIs">
          <article className="pf-stat-card pf-stat-card--accent-emerald">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Active Trips</span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">{monitor.activeTrips.length}</div>
            <div className="pf-stat-card__meta"><span>Dispatched runs</span></div>
          </article>
          <article className="pf-stat-card pf-stat-card--accent-warning">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Late Stops</span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">{monitor.lateStops.length}</div>
            <div className="pf-stat-card__meta"><span>ETA breached</span></div>
          </article>
          <article className="pf-stat-card pf-stat-card--accent-danger">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Failed Stops</span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">{monitor.failedStops.length}</div>
            <div className="pf-stat-card__meta"><span>Needs reschedule</span></div>
          </article>
          <article className="pf-stat-card pf-stat-card--accent-info">
            <div className="pf-stat-card__top">
              <span className="pf-stat-card__label">Filtered Orders</span>
            </div>
            <div className="pf-stat-card__value pf-tabular-nums">{filteredOrders.length}</div>
            <div className="pf-stat-card__meta"><span>In current queue</span></div>
          </article>
        </section>
      )}

      <div className="pf-tabs pf-tabs--pills" role="tablist" aria-label="Order lifecycle stage filter">
        {ORDER_TABS.map((tab) => {
          const active = statusFilter === tab.key;
          return (
            <button
              key={tab.key || "ALL"}
              type="button"
              role="tab"
              aria-selected={active}
              className={`pf-tabs__tab ${active ? "pf-tabs__tab--active" : ""}`}
              onClick={() => handleTabChange(tab.key)}
            >
              {tab.label}
            </button>
          );
        })}
      </div>

      <section className="pf-card">
        <div className="pf-card__header">
          <div>
            <h2 className="pf-card__title">Assign Delivery Trip</h2>
            <p className="pf-card__subtitle">
              Select orders from the queue below and assign them to a verified delivery rider.
            </p>
          </div>
          <span className="pf-badge pf-badge--primary pf-tabular-nums">
            {selectedOrderIds.length} selected
          </span>
        </div>

        <div className="pf-card__body">
          <form className="pf-toolbar-group" onSubmit={handleAssignTrip}>
            <div className="pf-field">
              <label htmlFor="oa-rider" className="pf-label">Rider (Optional for open offer)</label>
              <select
                id="oa-rider"
                className="pf-select"
                value={riderUserId}
                onChange={(e) => setRiderUserId(e.target.value)}
              >
                <option value="">Open Offer / Auto</option>
                {riders.map((r) => (
                  <option key={r.id} value={r.userId}>
                    {r.user?.displayName || r.userId} ({r.vehicleType} · {r.verificationStatus})
                  </option>
                ))}
              </select>
            </div>

            <div className="pf-field">
              <label htmlFor="oa-planned-date" className="pf-label">Planned Date</label>
              <input
                id="oa-planned-date"
                type="date"
                className="pf-input pf-tabular-nums"
                value={plannedDate}
                onChange={(e) => setPlannedDate(e.target.value)}
                required
              />
            </div>

            <div className="pf-field">
              <label htmlFor="oa-vehicle" className="pf-label">Vehicle No.</label>
              <input
                id="oa-vehicle"
                className="pf-input pf-font-mono"
                placeholder="WB-02-AB-1234"
                value={vehicleNumber}
                onChange={(e) => setVehicleNumber(e.target.value)}
              />
            </div>

            <button
              type="submit"
              className="pf-btn pf-btn--primary"
              disabled={assigning || selectedOrderIds.length === 0}
            >
              <Truck size={15} aria-hidden="true" />
              <span>{assigning ? "Assigning..." : "Assign Delivery Boy"}</span>
            </button>
          </form>
        </div>
      </section>

      <section className="pf-table-card">
        <div className="pf-table-toolbar">
          <div className="pf-table-toolbar__filters">
            <h2 className="pf-card__title">Orders Queue</h2>
            <div className="pf-search">
              <Search size={15} className="pf-search__icon" aria-hidden="true" />
              <input
                type="search"
                className="pf-input"
                aria-label="Search orders"
                placeholder="Search order # or chemist..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
            </div>
            <select
              id="oa-wh-filter"
              aria-label="Filter by warehouse"
              className="pf-select"
              value={selectedWhId}
              onChange={(e) => {
                setSelectedWhId(e.target.value);
                void loadData(e.target.value, statusFilter);
              }}
            >
              <option value="">All Warehouses</option>
              {warehouses.map((wh) => (
                <option key={wh.id} value={wh.id}>
                  {wh.code} — {wh.name}
                </option>
              ))}
            </select>
            <select
              id="oa-status-filter"
              aria-label="Filter by order status"
              className="pf-select"
              value={statusFilter}
              onChange={(e) => handleTabChange(e.target.value)}
            >
              <option value="">All Statuses</option>
              <option value="PACKED">PACKED (Ready for Dispatch)</option>
              <option value="PLACED">PLACED</option>
              <option value="CONFIRMED">CONFIRMED</option>
              <option value="ON_HOLD">ON_HOLD (Exceptions)</option>
              <option value="DISPATCHED">DISPATCHED</option>
              <option value="DELIVERED">DELIVERED</option>
            </select>
          </div>
          <div className="pf-table-toolbar__actions">
            <button type="button" className="pf-btn pf-btn--secondary" onClick={() => void loadData()}>
              <RefreshCw size={15} aria-hidden="true" />
              <span>Refresh</span>
            </button>
          </div>
        </div>

        {filteredOrders.length === 0 ? (
          <div className="pf-state-panel pf-state-panel--centered">
            <Inbox size={28} strokeWidth={1.5} aria-hidden="true" />
            <h3 className="pf-state-panel__title">No Orders Found</h3>
            <p className="pf-state-panel__desc">No orders matched the selected warehouse, status, or search filter.</p>
            <button
              type="button"
              className="pf-btn pf-btn--secondary"
              onClick={() => {
                setSearchQuery("");
                handleTabChange("");
              }}
            >
              Reset Filters
            </button>
          </div>
        ) : (
          <div className="pf-table-wrap">
            <table className="pf-table">
              <thead className="pf-table__head">
                <tr>
                  <th className="pf-table__th">Select</th>
                  <th className="pf-table__th">Order #</th>
                  <th className="pf-table__th">Retail Chemist</th>
                  <th className="pf-table__th">Mode</th>
                  <th className="pf-table__th">Status</th>
                  <th className="pf-table__th pf-table__th--numeric">Grand Total</th>
                  <th className="pf-table__th">Placed At</th>
                  <th className="pf-table__th pf-table__th--actions">Action</th>
                </tr>
              </thead>
              <tbody>
                {filteredOrders.map((ord) => (
                  <tr key={ord.id} className="pf-table__row">
                    <td className="pf-table__td">
                      <input
                        type="checkbox"
                        aria-label={`Select order ${ord.orderNumber}`}
                        checked={selectedOrderIds.includes(ord.id)}
                        onChange={() => toggleOrderSelection(ord.id)}
                      />
                    </td>
                    <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">
                      {ord.orderNumber}
                    </td>
                    <td className="pf-table__td">
                      <div className="pf-table__entity">
                        <span className="pf-table__entity-name">{ord.shop?.legalName || "—"}</span>
                        {ord.shop?.code && <span className="pf-table__entity-meta pf-font-mono">{ord.shop.code}</span>}
                      </div>
                    </td>
                    <td className="pf-table__td">
                      <span className="pf-badge pf-badge--neutral">{ord.paymentMode}</span>
                    </td>
                    <td className="pf-table__td">
                      <span className={orderStatusBadgeClass(ord.status)}>{ord.status}</span>
                    </td>
                    <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                      <strong>{formatInr(ord.grandTotal)}</strong>
                    </td>
                    <td className="pf-table__td pf-tabular-nums">
                      {new Date(ord.placedAt).toLocaleString("en-IN")}
                    </td>
                    <td className="pf-table__td pf-table__td--actions">
                      <button
                        type="button"
                        className="pf-btn pf-btn--ghost pf-btn--sm"
                        onClick={() => setInspectedOrder(ord)}
                      >
                        Inspect
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {monitor && (
        <section className="pf-table-card">
          <div className="pf-card__header">
            <div>
              <h2 className="pf-card__title">Delivery Tracking &amp; Active Runs</h2>
              <p className="pf-card__subtitle">Monitor dispatched runs by driver-reported stop status and planned date.</p>
            </div>
            <span className="pf-badge pf-badge--info pf-tabular-nums">{monitor.activeTrips.length} active</span>
          </div>

          {monitor.activeTrips.length === 0 ? (
            <div className="pf-state-panel pf-state-panel--centered">
              <p className="pf-state-panel__desc">No active delivery trips for the selected warehouse.</p>
            </div>
          ) : (
            <div className="pf-table-wrap">
              <table className="pf-table">
                <thead className="pf-table__head">
                  <tr>
                    <th className="pf-table__th">Trip #</th>
                    <th className="pf-table__th">Delivery Rider</th>
                    <th className="pf-table__th">Vehicle</th>
                    <th className="pf-table__th pf-table__th--numeric">Stops</th>
                    <th className="pf-table__th">Run Status</th>
                    <th className="pf-table__th">Planned Date</th>
                  </tr>
                </thead>
                <tbody>
                  {monitor.activeTrips.map((trip) => {
                    const doneCount = trip.stops.filter((s) => s.status === "DELIVERED" || s.status === "COMPLETED").length;
                    return (
                      <tr key={trip.id} className="pf-table__row">
                        <td className="pf-table__td pf-table__cell-mono pf-table__cell-mono--primary">
                          {trip.tripNumber}
                        </td>
                        <td className="pf-table__td">
                          <div className="pf-table__entity">
                            <span className="pf-table__entity-name">{trip.riderUser?.displayName || "Unassigned"}</span>
                            {trip.riderUser?.phone && (
                              <span className="pf-table__entity-meta pf-font-mono">{trip.riderUser.phone}</span>
                            )}
                          </div>
                        </td>
                        <td className="pf-table__td pf-font-mono">{trip.vehicleNumber || "—"}</td>
                        <td className="pf-table__td pf-table__td--numeric pf-tabular-nums">
                          {doneCount} / {trip.stops.length}
                        </td>
                        <td className="pf-table__td">
                          <span className="pf-badge pf-badge--info">{trip.status}</span>
                        </td>
                        <td className="pf-table__td pf-tabular-nums">{trip.plannedDate}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}

      {inspectedOrder && (
        <div
          className="pf-drawer-backdrop"
          role="presentation"
          onClick={(e) => {
            if (e.target === e.currentTarget) setInspectedOrder(null);
          }}
        >
          <aside className="pf-drawer" role="dialog" aria-modal="true" aria-labelledby="oa-order-drawer-title">
            <div className="pf-drawer__header">
              <div>
                <h2 id="oa-order-drawer-title" className="pf-drawer__title pf-font-mono">
                  {inspectedOrder.orderNumber}
                </h2>
                <p className="pf-card__subtitle">{inspectedOrder.shop?.legalName || "Retail Chemist"}</p>
              </div>
              <button
                type="button"
                className="pf-icon-btn pf-icon-btn--ghost"
                aria-label="Close order details"
                onClick={() => setInspectedOrder(null)}
              >
                <X size={16} aria-hidden="true" />
              </button>
            </div>
            <div className="pf-drawer__body">
              <div className="pf-detail-card__kv-grid">
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Status</span>
                  <span className={orderStatusBadgeClass(inspectedOrder.status)}>{inspectedOrder.status}</span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Payment Mode</span>
                  <span className="pf-detail-card__kv-value">{inspectedOrder.paymentMode}</span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Grand Total</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {formatInr(inspectedOrder.grandTotal)}
                  </span>
                </div>
                <div className="pf-detail-card__kv-item">
                  <span className="pf-detail-card__kv-label">Placed At</span>
                  <span className="pf-detail-card__kv-value pf-tabular-nums">
                    {new Date(inspectedOrder.placedAt).toLocaleString("en-IN")}
                  </span>
                </div>
              </div>
            </div>
            <div className="pf-drawer__footer">
              <button type="button" className="pf-btn pf-btn--secondary" onClick={() => setInspectedOrder(null)}>
                Close
              </button>
            </div>
          </aside>
        </div>
      )}
    </div>
  );
}

export default function OaOrdersPage() {
  return (
    <AppShell
      roleLabel="Operations Admin"
      allowedRoles={["ADMIN", "SUPER_ADMIN"]}
      navGroups={OA_NAV_GROUPS}
      pageTitle="Order Management & Delivery Tracking"
      breadcrumbs={[{ label: "Operations", href: "/oa" }, { label: "Orders" }]}
    >
      {(session) => <OaOrdersContent session={session} />}
    </AppShell>
  );
}
