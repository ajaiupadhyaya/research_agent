export type Publication = {
  topic: string;
  slug: string;
  title: string;
  summary?: string;
  created_at?: string;
  pdf_path: string;
  chart_paths: string[];
};

function isPublication(x: unknown): x is Publication {
  if (!x || typeof x !== "object") return false;
  const o = x as Record<string, unknown>;
  const charts = o.chart_paths;
  const chartOk =
    charts === undefined ||
    (Array.isArray(charts) && charts.every((c) => typeof c === "string"));
  return (
    typeof o.topic === "string" &&
    typeof o.slug === "string" &&
    typeof o.title === "string" &&
    typeof o.pdf_path === "string" &&
    chartOk
  );
}

function parseManifestData(raw: unknown): { publications: Publication[] } {
  if (!raw || typeof raw !== "object") return { publications: [] };
  const pubs = (raw as { publications?: unknown }).publications;
  if (!Array.isArray(pubs)) return { publications: [] };
  return { publications: pubs.filter(isPublication) };
}

export async function getManifest(): Promise<{ publications: Publication[] }> {
  const fs = await import("node:fs/promises");
  const path = await import("node:path");
  const manifestPath = path.join(process.cwd(), "public", "research", "manifest.json");
  try {
    const file = await fs.readFile(manifestPath, "utf-8");
    let parsed: unknown;
    try {
      parsed = JSON.parse(file) as unknown;
    } catch {
      return { publications: [] };
    }
    return parseManifestData(parsed);
  } catch {
    return { publications: [] };
  }
}
