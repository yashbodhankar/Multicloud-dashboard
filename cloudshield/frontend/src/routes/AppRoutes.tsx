import { Navigate, Route, Routes } from "react-router-dom";

import AuthenticatedRoute from "./AuthenticatedRoute";
import { HomePage } from "../pages/HomePage";
import LoginPage from "../pages/LoginPage";
import FindingsPage from "../pages/FindingsPage";
import ScansPage from "../pages/ScansPage";
import CloudAccountsPage from "../pages/CloudAccountsPage";
import ReportsPage from "../pages/ReportsPage";
import AuditLogsPage from "../pages/AuditLogsPage";

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />

      <Route
        path="/"
        element={
          <AuthenticatedRoute>
            <HomePage />
          </AuthenticatedRoute>
        }
      />

      <Route
        path="/findings"
        element={
          <AuthenticatedRoute>
            <FindingsPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/scans"
        element={
          <AuthenticatedRoute>
            <ScansPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/cloud-accounts"
        element={
          <AuthenticatedRoute>
            <CloudAccountsPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/reports"
        element={
          <AuthenticatedRoute>
            <ReportsPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/audit-logs"
        element={
          <AuthenticatedRoute>
            <AuditLogsPage />
          </AuthenticatedRoute>
        }
      />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

