"use client";

import { ChemistQueryTable } from "@/components/screens/ChemistPage";
import { SCHEMES_QUERY } from "@/lib/graphql-queries";

export default function Page() {
  return (
    <ChemistQueryTable
      screenId="RS-07"
      title="Schemes and offers"
      subtitle="Active trade schemes"
      document={SCHEMES_QUERY}
      variables={{ limit: 50 }}
      dataKey="schemes"
      columns={[
        { key: "code", label: "Code" },
        { key: "name", label: "Scheme" },
        { key: "type", label: "Type" },
        { key: "rule", label: "Rule" },
        { key: "until", label: "Valid to" },
      ]}
      mapRow={(s: any) => ({
        code: s.code,
        name: s.name,
        type: s.schemeType,
        rule: s.freeQty ? `Min ${s.minQty} + ${s.freeQty} free` : `Min ${s.minQty} / ${s.extraDiscountPct}%`,
        until: s.validTo,
      })}
      emptyTitle="No active schemes"
    />
  );
}
