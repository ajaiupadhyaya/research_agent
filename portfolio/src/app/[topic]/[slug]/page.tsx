import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { getPublication } from "../../../lib/manifest";
import { PDFViewer } from "../../../components/PDFViewer";
import { TopicNav } from "../../../components/TopicNav";

type Props = { params: { topic: string; slug: string } };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const pub = await getPublication(params.slug);
  if (!pub || pub.topic !== params.topic) {
    return { title: "Publication" };
  }
  return {
    title: pub.title,
    description: pub.summary ?? pub.subtitle ?? pub.title,
  };
}

export default async function PublicationPage({ params }: Props) {
  const pub = await getPublication(params.slug);
  if (!pub || pub.topic !== params.topic) notFound();

  const pdfSrc = `/research/${pub.pdf_path}`;

  return (
    <main className="mx-auto max-w-4xl space-y-6 p-6">
      <TopicNav />
      <article className="space-y-2 border-b border-slate-200 pb-6">
        <p className="text-xs font-semibold uppercase tracking-wide text-[#048A81]">{pub.topic}</p>
        <h1 className="text-3xl font-bold text-slate-900">{pub.title}</h1>
        {pub.subtitle ? <p className="text-lg text-slate-600">{pub.subtitle}</p> : null}
        {pub.created_at ? (
          <p className="text-sm text-slate-500">
            {new Date(pub.created_at).toLocaleDateString(undefined, {
              year: "numeric",
              month: "long",
              day: "numeric",
            })}
          </p>
        ) : null}
        {pub.summary ? <p className="text-slate-700">{pub.summary}</p> : null}
      </article>
      <PDFViewer file={pdfSrc} title={pub.title} />
    </main>
  );
}
