"use client";

import { ScreenRoutePage } from "@/components/screens/ScreenRoutePage";

export default function Page() {
  return (
    <ScreenRoutePage
      screenId="WH-12"
      title="Barcode scanner"
      routePath="/dashboard/warehouse/scanner"
      stitchSlug="wh_12_barcode_scanner"
      roleHint="WAREHOUSE"
    />
  );
}
