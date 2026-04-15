import Link from "next/link";
import { Publication } from "../lib/manifest";

export function PublicationCard({ publication }: { publication: Publication }) {
  return (
    <article className="rounded-lg border bg-white p-4 shadow-sm">
      <h2 className="text-lg font-semibold">{publication.title}</h2>
      <p className="text-sm text-slate-600">{publication.summary ?? "No summary."}</p>
      <Link className="mt-3 inline-block text-blue-600" href={`/${publication.topic}/${publication.slug}`}>Read</Link>
    </article>
  );
}
