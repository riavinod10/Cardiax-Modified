import { useMemo, useState } from "react";
import { CLASS_COLORS as TIER_COLORS } from "../api.js";

export function EcgTrace({ preview, height = 220 }) {
  const [hover, setHover] = useState(null);
  const W = 1000;
  const H = height;
  const pad = { l: 44, r: 12, t: 12, b: 28 };
  const { path, peaks, xs, ys, min, max, dur } = useMemo(() => {
    const s = preview.signal;
    const fs = preview.fs;
    let lo = Infinity;
    let hi = -Infinity;
    for (const v of s) {
      if (v < lo) lo = v;
      if (v > hi) hi = v;
    }
    const span = hi - lo || 1;
    lo -= span * 0.08;
    hi += span * 0.08;
    const duration = s.length / fs;
    const X = (i) => pad.l + (i / (s.length - 1)) * (W - pad.l - pad.r);
    const Y = (v) => pad.t + (1 - (v - lo) / (hi - lo)) * (H - pad.t - pad.b);
    let d = "";
    s.forEach((v, i) => {
      d += `${i ? "L" : "M"}${X(i).toFixed(1)},${Y(v).toFixed(1)}`;
    });
    return {
      path: d,
      peaks: preview.r_peaks.filter((p) => p < s.length).map((p) => [X(p), Y(s[p]), p]),
      xs: X,
      ys: Y,
      min: lo,
      max: hi,
      dur: duration,
    };
  }, [preview, H]);

  const grid = [];
  for (let sec = 0; sec <= Math.floor(dur); sec++) {
    const x = pad.l + (sec / dur) * (W - pad.l - pad.r);
    grid.push(
      <g key={`s${sec}`}>
        <line x1={x} x2={x} y1={pad.t} y2={H - pad.b} stroke="#f2b9a8" strokeWidth="1.2" />
        <text x={x} y={H - 8} fill="#74777c" fontSize="12" fontWeight="600" textAnchor="middle">{sec}s</text>
      </g>
    );
  }
  const ticks = [min, (min + max) / 2, max];

  const onMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * W;
    const n = preview.signal.length;
    const i = Math.round(((x - pad.l) / (W - pad.l - pad.r)) * (n - 1));
    if (i >= 0 && i < n) setHover(i);
    else setHover(null);
  };

  return (
    <svg className="ecg" viewBox={`0 0 ${W} ${H}`} onMouseMove={onMove} onMouseLeave={() => setHover(null)} role="img"
      aria-label={`ECG trace, ${dur.toFixed(1)} seconds, ${peaks.length} beats detected`}>
      <rect x={pad.l} y={pad.t} width={W - pad.l - pad.r} height={H - pad.t - pad.b} fill="#fff6f2" stroke="#282929" strokeWidth="2" rx="8" />
      {[0.25, 0.5, 0.75].map((f) => (
        <line key={f} x1={pad.l} x2={W - pad.r} y1={pad.t + f * (H - pad.t - pad.b)} y2={pad.t + f * (H - pad.t - pad.b)} stroke="#f7d3c7" strokeWidth="1.2" />
      ))}
      {grid}
      {ticks.map((v, i) => (
        <text key={i} x={pad.l - 8} y={ys(v) + 4} fill="#74777c" fontSize="12" fontWeight="600" textAnchor="end">{v.toFixed(1)}</text>
      ))}
      <text x={pad.l - 8} y={H - pad.b + 16} fill="#74777c" fontSize="12" fontWeight="600" textAnchor="end">mV</text>
      <path className="trace" pathLength="1" d={path} fill="none" stroke="#EA5F3A" strokeWidth="2.2" strokeLinejoin="round" />
      {peaks.map(([x, y], i) => (
        <circle key={i} className="peak" style={{ animationDelay: `${0.2 + (i / Math.max(1, peaks.length)) * 2}s` }} cx={x} cy={y} r="6" fill="#FFCF4F" stroke="#282929" strokeWidth="2.2" />
      ))}
      {hover !== null && (
        <g>
          <line x1={xs(hover)} x2={xs(hover)} y1={pad.t} y2={H - pad.b} stroke="#282929" strokeWidth="1.5" strokeDasharray="3 3" />
          <circle cx={xs(hover)} cy={ys(preview.signal[hover])} r="5.5" fill="#fff" stroke="#282929" strokeWidth="2.5" />
          <g transform={`translate(${Math.min(xs(hover) + 10, W - 150)}, ${pad.t + 4})`}>
            <rect width="138" height="42" rx="10" fill="#fff" stroke="#282929" strokeWidth="2" />
            <text x="10" y="18" fill="#282929" fontSize="13" fontWeight="700">{preview.signal[hover].toFixed(3)} mV</text>
            <text x="10" y="33" fill="#74777c" fontSize="12">{(hover / preview.fs).toFixed(2)} s</text>
          </g>
        </g>
      )}
    </svg>
  );
}

export function Spectrum({ fft }) {
  const [hover, setHover] = useState(null);
  const W = 1000;
  const H = 160;
  const pad = { l: 44, r: 28, t: 10, b: 28 };
  const fmax = fft.freq[fft.freq.length - 1] || 40;
  const X = (f) => pad.l + (f / fmax) * (W - pad.l - pad.r);
  const Y = (p) => pad.t + (1 - p) * (H - pad.t - pad.b);
  let d = "";
  fft.freq.forEach((f, i) => {
    d += `${i ? "L" : "M"}${X(f).toFixed(1)},${Y(fft.power[i]).toFixed(1)}`;
  });
  const area = `${d}L${X(fmax)},${Y(0)}L${X(0)},${Y(0)}Z`;
  const onMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const f = ((((e.clientX - rect.left) / rect.width) * W - pad.l) / (W - pad.l - pad.r)) * fmax;
    let best = 0;
    fft.freq.forEach((v, i) => {
      if (Math.abs(v - f) < Math.abs(fft.freq[best] - f)) best = i;
    });
    setHover(f >= 0 && f <= fmax ? best : null);
  };
  return (
    <svg className="ecg" viewBox={`0 0 ${W} ${H}`} onMouseMove={onMove} onMouseLeave={() => setHover(null)} role="img" aria-label="Frequency spectrum up to 40 Hz">
      {[0, 10, 20, 30, 40].filter((f) => f <= fmax).map((f) => (
        <g key={f}>
          <line x1={X(f)} x2={X(f)} y1={pad.t} y2={H - pad.b} stroke="#d5dbef" strokeWidth="1.2" />
          <text x={X(f)} y={H - 8} fill="#74777c" fontSize="12" fontWeight="600" textAnchor="middle">{f} Hz</text>
        </g>
      ))}
      <path d={area} fill="rgba(92, 120, 186, 0.22)" />
      <path d={d} fill="none" stroke="#5C78BA" strokeWidth="2.2" strokeLinejoin="round" />
      {hover !== null && (
        <g>
          <line x1={X(fft.freq[hover])} x2={X(fft.freq[hover])} y1={pad.t} y2={H - pad.b} stroke="#282929" strokeWidth="1.5" strokeDasharray="3 3" />
          <circle cx={X(fft.freq[hover])} cy={Y(fft.power[hover])} r="5.5" fill="#5C78BA" stroke="#282929" strokeWidth="2.5" />
          <g transform={`translate(${Math.min(X(fft.freq[hover]) + 10, W - 150)}, ${pad.t + 4})`}>
            <rect width="140" height="42" rx="10" fill="#fff" stroke="#282929" strokeWidth="2" />
            <text x="10" y="18" fill="#282929" fontSize="13" fontWeight="700">{fft.freq[hover].toFixed(2)} Hz</text>
            <text x="10" y="33" fill="#74777c" fontSize="12">relative power {fft.power[hover].toFixed(2)}</text>
          </g>
        </g>
      )}
    </svg>
  );
}

export function ProbBars({ probabilities, tiers }) {
  return (
    <div className="bars">
      {tiers.map((t, i) => {
        const p = probabilities[t] ?? 0;
        return (
          <div className="bar" key={t} title={`${t}: ${(p * 100).toFixed(1)}%`}>
            <span className="lab"><i style={{ background: TIER_COLORS[i] }} />{t}</span>
            <div className="track"><div className="fill" style={{ width: `${Math.max(1, p * 100)}%`, background: TIER_COLORS[i], animationDelay: `${i * 0.12}s` }} /></div>
            <span className="val">{(p * 100).toFixed(1)}%</span>
          </div>
        );
      })}
    </div>
  );
}

export function Impacts({ items, color }) {
  const max = Math.max(...items.map((e) => Math.abs(e.impact)), 0.01);
  return (
    <div>
      {items.map((e) => {
        const w = (Math.abs(e.impact) / max) * 50;
        const pos = e.impact >= 0;
        return (
          <div className="impact" key={e.feature} title={`${e.label} = ${e.value}: ${e.impact > 0 ? "+" : ""}${e.impact}`}>
            <span className="name">{e.label}</span>
            <span className="v">{e.imputed ? <span className="muted" title="Not given; training median used">median</span> : e.value}</span>
            <span className="axis">
              <span style={{ left: pos ? "50%" : `${50 - w}%`, width: `${w}%`, background: pos ? color : "#c9cede", transformOrigin: pos ? "left" : "right" }} />
            </span>
          </div>
        );
      })}
    </div>
  );
}
