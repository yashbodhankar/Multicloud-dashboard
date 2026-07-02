import type { Finding } from "../types/api";

interface FindingsTableProps {
  findings: Finding[];
}

export default function FindingsTable({ findings }: FindingsTableProps) {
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
              <th className="px-5 py-3">Account</th>
              <th className="px-5 py-3">Severity</th>
              <th className="px-5 py-3">Title</th>
              <th className="px-5 py-3">Source</th>
            </tr>
          </thead>
          <tbody>
            {findings.map((item) => (
              <tr key={item.id} className="border-t border-slate-100">
                <td className="px-5 py-3">{item.cloud_provider}</td>
                <td className="px-5 py-3">{item.account_id}</td>
                <td className="px-5 py-3 font-semibold uppercase">{item.severity}</td>
                <td className="px-5 py-3">{item.title}</td>
                <td className="px-5 py-3">{item.source}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
