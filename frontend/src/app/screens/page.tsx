import fs from "fs/promises";
import path from "path";
import { ScreensGrid, type ScreenItem } from "./ScreensGrid";

const PREFIXES = ["oa_", "wh_", "sa_", "auth_", "acc_", "com_", "sup_", "sys_", "leg_", "mobile_"];

function getCategory(slug: string): string {
  return PREFIXES.find((p) => slug.startsWith(p)) ?? "other";
}

function formatLabel(slug: string): string {
  const withoutPrefix = PREFIXES.reduce((s, p) => (s.startsWith(p) ? s.slice(p.length) : s), slug);
  return withoutPrefix
    .split("_")
    .filter(Boolean)
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}

async function getScreens(): Promise<ScreenItem[]> {
  const dir = path.resolve(process.cwd(), "../docs/pages_stich");
  try {
    const entries = await fs.readdir(dir, { withFileTypes: true });
    const screens: ScreenItem[] = [];
    for (const entry of entries) {
      if (!entry.isDirectory()) continue;
      try {
        await fs.access(path.join(dir, entry.name, "code.html"));
        screens.push({
          slug: entry.name,
          category: getCategory(entry.name),
          label: formatLabel(entry.name),
        });
      } catch {
        // skip directories without code.html
      }
    }
    return screens.sort((a, b) => a.slug.localeCompare(b.slug));
  } catch {
    return [];
  }
}

export default async function ScreensPage() {
  const screens = await getScreens();

  return (
    <main className="min-h-screen bg-light-surface p-space-6">
      <div className="max-w-7xl mx-auto space-y-space-6">
        <header className="border-b border-light-border pb-space-4">
          <h1 className="font-headline text-headline-md text-light-on-surface">
            Stitch Screen Gallery
          </h1>
          <p className="font-body text-body-md text-light-on-surface-secondary mt-space-1">
            Browse all {screens.length} static Stitch prototype screens grouped by module.
          </p>
        </header>
        <ScreensGrid screens={screens} />
      </div>
    </main>
  );
}
