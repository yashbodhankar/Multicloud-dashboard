import { create } from "zustand";

export type AuthRole = "admin" | "viewer" | string;

type AuthState = {
  token: string | null;
  role: AuthRole;
  initialized: boolean;
  setAuth: (token: string, role?: AuthRole) => void;
  clearAuth: () => void;
  initFromStorage: () => void;
};

const TOKEN_KEY = "cloudshield_token";
const ROLE_KEY = "cloudshield_role";

export const useAuthStore = create<AuthState>((set) => ({
  token: null,
  role: "viewer",
  initialized: false,
  setAuth: (token, role) => {
    localStorage.setItem(TOKEN_KEY, token);
    if (role) localStorage.setItem(ROLE_KEY, role);
    set({ token, role: role ?? "viewer", initialized: true });
  },
  clearAuth: () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(ROLE_KEY);
    set({ token: null, role: "viewer", initialized: true });
  },
  initFromStorage: () => {
    const token = localStorage.getItem(TOKEN_KEY);
    const role = (localStorage.getItem(ROLE_KEY) ?? "viewer") as AuthRole;
    set({ token, role, initialized: true });
  },
}));

