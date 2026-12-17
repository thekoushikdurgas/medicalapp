"use client";

export function DataTable({
  columns,
  rows,
  empty,
}: {
  columns: { key: string; label: string; align?: "left" | "right" }[];
  rows: Record<string, React.ReactNode>[];
  empty?: React.ReactNode;
}) {
  if (!rows.length) {
    return <>{empty ?? null}</>;
  }

  return (
    <div className="bg-light-surface-card border border-light-border rounded-lg overflow-x-auto">
      <table className="w-full min-w-[640px] text-left">
        <thead className="bg-light-surface border-b border-light-border sticky top-0">
          <tr>
            {columns.map((c) => (
              <th
                key={c.key}
                scope="col"
                className={`px-space-4 py-space-3 font-label text-label-md text-light-on-surface-secondary ${
                  c.align === "right" ? "text-right" : ""
                }`}
              >
                {c.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, idx) => (
            <tr key={idx} className="border-b border-light-border last:border-0">
              {columns.map((c) => (
                <td
                  key={c.key}
                  className={`px-space-4 py-space-3 font-body text-body-md text-light-on-surface ${
                    c.align === "right" ? "text-right tabular-nums" : ""
                  }`}
                >
                  {row[c.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
