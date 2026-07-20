import { http } from "../services/http";

export type User = {
  id: string;
  email: string;
  name: string;
  role: "admin" | "security_analyst" | "viewer";
  status: "active" | "disabled";
  email_verified: boolean;
  created_at: string;
  updated_at: string;
};

export type CreateUserPayload = {
  email: string;
  name: string;
  role: User["role"];
  status: User["status"];
  password: string;
};

export async function listUsers(): Promise<User[]> {
  const res = await http.get<User[]>("/users");
  return res.data;
}

export async function createUser(payload: CreateUserPayload): Promise<User> {
  const res = await http.post<User>("/users", payload);
  return res.data;
}
