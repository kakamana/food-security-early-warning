"use client";

import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

type SignalBreakdown = {
  price_z: number; ndvi_z: number; climate_z: number; conflict_z: number; composite: number;
};

type Assessment = {
  country: string;
  risk_level: string;
  risk_probability: number;
  signal_breakdown: SignalBreakdown;
  change_points: string[];
  lead_time_months: number;
  timeline: { month: string; risk_proba: number; composite: number; food_security_label: number }[];
  as_of: string;
  disclaimer: string;
};

const COUNTRIES = [
  "Yemen", "Somalia", "South Sudan", "Sudan", "Ethiopia", "Afghanistan",
  "Pakistan", "Niger", "Nigeria", "Mali", "Haiti", "Syria", "Lebanon",
];

export default function Home() {
  const [country, setCountry] = useState("Yemen");
  const [data, setData] = useState<Assessment | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function run() {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API}/assess`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ country }),
      });
      if (!res.ok) {
        setError(`API ${res.status}`);
        setData(null);
      } else {
        setData(await res.json());
      }
    } catch (e: unknown) {
      const msg = e instanceof Error ? e.message : "request failed";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  const levelColor: Record<string, string> = {
    low: "bg-emerald-500", moderate: "bg-amber-400", elevated: "bg-orange-500", high: "bg-rose-600",
  };

  return (
    <main className="min-h-screen p-8 max-w-5xl mx-auto">
      <h1 className="text-3xl font-bold">Food Security Early-Warning</h1>
      <p className="opacity-70 mb-6">
        FAO + NDVI + ERA5 + ACLED — fused into one country-month risk gauge.
      </p>

      <div className="flex flex-wrap gap-3 mb-4 items-end">
        <label className="flex flex-col text-sm">
          <span className="opacity-70">Country</span>
          <select value={country} onChange={(e) => setCountry(e.target.value)} className="border rounded-lg px-2 py-1">
            {COUNTRIES.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </label>
        <button onClick={run} disabled={loading} className="rounded-xl px-4 py-2 bg-black text-white disabled:opacity-50">
          {loading ? "Assessing..." : "Assess"}
        </button>
      </div>

      {error && <div className="text-rose-600 text-sm mb-3">{error}</div>}

      {data && (
        <>
          <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Gauge level={data.risk_level} prob={data.risk_probability} levelColor={levelColor} />
            <div className="rounded-2xl border p-4">
              <div className="text-xs uppercase opacity-60">Signal contributions (z-scored)</div>
              <SignalBars b={data.signal_breakdown} />
              <div className="text-xs mt-2 opacity-60">Lead-time (median months): {data.lead_time_months}</div>
            </div>
          </section>

          <section className="mt-6 rounded-2xl border p-4">
            <div className="text-xs uppercase opacity-60 mb-2">Change-points (CUSUM)</div>
            <ul className="text-sm flex flex-wrap gap-2">
              {data.change_points.length
                ? data.change_points.map((m) => <li key={m} className="px-2 py-0.5 bg-amber-100 rounded">{m}</li>)
                : <li className="opacity-60">none detected</li>}
            </ul>
          </section>

          <section className="mt-6">
            <h2 className="text-lg font-semibold mb-2">Timeline (risk probability)</h2>
            <Timeline timeline={data.timeline} />
          </section>

          <p className="mt-6 text-xs opacity-60 italic">{data.disclaimer}</p>
        </>
      )}
    </main>
  );
}

function Gauge({ level, prob, levelColor }: { level: string; prob: number; levelColor: Record<string, string> }) {
  const pct = Math.round(prob * 100);
  return (
    <div className="rounded-2xl border p-4">
      <div className="text-xs uppercase opacity-60">Risk level</div>
      <div className="flex items-baseline gap-3 mt-1">
        <div className={`px-3 py-1 rounded-full text-white text-sm ${levelColor[level] ?? "bg-gray-500"}`}>{level}</div>
        <div className="text-3xl font-semibold">{pct}%</div>
      </div>
      <div className="h-3 mt-3 bg-gray-100 rounded">
        <div className={`h-3 rounded ${levelColor[level] ?? "bg-gray-500"}`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

function SignalBars({ b }: { b: SignalBreakdown }) {
  const items: [string, number][] = [
    ["price", b.price_z], ["ndvi (lower = worse)", b.ndvi_z],
    ["climate", b.climate_z], ["conflict", b.conflict_z],
  ];
  return (
    <div className="space-y-1 mt-2">
      {items.map(([k, v]) => (
        <div key={k} className="flex items-center text-xs">
          <span className="w-32">{k}</span>
          <span className={`font-mono w-12 text-right ${v >= 0 ? "text-rose-700" : "text-emerald-700"}`}>{v.toFixed(2)}</span>
          <div className="ml-2 flex-1 h-2 bg-gray-100 rounded relative">
            <div
              className={v >= 0 ? "absolute h-2 bg-rose-500 rounded" : "absolute h-2 bg-emerald-500 rounded"}
              style={{
                left: v >= 0 ? "50%" : `${50 - Math.min(Math.abs(v), 3) * 16}%`,
                width: `${Math.min(Math.abs(v), 3) * 16}%`,
              }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}

function Timeline({ timeline }: { timeline: Assessment["timeline"] }) {
  if (!timeline?.length) return <div className="text-sm opacity-60">No timeline.</div>;
  const w = 720;
  const h = 200;
  const ys = timeline.map((p) => p.risk_proba);
  const ymin = 0;
  const ymax = 1;
  const xx = (i: number) => (i / Math.max(timeline.length - 1, 1)) * (w - 30) + 20;
  const yy = (y: number) => h - 20 - ((y - ymin) / (ymax - ymin)) * (h - 40);
  return (
    <svg width={w} height={h} className="border rounded">
      <line x1={0} x2={w} y1={yy(0.4)} y2={yy(0.4)} stroke="#fbbf24" strokeDasharray="4 4" />
      <polyline
        fill="none"
        stroke="#dc2626"
        strokeWidth={2}
        points={timeline.map((p, i) => `${xx(i)},${yy(p.risk_proba)}`).join(" ")}
      />
      {timeline.map((p, i) =>
        p.food_security_label ? <circle key={i} cx={xx(i)} cy={yy(p.risk_proba)} r={2.5} fill="#7f1d1d" /> : null
      )}
    </svg>
  );
}
