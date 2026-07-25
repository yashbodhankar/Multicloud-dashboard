import { FormEvent, useState } from "react";

import { login, register } from "../api/auth";
import type { RegisterRequest } from "../types/api";

interface LoginPageProps {
  onLoggedIn: (role: string) => void;
}

export default function LoginPage({ onLoggedIn }: LoginPageProps) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [registerForm, setRegisterForm] = useState<RegisterRequest>({
    username: "",
    password: "",
    email: "",
    full_name: "",
    preferred_clouds: ["aws"],
    cloud_api_key: "",
    subscription_plan: "starter",
  });
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setIsSubmitting(true);
    setError("");
    try {
      const data = await login(username, password);
      onLoggedIn(data.role);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Invalid credentials");
    } finally {
      setIsSubmitting(false);
    }
  }

  async function handleRegister(event: FormEvent) {
    event.preventDefault();
    setIsSubmitting(true);
    setError("");
    try {
      const data = await register(registerForm);
      onLoggedIn(data.role);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to create account");
    } finally {
      setIsSubmitting(false);
    }
  }

  function togglePreferredCloud(cloud: string) {
    const selected = registerForm.preferred_clouds.includes(cloud);
    setRegisterForm({
      ...registerForm,
      preferred_clouds: selected
        ? registerForm.preferred_clouds.filter((item) => item !== cloud)
        : [...registerForm.preferred_clouds, cloud],
    });
  }

  return (
    <main className="grid min-h-screen place-items-center px-4">
      <section className="card page-enter w-full max-w-xl p-8">
        <p className="text-xs font-semibold uppercase tracking-[0.2em] text-brand-700">Secure Access</p>
        <h1 className="mt-2 text-2xl font-bold text-ink">CloudShield Console</h1>
        <p className="mt-2 text-sm text-slate-500">
          Create a workspace or sign in with your registered account.
        </p>

        <div className="mt-6 grid grid-cols-2 rounded-lg bg-slate-100 p-1 text-sm font-semibold">
          <button
            className={`rounded-md px-3 py-2 ${mode === "login" ? "bg-white text-ink shadow-sm" : "text-slate-500"}`}
            onClick={() => {
              setError("");
              setMode("login");
            }}
            type="button"
          >
            Sign In
          </button>
          <button
            className={`rounded-md px-3 py-2 ${mode === "register" ? "bg-white text-ink shadow-sm" : "text-slate-500"}`}
            onClick={() => {
              setError("");
              setMode("register");
            }}
            type="button"
          >
            New User
          </button>
        </div>

        {mode === "login" ? (
          <form className="mt-6 space-y-4" onSubmit={handleSubmit}>
          <label className="block text-sm font-medium text-slate-600">
            Username
            <input
              className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 outline-none ring-brand-300 focus:ring"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
            />
          </label>

          <label className="block text-sm font-medium text-slate-600">
            Password
            <input
              type="password"
              className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 outline-none ring-brand-300 focus:ring"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>

          {error ? <p className="text-sm text-red-600">{error}</p> : null}

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full rounded-xl bg-brand-500 px-4 py-2.5 font-semibold text-white transition hover:bg-brand-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isSubmitting ? "Signing in..." : "Sign In"}
          </button>
          </form>
        ) : (
          <form className="mt-6 grid gap-4" onSubmit={handleRegister}>
            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block text-sm font-medium text-slate-600">
                Full name
                <input
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 outline-none ring-brand-300 focus:ring"
                  value={registerForm.full_name}
                  onChange={(e) => setRegisterForm({ ...registerForm, full_name: e.target.value })}
                  required
                />
              </label>
              <label className="block text-sm font-medium text-slate-600">
                Email
                <input
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 outline-none ring-brand-300 focus:ring"
                  type="email"
                  value={registerForm.email}
                  onChange={(e) => setRegisterForm({ ...registerForm, email: e.target.value })}
                  required
                />
              </label>
              <label className="block text-sm font-medium text-slate-600">
                Username
                <input
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 outline-none ring-brand-300 focus:ring"
                  value={registerForm.username}
                  onChange={(e) => setRegisterForm({ ...registerForm, username: e.target.value })}
                  required
                />
              </label>
              <label className="block text-sm font-medium text-slate-600">
                Password
                <input
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 outline-none ring-brand-300 focus:ring"
                  type="password"
                  value={registerForm.password}
                  onChange={(e) => setRegisterForm({ ...registerForm, password: e.target.value })}
                  required
                />
              </label>
            </div>

            <div>
              <p className="text-sm font-medium text-slate-600">Cloud preference</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {["aws", "gcp"].map((cloud) => (
                  <button
                    key={cloud}
                    type="button"
                    className={`rounded-lg border px-3 py-2 text-sm font-semibold uppercase ${
                      registerForm.preferred_clouds.includes(cloud)
                        ? "border-brand-500 bg-brand-50 text-brand-700"
                        : "border-slate-200 bg-white text-slate-500"
                    }`}
                    onClick={() => togglePreferredCloud(cloud)}
                  >
                    {cloud}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block text-sm font-medium text-slate-600">
                Cloud API key
                <input
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 outline-none ring-brand-300 focus:ring"
                  value={registerForm.cloud_api_key}
                  onChange={(e) => setRegisterForm({ ...registerForm, cloud_api_key: e.target.value })}
                />
              </label>
              <label className="block text-sm font-medium text-slate-600">
                Subscription
                <select
                  className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 outline-none ring-brand-300 focus:ring"
                  value={registerForm.subscription_plan}
                  onChange={(e) => setRegisterForm({ ...registerForm, subscription_plan: e.target.value })}
                >
                  <option value="starter">Starter</option>
                  <option value="team">Team</option>
                  <option value="business">Business</option>
                  <option value="enterprise">Enterprise</option>
                </select>
              </label>
            </div>

            {error ? <p className="text-sm text-red-600">{error}</p> : null}

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full rounded-xl bg-brand-500 px-4 py-2.5 font-semibold text-white transition hover:bg-brand-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {isSubmitting ? "Creating..." : "Create Workspace"}
            </button>
          </form>
        )}
      </section>
    </main>
  );
}
