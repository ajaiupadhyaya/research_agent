import Link from "next/link";
import type { Publication } from "../lib/manifest";

const TOPIC_COLORS: Record<string, string> = {
  fintech: "#2E4057",
  macro: "#048A81",
  ml: "#54C6EB",
  statistics: "#EF946C",
  cs: "#8B5CF6",
};

function formatDate(iso?: string): string {
  if (!iso) return "";
  try {
    return new Date(iso).toLocaleDateString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  } catch {
    return iso;
  }
}

export function PublicationCard({ publication }: { publication: Publication }) {
  const color = TOPIC_COLORS[publication.topic] ?? "#2E4057";
  const excerpt = (publication.summary ?? "").slice(0, 120);
  return (
    <article className="group rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-[#048A81]/40 hover:shadow-md">
      <div className="mb-3 flex items-start justify-between gap-2">
        <span
          className="inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold uppercase tracking-wide text-white"
          style={{ backgroundColor: color }}
        >
          {publication.topic}
        </span>
        <time className="text-xs text-slate-500" dateTime={publication.created_at}>
          {formatDate(publication.created_at)}
        </time>
      </div>
      <h2 className="text-lg font-semibold text-slate-900 group-hover:text-[#2E4057]">{publication.title}</h2>
      {publication.subtitle ? (
        <p className="mt-1 text-sm font-medium text-slate-600">{publication.subtitle}</p>
      ) : null}
      <p className="mt-2 line-clamp-3 text-sm text-slate-600">{excerpt || "No summary yet."}</p>
      <Link
        className="mt-4 inline-flex items-center gap-1 text-sm font-semibold text-[#048A81] transition group-hover:gap-2"
        href={`/${publication.topic}/${publication.slug}`}
      >
        Read <span aria-hidden>→</span>
      </Link>
    </article>
  );
}
