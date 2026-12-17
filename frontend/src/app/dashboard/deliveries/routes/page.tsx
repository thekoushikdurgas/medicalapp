"use client";

import { ScreenRoutePage } from "@/components/screens/ScreenRoutePage";

export default function Page() {
  return (
    <ScreenRoutePage
      screenId="DB-06"
      title="Route map"
      routePath="/dashboard/deliveries/routes"
      stitchSlug="mobile_db_06_route_map"
      roleHint="DELIVERY"
    />
  );
}
