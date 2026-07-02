import type { Finding } from "../types/api";

interface KpiCardsProps {
  findings: Finding[];
}

export default function KpiCards({ findings }: KpiCardsProps) {
  const critical = findings.filter((f) => f.severity.toLowerCase() === "critical").length;
  const high = findings.filter((f) => f.severity.toLowerCase() === "high").length;

  return (
    <section className="page-enter grid gap-4 md:grid-cols-3">
      <article className="card p-5">
        <p className="text-xs uppercase tracking-[0.15em] text-slate-500">Total Findings</p>
        <p className="mt-2 text-3xl font-bold text-ink">{findings.length}</p>
      </article>
      <article className="card p-5">
        <p className="text-xs uppercase tracking-[0.15em] text-slate-500">Critical</p>
        <p className="mt-2 text-3xl font-bold text-red-600">{critical}</p>
      </article>
      <article className="card p-5">
        <p className="text-xs uppercase tracking-[0.15em] text-slate-500">High</p>
        <p className="mt-2 text-3xl font-bold text-amber-600">{high}</p>
      </article>
    </section>
  );
}
