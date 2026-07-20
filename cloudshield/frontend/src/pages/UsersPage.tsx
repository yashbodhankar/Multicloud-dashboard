import { FormEvent, useEffect, useState } from "react";

import { createUser, listUsers, type CreateUserPayload, type User } from "../api/users";

const emptyForm: CreateUserPayload = {
  email: "",
  name: "",
  role: "viewer",
  status: "active",
  password: "",
};

function badgeClass(value: string) {
  if (value === "admin" || value === "active") return "bg-emerald-50 text-emerald-800 ring-emerald-200";
  if (value === "security_analyst") return "bg-sky-50 text-sky-800 ring-sky-200";
  if (value === "disabled") return "bg-slate-100 text-slate-700 ring-slate-200";
  return "bg-amber-50 text-amber-800 ring-amber-200";
}

export default function UsersPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [form, setForm] = useState<CreateUserPayload>(emptyForm);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function refreshUsers() {
    setLoading(true);
    try {
      setUsers(await listUsers());
      setError(null);
    } catch {
      setError("Users can only be viewed by an authenticated admin.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void refreshUsers();
  }, []);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setError(null);
    setMessage(null);

    try {
      const user = await createUser(form);
      setUsers((current) => [user, ...current]);
      setForm(emptyForm);
      setMessage(`${user.email} was created and can sign in now.`);
    } catch {
      setError("Could not create user. Check that the email is unique and the password is strong.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#f5f7fb] px-5 py-6 text-slate-950 sm:px-8">
      <div className="mx-auto grid max-w-6xl gap-6 xl:grid-cols-[0.75fr_1.25fr]">
        <section className="rounded-md border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Admin</p>
          <h1 className="mt-1 text-2xl font-semibold">New user</h1>

          <form className="mt-6 space-y-4" onSubmit={handleSubmit}>
            <label className="block text-sm font-medium text-slate-700">
              Name
              <input
                className="mt-1 w-full rounded border border-slate-200 bg-white px-3 py-2 outline-none ring-cyan-200 focus:ring"
                value={form.name}
                onChange={(event) => setForm({ ...form, name: event.target.value })}
                required
              />
            </label>
            <label className="block text-sm font-medium text-slate-700">
              Email
              <input
                className="mt-1 w-full rounded border border-slate-200 bg-white px-3 py-2 outline-none ring-cyan-200 focus:ring"
                type="email"
                value={form.email}
                onChange={(event) => setForm({ ...form, email: event.target.value })}
                required
              />
            </label>
            <label className="block text-sm font-medium text-slate-700">
              Temporary password
              <input
                className="mt-1 w-full rounded border border-slate-200 bg-white px-3 py-2 outline-none ring-cyan-200 focus:ring"
                type="password"
                minLength={12}
                value={form.password}
                onChange={(event) => setForm({ ...form, password: event.target.value })}
                required
              />
            </label>
            <div className="grid gap-3 sm:grid-cols-2">
              <label className="block text-sm font-medium text-slate-700">
                Role
                <select
                  className="mt-1 w-full rounded border border-slate-200 bg-white px-3 py-2 outline-none ring-cyan-200 focus:ring"
                  value={form.role}
                  onChange={(event) => setForm({ ...form, role: event.target.value as CreateUserPayload["role"] })}
                >
                  <option value="viewer">Viewer</option>
                  <option value="security_analyst">Security analyst</option>
                  <option value="admin">Admin</option>
                </select>
              </label>
              <label className="block text-sm font-medium text-slate-700">
                Status
                <select
                  className="mt-1 w-full rounded border border-slate-200 bg-white px-3 py-2 outline-none ring-cyan-200 focus:ring"
                  value={form.status}
                  onChange={(event) => setForm({ ...form, status: event.target.value as CreateUserPayload["status"] })}
                >
                  <option value="active">Active</option>
                  <option value="disabled">Disabled</option>
                </select>
              </label>
            </div>

            {message ? <p className="text-sm text-emerald-700">{message}</p> : null}
            {error ? <p className="text-sm text-red-600">{error}</p> : null}

            <button
              className="w-full rounded bg-slate-950 px-4 py-2.5 text-sm font-semibold text-white hover:bg-slate-800 disabled:opacity-60"
              disabled={saving}
              type="submit"
            >
              {saving ? "Creating..." : "Create user"}
            </button>
          </form>
        </section>

        <section className="rounded-md border border-slate-200 bg-white shadow-sm">
          <div className="border-b border-slate-200 px-5 py-4">
            <h2 className="text-base font-semibold">Users</h2>
            <p className="text-sm text-slate-500">Admin-created users are email verified immediately.</p>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px] text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-5 py-3 font-semibold">User</th>
                  <th className="px-5 py-3 font-semibold">Role</th>
                  <th className="px-5 py-3 font-semibold">Status</th>
                  <th className="px-5 py-3 font-semibold">Verified</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {loading ? (
                  <tr>
                    <td className="px-5 py-5 text-slate-500" colSpan={4}>
                      Loading users...
                    </td>
                  </tr>
                ) : users.length === 0 ? (
                  <tr>
                    <td className="px-5 py-5 text-slate-500" colSpan={4}>
                      No users yet.
                    </td>
                  </tr>
                ) : (
                  users.map((user) => (
                    <tr key={user.id}>
                      <td className="px-5 py-4">
                        <p className="font-medium text-slate-950">{user.name}</p>
                        <p className="text-slate-500">{user.email}</p>
                      </td>
                      <td className="px-5 py-4">
                        <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(user.role)}`}>
                          {user.role.replace("_", " ")}
                        </span>
                      </td>
                      <td className="px-5 py-4">
                        <span className={`rounded px-2.5 py-1 text-xs font-semibold ring-1 ${badgeClass(user.status)}`}>
                          {user.status}
                        </span>
                      </td>
                      <td className="px-5 py-4 text-slate-600">{user.email_verified ? "Yes" : "No"}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </main>
  );
}
