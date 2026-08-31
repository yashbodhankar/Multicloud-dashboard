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
import CloudStatusDashboard from "../components/CloudStatusDashboard";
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

const AWS_ACCESS_KEY_ID = /^(A3T[A-Z0-9]|AKIA|ASIA)[A-Z0-9]{16}$/;
const AWS_SECRET_ACCESS_KEY = /^[A-Za-z0-9/+=]{40}$/;
const AWS_ROLE_ARN = /^arn:(aws|aws-us-gov|aws-cn):iam::\d{12}:role\/[A-Za-z0-9+=,.@_\-/]+$/;
const CLOUD_API_KEY = /^[A-Za-z0-9._~+/=\-]{16,512}$/;
const GCP_PROJECT_ID = /^[a-z][a-z0-9-]{4,28}[a-z0-9]$/;

function createDefaultAccountForm(provider = "aws"): CloudAccountCreate {
  return {
    name: "",
    provider,
    account_id: "",
    auth_type: provider === "gcp" ? "service_account" : "access_key",
    region: provider === "gcp" ? "us-central1" : "us-east-1",
    access_key_id: "",
    secret_access_key: "",
    api_key: "",
    service_account_json: "",
    role_arn: "",
    project_id: "",
  };
}

const defaultAccountForm: CloudAccountCreate = createDefaultAccountForm();

const defaultProfileForm: UserProfileUpdate = {
  email: "",
  full_name: "",
  preferred_clouds: ["aws"],
  cloud_api_key: "",
};

function clean(value: string | undefined): string {
  return value?.trim() ?? "";
}

function validateCloudAccountForm(form: CloudAccountCreate): string | null {
  if (clean(form.name).length < 2) {
    return "Enter a cloud account name.";
  }
  if (form.provider === "aws") {
    if (!/^\d{12}$/.test(clean(form.account_id))) {
      return "AWS account ID must be exactly 12 digits.";
    }
    if (form.auth_type === "role") {
      return AWS_ROLE_ARN.test(clean(form.role_arn)) ? null : "Enter a valid AWS IAM role ARN.";
    }
    if (!AWS_ACCESS_KEY_ID.test(clean(form.access_key_id))) {
      return "AWS access key ID must be a 20-character AKIA or ASIA key.";
    }
    if (!AWS_SECRET_ACCESS_KEY.test(clean(form.secret_access_key))) {
      return "AWS secret access key must be 40 characters and contain no spaces.";
    }
    return null;
  }

  const projectId = clean(form.project_id);
  if (!GCP_PROJECT_ID.test(projectId)) {
    return "Google Cloud project ID must be 6-30 lowercase letters, numbers, or hyphens.";
  }
  try {
    const key = JSON.parse(clean(form.service_account_json)) as {
      type?: string;
      project_id?: string;
      private_key?: string;
      client_email?: string;
      token_uri?: string;
    };
    if (
      key.type !== "service_account" ||
      key.project_id !== projectId ||
      !key.private_key?.includes("BEGIN PRIVATE KEY") ||
      !key.client_email?.endsWith(".gserviceaccount.com") ||
      !key.token_uri
    ) {
      return "Paste a valid Google Cloud service account JSON key for the selected project.";
    }
  } catch {
    return "Google Cloud service account key must be valid JSON.";
  }
  return null;
}

function normalizeCloudAccountPayload(form: CloudAccountCreate): CloudAccountCreate {
  if (form.provider === "gcp") {
    const projectId = clean(form.project_id);
    return {
      name: clean(form.name),
      provider: "gcp",
      account_id: clean(form.account_id) || projectId,
      auth_type: "service_account",
      region: clean(form.region) || "us-central1",
      project_id: projectId,
      service_account_json: clean(form.service_account_json),
    };
  }

  const base = {
    name: clean(form.name),
    provider: "aws",
    account_id: clean(form.account_id),
    auth_type: form.auth_type,
    region: clean(form.region) || "us-east-1",
  };
  if (form.auth_type === "role") {
    return { ...base, role_arn: clean(form.role_arn) };
  }
  return {
    ...base,
    access_key_id: clean(form.access_key_id),
    secret_access_key: clean(form.secret_access_key),
  };
}

function statusBadgeClass(status: string): string {
  if (status === "synced" || status === "validated" || status === "ready") {
    return "bg-emerald-50 text-emerald-700";
  }
  if (status === "syncing" || status === "pending") {
    return "bg-amber-50 text-amber-700";
  }
  if (status === "failed") {
    return "bg-red-50 text-red-700";
  }
  return "bg-slate-100 text-slate-600";
}

interface DashboardPageProps {
  role: string;
}

export default function DashboardPage({ role }: DashboardPageProps) {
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
  const [target, setTarget] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [connectionStatus, setConnectionStatus] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [pendingAction, setPendingAction] = useState<string | null>(null);
  const [lastUpdatedAt, setLastUpdatedAt] = useState<string | null>(null);
  const canManage = role === "admin" || role === "analyst";
  const canDeleteAccounts = role === "admin";

  const totals = useMemo(() => {
    const resources = accounts.reduce(
      (sum, account) =>
        sum + account.resources.reduce((resourceSum, resource) => resourceSum + resource.count, 0),
      0,
    );
    const cost = accounts.reduce((sum, account) => sum + account.estimated_monthly_cost, 0);
    return { resources, cost };
  }, [accounts]);

  async function loadDashboard(syncForms = false) {
    const [rows, nextSummary, nextAccounts, nextHistory, nextCompliance] = await Promise.all([
      fetchFindings(50),
      fetchRiskSummary(),
      fetchCloudAccounts(),
      fetchScanHistory(),
      fetchComplianceSummary(),
    ]);
    setFindings(rows);
    setSummary(nextSummary);
    setAccounts(nextAccounts);
    setScanHistory(nextHistory);
    setCompliance(nextCompliance);
    setLastUpdatedAt(new Date().toLocaleTimeString());

    if (syncForms || profile === null) {
      const nextProfile = await fetchUserProfile();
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
  }

  async function runAction(action: string, task: () => Promise<void>) {
    setPendingAction(action);
    setError("");
    setMessage("");
    try {
      await task();
    } catch (err) {
      if (action === "connect-account") {
        setConnectionStatus("Connection failed. Review the error and update the cloud credentials.");
      }
      if (action.startsWith("sync-")) {
        await loadDashboard().catch(() => undefined);
      }
      setError(err instanceof Error ? err.message : "Action failed");
    } finally {
      setPendingAction(null);
    }
  }

  useEffect(() => {
    void loadDashboard(true)
      .catch((error) => setMessage(error instanceof Error ? error.message : "Unable to load dashboard"))
      .finally(() => setIsLoading(false));
  }, []);

  useEffect(() => {
    if (isLoading) {
      return;
    }
    const interval = window.setInterval(() => {
      void loadDashboard().catch(() => {
        setError("Realtime refresh failed. The dashboard will retry automatically.");
      });
    }, 10000);
    return () => window.clearInterval(interval);
  }, [isLoading, profile]);

  async function handleTriggerScan() {
    if (!canManage) {
      setError("Your role can view scans but cannot queue new scans.");
      return;
    }
    await runAction("trigger-scan", async () => {
      const response = await triggerScan(scanType, target);
      setMessage(`Queued task: ${response.task_id}`);
      await loadDashboard();
    });
  }

  async function handleCreateAccount() {
    if (!canManage) {
      setError("Your role cannot connect cloud accounts.");
      return;
    }
    const validationError = validateCloudAccountForm(accountForm);
    if (validationError) {
      setError(validationError);
      setMessage("");
      setConnectionStatus("Local validation stopped the request before credentials were sent.");
      return;
    }
    await runAction("connect-account", async () => {
      const providerLabel = accountForm.provider === "gcp" ? "Google Cloud" : "AWS";
      setConnectionStatus(`Validating ${providerLabel} credentials with the cloud provider...`);
      const slowValidationTimer = window.setTimeout(() => {
        setConnectionStatus(
          `${providerLabel} is still validating credentials. This can take a little longer on slow networks.`,
        );
      }, 8000);

      let created: CloudAccount;
      try {
        created = await createCloudAccount(normalizeCloudAccountPayload(accountForm));
      } finally {
        window.clearTimeout(slowValidationTimer);
      }
      setConnectionStatus(
        `${providerLabel} credentials validated. Inventory sync is running in the background.`,
      );
      setAccounts((current) => [created, ...current.filter((account) => account.id !== created.id)]);
      setMessage(`Connected ${created.provider.toUpperCase()} account: ${created.name}`);
      setAccountForm(createDefaultAccountForm(accountForm.provider));
      await loadDashboard();
    });
  }

  async function handleSyncAccount(id: string) {
    if (!canManage) {
      setError("Your role cannot sync cloud accounts.");
      return;
    }
    await runAction(`sync-${id}`, async () => {
      setAccounts((current) =>
        current.map((account) =>
          account.id === id ? { ...account, inventory_status: "syncing", inventory_error: null } : account,
        ),
      );
      await syncCloudAccount(id);
      setMessage("Cloud inventory refreshed");
      await loadDashboard();
    });
  }

  async function handleDeleteAccount(id: string) {
    if (!canDeleteAccounts) {
      setError("Only admins can remove cloud accounts.");
      return;
    }
    if (!window.confirm("Remove this cloud account from CloudShield?")) {
      return;
    }
    await runAction(`delete-${id}`, async () => {
      await deleteCloudAccount(id);
      setMessage("Cloud account removed");
      await loadDashboard();
    });
  }

  async function handleSaveProfile() {
    const cloudApiKey = clean(profileForm.cloud_api_key);
    if (cloudApiKey && !CLOUD_API_KEY.test(cloudApiKey)) {
      setError("Cloud API key must be at least 16 characters and contain no whitespace.");
      setMessage("");
      return;
    }
    await runAction("save-profile", async () => {
      const nextProfile = await updateUserProfile({ ...profileForm, cloud_api_key: cloudApiKey });
      setProfile(nextProfile);
      setProfileForm({
        email: nextProfile.email,
        full_name: nextProfile.full_name,
        preferred_clouds: nextProfile.preferences.preferred_clouds,
        cloud_api_key: "",
      });
      setMessage("Preferences saved");
      await loadDashboard();
    });
  }

  async function handleSaveSubscription() {
    if (!canManage) {
      setError("Your role cannot update subscriptions.");
      return;
    }
    await runAction("save-subscription", async () => {
      const nextProfile = await updateSubscription(subscriptionForm);
      setProfile(nextProfile);
      setMessage("Subscription updated");
      await loadDashboard();
    });
  }

  async function handleFindingStatus(id: string, statusValue: string) {
    if (!canManage) {
      setError("Your role cannot update findings.");
      return;
    }
    await runAction(`finding-${id}`, async () => {
      await updateFinding(id, {
        status: statusValue,
        remediation_state: statusValue === "resolved" ? "completed" : "in_progress",
      });
      await loadDashboard();
    });
  }

  async function handleRefresh() {
    await runAction("refresh", async () => {
      await loadDashboard(true);
      setMessage("Dashboard refreshed");
    });
  }

  async function handleDownloadCsv() {
    await runAction("download-csv", async () => {
      await downloadFindingsCsv();
      setMessage("CSV report downloaded");
    });
  }

  async function handleDownloadJson() {
    await runAction("download-json", async () => {
      await downloadFindingsJson();
      setMessage("JSON report downloaded");
    });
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
    setAccountForm(createDefaultAccountForm(provider));
    setConnectionStatus("");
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
      <section className="card page-enter flex flex-wrap items-center justify-between gap-3 px-5 py-3 text-sm">
        <div>
          <span className="font-semibold text-ink">Live dashboard</span>
          <span className="ml-2 text-slate-500">
            {lastUpdatedAt ? `Updated ${lastUpdatedAt}` : "Waiting for first refresh"}
          </span>
        </div>
        <button
          className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-semibold text-ink disabled:cursor-not-allowed disabled:opacity-50"
          disabled={pendingAction !== null}
          onClick={handleRefresh}
          type="button"
        >
          {pendingAction === "refresh" ? "Refreshing..." : "Refresh"}
        </button>
        {message ? <p className="basis-full text-brand-700">{message}</p> : null}
        {error ? <p className="basis-full text-red-600">{error}</p> : null}
      </section>

      <KpiCards findings={findings} summary={summary} />

      <CloudStatusDashboard />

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
          <button
            className="mt-4 rounded-lg bg-ink px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
            disabled={pendingAction !== null}
            onClick={handleSaveProfile}
            type="button"
          >
            {pendingAction === "save-profile" ? "Saving..." : "Save Preferences"}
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
          <button
            className="mt-4 rounded-lg bg-brand-500 px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
            disabled={pendingAction !== null}
            onClick={handleSaveSubscription}
            type="button"
          >
            {pendingAction === "save-subscription" ? "Updating..." : "Update Subscription"}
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
                <textarea
                  className="min-h-24 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm sm:col-span-2"
                  value={accountForm.service_account_json}
                  onChange={(event) =>
                    setAccountForm({ ...accountForm, service_account_json: event.target.value })
                  }
                  placeholder="Paste Google Cloud service account JSON"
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
                {accountForm.auth_type === "role" ? (
                  <input
                    className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                    value={accountForm.role_arn}
                    onChange={(event) =>
                      setAccountForm({ ...accountForm, role_arn: event.target.value })
                    }
                    placeholder="Role ARN"
                  />
                ) : (
                  <>
                    <input
                      className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                      value={accountForm.access_key_id}
                      onChange={(event) =>
                        setAccountForm({ ...accountForm, access_key_id: event.target.value })
                      }
                      placeholder="Access key ID"
                    />
                    <input
                      className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm"
                      type="password"
                      value={accountForm.secret_access_key}
                      onChange={(event) =>
                        setAccountForm({ ...accountForm, secret_access_key: event.target.value })
                      }
                      placeholder="Secret access key"
                    />
                  </>
                )}
              </>
            )}
          </div>
          <button
            className="mt-3 rounded-lg bg-ink px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
            disabled={pendingAction !== null}
            onClick={handleCreateAccount}
            type="button"
          >
            {pendingAction === "connect-account" ? "Validating..." : "Connect Account"}
          </button>
          {connectionStatus ? (
            <p className="mt-3 rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-600">
              {connectionStatus}
            </p>
          ) : null}
        </div>
        <div className="grid gap-2 text-sm">
          {accounts.slice(0, 5).map((account) => (
            <div key={account.id} className="rounded-lg bg-slate-50 px-3 py-2">
              <div className="flex items-center justify-between gap-3">
                <span className="font-medium text-slate-700">{account.name}</span>
                <span
                  className={`rounded-md px-2 py-1 text-xs font-semibold uppercase ${statusBadgeClass(
                    account.inventory_status,
                  )}`}
                >
                  {account.inventory_status}
                </span>
              </div>
              <p className="mt-1 text-xs text-slate-500">
                {account.provider.toUpperCase()} {account.project_id || account.account_id} | {account.region}
              </p>
              <div className="mt-2 flex flex-wrap gap-2 text-xs">
                <span className={`rounded-md px-2 py-1 ${statusBadgeClass(account.validation_status)}`}>
                  Credentials: {account.validation_status}
                </span>
                <span className={`rounded-md px-2 py-1 ${statusBadgeClass(account.inventory_status)}`}>
                  Inventory: {account.inventory_status}
                </span>
              </div>
              {account.validation_error ? (
                <p className="mt-2 rounded-md bg-red-50 px-2 py-1 text-xs text-red-700">
                  Credential error: {account.validation_error}
                </p>
              ) : null}
              {account.inventory_error ? (
                <p className="mt-2 rounded-md bg-red-50 px-2 py-1 text-xs text-red-700">
                  Inventory error: {account.inventory_error}
                </p>
              ) : null}
              <div className="mt-2 flex flex-wrap gap-2 text-xs text-slate-600">
                {account.resources.map((resource) => (
                  <span key={resource.id} className="rounded-md bg-white px-2 py-1">
                    {resource.name}: {resource.count}
                  </span>
                ))}
              </div>
              <div className="mt-2 flex gap-2">
                <button
                  className="rounded-md bg-white px-2 py-1 text-xs font-semibold text-ink disabled:cursor-not-allowed disabled:opacity-50"
                  disabled={pendingAction !== null}
                  onClick={() => handleSyncAccount(account.id)}
                  type="button"
                >
                  {pendingAction === `sync-${account.id}` ? "Syncing..." : "Sync"}
                </button>
                <button
                  className="rounded-md bg-white px-2 py-1 text-xs font-semibold text-red-600 disabled:cursor-not-allowed disabled:opacity-50"
                  disabled={pendingAction !== null}
                  onClick={() => handleDeleteAccount(account.id)}
                  type="button"
                >
                  {pendingAction === `delete-${account.id}` ? "Removing..." : "Remove"}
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
            <button
              className="rounded-lg bg-ink px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
              disabled={pendingAction !== null}
              onClick={handleDownloadCsv}
              type="button"
            >
              {pendingAction === "download-csv" ? "Downloading..." : "CSV Export"}
            </button>
            <button
              className="rounded-lg border border-slate-200 px-4 py-2 text-sm font-semibold text-ink disabled:cursor-not-allowed disabled:opacity-50"
              disabled={pendingAction !== null}
              onClick={handleDownloadJson}
              type="button"
            >
              {pendingAction === "download-json" ? "Downloading..." : "JSON Report"}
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
          <button
            className="rounded-lg bg-ink px-4 py-2 font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
            disabled={pendingAction !== null}
            onClick={handleTriggerScan}
            type="button"
          >
            {pendingAction === "trigger-scan" ? "Queueing..." : "Queue Scan"}
          </button>
        </div>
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

      <FindingsTable
        findings={findings}
        onStatusChange={handleFindingStatus}
        pendingFindingId={pendingAction?.startsWith("finding-") ? pendingAction.replace("finding-", "") : null}
      />
    </main>
  );
}
