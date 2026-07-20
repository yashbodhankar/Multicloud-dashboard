import { useMemo, useState } from "react";

import { ConsoleLayout } from "../components/ConsoleLayout";

const findings = [
  {
    id: "FND-1024",
    severity: "Critical",
    title: "Public read policy on production data bucket",
    asset: "prod-data-bucket",
    account: "AWS Production",
    owner: "Security",
    status: "Open",
    age: "2h",
  },
  {
    id: "FND-1018",
    severity: "High",
    title: "Root account MFA disabled",
    asset: "management",
    account: "AWS Organization",
    owner: "Platform",
    status: "Open",
    age: "1d",
  },
  {
    id: "FND-1007",
    severity: "Medium",
    title: "Access key unused for more than 90 days",
    asset: "ci-service-user",
    account: "AWS Shared Services",
    owner: "DevOps",
    status: "Review",
    age: "3d",
  },
  {
    id: "FND-0998",
    severity: "Low",
    title: "Security group description missing",
    asset: "web-tier",
    account: "AWS Production",
    owner: "Infrastructure",
    status: "Queued",
    age: "5d",
  },
];

const severityOptions = ["All", "Critical", "High", "Medium", "Low"];

function badgeClass(value: string) {
  const normalized = value.toLowerCase();
  if (normalized === "critical") return "bg-red-50 text-red-800 ring-red-200";
  if (normalized === "high") return "bg-orange-50 text-orange-800 ring-orange-200";
  if (normalized === "medium" || normalized === "review" || normalized === "queued") {
    return "bg-amber-50 text-amber-800 ring-amber-200";
  }
  if (normalized === "open") return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  return "bg-slate-100 text-slate-700 ring-slate-200";
}

export default function FindingsPage() {
  const [query, setQuery] = useState("");
  const [severity, setSeverity] = useState("All");

  const filteredFindings = useMemo(
    () =>
      findings.filter((finding) => {
        const matchesSeverity = severity === "All" || finding.severity === severity;
        const haystack = `${finding.id} ${finding.title} ${finding.asset} ${finding.account} ${finding.owner}`.toLowerCase();
        return matchesSeverity && haystack.includes(query.toLowerCase());
      }),
    [query, severity],
  );

  return (
    <ConsoleLayout
      title="Findings"
      eyebrow="Risk triage"
      actions={
        <>
          <button className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" type="button">
            Export CSV
          </button>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            Assign selected
          </button>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-4">
        {[
          { label: "Open", value: "128", tone: "text-slate-950" },
          { label: "Critical", value: "7", tone: "text-red-700" },
          { label: "High", value: "22", tone: "text-orange-700" },
          { label: "Mean age", value: "4.8d", tone: "text-slate-950" },
        ].map((item) => (
          <article className="rounded-md border border-slate-200 bg-white p-5 shadow-sm" key={item.label}>
            <p className="text-sm font-medium text-slate-500">{item.label}</p>
            <p className={`mt-3 text-3xl font-semibold ${item.tone}`}>{item.value}</p>
          </article>
        ))}
      </section>

      <section className="mt-6 rounded-md border border-slate-200 bg-white shadow-sm">
        <div className="flex flex-col gap-3 border-b border-slate-200 px-5 py-4 md:flex-row md:items-center md:justify-between">
          <input
            className="w-full rounded border border-slate-200 px-3 py-2 text-sm outline-none ring-cyan-200 focus:ring md:max-w-sm"
            placeholder="Search findings, assets, owners"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
          <div className="flex flex-wrap gap-2">
            {severityOptions.map((option) => (
              <button
                className={`rounded px-3 py-2 text-sm font-semibold ${
                  severity === option ? "bg-slate-950 text-white" : "border border-slate-200 text-slate-700 hover:bg-slate-50"
                }`}
                key={option}
                type="button"
                onClick={() => setSeverity(option)}
              >
                {option}
              </button>
            ))}
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[900px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3 font-semibold">Finding</th>
                <th className="px-5 py-3 font-semibold">Severity</th>
                <th className="px-5 py-3 font-semibold">Asset</th>
                <th className="px-5 py-3 font-semibold">Account</th>
                <th className="px-5 py-3 font-semibold">Owner</th>
                <th className="px-5 py-3 font-semibold">Status</th>
                <th className="px-5 py-3 font-semibold">Age</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredFindings.map((finding) => (
                <tr key={finding.id}>
                  <td className="px-5 py-4">
                    <p className="font-medium text-slate-950">{finding.title}</p>
                    <p className="text-xs text-slate-500">{finding.id}</p>
                  </td>
                  <td className="px-5 py-4">
                    <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(finding.severity)}`}>
                      {finding.severity}
                    </span>
                  </td>
                  <td className="px-5 py-4 text-slate-600">{finding.asset}</td>
                  <td className="px-5 py-4 text-slate-600">{finding.account}</td>
                  <td className="px-5 py-4 text-slate-600">{finding.owner}</td>
                  <td className="px-5 py-4">
                    <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(finding.status)}`}>
                      {finding.status}
                    </span>
                  </td>
                  <td className="px-5 py-4 text-slate-600">{finding.age}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </ConsoleLayout>
  );
}

