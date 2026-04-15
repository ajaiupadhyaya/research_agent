import Link from "next/link";

const topics = ["all", "fintech", "macro", "ml", "statistics", "cs"];

export function TopicNav() {
  return (
    <nav className="flex flex-wrap gap-3">
      {topics.map((topic) => (
        <Link className="rounded bg-slate-200 px-3 py-1 text-sm" key={topic} href={topic === "all" ? "/" : `/${topic}`}>{topic}</Link>
      ))}
    </nav>
  );
}
