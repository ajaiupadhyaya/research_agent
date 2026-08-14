import Link from "next/link";
import { getManifest } from "../lib/manifest";
import { PublicationCard } from "../components/PublicationCard";
import { TopicNav } from "../components/TopicNav";

export default async function HomePage() {
  const manifest = await getManifest();
  const sorted = [...manifest.publications].sort((a, b) =>
    (b.created_at ?? "").localeCompare(a.created_at ?? ""),
  );
  return (
    <main className="mx-auto max-w-5xl space-y-8 p-6">
      <header className="space-y-2 border-b border-slate-200 pb-6">
        <p className="text-sm font-medium uppercase tracking-wide text-slate-500">Portfolio</p>
        <h1 className="text-4xl font-bold text-slate-900">Research &amp; Analysis</h1>
        <p className="max-w-2xl text-slate-600">
          Autonomous briefs generated from news, markets, and research feeds—organized by topic with inline PDFs.
        </p>
        <Link href="/macro" className="inline-block text-sm font-medium text-[#048A81] hover:underline">
          Browse by topic →
        </Link>
      </header>
      <TopicNav />
      <section className="grid gap-5 md:grid-cols-2">
        {sorted.map((publication) => (
          <PublicationCard key={`${publication.topic}-${publication.slug}`} publication={publication} />
        ))}
      </section>
    </main>
  );
}
