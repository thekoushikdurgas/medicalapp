import fs from "fs/promises";
import path from "path";
import Link from "next/link";
import { notFound } from "next/navigation";

export default async function ScreenViewerPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;

  if (!/^[a-z0-9_]+$/.test(slug)) {
    notFound();
  }

  const filePath = path.resolve(
    process.cwd(),
    "..",
    "docs",
    "pages_stich",
    slug,
    "code.html"
  );

  let html: string;
  try {
    html = await fs.readFile(filePath, "utf8");
  } catch {
    notFound();
  }

  return (
    <div className="flex flex-col h-screen w-screen overflow-hidden bg-light-surface">
      <header className="flex items-center gap-space-4 px-space-4 py-space-2 border-b border-light-border bg-light-surface-card shrink-0">
        <Link
          href="/screens"
          className="font-body text-body-sm font-medium text-light-primary hover:underline"
        >
          ← All Screens
        </Link>
        <span className="font-mono text-mono-sm text-light-on-surface-secondary">
          {slug}
        </span>
      </header>
      <iframe srcDoc={html} className="w-full flex-1 border-0" title={slug} />
    </div>
  );
}
