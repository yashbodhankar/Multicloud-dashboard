import { Navigate, Route, Routes } from "react-router-dom";

import AuthenticatedRoute from "./AuthenticatedRoute";
import LandingPage from "../pages/LandingPage";
import { HomePage } from "../pages/HomePage";
import LoginPage from "../pages/LoginPage";
import CloudAccountsPage from "../pages/CloudAccountsPage";
import DeploymentsPage from "../pages/DeploymentsPage";
import LogsPage from "../pages/LogsPage";
import MonitoringPage from "../pages/MonitoringPage";
import ProjectsPage from "../pages/ProjectsPage";
import RegistryPage from "../pages/RegistryPage";
import UsersPage from "../pages/UsersPage";

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />

      <Route
        path="/dashboard"
        element={
          <AuthenticatedRoute>
            <HomePage />
          </AuthenticatedRoute>
        }
      />

      <Route
        path="/projects"
        element={
          <AuthenticatedRoute>
            <ProjectsPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/deployments"
        element={
          <AuthenticatedRoute>
            <DeploymentsPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/registry"
        element={
          <AuthenticatedRoute>
            <RegistryPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/cloud-deployment"
        element={
          <AuthenticatedRoute>
            <CloudAccountsPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/monitoring"
        element={
          <AuthenticatedRoute>
            <MonitoringPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/logs"
        element={
          <AuthenticatedRoute>
            <LogsPage />
          </AuthenticatedRoute>
        }
      />
      <Route
        path="/users"
        element={
          <AuthenticatedRoute>
            <UsersPage />
          </AuthenticatedRoute>
        }
      />

      <Route path="/findings" element={<Navigate to="/projects" replace />} />
      <Route path="/scans" element={<Navigate to="/deployments" replace />} />
      <Route path="/cloud-accounts" element={<Navigate to="/cloud-deployment" replace />} />
      <Route path="/reports" element={<Navigate to="/registry" replace />} />
      <Route path="/audit-logs" element={<Navigate to="/logs" replace />} />

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

