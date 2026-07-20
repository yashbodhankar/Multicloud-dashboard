import { http } from "../services/http";

type LoginResponse = {
  access_token: string;
  refresh_token: string;
  role: string;
};

export async function login(email: string, password: string): Promise<{ token: string; role: string }> {
  const res = await http.post<LoginResponse>("/auth/login", { email, password });
  return {
    token: res.data.access_token,
    role: res.data.role,
  };
}

export async function logout(): Promise<void> {
  await http.post("/auth/logout");
}

