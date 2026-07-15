import { http } from "../services/http";

export async function login(username: string, password: string): Promise<{ token: string; role: string }> {
  const res = await http.post("/auth/login", { username, password });
  return res.data;
}

export async function logout(): Promise<void> {
  await http.post("/auth/logout");
}

