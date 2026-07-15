import { useEffect } from "react";
import { BrowserRouter } from "react-router-dom";

import { AppRoutes } from "../routes/AppRoutes";
import { useAuthStore } from "../store/authStore";

export function App() {
  const initFromStorage = useAuthStore((s) => s.initFromStorage);

  useEffect(() => {
    initFromStorage();
  }, [initFromStorage]);

  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  );
}

