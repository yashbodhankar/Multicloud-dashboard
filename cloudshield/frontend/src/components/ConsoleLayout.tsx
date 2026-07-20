import { Link, useLocation, useNavigate } from "react-router-dom";
import type { ReactNode } from "react";

import { useAuthStore } from "../store/authStore";

type ConsoleLayoutProps = {
  title: string;
  eyebrow?: string;
  actions?: ReactNode;
  children: ReactNode;
};

const navItems = [
  { label: "Overview", to: "/dashboard" },
  { label: "Projects", to: "/projects" },
  { label: "Deployments", to: "/deployments" },
  { label: "Registry", to: "/registry" },
  { label: "Cloud Deploy", to: "/cloud-deployment" },
  { label: "Monitoring", to: "/monitoring" },
  { label: "Logs", to: "/logs" },
  { label: "Users", to: "/users" },
];

function navClass(active: boolean) {
  return active
    ? "bg-slate-950 text-white"
    : "text-slate-600 hover:bg-slate-100 hover:text-slate-950";
}

export function ConsoleLayout({ title, eyebrow = "Development console", actions, children }: ConsoleLayoutProps) {
  const location = useLocation();
  const navigate = useNavigate();
  const clearAuth = useAuthStore((state) => state.clearAuth);
  const role = useAuthStore((state) => state.role);

  function handleSignOut() {
    clearAuth();
    navigate("/login", { replace: true });
  }

  return (
    <main className="min-h-screen bg-[#f5f7fb] text-slate-950">
      <div className="flex min-h-screen">
        <aside className="hidden w-64 shrink-0 border-r border-slate-200 bg-white px-5 py-6 lg:block">
          <Link className="flex items-center gap-3" to="/dashboard">
            <div className="grid h-10 w-10 place-items-center rounded bg-slate-950 text-sm font-bold text-white">CS</div>
            <div>
              <p className="text-sm font-semibold">Multi-Cloud Dev</p>
              <p className="text-xs text-slate-500">Deployment dashboard</p>
            </div>
          </Link>

          <nav className="mt-8 space-y-1 text-sm">
            {navItems.map((item) => (
              <Link
                className={`block rounded px-3 py-2 font-medium ${navClass(location.pathname === item.to)}`}
                to={item.to}
                key={item.to}
              >
                {item.label}
              </Link>
            ))}
          </nav>

          <div className="mt-8 border-t border-slate-200 pt-5">
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Signed in</p>
            <p className="mt-1 text-sm font-medium capitalize text-slate-800">{role.replace("_", " ")}</p>
            <button
              className="mt-4 w-full rounded border border-slate-200 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
              type="button"
              onClick={handleSignOut}
            >
              Sign out
            </button>
          </div>
        </aside>

        <section className="min-w-0 flex-1">
          <header className="border-b border-slate-200 bg-white px-5 py-4 sm:px-8">
            <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{eyebrow}</p>
                <h1 className="mt-1 text-2xl font-semibold tracking-normal text-slate-950 sm:text-3xl">{title}</h1>
              </div>
              {actions ? <div className="flex flex-wrap items-center gap-2">{actions}</div> : null}
            </div>

            <nav className="mt-4 flex gap-2 overflow-x-auto text-sm lg:hidden">
              {navItems.map((item) => (
                <Link
                  className={`shrink-0 rounded px-3 py-2 font-medium ${navClass(location.pathname === item.to)}`}
                  to={item.to}
                  key={item.to}
                >
                  {item.label}
                </Link>
              ))}
            </nav>
          </header>

          <div className="px-5 py-6 sm:px-8">{children}</div>
        </section>
      </div>
    </main>
  );
}
