import { apiClient } from "./client";
import type { Finding } from "../types/api";

export function fetchFindings(limit = 50): Promise<Finding[]> {
  return apiClient.get<Finding[]>(`/findings?limit=${limit}`);
}

export function triggerScan(scan_type: string, target: string): Promise<{ task_id: string; message: string }> {
  return apiClient.post("/scans/trigger", { scan_type, target });
}
