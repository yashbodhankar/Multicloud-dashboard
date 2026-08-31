import { useEffect, useState } from "react";
import { fetchCloudStatusDashboard } from "../api/findings";
import type { CloudStatusDashboard as CloudStatusDashboardType } from "../types/api";

interface StatusIndicatorProps {
  status: "healthy" | "syncing" | "failed" | "needs_validation";
  message: string;
}

function StatusIndicator({ status, message }: StatusIndicatorProps) {
  const statusStyles = {
    healthy: "bg-emerald-100 text-emerald-700 border-emerald-300",
    syncing: "bg-blue-100 text-blue-700 border-blue-300",
    failed: "bg-red-100 text-red-700 border-red-300",
    needs_validation: "bg-amber-100 text-amber-700 border-amber-300",
  };

  const dotColors = {
    healthy: "bg-emerald-500",
    syncing: "bg-blue-500 animate-pulse",
    failed: "bg-red-500",
    needs_validation: "bg-amber-500",
  };

  return (
    <div className={`flex items-center gap-2 rounded-lg border px-3 py-1 text-xs font-medium ${statusStyles[status]}`}>
      <span className={`inline-block h-2 w-2 rounded-full ${dotColors[status]}`}></span>
      {message}
    </div>
  );
}

function ProviderIcon({ provider }: { provider: string }) {
  const icons: Record<string, string> = {
    aws: "☁️",
    gcp: "🌐",
    azure: "◼️",
  };

  return <span className="text-lg">{icons[provider.toLowerCase()] || "⚙️"}</span>;
}

export default function CloudStatusDashboard() {
  const [dashboard, setDashboard] = useState<CloudStatusDashboardType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [refreshInterval, setRefreshInterval] = useState<NodeJS.Timeout | null>(null);

  const loadDashboard = async () => {
    try {
      setError(null);
      const data = await fetchCloudStatusDashboard();
      setDashboard(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load cloud status");
      console.error("Error loading cloud status:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();

    // Refresh every 10 seconds
    const interval = setInterval(loadDashboard, 10000);
    setRefreshInterval(interval);

    return () => {
      if (interval) clearInterval(interval);
    };
  }, []);

  if (error && !dashboard) {
    return (
      <div className="card page-enter mx-auto mt-6 w-[min(1100px,92vw)] rounded-2xl bg-red-50 p-6">
        <p className="text-sm font-semibold text-red-700">Error: {error}</p>
      </div>
    );
  }

  if (loading || !dashboard) {
    return (
      <div className="card page-enter mx-auto mt-6 w-[min(1100px,92vw)] rounded-2xl p-6">
        <div className="flex items-center justify-center py-12">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-gray-200 border-t-brand-600"></div>
          <span className="ml-3 text-sm font-medium text-gray-600">Loading cloud status...</span>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Summary Stats */}
      <div className="card page-enter mx-auto w-[min(1100px,92vw)] rounded-2xl p-6">
        <h2 className="mb-4 text-lg font-bold text-ink">Cloud Accounts Status</h2>

        <div className="grid grid-cols-2 gap-4 md:grid-cols-5">
          {/* Total Accounts */}
          <div className="rounded-xl bg-gradient-to-br from-blue-50 to-blue-100 p-4">
            <p className="text-xs font-semibold uppercase tracking-widest text-blue-600">Total Accounts</p>
            <p className="mt-2 text-3xl font-bold text-blue-900">{dashboard.total_accounts}</p>
          </div>

          {/* Healthy */}
          <div className="rounded-xl bg-gradient-to-br from-emerald-50 to-emerald-100 p-4">
            <p className="text-xs font-semibold uppercase tracking-widest text-emerald-600">Healthy</p>
            <p className="mt-2 text-3xl font-bold text-emerald-900">{dashboard.healthy_accounts}</p>
          </div>

          {/* Syncing */}
          <div className="rounded-xl bg-gradient-to-br from-cyan-50 to-cyan-100 p-4">
            <p className="text-xs font-semibold uppercase tracking-widest text-cyan-600">Syncing</p>
            <p className="mt-2 text-3xl font-bold text-cyan-900">{dashboard.syncing_accounts}</p>
          </div>

          {/* Failed */}
          <div className="rounded-xl bg-gradient-to-br from-red-50 to-red-100 p-4">
            <p className="text-xs font-semibold uppercase tracking-widest text-red-600">Failed</p>
            <p className="mt-2 text-3xl font-bold text-red-900">{dashboard.failed_accounts}</p>
          </div>

          {/* Needs Validation */}
          <div className="rounded-xl bg-gradient-to-br from-amber-50 to-amber-100 p-4">
            <p className="text-xs font-semibold uppercase tracking-widest text-amber-600">Needs Setup</p>
            <p className="mt-2 text-3xl font-bold text-amber-900">{dashboard.needs_validation}</p>
          </div>
        </div>

        {/* Total Resources */}
        <div className="mt-4 rounded-lg border border-gray-200 bg-gray-50 px-4 py-3">
          <p className="text-xs font-semibold uppercase tracking-widest text-gray-600">Total Resources Tracked</p>
          <p className="mt-1 text-2xl font-bold text-gray-900">{dashboard.total_resources} resources</p>
        </div>
      </div>

      {/* Provider Summary */}
      {Object.keys(dashboard.providers_summary).length > 0 && (
        <div className="card page-enter mx-auto w-[min(1100px,92vw)] rounded-2xl p-6">
          <h3 className="mb-4 text-lg font-bold text-ink">By Cloud Provider</h3>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            {Object.entries(dashboard.providers_summary).map(([provider, stats]) => (
              <div key={provider} className="rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow">
                <div className="flex items-center gap-2">
                  <ProviderIcon provider={provider} />
                  <div>
                    <p className="text-sm font-semibold uppercase text-gray-700">{provider}</p>
                    <p className="text-xs text-gray-500">{stats.count} account(s)</p>
                  </div>
                </div>
                <div className="mt-3 space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Healthy:</span>
                    <span className="font-semibold text-emerald-600">
                      {stats.healthy}/{stats.count}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Resources:</span>
                    <span className="font-semibold text-gray-900">{stats.resources}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Individual Cloud Accounts */}
      <div className="card page-enter mx-auto w-[min(1100px,92vw)] rounded-2xl p-6">
        <h3 className="mb-4 text-lg font-bold text-ink">Cloud Accounts Details</h3>
        {dashboard.accounts.length === 0 ? (
          <div className="rounded-lg border border-dashed border-gray-300 bg-gray-50 p-8 text-center">
            <p className="text-sm text-gray-600">No cloud accounts connected yet.</p>
            <p className="mt-2 text-xs text-gray-500">Add your first cloud account to start monitoring.</p>
          </div>
        ) : (
          <div className="space-y-4">
            {dashboard.accounts.map((account) => (
              <div
                key={account.id}
                className="flex flex-col gap-4 rounded-lg border border-gray-200 p-4 hover:shadow-md transition-shadow md:flex-row md:items-center md:justify-between"
              >
                <div className="flex-1">
                  <div className="mb-2 flex items-center gap-3">
                    <ProviderIcon provider={account.provider} />
                    <div>
                      <h4 className="font-semibold text-gray-900">{account.name}</h4>
                      <p className="text-xs text-gray-500">
                        {account.provider.toUpperCase()} • ID: {account.account_id}
                      </p>
                    </div>
                  </div>

                  <div className="mt-2 grid grid-cols-2 gap-2 md:grid-cols-3">
                    <div className="text-xs">
                      <p className="text-gray-600">Validation</p>
                      <p className="font-semibold capitalize text-gray-900">{account.validation_status}</p>
                    </div>
                    <div className="text-xs">
                      <p className="text-gray-600">Inventory</p>
                      <p className="font-semibold capitalize text-gray-900">{account.inventory_status}</p>
                    </div>
                    <div className="text-xs">
                      <p className="text-gray-600">Resources</p>
                      <p className="font-semibold text-gray-900">{account.resource_count}</p>
                    </div>
                  </div>

                  {account.last_synced_at && (
                    <p className="mt-2 text-xs text-gray-500">
                      Last synced: {new Date(account.last_synced_at).toLocaleString()}
                    </p>
                  )}
                </div>

                <div className="flex flex-col items-end gap-2">
                  <StatusIndicator
                    status={
                      account.validation_status === "needs_credentials"
                        ? "needs_validation"
                        : account.inventory_status === "syncing"
                          ? "syncing"
                          : account.inventory_status === "failed"
                            ? "failed"
                            : account.is_healthy
                              ? "healthy"
                              : "syncing"
                    }
                    message={account.health_message}
                  />

                  {account.service_counts && Object.keys(account.service_counts).length > 0 && (
                    <div className="text-right text-xs text-gray-600">
                      <p className="font-semibold">Services:</p>
                      <div className="mt-1 space-y-0.5">
                        {Object.entries(account.service_counts)
                          .slice(0, 3)
                          .map(([service, count]) => (
                            <p key={service} className="text-gray-700">
                              {service}: <span className="font-semibold">{count}</span>
                            </p>
                          ))}
                        {Object.keys(account.service_counts).length > 3 && (
                          <p className="text-gray-500">
                            +{Object.keys(account.service_counts).length - 3} more
                          </p>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
