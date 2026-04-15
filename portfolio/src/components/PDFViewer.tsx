"use client";

import { useEffect, useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";

if (typeof window !== "undefined") {
  pdfjs.GlobalWorkerOptions.workerSrc = `https://unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.mjs`;
}

export function PDFViewer({ file }: { file: string }) {
  const [useIframe, setUseIframe] = useState(false);

  useEffect(() => {
    setUseIframe(false);
  }, [file]);

  if (useIframe) {
    return (
      <div className="space-y-2">
        <iframe title="PDF preview" src={file} className="h-[720px] w-full rounded border" />
        <a className="text-blue-600" href={file} target="_blank" rel="noreferrer">
          Open PDF in new tab
        </a>
      </div>
    );
  }

  return (
    <div className="rounded border bg-white p-2">
      <Document
        file={file}
        onLoadError={() => setUseIframe(true)}
        loading={<p className="text-sm text-slate-600">Loading PDF…</p>}
      >
        <Page pageNumber={1} renderTextLayer={false} renderAnnotationLayer={false} />
      </Document>
      <div className="mt-2 flex flex-wrap gap-3">
        <a className="text-blue-600" href={file} target="_blank" rel="noreferrer">
          Download PDF
        </a>
        <button
          type="button"
          className="text-sm text-slate-600 underline"
          onClick={() => setUseIframe(true)}
        >
          Use browser viewer
        </button>
      </div>
    </div>
  );
}
