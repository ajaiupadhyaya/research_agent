import { getManifest } from "../../lib/manifest";
import { PublicationCard } from "../../components/PublicationCard";
import { TopicNav } from "../../components/TopicNav";

export default async function TopicPage({ params }: { params: { topic: string } }) {
  const manifest = await getManifest();
  const filtered = manifest.publications.filter((p) => p.topic === params.topic);
  return (
    <main className="mx-auto max-w-5xl space-y-6 p-6">
      <h1 className="text-3xl font-bold">Topic: {params.topic}</h1>
      <TopicNav />
      <section className="grid gap-4 md:grid-cols-2">
        {filtered.map((publication) => (
          <PublicationCard key={`${publication.topic}-${publication.slug}`} publication={publication} />
        ))}
      </section>
    </main>
  );
}
