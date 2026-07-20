import { ConsoleLayout } from "../components/ConsoleLayout";

const accounts = [
  {
    provider: "AWS",
    name: "portfolio-web",
    identifier: "1234-5678-9012",
    regions: "us-east-1",
    status: "Running",
    lastSync: "4 min ago",
    findings: 3,
  },
  {
    provider: "Azure",
    name: "payments-api",
    identifier: "rg-dev-staging",
    regions: "central-india",
    status: "Deploying",
    lastSync: "now",
    findings: 2,
  },
  {
    provider: "Google Cloud",
    name: "analytics-worker",
    identifier: "gcp-prod-analytics",
    regions: "asia-south1",
    status: "Running",
    lastSync: "8 min ago",
    findings: 5,
  },
  {
    provider: "AWS",
    name: "admin-console",
    identifier: "dev-admin",
    regions: "ap-south-1",
    status: "Stopped",
    lastSync: "1h ago",
    findings: 1,
  },
];

function badgeClass(value: string) {
  const normalized = value.toLowerCase();
  if (normalized === "running") return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  if (normalized === "deploying") return "bg-sky-50 text-sky-800 ring-sky-200";
  if (normalized === "stopped") return "bg-slate-100 text-slate-700 ring-slate-200";
  return "bg-slate-100 text-slate-700 ring-slate-200";
}

export default function CloudAccountsPage() {
  return (
    <ConsoleLayout
      title="Multi-cloud deployment"
      eyebrow="Provision compute and run containers"
      actions={
        <>
          <button className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" type="button">
            Refresh status
          </button>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            Provision cloud
          </button>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-4">
          {[
          { label: "Running apps", value: "2" },
          { label: "Providers", value: "3" },
          { label: "Regions covered", value: "4" },
          { label: "Generated URLs", value: "11" },
        ].map((metric) => (
          <article className="rounded-md border border-slate-200 bg-white p-5 shadow-sm" key={metric.label}>
            <p className="text-sm font-medium text-slate-500">{metric.label}</p>
            <p className="mt-3 text-3xl font-semibold">{metric.value}</p>
          </article>
        ))}
      </section>

      <section className="mt-6 rounded-md border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-base font-semibold">Cloud runtime targets</h2>
          <p className="text-sm text-slate-500">Provider, compute target, deployment state, and generated endpoints</p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[860px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3 font-semibold">Application</th>
                <th className="px-5 py-3 font-semibold">Provider</th>
                <th className="px-5 py-3 font-semibold">Compute target</th>
                <th className="px-5 py-3 font-semibold">Region</th>
                <th className="px-5 py-3 font-semibold">Status</th>
                <th className="px-5 py-3 font-semibold">Updated</th>
                <th className="px-5 py-3 font-semibold">Replicas</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {accounts.map((account) => (
                <tr key={`${account.provider}-${account.identifier}`}>
                  <td className="px-5 py-4 font-medium text-slate-950">{account.name}</td>
                  <td className="px-5 py-4 text-slate-600">{account.provider}</td>
                  <td className="px-5 py-4 font-mono text-xs text-slate-600">{account.identifier}</td>
                  <td className="px-5 py-4 text-slate-600">{account.regions}</td>
                  <td className="px-5 py-4">
                    <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(account.status)}`}>
                      {account.status}
                    </span>
                  </td>
                  <td className="px-5 py-4 text-slate-600">{account.lastSync}</td>
                  <td className="px-5 py-4 text-slate-600">{account.findings}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </ConsoleLayout>
  );
}

