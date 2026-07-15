import { Navigate } from "react-router-dom";

import { useAuthStore } from "../store/authStore";

interface AuthenticatedRouteProps {
  children: React.ReactElement;
}

export default function AuthenticatedRoute({ children }: AuthenticatedRouteProps) {
  const { token, initialized } = useAuthStore();

  if (!initialized) return null;
  if (!token) return <Navigate to="/login" replace />;

  return children;
}

