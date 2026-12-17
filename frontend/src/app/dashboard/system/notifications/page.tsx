"use client";

import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { MY_NOTIFICATIONS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-23"
      title="Notification settings"
      subtitle="Inbox preview for this Super Admin session"
      document={MY_NOTIFICATIONS_QUERY}
      dataKey="myNotifications"
      emptyTitle="No notifications"
      emptyDescription="System notification channel preferences will extend this screen; inbox rows show current deliveries."
      columns={[
        { key: "title", label: "Title" },
        { key: "category", label: "Category" },
        { key: "read", label: "Read" },
      ]}
      mapRow={(n: any) => ({
        title: n.title,
        category: n.category || n.eventType,
        read: n.isRead ? "yes" : "no",
      })}
    />
  );
}
