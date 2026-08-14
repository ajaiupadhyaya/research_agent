import fs from "node:fs/promises";
import path from "node:path";

export type Publication = {
  id?: string;
  topic: string;
  slug: string;
  title: string;
  subtitle?: string;
  summary?: string;
  created_at?: string;
  pdf_path: string;
  chart_paths: string[];
};

export type Manifest = {
  generated_at?: string;
  topics: string[];
  publications: Publication[];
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

function parseManifestData(raw: unknown): Manifest {
  if (!raw || typeof raw !== "object") {
    return { topics: [], publications: [] };
  }
  const o = raw as Record<string, unknown>;
  const topics = Array.isArray(o.topics)
    ? (o.topics as unknown[]).filter((t): t is string => typeof t === "string")
    : [];
  const pubs = o.publications;
  if (!Array.isArray(pubs)) return { topics, publications: [] };
  return {
    generated_at: typeof o.generated_at === "string" ? o.generated_at : undefined,
    topics,
    publications: pubs.filter(isPublication),
  };
}

export async function getManifest(): Promise<Manifest> {
  const manifestPath = path.join(process.cwd(), "public", "research", "manifest.json");
  try {
    const file = await fs.readFile(manifestPath, "utf-8");
    let parsed: unknown;
    try {
      parsed = JSON.parse(file) as unknown;
    } catch {
      return { topics: [], publications: [] };
    }
    return parseManifestData(parsed);
  } catch {
    return { topics: [], publications: [] };
  }
}

export async function getTopics(): Promise<string[]> {
  const m = await getManifest();
  if (m.topics.length) return m.topics;
  const seen = new Set<string>();
  for (const p of m.publications) seen.add(p.topic);
  return Array.from(seen).sort();
}

export async function getPublicationsByTopic(topic: string): Promise<Publication[]> {
  const m = await getManifest();
  return m.publications.filter((p) => p.topic === topic);
}

export async function getPublication(slug: string): Promise<Publication | undefined> {
  const m = await getManifest();
  return m.publications.find((p) => p.slug === slug);
}
