import { EcgTrace, ProbBars } from "./Charts.jsx";
import Heart from "./Heart.jsx";
import { LeadImportance, TwelveLead } from "./Leads.jsx";
import { useEffect, useState } from "react";
import { api, CLASS_COLORS, pct } from "../api.js";

const MOOD = { accept: "happy", review: "thinking", defer: "dizzy" };
const LINE = {
  accept: "I'm confident about this one.",
  review: "It's one of two. A cardiologist should pick.",
  defer: "I can't narrow this down. Needs a full read.",
};
const BADGE = { accept: ["ok", "Accept"], review: ["warn", "Review"], defer: ["warn", "Defer"] };

function YourRead({ r, classes, onFeedback }) {
  const [given, setGiven] = useState(r.my_read || null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  useEffect(() => { setGiven(r.my_read || null); setErr(""); }, [r]);
  const send = async (label) => {
    setBusy(true);
    setErr("");
    try {
      const st = await api.feedback(r.feedback_id, label);
      r.my_read = label;
      setGiven(label);
      onFeedback && onFeedback(st);
    } catch (e) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="yourread">
      <div>
        <b>Your read</b>
        <p className="small muted">{given ? `Saved as ${given}. Cardiax will learn from it the next time the model is tuned.` : "Confirm or correct the result. Your reads are used to tune Cardiax to this hospital."}</p>
      </div>
      <div className="qbtns">
        <button className="btn small" disabled={busy} aria-pressed={given === r.prediction} onClick={() => send(r.prediction)}>Agree</button>
        {classes.filter((c) => c !== r.prediction).map((c) => (
          <button key={c} className="btn small flat" style={{ "--c": CLASS_COLORS[classes.indexOf(c)] }} disabled={busy} aria-pressed={given === c} onClick={() => send(c)}>It's {c}</button>
        ))}
      </div>
      {err && <p className="error">{err}</p>}
    </div>
  );
}

export default function Result({ r, classes, onFeedback }) {
  const top = classes.indexOf(r.prediction);
  const mood = r.decision === "accept" && top === 0 ? "happy" : r.decision === "accept" ? "worried" : MOOD[r.decision];
  const [cls, lab] = BADGE[r.decision];
  return (
    <div className="stack stagger">
      <section className="card" style={{ "--i": 0 }}>
        <header>
          <h2>Result</h2>
          <span className="aside">model {r.model_detail} · {r.latency_ms} ms</span>
        </header>
        <div className="body stack" style={{ gap: 18 }}>
          <div className="verdict">
            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>
              <span className="bubble">{LINE[r.decision]}</span>
              <Heart mood={mood} size={110} />
            </div>
            <div className="stack" style={{ gap: 10 }}>
              <span className={`badge ${cls}`}><span className="pip" />{lab}</span>
              <div className="cat">{r.prediction}</div>
              <div className="setline">
                <span className="muted small">Prediction set ({pct(r.coverage_target, 0)} coverage):</span>
                <div className="chips">
                  {classes.map((c, i) => (
                    <span key={c} className={`chip ${r.prediction_set.includes(c) ? "in" : "out"}`}>
                      <i style={{ background: CLASS_COLORS[i] }} />{c}
                    </span>
                  ))}
                </div>
              </div>
              <p className="desc">{r.decision_text}</p>
            </div>
          </div>
          <ProbBars probabilities={r.probabilities} tiers={classes} />
          <YourRead r={r} classes={classes} onFeedback={onFeedback} />
          <div className="kpis">
            <div className="kpi coral"><span className="k">Heart rate</span><span className="v">{r.heart_rate ?? "–"}</span><span className="s">bpm</span></div>
            <div className="kpi sun"><span className="k">RR irregularity</span><span className="v">{r.rr_irregularity}</span><span className="s">coefficient of variation</span></div>
            <div className="kpi indigo"><span className="k">Beats found</span><span className="v">{r.beats}</span><span className="s">in 10 s</span></div>
          </div>
        </div>
      </section>

      <section className="card" style={{ "--i": 1 }}>
        <header><h2>Clinical note</h2><span className="aside">{r.note.source}</span></header>
        <div className="body"><p className="note-text">{r.note.text}</p></div>
      </section>

      <section className="card" style={{ "--i": 2 }}>
        <header><h2>Lead II</h2><span className="aside">100 Hz, band-pass 0.5–40 Hz</span></header>
        <div className="body">
          <EcgTrace preview={{ signal: r.preview.signals[1], fs: r.preview.fs, r_peaks: r.preview.r_peaks }} />
        </div>
      </section>

      <section className="card" style={{ "--i": 3 }}>
        <header><h2>All 12 leads</h2><span className="aside">the three leads that mattered most are highlighted</span></header>
        <div className="body grid-ecg">
          <TwelveLead preview={r.preview} importance={r.lead_importance} />
          <div>
            <h3 className="sub">Which leads drove the result</h3>
            <p className="muted small">Drop in the probability of "{r.prediction}" when each lead is hidden, in percentage points.</p>
            <LeadImportance items={r.lead_importance} />
          </div>
        </div>
      </section>
    </div>
  );
}
