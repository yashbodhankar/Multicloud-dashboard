import { useMemo, useState } from "react";

import { ConsoleLayout } from "../components/ConsoleLayout";

const reports = [
  {
    id: "RPT-882",
    name: "Executive risk summary",
    type: "Executive",
    status: "Ready",
    generatedBy: "CloudShield Admin",
    created: "Today, 10:20",
    coverage: "3 accounts",
  },
  {
    id: "RPT-879",
    name: "CIS benchmark evidence",
    type: "Compliance",
    status: "Generating",
    generatedBy: "Demo User",
    created: "Today, 09:50",
    coverage: "AWS Production",
  },
  {
    id: "RPT-873",
    name: "Public exposure review",
    type: "Technical",
    status: "Ready",
    generatedBy: "Platform",
    created: "Yesterday",
    coverage: "2 accounts",
  },
  {
    id: "RPT-861",
    name: "Monthly remediation trend",
    type: "Executive",
    status: "Failed",
    generatedBy: "CloudShield Admin",
    created: "Jul 12",
    coverage: "All accounts",
  },
];

function badgeClass(value: string) {
  const normalized = value.toLowerCase();
  if (normalized === "ready") return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  if (normalized === "generating") return "bg-sky-50 text-sky-800 ring-sky-200";
  if (normalized === "failed") return "bg-red-50 text-red-800 ring-red-200";
  return "bg-slate-100 text-slate-700 ring-slate-200";
}

export default function ReportsPage() {
  const [type, setType] = useState("All");
  const filteredReports = useMemo(
    () => reports.filter((report) => type === "All" || report.type === type),
    [type],
  );

  return (
    <ConsoleLayout
      title="Reports"
      eyebrow="Evidence and summaries"
      actions={
        <>
          <select
            className="rounded border border-slate-200 px-3 py-2 text-sm outline-none ring-cyan-200 focus:ring"
            value={type}
            onChange={(event) => setType(event.target.value)}
          >
            {["All", "Executive", "Compliance", "Technical"].map((option) => (
              <option key={option}>{option}</option>
            ))}
          </select>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            Generate report
          </button>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-4">
        {[
          { label: "Ready", value: "14" },
          { label: "Generating", value: "1" },
          { label: "Schedules", value: "5" },
          { label: "Evidence files", value: "238" },
        ].map((metric) => (
          <article className="rounded-md border border-slate-200 bg-white p-5 shadow-sm" key={metric.label}>
            <p className="text-sm font-medium text-slate-500">{metric.label}</p>
            <p className="mt-3 text-3xl font-semibold">{metric.value}</p>
          </article>
        ))}
      </section>

      <section className="mt-6 grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        <div className="rounded-md border border-slate-200 bg-white shadow-sm">
          <div className="border-b border-slate-200 px-5 py-4">
            <h2 className="text-base font-semibold">Report library</h2>
            <p className="text-sm text-slate-500">Generated artifacts and in-progress jobs</p>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[820px] text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-5 py-3 font-semibold">Report</th>
                  <th className="px-5 py-3 font-semibold">Type</th>
                  <th className="px-5 py-3 font-semibold">Coverage</th>
                  <th className="px-5 py-3 font-semibold">Status</th>
                  <th className="px-5 py-3 font-semibold">Created</th>
                  <th className="px-5 py-3 font-semibold">Owner</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredReports.map((report) => (
                  <tr key={report.id}>
                    <td className="px-5 py-4">
                      <p className="font-medium text-slate-950">{report.name}</p>
                      <p className="text-xs text-slate-500">{report.id}</p>
                    </td>
                    <td className="px-5 py-4 text-slate-600">{report.type}</td>
                    <td className="px-5 py-4 text-slate-600">{report.coverage}</td>
                    <td className="px-5 py-4">
                      <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(report.status)}`}>
                        {report.status}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-slate-600">{report.created}</td>
                    <td className="px-5 py-4 text-slate-600">{report.generatedBy}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="rounded-md border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="text-base font-semibold">Scheduled reports</h2>
          <div className="mt-5 space-y-4">
            {[
              { name: "Weekly executive summary", cadence: "Every Monday at 08:00", recipients: "Leadership" },
              { name: "Monthly CIS evidence", cadence: "First day of month", recipients: "Compliance" },
              { name: "Critical findings digest", cadence: "Daily at 17:00", recipients: "Security" },
            ].map((schedule) => (
              <div className="border-b border-slate-100 pb-4 last:border-0 last:pb-0" key={schedule.name}>
                <p className="font-medium text-slate-950">{schedule.name}</p>
                <p className="mt-1 text-sm text-slate-500">{schedule.cadence}</p>
                <p className="mt-1 text-sm text-slate-500">{schedule.recipients}</p>
              </div>
            ))}
          </div>
        </div>
      </section>
    </ConsoleLayout>
  );
}

