"use client";

import { SuperAdminQueryTable } from "@/components/screens/SuperAdminPage";
import { SYSTEM_CONFIGS_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <SuperAdminQueryTable
      screenId="SA-20"
      title="System settings"
      subtitle="system_config keys"
      document={SYSTEM_CONFIGS_QUERY}
      variables={{ limit: 50 }}
      dataKey="systemConfigs"
      columns={[
        { key: "key", label: "Key" },
        { key: "value", label: "Value" },
        { key: "desc", label: "Description" },
        { key: "sens", label: "Sensitive" },
      ]}
      mapRow={(c: any) => ({
        key: c.configKey,
        value: JSON.stringify(c.configValue),
        desc: c.description || "—",
        sens: c.isSensitive ? "yes" : "no",
      })}
    />
  );
}
