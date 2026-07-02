import { useEffect, useState } from "react";

import { fetchFindings, triggerScan } from "../api/findings";
import FindingsTable from "../components/FindingsTable";
import KpiCards from "../components/KpiCards";
import type { Finding } from "../types/api";

export default function DashboardPage() {
  const [findings, setFindings] = useState<Finding[]>([]);
  const [scanType, setScanType] = useState("aws_security_hub");
  const [target, setTarget] = useState("default-target");
  const [message, setMessage] = useState("");

  async function loadFindings() {
    const rows = await fetchFindings(50);
    setFindings(rows);
  }

  useEffect(() => {
    void loadFindings();
  }, []);

  async function handleTriggerScan() {
    const response = await triggerScan(scanType, target);
    setMessage(`Queued task: ${response.task_id}`);
  }

  return (
    <main className="mx-auto mt-6 grid w-[min(1100px,92vw)] gap-5 pb-8">
      <KpiCards findings={findings} />

      <section className="card page-enter p-5">
        <h2 className="text-lg font-semibold text-ink">Trigger Security Scan</h2>
        <div className="mt-3 grid gap-3 md:grid-cols-3">
          <select
            className="rounded-xl border border-slate-200 bg-white px-3 py-2"
            value={scanType}
            onChange={(e) => setScanType(e.target.value)}
          >
            <option value="aws_security_hub">AWS Security Hub</option>
            <option value="s3">Amazon S3 Scanner</option>
            <option value="trufflehog">TruffleHog</option>
            <option value="zap">OWASP ZAP</option>
          </select>
          <input
            className="rounded-xl border border-slate-200 bg-white px-3 py-2"
            placeholder="Target"
            value={target}
            onChange={(e) => setTarget(e.target.value)}
          />
          <button
            className="rounded-xl bg-ink px-4 py-2 font-semibold text-white"
            onClick={handleTriggerScan}
          >
            Queue Scan
          </button>
        </div>
        {message ? <p className="mt-3 text-sm text-brand-700">{message}</p> : null}
      </section>

      <FindingsTable findings={findings} />
    </main>
  );
}
