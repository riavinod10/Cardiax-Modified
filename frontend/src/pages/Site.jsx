import { useEffect, useState } from "react";
import { api, CLASS_COLORS, pct } from "../api.js";
import Heart from "../components/Heart.jsx";
import { MiniTrace } from "../components/Leads.jsx";

function HistoryChart({ history }) {
  const W = 640;
  const H = 220;
  const pad = { l: 46, r: 16, t: 14, b: 34 };
  const n = history.length;
  const X = (i) => pad.l + (n <= 1 ? 0.5 : i / (n - 1)) * (W - pad.l - pad.r);
  const lo = 0;
  const Y = (v) => pad.t + (1 - (v - lo) / (1 - lo)) * (H - pad.t - pad.b);
  const line = (k) => history.map((h, i) => `${i ? "L" : "M"}${X(i)},${Y(Math.max(lo, h[k] ?? lo))}`).join("");
  const series = [
    ["accuracy", "Accuracy", "#c2255c"],
    ["coverage", "Coverage", "#3b5bdb"],
  ];
  return (
    <div>
      <svg className="ecg" viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Accuracy and coverage after each adaptation round">
        {[0.2, 0.4, 0.6, 0.8, 1.0].map((v) => (
          <g key={v}>
            <line x1={pad.l} x2={W - pad.r} y1={Y(v)} y2={Y(v)} stroke="#e3e6ee" />
            <text x={pad.l - 8} y={Y(v) + 4} fontSize="12" fill="#74777c" textAnchor="end">{v.toFixed(1)}</text>
          </g>
        ))}
        <line x1={pad.l} x2={W - pad.r} y1={Y(0.9)} y2={Y(0.9)} stroke="#282929" strokeDasharray="4 4" />
        <text x={W - pad.r} y={Y(0.9) - 6} fontSize="11" fill="#282929" textAnchor="end">90% coverage target</text>
        {history.map((h, i) => (
          <text key={i} x={X(i)} y={H - 10} fontSize="11" fill="#74777c" textAnchor="middle">{i === 0 ? "base" : `${h.labels} lab.`}</text>
        ))}
        {series.map(([k, , c]) => (
          <g key={k}>
            <path d={line(k)} fill="none" stroke={c} strokeWidth="2.5" />
            {history.map((h, i) => <circle key={i} cx={X(i)} cy={Y(Math.max(lo, h[k] ?? lo))} r="5" fill={c} stroke="#fff" strokeWidth="2" />)}
          </g>
        ))}
      </svg>
      <div className="legend">
        {series.map(([k, l, c]) => <span key={k}><i style={{ background: c }} />{l}</span>)}
      </div>
    </div>
  );
}

export default function Site({ health }) {
  const [s, setS] = useState(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [reveal, setReveal] = useState(false);
  const [k, setK] = useState(10);
  const classes = health?.classes || [];

  const call = async (name, fn) => {
    setBusy(name);
    setError("");
    try {
      setS(await fn());
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy("");
    }
  };

  useEffect(() => {
    if (health?.ready) call("load", api.site);
  }, [health?.ready]);

  if (!health?.ready) return null;
  if (!s) return <div className="card"><div className="body" style={{ display: "grid", placeItems: "center", padding: 40 }}><Heart mood="loading" size={150} /></div></div>;

  const mon = s.monitor;
  const last = s.history[s.history.length - 1];
  const first = s.history[0];

  const autofill = async () => {
    setBusy("fill");
    try {
      let st = s;
      for (const q of s.queue) st = await api.siteLabel(q.id, q.reference_label);
      setS(st);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy("");
    }
  };

  return (
    <div className="stack">
      <div className="hero-head">
        <span className="tag">Deployment agent</span>
        <h1>Meet a <span className="serif">new hospital</span></h1>
        <p>The model was trained on {health.trained_on.join(" and ")}. Here it meets {s.site}, which it has never seen. The agent watches for drift, asks a cardiologist for a few well-chosen labels, adapts, and resets its uncertainty threshold so the coverage promise holds again.</p>
      </div>

      <div className="site-grid">
        <section className="card">
          <header><h2>1 · Drift monitor</h2><span className="aside">{s.pool_size} unlabelled ECGs from the site</span></header>
          <div className="body stack">
            <div className={`banner ${mon.drift ? "warn" : "ok"}`}>
              <Heart mood={mon.drift ? "worried" : "happy"} size={70} />
              <div>
                <b>{mon.drift ? "Drift detected" : "No drift detected"}</b>
                <p className="small">Confident single answers: {pct(mon.reference.singleton_rate, 0)} at the training sites, {pct(mon.current.singleton_rate, 0)} here. Mean confidence: {pct(mon.reference.mean_confidence, 0)} vs {pct(mon.current.mean_confidence, 0)}.</p>
              </div>
            </div>
            <div className="kpis">
              <div className="kpi coral"><span className="k">Accuracy now</span><span className="v">{pct(last.accuracy)}</span><span className="s">base: {pct(first.accuracy)}</span></div>
              <div className="kpi indigo"><span className="k">Coverage now</span><span className="v">{pct(last.coverage)}</span><span className="s">target {pct(1 - health.alpha, 0)}</span></div>
              <div className="kpi sun"><span className="k">Avg set size</span><span className="v">{last.avg_set_size?.toFixed(2)}</span><span className="s">1 = always certain</span></div>
            </div>
            <p className="small"><b>Current model:</b> {s.choice}</p>
            <p className="muted small">Accuracy and coverage are measured on {s.test_size} held-out ECGs from this site that the agent never sees labels for.</p>
          </div>
        </section>

        <section className="card">
          <header><h2>Progress</h2><span className="aside">after each round</span></header>
          <div className="body"><HistoryChart history={s.history} /></div>
        </section>
      </div>

      <section className="card">
        <header>
          <h2>2 · Label requests</h2>
          <span className="aside">{s.labelled} labelled so far</span>
        </header>
        <div className="body stack">
          <div className="row wrapgap">
            <div className="seg">
              {[10, 20].map((n) => <button key={n} aria-pressed={k === n} onClick={() => setK(n)}>{n} ECGs</button>)}
            </div>
            <button className="btn indigo" disabled={!!busy} onClick={() => call("req", () => api.siteRequest(k))}>Ask for labels</button>
            <label className="row small" style={{ gap: 8 }}>
              <input type="checkbox" checked={reveal} onChange={(e) => setReveal(e.target.checked)} />
              Show the dataset's label (demo)
            </label>
            {s.queue.length > 0 && <button className="btn small flat" disabled={!!busy} onClick={autofill}>Fill in dataset labels</button>}
          </div>
          <p className="muted small">Half of each request is picked at random: those labels are used to judge each way of adapting and to reset the uncertainty threshold fairly. The other half are ECGs whose prediction sets show the model is torn between categories.</p>
          {s.queue.length === 0 ? (
            <p className="muted">No open requests. Ask for labels, then label them as a cardiologist would.</p>
          ) : (
            <div className="queue">
              {s.queue.map((q) => (
                <div className="qcard" key={q.id}>
                  <div className="qhead">
                    <span className={`pill ${q.purpose}`}>{q.purpose === "calibration" ? "random" : "informative"}</span>
                    <span className="small muted">#{q.id}</span>
                  </div>
                  {q.preview ? (
                    <>
                      <MiniTrace signal={q.preview[0]} label="II" height={60} />
                      <MiniTrace signal={q.preview[1]} label="V2" height={60} />
                    </>
                  ) : <p className="muted small">Signal preview unavailable (cache not found).</p>}
                  <div className="small">Model's set: {q.prediction_set.join(" or ")}</div>
                  {reveal && <div className="small"><b>Dataset label:</b> {q.reference_label}</div>}
                  <div className="qbtns">
                    {classes.map((c, i) => (
                      <button key={c} className="btn small" style={{ "--c": CLASS_COLORS[i] }} disabled={!!busy} onClick={() => call("lab", () => api.siteLabel(q.id, c))}>{c}</button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      <section className="card">
        <header><h2>3 · Adapt and recalibrate</h2><span className="aside">the agent tries 8 ways to adapt and keeps the one that predicts your labels best</span></header>
        <div className="body stack">
          <div className="row wrapgap">
            <button className="btn go" disabled={!!busy || s.labelled === 0} onClick={() => call("adapt", api.siteAdapt)}>{busy === "adapt" ? "Adapting…" : `Adapt with ${s.labelled} labels`}</button>
            <button className="btn small flat" disabled={!!busy} onClick={() => call("reset", api.siteReset)}>Start over</button>
          </div>
          {s.history.length > 1 && (
            <p className="small">The adapted model is now available as <b>Site-adapted</b> on the <a href="#analyze">Analyze</a> page.</p>
          )}
          {error && <p className="error">{error}</p>}
          <div className="scroll-x">
            <table className="t tight">
              <thead><tr><th>Stage</th><th>Labels</th><th>Accuracy</th><th>Balanced acc.</th><th>Coverage</th><th>Avg set size</th><th>Accepted automatically</th><th>Accuracy when accepted</th></tr></thead>
              <tbody>
                {s.history.map((h, i) => (
                  <tr key={i}>
                    <td>{h.stage}</td><td>{h.labels}</td><td>{pct(h.accuracy)}</td><td>{pct(h.balanced_accuracy)}</td>
                    <td className={h.coverage >= 1 - health.alpha ? "good" : "bad"}>{pct(h.coverage)}</td>
                    <td>{h.avg_set_size?.toFixed(2)}</td><td>{pct(h.singleton_rate)}</td><td>{pct(h.singleton_accuracy)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>
    </div>
  );
}
