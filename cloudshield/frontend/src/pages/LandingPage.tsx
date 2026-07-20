import { Link } from "react-router-dom";

const proofPoints = [
  { label: "Project service", value: "Repositories and environments" },
  { label: "Deployment engine", value: "Docker build and registry push" },
  { label: "Monitoring", value: "Metrics, logs, and analytics" },
];

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-slate-950 text-white">
      <section className="relative flex min-h-screen items-center overflow-hidden">
        <img
          className="absolute inset-0 h-full w-full object-cover opacity-45"
          src="https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1800&q=85"
          alt=""
        />
        <div className="absolute inset-0 bg-slate-950/60" />

        <div className="relative mx-auto grid w-[min(1180px,92vw)] gap-10 py-16 lg:grid-cols-[1.05fr_0.95fr] lg:items-center">
          <div>
            <p className="text-sm font-semibold uppercase tracking-widest text-cyan-200">Multi-Cloud Development Dashboard</p>
            <h1 className="mt-4 max-w-3xl text-4xl font-semibold tracking-normal sm:text-6xl">
              Deploy and monitor applications across clouds
            </h1>
            <p className="mt-5 max-w-2xl text-base leading-7 text-slate-200 sm:text-lg">
              Connect repositories, build Docker images, push to a registry, deploy containers, and monitor logs from one interface.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link className="rounded bg-white px-5 py-3 text-sm font-semibold text-slate-950 hover:bg-cyan-100" to="/login">
                Sign in
              </Link>
              <Link className="rounded border border-white/40 px-5 py-3 text-sm font-semibold text-white hover:bg-white/10" to="/dashboard">
                Open dashboard
              </Link>
            </div>
          </div>

          <div className="rounded-md border border-white/15 bg-white/10 p-5 shadow-2xl backdrop-blur">
            <div className="flex items-center justify-between border-b border-white/10 pb-4">
              <div>
                <p className="text-sm font-semibold">Deployment overview</p>
                <p className="text-xs text-slate-300">Repository to cloud automation</p>
              </div>
              <span className="rounded bg-emerald-300 px-2.5 py-1 text-xs font-bold text-emerald-950">Healthy</span>
            </div>
            <div className="mt-5 grid gap-3 sm:grid-cols-3">
              {proofPoints.map((item) => (
                <div className="rounded border border-white/10 bg-slate-950/45 p-4" key={item.label}>
                  <p className="text-xs font-semibold uppercase tracking-wide text-cyan-100">{item.label}</p>
                  <p className="mt-3 text-sm text-slate-100">{item.value}</p>
                </div>
              ))}
            </div>
            <div className="mt-5 space-y-3">
              {["Docker image build", "Registry upload", "Cloud health check"].map((label, index) => (
                <div className="rounded border border-white/10 bg-slate-950/35 p-4" key={label}>
                  <div className="flex items-center justify-between gap-4">
                    <span className="text-sm font-medium">{label}</span>
                    <span className="text-xs text-slate-300">{index === 0 ? "Ready" : index === 1 ? "Queued" : "Review"}</span>
                  </div>
                  <div className="mt-3 h-2 rounded bg-white/10">
                    <div className="h-2 rounded bg-cyan-300" style={{ width: `${90 - index * 24}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
