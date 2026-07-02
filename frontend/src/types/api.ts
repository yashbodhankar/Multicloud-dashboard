export type Severity = "critical" | "high" | "medium" | "low";

export interface Finding {
  id: string;
  cloud_provider: string;
  account_id: string;
  severity: Severity | string;
  title: string;
  description: string;
  source: string;
  status: string;
  metadata: Record<string, unknown>;
  created_at: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  role: string;
}
