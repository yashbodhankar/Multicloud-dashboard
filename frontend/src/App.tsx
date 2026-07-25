import { useMemo, useState } from "react";

import { logout } from "./api/auth";
import Navbar from "./components/Navbar";
import DashboardPage from "./pages/DashboardPage";
import LoginPage from "./pages/LoginPage";

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("cloudshield_token"));
  const [role, setRole] = useState(() => localStorage.getItem("cloudshield_role") ?? "viewer");

  const isAuthenticated = useMemo(() => Boolean(token), [token]);

  if (!isAuthenticated) {
    return (
      <LoginPage
        onLoggedIn={(nextRole) => {
          setRole(nextRole);
          setToken(localStorage.getItem("cloudshield_token"));
        }}
      />
    );
  }

  return (
    <>
      <Navbar
        role={role}
        onLogout={() => {
          logout();
          setToken(null);
        }}
      />
      <DashboardPage role={role} />
    </>
  );
}
