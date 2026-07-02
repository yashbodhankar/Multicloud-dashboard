import { apiClient } from "./client";
import type { LoginResponse } from "../types/api";

export async function login(username: string, password: string): Promise<LoginResponse> {
  const payload = await apiClient.post<LoginResponse>("/auth/login", { username, password });
  localStorage.setItem("cloudshield_token", payload.access_token);
  localStorage.setItem("cloudshield_role", payload.role);
  return payload;
}

export function logout(): void {
  localStorage.removeItem("cloudshield_token");
  localStorage.removeItem("cloudshield_role");
}
