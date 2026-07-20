import { useMemo, useState } from "react";

import { ConsoleLayout } from "../components/ConsoleLayout";

const auditEvents = [
  {
    id: "AUD-9102",
    action: "auth.login",
    actor: "admin@cloudshield.io",
    entity: "session",
    result: "Success",
    ip: "172.20.0.1",
    time: "2 min ago",
  },
  {
    id: "AUD-9101",
    action: "users.create",
    actor: "admin@cloudshield.io",
    entity: "user@cloudshield.io",
    result: "Success",
    ip: "172.20.0.1",
    time: "8 min ago",
  },
  {
    id: "AUD-9097",
    action: "scan.start",
    actor: "demo.user@cloudshield.io",
    entity: "SCAN-2045",
    result: "Success",
    ip: "10.0.2.15",
    time: "1h ago",
  },
  {
    id: "AUD-9088",
    action: "auth.login_failed",
    actor: "unknown",
    entity: "admin@cloudshield.io",
    result: "Denied",
    ip: "198.51.100.24",
    time: "3h ago",
  },
  {
    id: "AUD-9070",
    action: "report.generate",
    actor: "platform@cloudshield.io",
    entity: "RPT-882",
    result: "Success",
    ip: "10.0.2.20",
    time: "Yesterday",
  },
];

function badgeClass(value: string) {
  if (value.toLowerCase() === "denied") return "bg-red-50 text-red-800 ring-red-200";
  return "bg-emerald-50 text-emerald-800 ring-emerald-200";
}

export default function AuditLogsPage() {
  const [query, setQuery] = useState("");
  const filteredEvents = useMemo(
    () =>
      auditEvents.filter((event) =>
        `${event.id} ${event.action} ${event.actor} ${event.entity} ${event.ip}`.toLowerCase().includes(query.toLowerCase()),
      ),
    [query],
  );

  return (
    <ConsoleLayout
      title="Audit Logs"
      eyebrow="Security evidence"
      actions={
        <>
          <button className="rounded border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50" type="button">
            Export events
          </button>
          <button className="rounded bg-slate-950 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800" type="button">
            Create alert
          </button>
        </>
      }
    >
      <section className="grid gap-4 md:grid-cols-4">
        {[
          { label: "Events today", value: "412" },
          { label: "Denied actions", value: "6" },
          { label: "Unique actors", value: "18" },
          { label: "Retention", value: "365d" },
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
            <h2 className="text-base font-semibold">Event stream</h2>
            <p className="text-sm text-slate-500">Authentication, user, scanner, and report activity</p>
          </div>
          <input
            className="w-full rounded border border-slate-200 px-3 py-2 text-sm outline-none ring-cyan-200 focus:ring md:max-w-sm"
            placeholder="Search actor, action, entity, IP"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[900px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-3 font-semibold">Time</th>
                <th className="px-5 py-3 font-semibold">Actor</th>
                <th className="px-5 py-3 font-semibold">Action</th>
                <th className="px-5 py-3 font-semibold">Entity</th>
                <th className="px-5 py-3 font-semibold">Result</th>
                <th className="px-5 py-3 font-semibold">IP address</th>
                <th className="px-5 py-3 font-semibold">Event ID</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredEvents.map((event) => (
                <tr key={event.id}>
                  <td className="px-5 py-4 text-slate-600">{event.time}</td>
                  <td className="px-5 py-4 font-medium text-slate-950">{event.actor}</td>
                  <td className="px-5 py-4 font-mono text-xs text-slate-700">{event.action}</td>
                  <td className="px-5 py-4 text-slate-600">{event.entity}</td>
                  <td className="px-5 py-4">
                    <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(event.result)}`}>
                      {event.result}
                    </span>
                  </td>
                  <td className="px-5 py-4 font-mono text-xs text-slate-600">{event.ip}</td>
                  <td className="px-5 py-4 text-slate-500">{event.id}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </ConsoleLayout>
  );
}

