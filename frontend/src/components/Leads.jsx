import { useMemo } from "react";

export function MiniTrace({ signal, height = 70, color = "#EA5F3A", label, highlight }) {
  const W = 400;
  const H = height;
  const d = useMemo(() => {
    let lo = Infinity;
    let hi = -Infinity;
    for (const v of signal) {
      if (v < lo) lo = v;
      if (v > hi) hi = v;
    }
    const span = hi - lo || 1;
    lo -= span * 0.1;
    hi += span * 0.1;
    let p = "";
    signal.forEach((v, i) => {
      const x = (i / (signal.length - 1)) * W;
      const y = (1 - (v - lo) / (hi - lo)) * H;
      p += `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
    });
    return p;
  }, [signal, H]);
  return (
    <svg className={`mini ${highlight ? "hot" : ""}`} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" role="img" aria-label={label ? `Lead ${label}` : "ECG lead"}>
      <rect x="0" y="0" width={W} height={H} rx="6" fill="#fff6f2" />
      {[1, 2, 3, 4, 5, 6, 7, 8, 9].map((s) => (
        <line key={s} x1={(s / 10) * W} x2={(s / 10) * W} y1="0" y2={H} stroke="#f7d3c7" strokeWidth="1" />
      ))}
      <path d={d} fill="none" stroke={color} strokeWidth="1.6" strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
      {label && <text x="8" y="16" fontSize="13" fontWeight="800" fill="#282929">{label}</text>}
    </svg>
  );
}

export function TwelveLead({ preview, importance }) {
  const top = new Set((importance || []).slice(0, 3).map((l) => l.lead));
  return (
    <div className="lead-grid">
      {preview.leads.map((l, i) => (
        <MiniTrace key={l} signal={preview.signals[i]} label={l} highlight={top.has(l)} color={top.has(l) ? "#c2255c" : "#EA5F3A"} />
      ))}
    </div>
  );
}

export function LeadImportance({ items }) {
  const max = Math.max(...items.map((e) => Math.abs(e.impact)), 1e-6);
  return (
    <div className="limp">
      {items.map((e) => (
        <div key={e.lead} className="limp-row" title={`Hiding lead ${e.lead} changes the probability by ${(e.impact * 100).toFixed(1)} points`}>
          <span className="name">{e.lead}</span>
          <span className="axis">
            <span style={{ width: `${(Math.abs(e.impact) / max) * 100}%`, background: e.impact >= 0 ? "var(--t1)" : "#c9cede" }} />
          </span>
          <span className="v">{e.impact >= 0 ? "+" : ""}{(e.impact * 100).toFixed(1)}</span>
        </div>
      ))}
    </div>
  );
}
