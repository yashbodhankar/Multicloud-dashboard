import { apiClient } from "./client";
import type {
  CloudAccount,
  CloudAccountCreate,
  CloudStatusDashboard,
  ComplianceSummary,
  Finding,
  FindingUpdate,
  RiskSummary,
  ScanHistory,
  SubscriptionUpdate,
  UserProfile,
  UserProfileUpdate,
} from "../types/api";

export function fetchFindings(limit = 50): Promise<Finding[]> {
  return apiClient.get<Finding[]>(`/findings?limit=${limit}`);
}

export function fetchRiskSummary(): Promise<RiskSummary> {
  return apiClient.get<RiskSummary>("/findings/summary");
}

export function triggerScan(scan_type: string, target: string): Promise<{ task_id: string; message: string }> {
  return apiClient.post("/scans/trigger", { scan_type, target });
}

export function fetchCloudAccounts(): Promise<CloudAccount[]> {
  return apiClient.get<CloudAccount[]>("/cloud-accounts");
}

export function fetchCloudStatusDashboard(): Promise<CloudStatusDashboard> {
  return apiClient.get<CloudStatusDashboard>("/cloud-accounts/status/dashboard");
}

export function createCloudAccount(payload: CloudAccountCreate): Promise<CloudAccount> {
  return apiClient.post<CloudAccount>("/cloud-accounts", payload);
}

export function syncCloudAccount(id: string): Promise<CloudAccount> {
  return apiClient.post<CloudAccount>(`/cloud-accounts/${id}/sync`, {});
}

export function deleteCloudAccount(id: string): Promise<void> {
  return apiClient.delete<void>(`/cloud-accounts/${id}`);
}

export function updateFinding(id: string, payload: FindingUpdate): Promise<Finding> {
  return apiClient.patch<Finding>(`/findings/${id}`, payload);
}

export function fetchUserProfile(): Promise<UserProfile> {
  return apiClient.get<UserProfile>("/users/me");
}

export function updateUserProfile(payload: UserProfileUpdate): Promise<UserProfile> {
  return apiClient.patch<UserProfile>("/users/me", payload);
}

export function updateSubscription(payload: SubscriptionUpdate): Promise<UserProfile> {
  return apiClient.patch<UserProfile>("/users/me/subscription", payload);
}

export function fetchScanHistory(): Promise<ScanHistory[]> {
  return apiClient.get<ScanHistory[]>("/scans/history");
}

export function fetchComplianceSummary(): Promise<ComplianceSummary> {
  return apiClient.get<ComplianceSummary>("/compliance/summary");
}

export function downloadFindingsCsv(): Promise<void> {
  return apiClient.download("/reports/findings.csv", "cloudshield-findings.csv");
}

export function downloadFindingsJson(): Promise<void> {
  return apiClient.download("/reports/findings.json", "cloudshield-findings.json");
}
