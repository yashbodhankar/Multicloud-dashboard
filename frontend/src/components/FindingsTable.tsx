import type { Finding } from "../types/api";

interface FindingsTableProps {
  findings: Finding[];
  onStatusChange?: (id: string, status: string) => void;
  pendingFindingId?: string | null;
}

export default function FindingsTable({
  findings,
  onStatusChange,
  pendingFindingId,
}: FindingsTableProps) {
  return (
    <section className="card page-enter overflow-hidden">
      <div className="border-b border-slate-100 px-5 py-4">
        <h2 className="text-lg font-semibold text-ink">Latest Findings</h2>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-[0.12em] text-slate-500">
            <tr>
              <th className="px-5 py-3">Provider</th>
              <th className="px-5 py-3">Resource</th>
              <th className="px-5 py-3">Severity</th>
              <th className="px-5 py-3">Title</th>
              <th className="px-5 py-3">Compliance</th>
              <th className="px-5 py-3">Risk</th>
              <th className="px-5 py-3">Status</th>
            </tr>
          </thead>
          <tbody>
            {findings.map((item) => (
              <tr key={item.id} className="border-t border-slate-100">
                <td className="px-5 py-3">{item.cloud_provider}</td>
                <td className="px-5 py-3">{item.resource}</td>
                <td className="px-5 py-3 font-semibold uppercase">{item.severity}</td>
                <td className="px-5 py-3">
                  <p className="font-medium text-ink">{item.title}</p>
                  <p className="mt-1 text-xs text-slate-500">{item.recommendation}</p>
                </td>
                <td className="px-5 py-3">{item.compliance_mapping.join(", ") || "Unmapped"}</td>
                <td className="px-5 py-3 font-semibold">{item.risk_score}</td>
                <td className="px-5 py-3">
                  <select
                    className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-xs font-semibold disabled:cursor-not-allowed disabled:opacity-50"
                    disabled={pendingFindingId !== null && pendingFindingId !== undefined}
                    value={item.status}
                    onChange={(event) => onStatusChange?.(item.id, event.target.value)}
                  >
                    <option value="open">Open</option>
                    <option value="in_progress">In progress</option>
                    <option value="resolved">Resolved</option>
                  </select>
                  {pendingFindingId === item.id ? (
                    <p className="mt-1 text-xs text-slate-500">Saving...</p>
                  ) : null}
                </td>
              </tr>
            ))}
            {findings.length === 0 ? (
              <tr>
                <td className="px-5 py-8 text-center text-slate-500" colSpan={7}>
                  No findings available
                </td>
              </tr>
            ) : null}
          </tbody>
        </table>
      </div>
    </section>
  );
}
