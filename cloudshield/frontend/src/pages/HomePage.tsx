import { useEffect, useMemo, useState } from "react";
import { Link, useLocation } from "react-router-dom";


import { http } from "../services/http";


type HealthResponse = {
  status: "ok" | "degraded" | string;
  checks: {
    api: boolean;
    mongo: boolean;
    redis: boolean;
  };
};

const metrics = [
  { label: "Open Findings", value: "128", delta: "-12%", tone: "text-emerald-700", caption: "since last week" },
  { label: "Critical Risks", value: "7", delta: "+2", tone: "text-red-700", caption: "need review" },
  { label: "Cloud Accounts", value: "18", delta: "3 providers", tone: "text-sky-700", caption: "connected" },
  { label: "Scanner Health", value: "96%", delta: "healthy", tone: "text-emerald-700", caption: "last 24h" },
];

function pageClass(active: boolean) {
  return active
    ? "bg-slate-950 text-white"
    : "text-slate-600 hover:bg-slate-100 hover:text-slate-950";
}


const scannerRows = [
  { name: "Identity posture", provider: "Framework", status: "Ready", progress: 100, result: "Base contract active" },
  { name: "Configuration scan", provider: "Framework", status: "Queued", progress: 72, result: "Retry policy enabled" },
  { name: "Exposure review", provider: "Framework", status: "Idle", progress: 0, result: "Waiting for provider plugin" },
];

const findings = [
  { severity: "Critical", title: "Public storage policy", asset: "prod-data-bucket", owner: "Security", status: "Open" },
  { severity: "High", title: "Root account lacks MFA", asset: "management", owner: "Platform", status: "Open" },
  { severity: "Medium", title: "Unused access key", asset: "ci-service-user", owner: "DevOps", status: "Review" },
  { severity: "Low", title: "Security group description missing", asset: "web-tier", owner: "Infra", status: "Queued" },
];

const accounts = [
  { provider: "AWS", count: 12, status: "Supported", tone: "bg-emerald-50 text-emerald-800 ring-emerald-200" },
  { provider: "Azure", count: 0, status: "Planned", tone: "bg-sky-50 text-sky-800 ring-sky-200" },
  { provider: "Google Cloud", count: 0, status: "Planned", tone: "bg-amber-50 text-amber-800 ring-amber-200" },
];

function statusClass(value: string) {
  const normalized = value.toLowerCase();
  if (["ok", "ready", "supported", "healthy", "open"].includes(normalized)) return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  if (["critical", "failed"].includes(normalized)) return "bg-red-50 text-red-800 ring-red-200";
  if (["high", "queued", "review", "planned"].includes(normalized)) return "bg-amber-50 text-amber-800 ring-amber-200";
  return "bg-slate-100 text-slate-700 ring-slate-200";
}

export function HomePage() {
  const location = useLocation();
  const [health, setHealth] = useState<HealthResponse | null>(null);

  const [healthError, setHealthError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;

    http
      .get<HealthResponse>("/health")
      .then((response) => {
        if (!mounted) return;
        setHealth(response.data);
        setHealthError(null);
      })
      .catch(() => {
        if (!mounted) return;
        setHealthError("API health unavailable from this origin");
      });

    return () => {
      mounted = false;
    };
  }, []);

  const serviceChecks = useMemo(
    () => [
      { name: "API", ok: health?.checks.api ?? false },
      { name: "MongoDB", ok: health?.checks.mongo ?? false },
      { name: "Redis", ok: health?.checks.redis ?? false },
    ],
    [health],
  );

  return (
    <main className="min-h-screen bg-[#f5f7fb] text-slate-950">
      <div className="flex min-h-screen">
        <aside className="hidden w-64 shrink-0 border-r border-slate-200 bg-white px-5 py-6 lg:block">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded bg-slate-950 text-sm font-bold text-white">CS</div>
            <div>
              <p className="text-sm font-semibold">CloudShield</p>
              <p className="text-xs text-slate-500">Security command center</p>
            </div>
          </div>

          <nav className="mt-8 space-y-1 text-sm">
            {[
              { label: "Overview", to: "/" },
              { label: "Findings", to: "/findings" },
              { label: "Scanners", to: "/scans" },
              { label: "Cloud Accounts", to: "/cloud-accounts" },
              { label: "Reports", to: "/reports" },
              { label: "Audit Logs", to: "/audit-logs" },
            ].map((item) => {
              const active =
                item.to === "/" ? location.pathname === "/" : location.pathname === item.to;

              return (
                <Link
                  className={`block rounded px-3 py-2 font-medium ${pageClass(active)}`}
                  to={item.to}
                  key={item.to}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>



        </aside>

        <section className="min-w-0 flex-1">
          <header className="border-b border-slate-200 bg-white px-5 py-4 sm:px-8">

            <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Multicloud dashboard</p>
                <h1 className="mt-1 text-2xl font-semibold tracking-normal text-slate-950 sm:text-3xl">Cloud security overview</h1>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <span className={`rounded px-3 py-1.5 text-sm font-medium ring-1 ${statusClass(health?.status ?? "degraded")}`}>
                  API {health?.status ?? "checking"}
                </span>
                <a className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" href="/docs">
                  API docs
                </a>
              </div>
            </div>
          </header>

          <div className="space-y-6 px-5 py-6 sm:px-8">
            <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">

              {metrics.map((metric) => (

                <article className="rounded-md border border-slate-200 bg-white p-5 shadow-sm" key={metric.label}>
                  <p className="text-sm font-medium text-slate-500">{metric.label}</p>
                  <div className="mt-3 flex items-end justify-between gap-3">
                    <p className="text-3xl font-semibold">{metric.value}</p>
                    <p className={`text-sm font-semibold ${metric.tone}`}>{metric.delta}</p>
                  </div>
                  <p className="mt-1 text-xs text-slate-500">{metric.caption}</p>
                </article>
              ))}
            </section>

            <section className="grid gap-6 xl:grid-cols-[1.3fr_0.7fr]">
              <div className="rounded-md border border-slate-200 bg-white shadow-sm">
                <div className="flex flex-col gap-2 border-b border-slate-200 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
                  <div>
                    <h2 className="text-base font-semibold">Scanner framework</h2>
                    <p className="text-sm text-slate-500">Queue, retry, normalization, progress, and health monitoring</p>
                  </div>
                  <span className="w-fit rounded bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700 ring-1 ring-slate-200">
                    Provider logic not loaded
                  </span>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full min-w-[640px] text-left text-sm">
                    <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                      <tr>
                        <th className="px-5 py-3 font-semibold">Scanner</th>
                        <th className="px-5 py-3 font-semibold">Provider</th>
                        <th className="px-5 py-3 font-semibold">Progress</th>
                        <th className="px-5 py-3 font-semibold">Status</th>
                        <th className="px-5 py-3 font-semibold">Result</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {scannerRows.map((row) => (
                        <tr key={row.name}>
                          <td className="px-5 py-4 font-medium text-slate-950">{row.name}</td>
                          <td className="px-5 py-4 text-slate-600">{row.provider}</td>
                          <td className="px-5 py-4">
                            <div className="h-2 w-32 rounded bg-slate-100">
                              <div className="h-2 rounded bg-slate-950" style={{ width: `${row.progress}%` }} />
                            </div>
                          </td>
                          <td className="px-5 py-4">
                            <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${statusClass(row.status)}`}>{row.status}</span>
                          </td>
                          <td className="px-5 py-4 text-slate-600">{row.result}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="rounded-md border border-slate-200 bg-white p-5 shadow-sm">
                <h2 className="text-base font-semibold">Service health</h2>
                <p className="mt-1 text-sm text-slate-500">{healthError ?? "Live backend dependency checks"}</p>
                <div className="mt-5 space-y-3">
                  {serviceChecks.map((check) => (
                    <div className="flex items-center justify-between rounded border border-slate-200 px-4 py-3" key={check.name}>
                      <span className="text-sm font-medium text-slate-700">{check.name}</span>
                      <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${check.ok ? statusClass("ok") : statusClass("degraded")}`}>
                        {check.ok ? "Online" : "Unknown"}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </section>

            <section className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
              <div className="rounded-md border border-slate-200 bg-white p-5 shadow-sm">
                <h2 className="text-base font-semibold">Cloud accounts</h2>
                <div className="mt-5 space-y-3">
                  {accounts.map((account) => (
                    <div className="flex items-center justify-between border-b border-slate-100 pb-3 last:border-0 last:pb-0" key={account.provider}>
                      <div>
                        <p className="font-medium">{account.provider}</p>
                        <p className="text-sm text-slate-500">{account.count} accounts</p>
                      </div>
                      <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${account.tone}`}>{account.status}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="rounded-md border border-slate-200 bg-white shadow-sm">
                <div className="border-b border-slate-200 px-5 py-4">
                  <h2 className="text-base font-semibold">Priority findings</h2>
                  <p className="text-sm text-slate-500">Security issues ready for triage</p>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full min-w-[640px] text-left text-sm">
                    <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                      <tr>
                        <th className="px-5 py-3 font-semibold">Severity</th>
                        <th className="px-5 py-3 font-semibold">Finding</th>
                        <th className="px-5 py-3 font-semibold">Asset</th>
                        <th className="px-5 py-3 font-semibold">Owner</th>
                        <th className="px-5 py-3 font-semibold">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {findings.map((finding) => (
                        <tr key={`${finding.asset}-${finding.title}`}>
                          <td className="px-5 py-4">
                            <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${statusClass(finding.severity)}`}>{finding.severity}</span>
                          </td>
                          <td className="px-5 py-4 font-medium">{finding.title}</td>
                          <td className="px-5 py-4 text-slate-600">{finding.asset}</td>
                          <td className="px-5 py-4 text-slate-600">{finding.owner}</td>
                          <td className="px-5 py-4 text-slate-600">{finding.status}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </section>
          </div>
        </section>
      </div>
    </main>
  );
}
