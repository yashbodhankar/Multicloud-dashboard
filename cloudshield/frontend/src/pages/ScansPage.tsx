import { useMemo, useState } from "react";

import { ConsoleLayout } from "../components/ConsoleLayout";

const scanJobs = [
  {
    id: "SCAN-2045",
    name: "AWS CIS foundation",
    account: "AWS Production",
    scanner: "Configuration scan",
    status: "Running",
    progress: 68,
    requestedBy: "CloudShield Admin",
    started: "10:42",
  },
  {
    id: "SCAN-2044",
    name: "Identity posture sweep",
    account: "AWS Organization",
    scanner: "Identity posture",
    status: "Queued",
    progress: 0,
    requestedBy: "Demo User",
    started: "Next",
  },
  {
    id: "SCAN-2042",
    name: "Public exposure review",
    account: "AWS Shared Services",
    scanner: "Exposure review",
    status: "Succeeded",
    progress: 100,
    requestedBy: "CloudShield Admin",
    started: "09:15",
  },
  {
    id: "SCAN-2038",
    name: "Secrets discovery",
    account: "Developer Sandbox",
    scanner: "Repository scanner",
    status: "Failed",
    progress: 42,
    requestedBy: "Platform",
    started: "Yesterday",
  },
];

const scannerHealth = [
  { name: "Configuration scan", workers: 3, latency: "42s", status: "Healthy" },
  { name: "Identity posture", workers: 2, latency: "1m 10s", status: "Healthy" },
  { name: "Exposure review", workers: 1, latency: "Idle", status: "Ready" },
  { name: "Repository scanner", workers: 0, latency: "Paused", status: "Attention" },
];

function badgeClass(value: string) {
  const normalized = value.toLowerCase();
  if (["healthy", "ready", "succeeded", "running"].includes(normalized)) return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  if (["queued", "attention"].includes(normalized)) return "bg-amber-50 text-amber-800 ring-amber-200";
  if (normalized === "failed") return "bg-red-50 text-red-800 ring-red-200";
  return "bg-slate-100 text-slate-700 ring-slate-200";
}

export default function ScansPage() {
  const [status, setStatus] = useState("All");
  const filteredJobs = useMemo(
    () => scanJobs.filter((job) => status === "All" || job.status === status),
    [status],
  );

  return (
    <ConsoleLayout
      title="Scans"
      eyebrow="Scanner operations"
      actions={
        <>
          <button className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" type="button">
            Pause queue
          </button>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            Run scan
          </button>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-4">
        {[
          { label: "Running", value: "1" },
          { label: "Queued", value: "1" },
          { label: "Completed today", value: "18" },
          { label: "Worker capacity", value: "6/8" },
        ].map((metric) => (
          <article className="rounded-md border border-slate-200 bg-white p-5 shadow-sm" key={metric.label}>
            <p className="text-sm font-medium text-slate-500">{metric.label}</p>
            <p className="mt-3 text-3xl font-semibold">{metric.value}</p>
          </article>
        ))}
      </section>

      <section className="mt-6 grid gap-6 xl:grid-cols-[1.15fr_0.85fr]">
        <div className="rounded-md border border-slate-200 bg-white shadow-sm">
          <div className="flex flex-col gap-3 border-b border-slate-200 px-5 py-4 md:flex-row md:items-center md:justify-between">
            <div>
              <h2 className="text-base font-semibold">Scan jobs</h2>
              <p className="text-sm text-slate-500">Queue position, scanner progress, and run state</p>
            </div>
            <select
              className="rounded border border-slate-200 px-3 py-2 text-sm outline-none ring-cyan-200 focus:ring"
              value={status}
              onChange={(event) => setStatus(event.target.value)}
            >
              {["All", "Running", "Queued", "Succeeded", "Failed"].map((option) => (
                <option key={option}>{option}</option>
              ))}
            </select>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[840px] text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-5 py-3 font-semibold">Job</th>
                  <th className="px-5 py-3 font-semibold">Account</th>
                  <th className="px-5 py-3 font-semibold">Scanner</th>
                  <th className="px-5 py-3 font-semibold">Progress</th>
                  <th className="px-5 py-3 font-semibold">Status</th>
                  <th className="px-5 py-3 font-semibold">Requested</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredJobs.map((job) => (
                  <tr key={job.id}>
                    <td className="px-5 py-4">
                      <p className="font-medium text-slate-950">{job.name}</p>
                      <p className="text-xs text-slate-500">{job.id}</p>
                    </td>
                    <td className="px-5 py-4 text-slate-600">{job.account}</td>
                    <td className="px-5 py-4 text-slate-600">{job.scanner}</td>
                    <td className="px-5 py-4">
                      <div className="h-2 w-32 rounded bg-slate-100">
                        <div className="h-2 rounded bg-slate-950" style={{ width: `${job.progress}%` }} />
                      </div>
                    </td>
                    <td className="px-5 py-4">
                      <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(job.status)}`}>
                        {job.status}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-slate-600">{job.requestedBy}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="rounded-md border border-slate-200 bg-white shadow-sm">
          <div className="border-b border-slate-200 px-5 py-4">
            <h2 className="text-base font-semibold">Scanner health</h2>
            <p className="text-sm text-slate-500">Worker availability and queue latency</p>
          </div>
          <div className="divide-y divide-slate-100">
            {scannerHealth.map((scanner) => (
              <div className="flex items-center justify-between gap-4 px-5 py-4" key={scanner.name}>
                <div>
                  <p className="font-medium text-slate-950">{scanner.name}</p>
                  <p className="text-sm text-slate-500">{scanner.workers} workers · {scanner.latency}</p>
                </div>
                <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(scanner.status)}`}>
                  {scanner.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </section>
    </ConsoleLayout>
  );
}

