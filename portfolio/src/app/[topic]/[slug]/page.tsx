import { getManifest } from "../../../lib/manifest";
import { PDFViewer } from "../../../components/PDFViewer";

export default async function PublicationPage({ params }: { params: { topic: string; slug: string } }) {
  const manifest = await getManifest();
  const publication = manifest.publications.find((p) => p.topic === params.topic && p.slug === params.slug);
  if (!publication) return <main className="p-6">Publication not found.</main>;
  const pdfSrc = `/research/${publication.pdf_path}`;
  return (
    <main className="mx-auto max-w-4xl space-y-4 p-6">
      <h1 className="text-3xl font-bold">{publication.title}</h1>
      <p className="text-slate-600">{publication.summary}</p>
      <PDFViewer file={pdfSrc} />
    </main>
  );
}
