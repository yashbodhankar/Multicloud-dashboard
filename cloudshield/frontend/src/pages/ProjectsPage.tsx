import { useMemo, useState } from "react";

import { ConsoleLayout } from "../components/ConsoleLayout";

const projects = [
  { name: "portfolio-web", repo: "github.com/team/portfolio-web", cloud: "AWS", env: "Production", status: "Ready" },
  { name: "payments-api", repo: "github.com/team/payments-api", cloud: "Azure", env: "Staging", status: "Configured" },
  { name: "analytics-worker", repo: "github.com/team/analytics-worker", cloud: "GCP", env: "Production", status: "Ready" },
  { name: "admin-console", repo: "github.com/team/admin-console", cloud: "AWS", env: "Development", status: "Needs env" },
];

function badgeClass(value: string) {
  if (["Ready", "Configured"].includes(value)) return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  return "bg-amber-50 text-amber-800 ring-amber-200";
}

export default function ProjectsPage() {
  const [query, setQuery] = useState("");
  const filteredProjects = useMemo(
    () => projects.filter((project) => `${project.name} ${project.repo} ${project.cloud}`.toLowerCase().includes(query.toLowerCase())),
    [query],
  );

  return (
    <ConsoleLayout
      title="Project management"
      eyebrow="Applications and repositories"
      actions={
        <>
          <button className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" type="button">
            Connect repo
          </button>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            Create project
          </button>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-4">
        {[
          { label: "Projects", value: "9" },
          { label: "Repositories", value: "7" },
          { label: "Environments", value: "14" },
          { label: "Cloud targets", value: "3" },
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
            <h2 className="text-base font-semibold">Projects</h2>
            <p className="text-sm text-slate-500">Repository, target cloud, and environment configuration</p>
          </div>
          <input
            className="w-full rounded border border-slate-200 px-3 py-2 text-sm outline-none ring-cyan-200 focus:ring md:max-w-sm"
            placeholder="Search projects"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[760px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3 font-semibold">Project</th>
                <th className="px-5 py-3 font-semibold">Repository</th>
                <th className="px-5 py-3 font-semibold">Cloud</th>
                <th className="px-5 py-3 font-semibold">Environment</th>
                <th className="px-5 py-3 font-semibold">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredProjects.map((project) => (
                <tr key={project.name}>
                  <td className="px-5 py-4 font-medium text-slate-950">{project.name}</td>
                  <td className="px-5 py-4 font-mono text-xs text-slate-600">{project.repo}</td>
                  <td className="px-5 py-4 text-slate-600">{project.cloud}</td>
                  <td className="px-5 py-4 text-slate-600">{project.env}</td>
                  <td className="px-5 py-4">
                    <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(project.status)}`}>{project.status}</span>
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
