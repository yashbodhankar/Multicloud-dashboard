import { apiClient } from "./client";
import type { LoginResponse, RegisterRequest } from "../types/api";

export async function login(username: string, password: string): Promise<LoginResponse> {
  const payload = await apiClient.post<LoginResponse>("/auth/login", { username, password });
  localStorage.setItem("cloudshield_token", payload.access_token);
  localStorage.setItem("cloudshield_role", payload.role);
  return payload;
}

export async function register(payload: RegisterRequest): Promise<LoginResponse> {
  const data = await apiClient.post<LoginResponse>("/auth/register", payload);
  localStorage.setItem("cloudshield_token", data.access_token);
  localStorage.setItem("cloudshield_role", data.role);
  return data;
}

export function logout(): void {
  localStorage.removeItem("cloudshield_token");
  localStorage.removeItem("cloudshield_role");
}
