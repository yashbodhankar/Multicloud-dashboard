import { ConsoleLayout } from "../components/ConsoleLayout";

const steps = ["Fetch code", "Docker build", "Image push", "Cloud deploy", "Health check"];

const deployments = [
  { id: "DEP-4512", project: "portfolio-web", image: "registry.local/portfolio:v12", cloud: "AWS", status: "Running", progress: 100 },
  { id: "DEP-4511", project: "payments-api", image: "registry.local/payments:v8", cloud: "Azure", status: "Deploying", progress: 72 },
  { id: "DEP-4508", project: "admin-console", image: "registry.local/admin:v3", cloud: "AWS", status: "Failed", progress: 40 },
];

function badgeClass(value: string) {
  if (value === "Running") return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  if (value === "Deploying") return "bg-sky-50 text-sky-800 ring-sky-200";
  return "bg-red-50 text-red-800 ring-red-200";
}

export default function DeploymentsPage() {
  return (
    <ConsoleLayout
      title="Deployment engine"
      eyebrow="Docker build and release pipeline"
      actions={
        <>
          <button className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" type="button">
            View queue
          </button>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            Deploy project
          </button>
        </>
      }
    >
      <section className="rounded-md border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-base font-semibold">Deployment flow</h2>
        <div className="mt-5 grid gap-3 md:grid-cols-5">
          {steps.map((step, index) => (
            <div className="rounded border border-slate-200 p-4" key={step}>
              <div className="grid h-8 w-8 place-items-center rounded bg-slate-950 text-xs font-semibold text-white">{index + 1}</div>
              <p className="mt-3 text-sm font-semibold text-slate-950">{step}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mt-6 rounded-md border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-base font-semibold">Deployments</h2>
          <p className="text-sm text-slate-500">Image URL, cloud target, and deployment status</p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[840px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3 font-semibold">Deployment</th>
                <th className="px-5 py-3 font-semibold">Project</th>
                <th className="px-5 py-3 font-semibold">Image</th>
                <th className="px-5 py-3 font-semibold">Cloud</th>
                <th className="px-5 py-3 font-semibold">Progress</th>
                <th className="px-5 py-3 font-semibold">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {deployments.map((deployment) => (
                <tr key={deployment.id}>
                  <td className="px-5 py-4 font-medium text-slate-950">{deployment.id}</td>
                  <td className="px-5 py-4 text-slate-600">{deployment.project}</td>
                  <td className="px-5 py-4 font-mono text-xs text-slate-600">{deployment.image}</td>
                  <td className="px-5 py-4 text-slate-600">{deployment.cloud}</td>
                  <td className="px-5 py-4">
                    <div className="h-2 w-32 rounded bg-slate-100">
                      <div className="h-2 rounded bg-slate-950" style={{ width: `${deployment.progress}%` }} />
                    </div>
                  </td>
                  <td className="px-5 py-4">
                    <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(deployment.status)}`}>
                      {deployment.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </ConsoleLayout>
  );
}
