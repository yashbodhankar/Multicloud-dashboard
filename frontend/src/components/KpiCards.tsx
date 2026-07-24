import type { Finding, RiskSummary } from "../types/api";

interface KpiCardsProps {
  findings: Finding[];
  summary: RiskSummary | null;
}

export default function KpiCards({ findings, summary }: KpiCardsProps) {
  const critical = findings.filter((f) => f.severity.toLowerCase() === "critical").length;
  const high = findings.filter((f) => f.severity.toLowerCase() === "high").length;
  const securityScore = summary?.security_score ?? 100;
  const openFindings = summary?.open_findings ?? findings.length;

  return (
    <section className="page-enter grid gap-4 md:grid-cols-4">
      <article className="card p-5">
        <p className="text-xs uppercase tracking-[0.15em] text-slate-500">Security Score</p>
        <p className="mt-2 text-3xl font-bold text-emerald-700">{securityScore}</p>
      </article>
      <article className="card p-5">
        <p className="text-xs uppercase tracking-[0.15em] text-slate-500">Open Findings</p>
        <p className="mt-2 text-3xl font-bold text-ink">{openFindings}</p>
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
