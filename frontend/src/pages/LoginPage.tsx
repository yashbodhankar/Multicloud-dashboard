import { FormEvent, useState } from "react";

import { login } from "../api/auth";

interface LoginPageProps {
  onLoggedIn: (role: string) => void;
}

export default function LoginPage({ onLoggedIn }: LoginPageProps) {
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("admin123");
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError("");
    try {
      const data = await login(username, password);
      onLoggedIn(data.role);
    } catch {
      setError("Invalid credentials");
    }
  }

  return (
    <main className="grid min-h-screen place-items-center px-4">
      <section className="card page-enter w-full max-w-md p-8">
        <p className="text-xs font-semibold uppercase tracking-[0.2em] text-brand-700">Secure Access</p>
        <h1 className="mt-2 text-2xl font-bold text-ink">CloudShield Console</h1>
        <p className="mt-2 text-sm text-slate-500">Use your role-based credentials to continue.</p>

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
            className="w-full rounded-xl bg-brand-500 px-4 py-2.5 font-semibold text-white transition hover:bg-brand-700"
          >
            Sign In
          </button>
        </form>
      </section>
    </main>
  );
}
