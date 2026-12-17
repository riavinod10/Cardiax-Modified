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
          <text key={i} x={X(i)} y={H - 10} fontSize="11" fill="#74777c" textAnchor="middle">{i === 0 ? "base" : `${h.labels} reads`}</text>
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
  if (!s) return <div className="card"><div className="body" style={{ display: "grid", placeItems: "center", padding: 40 }}><Heart mood="loading" size={100} /></div></div>;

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

  const tuned = s.history.length > 1;
  const reads = s.labelled + s.feedback;
  const trainAcc = s.train_accuracy;

  return (
    <div className="stack">
      <div className="hero-head">
        <span className="tag">This hospital · {s.site}</span>
        <h1>Tune Cardiax to <span className="serif">your hospital</span></h1>
        <p>A one-time setup step, done by a cardiologist when Cardiax is installed at a new hospital. Day to day, doctors only use the Analyze page.</p>
      </div>

      <div className="story">
        <section className="card story-card">
          <span className="story-n">The problem</span>
          <div className="story-big">
            {trainAcc != null && <><b>{pct(trainAcc, 0)}</b><span>at the hospitals it was trained on</span></>}
            <b className="bad-txt">{pct(first.accuracy, 0)}</b><span>here, out of the box</span>
          </div>
          <p className="small">Cardiax learned at {health.trained_on.join(" and ")}. Here the patients, ECG machines and even diagnosis habits differ, so it makes more mistakes and is over-confident.</p>
        </section>
        <section className="card story-card">
          <span className="story-n">The fix</span>
          <ol className="mini-steps">
            <li><b>Read ECGs.</b> A cardiologist reads about 50 ECGs from this hospital that Cardiax picks (step 1 below).</li>
            <li><b>Update.</b> Cardiax adjusts itself to match those reads and resets its confidence threshold (step 2).</li>
            <li><b>Use it.</b> Every new ECG on the Analyze page now uses the tuned model.</li>
          </ol>
        </section>
        <section className={`card story-card ${tuned ? "done" : ""}`}>
          <span className="story-n">The result</span>
          {tuned ? (
            <div className="story-big">
              <b className={last.accuracy >= first.accuracy ? "good-txt" : "bad-txt"}>{pct(last.accuracy, 0)}</b><span>accuracy here now (was {pct(first.accuracy, 0)})</span>
              <b className={last.coverage >= 1 - health.alpha ? "good-txt" : "bad-txt"}>{pct(last.coverage, 0)}</b><span>right answer in its set (target {pct(1 - health.alpha, 0)}, was {pct(first.coverage, 0)})</span>
            </div>
          ) : (
            <p className="small">Not tuned yet. After you update, this shows the new accuracy here, measured on {s.test_size} ECGs from this hospital whose diagnoses Cardiax never sees.</p>
          )}
          {tuned && reads < 50 && <p className="small muted">With fewer than about 50 reads the numbers can still jump around.</p>}
        </section>
      </div>

      <section className="card">
        <header>
          <h2>Step 1 · Read the ECGs Cardiax picks</h2>
          <span className="aside">{s.labelled} read here · {s.feedback} confirmed on the Analyze page</span>
        </header>
        <div className="body stack">
          <div className="row wrapgap">
            <div className="seg">
              {[10, 20].map((n) => <button key={n} aria-pressed={k === n} onClick={() => setK(n)}>{n} ECGs</button>)}
            </div>
            <button className="btn indigo" disabled={!!busy} onClick={() => call("req", () => api.siteRequest(k))}>Get ECGs to read</button>
            <label className="row small" style={{ gap: 8 }}>
              <input type="checkbox" checked={reveal} onChange={(e) => setReveal(e.target.checked)} />
              Demo: show the dataset diagnosis
            </label>
            {s.queue.length > 0 && <button className="btn small flat" disabled={!!busy} onClick={autofill}>Demo: fill in dataset diagnoses</button>}
          </div>
          <p className="muted small">For each ECG, pick the diagnosis you would give. Half are picked at random so Cardiax can check itself fairly; half are ones it is unsure about.</p>
          {s.queue.length === 0 ? (
            <p className="muted">Nothing to read right now. Click "Get ECGs to read".</p>
          ) : (
            <div className="queue">
              {s.queue.map((q) => (
                <div className="qcard" key={q.id}>
                  <div className="qhead">
                    <span className={`pill ${q.purpose}`}>{q.purpose === "calibration" ? "random" : "unsure"}</span>
                    <span className="small muted">ECG #{q.id}</span>
                  </div>
                  {q.preview ? (
                    <>
                      <MiniTrace signal={q.preview[0]} label="II" height={60} />
                      <MiniTrace signal={q.preview[1]} label="V2" height={60} />
                    </>
                  ) : <p className="muted small">Signal preview unavailable (cache not found).</p>}
                  <div className="small">Cardiax thinks: {q.prediction_set.join(" or ")}</div>
                  {reveal && <div className="small"><b>Dataset diagnosis:</b> {q.reference_label}</div>}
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
        <header><h2>Step 2 · Update the model</h2><span className="aside">uses all {reads} reads so far</span></header>
        <div className="body stack">
          <div className="row wrapgap">
            <button className="btn go" disabled={!!busy || reads === 0} onClick={() => call("adapt", api.siteAdapt)}>{busy === "adapt" ? "Updating…" : `Update with ${reads} reads`}</button>
            <button className="btn small flat" disabled={!!busy} onClick={() => call("reset", api.siteReset)}>Reset to the original model</button>
          </div>
          {tuned && <p className="small">Done. New ECGs on the <a href="#analyze">Analyze</a> page now use the tuned model.</p>}
          {error && <p className="error">{error}</p>}
        </div>
      </section>

      <details className="card details">
        <summary><h2>Details for reviewers</h2><span className="aside">drift monitor, progress and every update</span></summary>
        <div className="body stack">
          <div className="site-grid">
            <div className="stack">
              <div className={`banner ${mon.drift ? "warn" : "ok"}`}>
                <Heart mood={mon.drift ? "worried" : "happy"} size={60} />
                <div>
                  <b>{mon.drift ? "Drift detected" : "No drift flagged by the confidence monitor"}</b>
                  <p className="small">Confident single answers: {pct(mon.reference.singleton_rate, 0)} at the training hospitals, {pct(mon.current.singleton_rate, 0)} here. Mean confidence: {pct(mon.reference.mean_confidence, 0)} vs {pct(mon.current.mean_confidence, 0)}.</p>
                </div>
              </div>
              <p className="small"><b>Current model:</b> {s.model_detail}{tuned ? ` (${s.choice})` : ""}</p>
            </div>
            <HistoryChart history={s.history} />
          </div>
          <div className="scroll-x">
            <table className="t tight">
              <thead><tr><th>Stage</th><th>Reads</th><th>Accuracy</th><th>Balanced acc.</th><th>Right answer in set</th><th>Avg answers</th><th>Accepted automatically</th><th>Accuracy when accepted</th></tr></thead>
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
      </details>
    </div>
  );
}
