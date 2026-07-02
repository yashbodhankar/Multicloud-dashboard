interface NavbarProps {
  onLogout: () => void;
  role: string;
}

export default function Navbar({ onLogout, role }: NavbarProps) {
  return (
    <header className="card page-enter mx-auto mt-6 flex w-[min(1100px,92vw)] items-center justify-between px-6 py-4">
      <div>
        <p className="text-xs font-semibold uppercase tracking-[0.2em] text-brand-700">CloudShield</p>
        <h1 className="text-xl font-bold text-ink">Multi-Cloud Security & Compliance</h1>
      </div>
      <div className="flex items-center gap-3">
        <span className="rounded-full bg-brand-100 px-3 py-1 text-xs font-semibold uppercase text-brand-700">
          {role}
        </span>
        <button
          className="rounded-xl bg-ink px-4 py-2 text-sm font-semibold text-white transition hover:opacity-90"
          onClick={onLogout}
        >
          Logout
        </button>
      </div>
    </header>
  );
}
