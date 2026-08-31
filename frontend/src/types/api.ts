export type Severity = "critical" | "high" | "medium" | "low";

export interface Finding {
  id: string;
  cloud_provider: string;
  account_id: string;
  severity: Severity | string;
  title: string;
  description: string;
  source: string;
  resource: string;
  category: string;
  recommendation: string;
  compliance_mapping: string[];
  status: string;
  remediation_state: string;
  risk_score: number;
  metadata: Record<string, unknown>;
  created_at: string;
}

export interface FindingUpdate {
  status?: string;
  remediation_state?: string;
  recommendation?: string;
}

export interface RiskSummary {
  total_findings: number;
  open_findings: number;
  risk_points: number;
  security_score: number;
  severity_counts: Record<string, number>;
  compliance_counts: Record<string, number>;
  remediation_counts: Record<string, number>;
}

export interface CloudAccount {
  id: string;
  name: string;
  provider: string;
  account_id: string;
  auth_type: string;
  region: string;
  access_key_id_masked?: string | null;
  api_key_masked?: string | null;
  role_arn?: string | null;
  project_id?: string | null;
  validation_status: string;
  validation_error?: string | null;
  inventory_status: string;
  inventory_error?: string | null;
  resources: Array<{
    id: string;
    type: string;
    name: string;
    count: number;
    status: string;
  }>;
  service_counts: Record<string, number>;
  estimated_monthly_cost: number;
  last_synced_at?: string | null;
  created_by: string;
  created_at: string;
}

export interface CloudAccountCreate {
  name: string;
  provider: string;
  account_id: string;
  auth_type: string;
  region: string;
  access_key_id?: string;
  secret_access_key?: string;
  api_key?: string;
  service_account_json?: string;
  role_arn?: string;
  project_id?: string;
}

export interface ScanHistory {
  id: string;
  scan_type: string;
  target: string;
  requested_by: string;
  status: string;
  finding_count: number;
  started_at: string;
  finished_at?: string | null;
}

export interface ComplianceSummary {
  total_controls_mapped: number;
  framework_counts: Record<string, number>;
  controls: Array<{
    framework: string;
    control_id: string;
    title: string;
    category: string;
  }>;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  role: string;
}

export interface RegisterRequest {
  username: string;
  password: string;
  email: string;
  full_name: string;
  preferred_clouds: string[];
  cloud_api_key?: string;
  subscription_plan: string;
}

export interface UserProfile {
  username: string;
  email: string;
  full_name: string;
  role: string;
  preferences: {
    preferred_clouds: string[];
    cloud_api_key_masked?: string | null;
  };
  subscription: {
    plan: string;
    status: string;
    seats: number;
    billing_cycle: string;
  };
  created_at: string;
}

export interface UserProfileUpdate {
  email?: string;
  full_name?: string;
  preferred_clouds?: string[];
  cloud_api_key?: string;
}

export interface SubscriptionUpdate {
  plan: string;
  seats: number;
  billing_cycle: string;
}

export interface CloudAccountStatusSummary {
  id: string;
  name: string;
  provider: string;
  account_id: string;
  validation_status: string;
  validation_error?: string | null;
  inventory_status: string;
  inventory_error?: string | null;
  service_counts: Record<string, number>;
  resource_count: number;
  last_synced_at?: string | null;
  is_healthy: boolean;
  health_message: string;
}

export interface CloudStatusDashboard {
  total_accounts: number;
  healthy_accounts: number;
  syncing_accounts: number;
  failed_accounts: number;
  needs_validation: number;
  total_resources: number;
  providers_summary: Record<string, { count: number; healthy: number; resources: number }>;
  accounts: CloudAccountStatusSummary[];
}
