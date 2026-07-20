import { useMemo, useState } from "react";

import { ConsoleLayout } from "../components/ConsoleLayout";

const logs = [
  { level: "INFO", source: "deployment-engine", message: "Docker build complete for portfolio-web:v12", time: "2 min ago" },
  { level: "INFO", source: "registry", message: "Image pushed to registry.local/portfolio:v12", time: "2 min ago" },
  { level: "WARN", source: "monitoring", message: "payments-api CPU above 70 percent for 5 minutes", time: "8 min ago" },
  { level: "ERROR", source: "deployment-engine", message: "admin-console health check failed after deploy", time: "1h ago" },
  { level: "INFO", source: "auth", message: "admin@cloudshield.io signed in", time: "1h ago" },
];

function badgeClass(level: string) {
  if (level === "ERROR") return "bg-red-50 text-red-800 ring-red-200";
  if (level === "WARN") return "bg-amber-50 text-amber-800 ring-amber-200";
  return "bg-emerald-50 text-emerald-800 ring-emerald-200";
}

export default function LogsPage() {
  const [query, setQuery] = useState("");
  const filteredLogs = useMemo(
    () => logs.filter((log) => `${log.level} ${log.source} ${log.message}`.toLowerCase().includes(query.toLowerCase())),
    [query],
  );

  return (
    <ConsoleLayout
      title="Logs and analytics"
      eyebrow="Deployment, access, and error logs"
      actions={
        <>
          <button className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" type="button">
            Download logs
          </button>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            Add notification
          </button>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-4">
        {[
          { label: "Events today", value: "1,284" },
          { label: "Errors", value: "4" },
          { label: "Warnings", value: "19" },
          { label: "Alerts sent", value: "3" },
        ].map((metric) => (
          <article className="rounded-md border border-slate-200 bg-white p-5 shadow-sm" key={metric.label}>
            <p className="text-sm font-medium text-slate-500">{metric.label}</p>
            <p className="mt-3 text-3xl font-semibold">{metric.value}</p>
          </article>
        ))}
      </section>

      <section className="mt-6 rounded-md border border-slate-200 bg-white shadow-sm">
        <div className="flex flex-col gap-3 border-b border-slate-200 px-5 py-4 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="text-base font-semibold">Log stream</h2>
            <p className="text-sm text-slate-500">Deployment logs, error logs, and access events</p>
          </div>
          <input
            className="w-full rounded border border-slate-200 px-3 py-2 text-sm outline-none ring-cyan-200 focus:ring md:max-w-sm"
            placeholder="Search logs"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </div>
        <div className="divide-y divide-slate-100">
          {filteredLogs.map((log) => (
            <div className="grid gap-3 px-5 py-4 md:grid-cols-[90px_180px_1fr_100px] md:items-center" key={`${log.source}-${log.message}`}>
              <span className={`w-fit rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(log.level)}`}>{log.level}</span>
              <span className="font-mono text-xs text-slate-600">{log.source}</span>
              <span className="text-sm text-slate-800">{log.message}</span>
              <span className="text-sm text-slate-500">{log.time}</span>
            </div>
          ))}
        </div>
      </section>
    </ConsoleLayout>
  );
}
