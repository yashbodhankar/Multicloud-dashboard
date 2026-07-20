import { ConsoleLayout } from "../components/ConsoleLayout";

const services = [
  { app: "portfolio-web", cpu: "42%", memory: "612 MB", response: "120 ms", status: "Healthy" },
  { app: "payments-api", cpu: "71%", memory: "1.4 GB", response: "260 ms", status: "Watch" },
  { app: "analytics-worker", cpu: "58%", memory: "980 MB", response: "Queue based", status: "Healthy" },
];

function badgeClass(value: string) {
  if (value === "Healthy") return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  return "bg-amber-50 text-amber-800 ring-amber-200";
}

export default function MonitoringPage() {
  return (
    <ConsoleLayout
      title="Monitoring"
      eyebrow="Metrics and performance"
      actions={
        <>
          <a className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" href="http://localhost:9090">
            Prometheus
          </a>
          <a className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" href="http://localhost:3001">
            Grafana
          </a>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-4">
        {[
          { label: "CPU avg", value: "57%" },
          { label: "Memory used", value: "3.1 GB" },
          { label: "Response time", value: "184 ms" },
          { label: "Uptime", value: "98.7%" },
        ].map((metric) => (
          <article className="rounded-md border border-slate-200 bg-white p-5 shadow-sm" key={metric.label}>
            <p className="text-sm font-medium text-slate-500">{metric.label}</p>
            <p className="mt-3 text-3xl font-semibold">{metric.value}</p>
          </article>
        ))}
      </section>

      <section className="mt-6 rounded-md border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-base font-semibold">Application metrics</h2>
          <p className="text-sm text-slate-500">CPU, memory, network response, and health state</p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3 font-semibold">Application</th>
                <th className="px-5 py-3 font-semibold">CPU</th>
                <th className="px-5 py-3 font-semibold">Memory</th>
                <th className="px-5 py-3 font-semibold">Response</th>
                <th className="px-5 py-3 font-semibold">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {services.map((service) => (
                <tr key={service.app}>
                  <td className="px-5 py-4 font-medium text-slate-950">{service.app}</td>
                  <td className="px-5 py-4 text-slate-600">{service.cpu}</td>
                  <td className="px-5 py-4 text-slate-600">{service.memory}</td>
                  <td className="px-5 py-4 text-slate-600">{service.response}</td>
                  <td className="px-5 py-4">
                    <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(service.status)}`}>{service.status}</span>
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
