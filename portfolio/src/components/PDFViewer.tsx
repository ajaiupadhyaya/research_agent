"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";

if (typeof window !== "undefined") {
  pdfjs.GlobalWorkerOptions.workerSrc = `https://unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.mjs`;
}

type Props = { file: string; title?: string };

function Skeleton() {
  return <div className="h-[min(80vh,900px)] animate-pulse rounded-lg border border-slate-200 bg-slate-100" />;
}

export function PDFViewer({ file, title }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(720);
  const [numPages, setNumPages] = useState<number | null>(null);
  const [page, setPage] = useState(1);
  const [useFallback, setUseFallback] = useState(false);

  const measure = useCallback(() => {
    const el = containerRef.current;
    if (!el) return;
    const w = el.getBoundingClientRect().width;
    setWidth(Math.max(280, Math.floor(w)));
  }, []);

  useEffect(() => {
    measure();
    window.addEventListener("resize", measure);
    return () => window.removeEventListener("resize", measure);
  }, [measure, file]);

  useEffect(() => {
    setPage(1);
    setNumPages(null);
    setUseFallback(false);
  }, [file]);

  if (useFallback) {
    return (
      <div className="space-y-3">
        {title ? (
          <p className="text-sm text-slate-600">Preview unavailable for &ldquo;{title}&rdquo;. Open the file directly.</p>
        ) : null}
        <iframe title="PDF preview" src={file} className="h-[min(80vh,900px)] w-full rounded-lg border border-slate-200" />
        <a className="text-sm font-medium text-[#048A81] hover:underline" href={file} download>
          Download PDF
        </a>
      </div>
    );
  }

  return (
    <div ref={containerRef} className="space-y-4">
      <Document
        file={file}
        loading={<Skeleton />}
        onLoadSuccess={(doc) => setNumPages(doc.numPages)}
        onLoadError={() => setUseFallback(true)}
      >
        <Page
          pageNumber={page}
          width={width}
          renderTextLayer={false}
          renderAnnotationLayer={false}
          className="mx-auto shadow-sm"
        />
      </Document>
      {numPages && numPages > 1 ? (
        <div className="flex flex-wrap items-center justify-center gap-4 text-sm">
          <button
            type="button"
            disabled={page <= 1}
            className="rounded-md border border-slate-300 px-3 py-1.5 font-medium text-slate-700 disabled:opacity-40"
            onClick={() => setPage((p) => Math.max(1, p - 1))}
          >
            Previous
          </button>
          <span className="text-slate-600">
            Page {page} of {numPages}
          </span>
          <button
            type="button"
            disabled={page >= numPages}
            className="rounded-md border border-slate-300 px-3 py-1.5 font-medium text-slate-700 disabled:opacity-40"
            onClick={() => setPage((p) => Math.min(numPages!, p + 1))}
          >
            Next
          </button>
        </div>
      ) : null}
      <div className="flex flex-wrap gap-4 text-sm">
        <a className="font-medium text-[#048A81] hover:underline" href={file} target="_blank" rel="noreferrer">
          Open in new tab
        </a>
        <a className="font-medium text-[#048A81] hover:underline" href={file} download>
          Download
        </a>
        <button type="button" className="text-slate-600 underline" onClick={() => setUseFallback(true)}>
          Use browser viewer
        </button>
      </div>
    </div>
  );
}
