import { ConsoleLayout } from "../components/ConsoleLayout";

const images = [
  { name: "portfolio-web", tag: "v12", size: "184 MB", pushed: "12 min ago", cloud: "AWS pull enabled" },
  { name: "payments-api", tag: "v8", size: "256 MB", pushed: "38 min ago", cloud: "Azure pull enabled" },
  { name: "analytics-worker", tag: "v4", size: "311 MB", pushed: "2h ago", cloud: "GCP pull enabled" },
  { name: "admin-console", tag: "v3", size: "202 MB", pushed: "Yesterday", cloud: "AWS pull enabled" },
];

export default function RegistryPage() {
  return (
    <ConsoleLayout
      title="Container registry"
      eyebrow="Docker image storage"
      actions={
        <>
          <button className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" type="button">
            Prune old tags
          </button>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            Push image
          </button>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-4">
        {[
          { label: "Images", value: "18" },
          { label: "Active tags", value: "42" },
          { label: "Storage used", value: "5.8 GB" },
          { label: "Pull tokens", value: "6" },
        ].map((metric) => (
          <article className="rounded-md border border-slate-200 bg-white p-5 shadow-sm" key={metric.label}>
            <p className="text-sm font-medium text-slate-500">{metric.label}</p>
            <p className="mt-3 text-3xl font-semibold">{metric.value}</p>
          </article>
        ))}
      </section>

      <section className="mt-6 rounded-md border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-base font-semibold">Docker images</h2>
          <p className="text-sm text-slate-500">Images created by the deployment engine</p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3 font-semibold">Image</th>
                <th className="px-5 py-3 font-semibold">Tag</th>
                <th className="px-5 py-3 font-semibold">Size</th>
                <th className="px-5 py-3 font-semibold">Pushed</th>
                <th className="px-5 py-3 font-semibold">Cloud access</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {images.map((image) => (
                <tr key={`${image.name}-${image.tag}`}>
                  <td className="px-5 py-4 font-medium text-slate-950">{image.name}</td>
                  <td className="px-5 py-4 font-mono text-xs text-slate-600">{image.tag}</td>
                  <td className="px-5 py-4 text-slate-600">{image.size}</td>
                  <td className="px-5 py-4 text-slate-600">{image.pushed}</td>
                  <td className="px-5 py-4 text-slate-600">{image.cloud}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </ConsoleLayout>
  );
}
