import { ConsoleLayout } from "../components/ConsoleLayout";

const pipeline = [
  { label: "Repository", value: "GitHub connected", status: "Ready" },
  { label: "Docker build", value: "12 images built", status: "Healthy" },
  { label: "Registry", value: "8 active tags", status: "Synced" },
  { label: "Cloud deploy", value: "3 providers", status: "Online" },
  { label: "Monitoring", value: "98.7% uptime", status: "Live" },
];

const deployments = [
  { app: "portfolio-web", cloud: "AWS", env: "Production", status: "Running", url: "portfolio.example.com" },
  { app: "payments-api", cloud: "Azure", env: "Staging", status: "Deploying", url: "staging-payments.example.com" },
  { app: "analytics-worker", cloud: "GCP", env: "Production", status: "Running", url: "worker.internal" },
];

function badgeClass(value: string) {
  const normalized = value.toLowerCase();
  if (["ready", "healthy", "synced", "online", "live", "running"].includes(normalized)) {
    return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  }
  if (normalized === "deploying") return "bg-sky-50 text-sky-800 ring-sky-200";
  return "bg-slate-100 text-slate-700 ring-slate-200";
}

export function HomePage() {
  return (
    <ConsoleLayout
      title="Multi-cloud development dashboard"
      eyebrow="Deployment control center"
      actions={
        <>
          <button className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" type="button">
            Import repository
          </button>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            New deployment
          </button>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {[
          { label: "Projects", value: "9", caption: "connected repositories" },
          { label: "Deployments", value: "24", caption: "across cloud providers" },
          { label: "Build success", value: "96%", caption: "last 30 builds" },
          { label: "Alerts", value: "3", caption: "need attention" },
        ].map((metric) => (
          <article className="rounded-md border border-slate-200 bg-white p-5 shadow-sm" key={metric.label}>
            <p className="text-sm font-medium text-slate-500">{metric.label}</p>
            <p className="mt-3 text-3xl font-semibold">{metric.value}</p>
            <p className="mt-1 text-xs text-slate-500">{metric.caption}</p>
          </article>
        ))}
      </section>

      <section className="mt-6 grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
        <div className="rounded-md border border-slate-200 bg-white shadow-sm">
          <div className="border-b border-slate-200 px-5 py-4">
            <h2 className="text-base font-semibold">Automation pipeline</h2>
            <p className="text-sm text-slate-500">Repository to cloud deployment flow</p>
          </div>
          <div className="divide-y divide-slate-100">
            {pipeline.map((item, index) => (
              <div className="flex items-center justify-between gap-4 px-5 py-4" key={item.label}>
                <div className="flex items-center gap-3">
                  <div className="grid h-8 w-8 place-items-center rounded bg-slate-950 text-xs font-semibold text-white">{index + 1}</div>
                  <div>
                    <p className="font-medium text-slate-950">{item.label}</p>
                    <p className="text-sm text-slate-500">{item.value}</p>
                  </div>
                </div>
                <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(item.status)}`}>{item.status}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-md border border-slate-200 bg-white shadow-sm">
          <div className="border-b border-slate-200 px-5 py-4">
            <h2 className="text-base font-semibold">Active deployments</h2>
            <p className="text-sm text-slate-500">Applications currently running or being deployed</p>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px] text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-5 py-3 font-semibold">Application</th>
                  <th className="px-5 py-3 font-semibold">Cloud</th>
                  <th className="px-5 py-3 font-semibold">Environment</th>
                  <th className="px-5 py-3 font-semibold">Status</th>
                  <th className="px-5 py-3 font-semibold">URL</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {deployments.map((deployment) => (
                  <tr key={deployment.app}>
                    <td className="px-5 py-4 font-medium text-slate-950">{deployment.app}</td>
                    <td className="px-5 py-4 text-slate-600">{deployment.cloud}</td>
                    <td className="px-5 py-4 text-slate-600">{deployment.env}</td>
                    <td className="px-5 py-4">
                      <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(deployment.status)}`}>
                        {deployment.status}
                      </span>
                    </td>
                    <td className="px-5 py-4 font-mono text-xs text-slate-600">{deployment.url}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>
    </ConsoleLayout>
  );
}
