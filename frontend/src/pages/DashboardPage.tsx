import { useEffect, useMemo, useState } from "react";

import {
  createCloudAccount,
  deleteCloudAccount,
  downloadFindingsCsv,
  downloadFindingsJson,
  fetchCloudAccounts,
  fetchComplianceSummary,
  fetchFindings,
  fetchRiskSummary,
  fetchScanHistory,
  fetchUserProfile,
  syncCloudAccount,
  triggerScan,
  updateFinding,
  updateSubscription,
  updateUserProfile,
} from "../api/findings";
import FindingsTable from "../components/FindingsTable";
import KpiCards from "../components/KpiCards";
import type {
  CloudAccount,
  CloudAccountCreate,
  ComplianceSummary,
  Finding,
  RiskSummary,
  ScanHistory,
  SubscriptionUpdate,
  UserProfile,
  UserProfileUpdate,
} from "../types/api";

const defaultAccountForm: CloudAccountCreate = {
  name: "AWS Production",
  provider: "aws",
  account_id: "123456789012",
  auth_type: "access_key",
  region: "us-east-1",
  access_key_id: "",
  secret_access_key: "",
  api_key: "",
  role_arn: "",
  project_id: "",
};

const defaultProfileForm: UserProfileUpdate = {
  email: "",
  full_name: "",
  preferred_clouds: ["aws"],
  cloud_api_key: "",
};

export default function DashboardPage() {
  const [findings, setFindings] = useState<Finding[]>([]);
  const [summary, setSummary] = useState<RiskSummary | null>(null);
  const [accounts, setAccounts] = useState<CloudAccount[]>([]);
  const [scanHistory, setScanHistory] = useState<ScanHistory[]>([]);
  const [compliance, setCompliance] = useState<ComplianceSummary | null>(null);
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [profileForm, setProfileForm] = useState<UserProfileUpdate>(defaultProfileForm);
  const [subscriptionForm, setSubscriptionForm] = useState<SubscriptionUpdate>({
    plan: "starter",
    seats: 1,
    billing_cycle: "monthly",
  });
  const [accountForm, setAccountForm] = useState<CloudAccountCreate>(defaultAccountForm);
  const [scanType, setScanType] = useState("aws_security_hub");
  const [target, setTarget] = useState("default-target");
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  const totals = useMemo(() => {
    const resources = accounts.reduce(
      (sum, account) =>
        sum + account.resources.reduce((resourceSum, resource) => resourceSum + resource.count, 0),
      0,
    );
    const cost = accounts.reduce((sum, account) => sum + account.estimated_monthly_cost, 0);
    return { resources, cost };
  }, [accounts]);

  async function loadDashboard() {
    const [rows, nextSummary, nextAccounts, nextHistory, nextCompliance, nextProfile] =
      await Promise.all([
        fetchFindings(50),
        fetchRiskSummary(),
        fetchCloudAccounts(),
        fetchScanHistory(),
        fetchComplianceSummary(),
        fetchUserProfile(),
      ]);
    setFindings(rows);
    setSummary(nextSummary);
    setAccounts(nextAccounts);
    setScanHistory(nextHistory);
    setCompliance(nextCompliance);
    setProfile(nextProfile);
    setProfileForm({
      email: nextProfile.email,
      full_name: nextProfile.full_name,
      preferred_clouds: nextProfile.preferences.preferred_clouds,
      cloud_api_key: "",
    });
    setSubscriptionForm({
      plan: nextProfile.subscription.plan,
      seats: nextProfile.subscription.seats,
      billing_cycle: nextProfile.subscription.billing_cycle,
    });
  }

  useEffect(() => {
    void loadDashboard()
      .catch((error) => setMessage(error instanceof Error ? error.message : "Unable to load dashboard"))
      .finally(() => setIsLoading(false));
  }, []);

  async function handleTriggerScan() {
    const response = await triggerScan(scanType, target);
    setMessage(`Queued task: ${response.task_id}`);
    window.setTimeout(() => {
      void loadDashboard();
    }, 1500);
  }

  async function handleCreateAccount() {
    const created = await createCloudAccount(accountForm);
    setMessage(`Connected ${created.provider.toUpperCase()} account: ${created.name}`);
    await loadDashboard();
  }

  async function handleSyncAccount(id: string) {
    await syncCloudAccount(id);
    setMessage("Cloud inventory refreshed");
    await loadDashboard();
  }

  async function handleDeleteAccount(id: string) {
    await deleteCloudAccount(id);
    setMessage("Cloud account removed");
    await loadDashboard();
  }

  async function handleSaveProfile() {
    const nextProfile = await updateUserProfile(profileForm);
    setProfile(nextProfile);
    setMessage("Preferences saved");
  }

  async function handleSaveSubscription() {
    const nextProfile = await updateSubscription(subscriptionForm);
    setProfile(nextProfile);
    setMessage("Subscription updated");
  }

  async function handleFindingStatus(id: string, statusValue: string) {
    await updateFinding(id, {
      status: statusValue,
      remediation_state: statusValue === "resolved" ? "completed" : "in_progress",
    });
    await loadDashboard();
  }

  function setPreferredCloud(cloud: string) {
    const selected = profileForm.preferred_clouds?.includes(cloud) ?? false;
    setProfileForm({
      ...profileForm,
      preferred_clouds: selected
        ? profileForm.preferred_clouds?.filter((item) => item !== cloud)
        : [...(profileForm.preferred_clouds ?? []), cloud],
    });
  }

  function handleProviderChange(provider: string) {
    setAccountForm({
      ...defaultAccountForm,
      provider,
      name: provider === "gcp" ? "Google Cloud Production" : "AWS Production",
      account_id: provider === "gcp" ? "gcp-project-001" : "123456789012",
      region: provider === "gcp" ? "us-central1" : "us-east-1",
      auth_type: provider === "gcp" ? "api_key" : "access_key",
      project_id: provider === "gcp" ? "gcp-project-001" : "",
    });
  }

  if (isLoading) {
    return (
      <main className="mx-auto mt-6 w-[min(1100px,92vw)] pb-8">
        <section className="card page-enter p-6 text-sm text-slate-600">Loading dashboard...</section>
      </main>
    );
  }

  return (
    <main className="mx-auto mt-6 grid w-[min(1100px,92vw)] gap-5 pb-8">
      <KpiCards findings={findings} summary={summary} />

      <section className="grid gap-4 md:grid-cols-3">
        <article className="card page-enter p-5">
          <p className="text-xs uppercase tracking-[0.15em] text-slate-500">Connected Clouds</p>
          <p className="mt-2 text-3xl font-bold text-ink">{accounts.length}</p>
        </article>
        <article className="card page-enter p-5">
          <p className="text-xs uppercase tracking-[0.15em] text-slate-500">Managed Resources</p>
          <p className="mt-2 text-3xl font-bold text-brand-700">{totals.resources}</p>
        </article>
        <article className="card page-enter p-5">
          <p className="text-xs uppercase tracking-[0.15em] text-slate-500">Monthly Cloud Spend</p>
          <p className="mt-2 text-3xl font-bold text-emerald-700">
            ${totals.cost.toLocaleString()}
          </p>
        </article>
      </section>

      <section className="card page-enter grid gap-5 p-5 lg:grid-cols-[1fr_0.85fr]">
        <div>
          <h2 className="text-lg font-semibold text-ink">Workspace Preferences</h2>
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            <label className="text-sm font-medium text-slate-600">
              Full name
              <input
                className="mt-1 w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                value={profileForm.full_name ?? ""}
                onChange={(event) => setProfileForm({ ...profileForm, full_name: event.target.value })}
              />
            </label>
            <label className="text-sm font-medium text-slate-600">
              Email
              <input
                className="mt-1 w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                value={profileForm.email ?? ""}
                onChange={(event) => setProfileForm({ ...profileForm, email: event.target.value })}
              />
            </label>
            <label className="text-sm font-medium text-slate-600 sm:col-span-2">
              Cloud API key
              <input
                className="mt-1 w-full rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                value={profileForm.cloud_api_key ?? ""}
                onChange={(event) =>
                  setProfileForm({ ...profileForm, cloud_api_key: event.target.value })
                }
                placeholder={profile?.preferences.cloud_api_key_masked ?? "Paste API key"}
              />
            </label>
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            {["aws", "gcp"].map((cloud) => (
              <button
                key={cloud}
                className={`rounded-lg border px-3 py-2 text-sm font-semibold uppercase ${
                  profileForm.preferred_clouds?.includes(cloud)
                    ? "border-brand-500 bg-brand-50 text-brand-700"
                    : "border-slate-200 bg-white text-slate-500"
                }`}
                onClick={() => setPreferredCloud(cloud)}
                type="button"
              >
                {cloud}
              </button>
            ))}
          </div>
          <button className="mt-4 rounded-lg bg-ink px-4 py-2 text-sm font-semibold text-white" onClick={handleSaveProfile}>
            Save Preferences
          </button>
        </div>

        <div>
          <h2 className="text-lg font-semibold text-ink">Subscription</h2>
          <div className="mt-3 grid gap-3">
            <select
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
              value={subscriptionForm.plan}
              onChange={(event) => setSubscriptionForm({ ...subscriptionForm, plan: event.target.value })}
            >
              <option value="starter">Starter</option>
              <option value="team">Team</option>
              <option value="business">Business</option>
              <option value="enterprise">Enterprise</option>
            </select>
            <input
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
              type="number"
              min={1}
              value={subscriptionForm.seats}
              onChange={(event) =>
                setSubscriptionForm({ ...subscriptionForm, seats: Number(event.target.value) })
              }
            />
            <select
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
              value={subscriptionForm.billing_cycle}
              onChange={(event) =>
                setSubscriptionForm({ ...subscriptionForm, billing_cycle: event.target.value })
              }
            >
              <option value="monthly">Monthly</option>
              <option value="annual">Annual</option>
            </select>
          </div>
          <p className="mt-3 text-sm text-slate-500">
            Current: {profile?.subscription.plan} plan, {profile?.subscription.status}
          </p>
          <button className="mt-4 rounded-lg bg-brand-500 px-4 py-2 text-sm font-semibold text-white" onClick={handleSaveSubscription}>
            Update Subscription
          </button>
        </div>
      </section>

      <section className="card page-enter grid gap-4 p-5 md:grid-cols-[0.9fr_1.1fr]">
        <div>
          <h2 className="text-lg font-semibold text-ink">Connect Cloud Account</h2>
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            <select
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
              value={accountForm.provider}
              onChange={(event) => handleProviderChange(event.target.value)}
            >
              <option value="aws">AWS</option>
              <option value="gcp">Google Cloud</option>
            </select>
            <input
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
              value={accountForm.name}
              onChange={(event) => setAccountForm({ ...accountForm, name: event.target.value })}
              placeholder="Name"
            />
            <input
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
              value={accountForm.account_id}
              onChange={(event) => setAccountForm({ ...accountForm, account_id: event.target.value })}
              placeholder={accountForm.provider === "gcp" ? "Billing account or project" : "AWS account ID"}
            />
            <input
              className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
              value={accountForm.region}
              onChange={(event) => setAccountForm({ ...accountForm, region: event.target.value })}
              placeholder="Region"
            />
            {accountForm.provider === "gcp" ? (
              <>
                <input
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                  value={accountForm.project_id}
                  onChange={(event) =>
                    setAccountForm({ ...accountForm, project_id: event.target.value })
                  }
                  placeholder="Project ID"
                />
                <input
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                  value={accountForm.api_key}
                  onChange={(event) => setAccountForm({ ...accountForm, api_key: event.target.value })}
                  placeholder="Google Cloud API key"
                />
              </>
            ) : (
              <>
                <select
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                  value={accountForm.auth_type}
                  onChange={(event) =>
                    setAccountForm({ ...accountForm, auth_type: event.target.value })
                  }
                >
                  <option value="access_key">Access Key</option>
                  <option value="role">IAM Role</option>
                </select>
                <input
                  className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                  value={accountForm.auth_type === "role" ? accountForm.role_arn : accountForm.access_key_id}
                  onChange={(event) =>
                    setAccountForm(
                      accountForm.auth_type === "role"
                        ? { ...accountForm, role_arn: event.target.value }
                        : { ...accountForm, access_key_id: event.target.value },
                    )
                  }
                  placeholder={accountForm.auth_type === "role" ? "Role ARN" : "Access key ID"}
                />
              </>
            )}
          </div>
          <button className="mt-3 rounded-lg bg-ink px-4 py-2 text-sm font-semibold text-white" onClick={handleCreateAccount}>
            Connect Account
          </button>
        </div>
        <div className="grid gap-2 text-sm">
          {accounts.slice(0, 5).map((account) => (
            <div key={account.id} className="rounded-lg bg-slate-50 px-3 py-2">
              <div className="flex items-center justify-between gap-3">
                <span className="font-medium text-slate-700">{account.name}</span>
                <span className="text-xs font-semibold uppercase text-emerald-700">
                  {account.inventory_status}
                </span>
              </div>
              <p className="mt-1 text-xs text-slate-500">
                {account.provider.toUpperCase()} {account.project_id || account.account_id} | {account.region}
              </p>
              <div className="mt-2 flex flex-wrap gap-2 text-xs text-slate-600">
                {account.resources.map((resource) => (
                  <span key={resource.id} className="rounded-md bg-white px-2 py-1">
                    {resource.name}: {resource.count}
                  </span>
                ))}
              </div>
              <div className="mt-2 flex gap-2">
                <button className="rounded-md bg-white px-2 py-1 text-xs font-semibold text-ink" onClick={() => handleSyncAccount(account.id)}>
                  Sync
                </button>
                <button className="rounded-md bg-white px-2 py-1 text-xs font-semibold text-red-600" onClick={() => handleDeleteAccount(account.id)}>
                  Remove
                </button>
              </div>
            </div>
          ))}
          {accounts.length === 0 ? (
            <p className="rounded-lg bg-slate-50 px-3 py-2 text-slate-500">No accounts connected</p>
          ) : null}
        </div>
      </section>

      <section className="grid gap-5 lg:grid-cols-2">
        <article className="card page-enter p-5">
          <div className="flex items-center justify-between gap-3">
            <h2 className="text-lg font-semibold text-ink">Compliance</h2>
            <span className="rounded-lg bg-slate-100 px-2 py-1 text-xs font-semibold text-slate-600">
              {compliance?.total_controls_mapped ?? 0} mapped
            </span>
          </div>
          <div className="mt-3 grid gap-2 text-sm">
            {Object.entries(compliance?.framework_counts ?? {}).map(([framework, count]) => (
              <div key={framework} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2">
                <span className="font-medium text-slate-700">{framework}</span>
                <span className="font-semibold text-ink">{count}</span>
              </div>
            ))}
            {compliance && Object.keys(compliance.framework_counts).length === 0 ? (
              <p className="rounded-lg bg-slate-50 px-3 py-2 text-slate-500">No mapped controls yet</p>
            ) : null}
          </div>
        </article>

        <article className="card page-enter p-5">
          <div className="flex items-center justify-between gap-3">
            <h2 className="text-lg font-semibold text-ink">Reports</h2>
          </div>
          <div className="mt-3 flex flex-wrap gap-3">
            <button className="rounded-lg bg-ink px-4 py-2 text-sm font-semibold text-white" onClick={() => void downloadFindingsCsv()}>
              CSV Export
            </button>
            <button
              className="rounded-lg border border-slate-200 px-4 py-2 text-sm font-semibold text-ink"
              onClick={() => void downloadFindingsJson()}
            >
              JSON Report
            </button>
          </div>
        </article>
      </section>

      <section className="card page-enter p-5">
        <h2 className="text-lg font-semibold text-ink">Trigger Security Scan</h2>
        <div className="mt-3 grid gap-3 md:grid-cols-3">
          <select
            className="rounded-lg border border-slate-200 bg-white px-3 py-2"
            value={scanType}
            onChange={(e) => setScanType(e.target.value)}
          >
            <option value="aws_security_hub">AWS Security Hub</option>
            <option value="gcp_security">Google Cloud Security</option>
            <option value="s3">Amazon S3 Scanner</option>
            <option value="trufflehog">TruffleHog</option>
            <option value="zap">OWASP ZAP</option>
          </select>
          <input
            className="rounded-lg border border-slate-200 bg-white px-3 py-2"
            placeholder="Target"
            value={target}
            onChange={(e) => setTarget(e.target.value)}
          />
          <button className="rounded-lg bg-ink px-4 py-2 font-semibold text-white" onClick={handleTriggerScan}>
            Queue Scan
          </button>
        </div>
        {message ? <p className="mt-3 text-sm text-brand-700">{message}</p> : null}
      </section>

      <section className="card page-enter overflow-hidden">
        <div className="border-b border-slate-100 px-5 py-4">
          <h2 className="text-lg font-semibold text-ink">Scan History</h2>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-[0.12em] text-slate-500">
              <tr>
                <th className="px-5 py-3">Scanner</th>
                <th className="px-5 py-3">Target</th>
                <th className="px-5 py-3">Status</th>
                <th className="px-5 py-3">Findings</th>
              </tr>
            </thead>
            <tbody>
              {scanHistory.slice(0, 5).map((scan) => (
                <tr key={scan.id} className="border-t border-slate-100">
                  <td className="px-5 py-3 font-medium">{scan.scan_type}</td>
                  <td className="px-5 py-3">{scan.target}</td>
                  <td className="px-5 py-3 uppercase">{scan.status}</td>
                  <td className="px-5 py-3 font-semibold">{scan.finding_count}</td>
                </tr>
              ))}
              {scanHistory.length === 0 ? (
                <tr>
                  <td className="px-5 py-8 text-center text-slate-500" colSpan={4}>
                    No scan history available
                  </td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </section>

      <FindingsTable findings={findings} onStatusChange={handleFindingStatus} />
    </main>
  );
}
