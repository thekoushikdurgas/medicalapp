"use client";

import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { ACTIVITY_TIMELINE_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-19"
      title="Audit logs"
      subtitle="activityTimeline"
      document={ACTIVITY_TIMELINE_QUERY}
      variables={{ limit: 50 }}
      dataKey="activityTimeline"
      columns={[
        { key: "when", label: "When" },
        { key: "action", label: "Action" },
        { key: "entity", label: "Entity" },
        { key: "role", label: "Actor role" },
        { key: "reason", label: "Reason" },
      ]}
      mapRow={(e: any) => ({
        when: e.occurredAt ? new Date(e.occurredAt).toLocaleString() : "—",
        action: e.action,
        entity: `${e.entityType}${e.entityId ? ` · ${e.entityId}` : ""}`,
        role: e.actorRole || "—",
        reason: e.reason || "—",
      })}
    />
  );
}
