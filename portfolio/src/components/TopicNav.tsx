"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const TOPICS = ["fintech", "macro", "ml", "statistics", "cs"] as const;

export function TopicNav() {
  const pathname = usePathname() ?? "/";
  const activeFromPath = pathname.split("/").filter(Boolean)[0];
  return (
    <nav className="flex gap-2 overflow-x-auto pb-1 [-ms-overflow-style:none] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
      <Link
        href="/"
        className={`shrink-0 rounded-full px-3 py-1.5 text-sm font-medium transition ${
          pathname === "/" ? "bg-[#2E4057] text-white" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
        }`}
      >
        All
      </Link>
      {TOPICS.map((t) => {
        const active = activeFromPath === t;
        return (
          <Link
            key={t}
            href={`/${t}`}
            className={`shrink-0 rounded-full px-3 py-1.5 text-sm font-medium capitalize transition ${
              active ? "bg-[#048A81] text-white" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            }`}
          >
            {t}
          </Link>
        );
      })}
    </nav>
  );
}
