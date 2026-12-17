import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import Heart from "../components/Heart.jsx";
import Result from "../components/Result.jsx";

function Upload() {
  return (
    <svg width="46" height="40" viewBox="0 0 46 40" aria-hidden="true">
      <rect x="3" y="12" width="40" height="25" rx="8" fill="#fff" stroke="#282929" strokeWidth="2.5" />
      <path d="M8 26 h7 l3 -6 l4 11 l3 -7 l2 2 h11" fill="none" stroke="#EA5F3A" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M23 3 v10 M18 8 l5 -5 l5 5" fill="none" stroke="#282929" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export default function Analyze({ health }) {
  const [files, setFiles] = useState([]);
  const [fs, setFs] = useState("");
  const [siteModel, setSiteModel] = useState(false);
  const [over, setOver] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [results, setResults] = useState([]);
  const [active, setActive] = useState(0);
  const [samples, setSamples] = useState([]);
  const input = useRef(null);
  const classes = health?.classes || ["Normal", "Rhythm / conduction", "Structural / ischemic"];

  const [site, setSite] = useState(null);

  useEffect(() => {
    api.samples().then(setSamples).catch(() => setSamples([]));
  }, []);

  useEffect(() => {
    if (health?.ready) api.site().then(setSite).catch(() => setSite(null));
  }, [health?.ready]);

  const adapted = !!site && site.history.length > 1;

  useEffect(() => {
    if (!adapted) setSiteModel(false);
  }, [adapted]);
  const trainedOn = health?.trained_on?.join(" and ") || "two hospitals";
  const newSite = health?.new_site || "the new hospital";

  const pick = (list) => {
    const arr = Array.from(list || []);
    if (!arr.length) return;
    setFiles(arr);
    setError("");
  };

  const run = async (fileList, label) => {
    setBusy(true);
    setError("");
    const fd = new FormData();
    fileList.forEach((f) => fd.append("files", f));
    if (fs) fd.append("fs", fs);
    fd.append("site_model", siteModel ? "true" : "false");
    try {
      const r = await api.analyze(fd);
      const short = (r.file || "ECG").replace(/\.[^.]+$/, "");
      r.label = `${short} · ${r.model === "site-adapted" ? "site-adapted" : "base"}`;
      setResults((prev) => [r, ...prev].slice(0, 8));
      setActive(0);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  const submit = (e) => {
    e.preventDefault();
    if (!files.length) {
      setError("Choose an ECG file first.");
      return;
    }
    run(files);
  };

  const useSample = async (s) => {
    try {
      const blob = await api.sample(s.file);
      const f = new File([blob], s.file, { type: "text/csv" });
      setFiles([f]);
      setFs("100");
      run([f], `${s.file} (reference: ${s.true_class})`);
    } catch (e) {
      setError(e.message);
    }
  };

  const r = results[active];

  return (
    <div className="stack">
    <div className="hero-head">
      <span className="tag">12-lead ECG triage</span>
      <h1>Check an <span className="serif">ECG</span></h1>
      <p>Upload a 10-second 12-lead ECG. Cardiax returns a set of categories that contains the right answer about {Math.round((1 - (health?.alpha ?? 0.1)) * 100)}% of the time, and decides whether to accept, send for review or defer.</p>
    </div>
    <div className="analyze">
      <div className="stack">
        <form className="card" onSubmit={submit}>
          <header><h2>Upload</h2><span className="aside">CSV or WFDB (.hea + .mat/.dat)</span></header>
          <div className="body stack">
            <div
              className={`drop ${over ? "over" : ""}`}
              onDragOver={(e) => { e.preventDefault(); setOver(true); }}
              onDragLeave={() => setOver(false)}
              onDrop={(e) => { e.preventDefault(); setOver(false); pick(e.dataTransfer.files); }}
              onClick={() => input.current?.click()}
              role="button"
              tabIndex={0}
            >
              <Upload />
              <div style={{ display: "flex", flexDirection: "column" }}>
              <b>{files.length ? "Change file" : "Drop an ECG here"}</b>
              <span className="file">{files.length ? files.map((f) => f.name).join(" + ") : "CSV with columns I, II, III, aVR, aVL, aVF, V1–V6 in mV, or a .hea with its .mat/.dat"}</span>
              </div>
              <input ref={input} type="file" multiple hidden accept=".csv,.hea,.mat,.dat" onChange={(e) => pick(e.target.files)} />
            </div>
            <div className="stack" style={{ gap: 14 }}>
              <label className="field">
                <span>Sampling rate (Hz, CSV only)</span>
                <input value={fs} onChange={(e) => setFs(e.target.value)} placeholder="auto-detect" inputMode="numeric" />
              </label>
              <div className="field toggle">
                <span>Model</span>
                <div className="seg">
                  <button type="button" aria-pressed={!siteModel} onClick={() => setSiteModel(false)}>Base</button>
                  <button type="button" aria-pressed={siteModel} disabled={!adapted} title={adapted ? "" : "Adapt the model on the New hospital page first"} onClick={() => setSiteModel(true)}>Site-adapted</button>
                </div>
                <span className="hint">
                  {siteModel && adapted
                    ? `Site-adapted: the model after the agent adapted it to ${newSite} with ${site.labelled} cardiologist labels (${site.choice}).`
                    : `Base: trained on ${trainedOn} only. `}
                  {!adapted && <>Site-adapted is available after you adapt the model on the <a href="#site">New hospital</a> page.</>}
                </span>
              </div>
            </div>
            {error && <p className="error">{error}</p>}
            <button className="btn go" disabled={busy || !health?.ready}>{busy ? "Analyzing…" : "Analyze"}</button>
          </div>
        </form>
        {samples.length > 0 && (
          <section className="card">
            <header><h2>Try a sample</h2><span className="aside">from the hospital the model never saw</span></header>
            <div className="body samples">
              {samples.map((s) => (
                <button key={s.file} className="btn small flat" disabled={busy || !health?.ready} onClick={() => useSample(s)}>
                  {s.true_class} · {s.file.split("_")[1]}
                </button>
              ))}
            </div>
          </section>
        )}
      </div>
      <div className="stack">
        {results.length > 1 && (
          <div className="seg wrap" role="tablist">
            {results.map((x, i) => (
              <button key={i} aria-pressed={i === active} onClick={() => setActive(i)}>{x.label}</button>
            ))}
          </div>
        )}
        {r ? (
          <Result r={r} classes={classes} />
        ) : (
          <section className="card empty">
            <header><h2>{busy ? "Reading the ECG…" : "How it works"}</h2><span className="aside">pick a sample to try it</span></header>
            <div className="body empty-body">
              <Heart mood={busy ? "loading" : "idle"} size={130} />
              <ol className="how">
                <li><b>Upload or pick a sample.</b><span>A 10-second, 12-lead ECG as CSV or WFDB. It is filtered and resampled to 100 Hz.</span></li>
                <li><b>Two models read it.</b><span>XGBoost on 609 ECG features and a 1D ResNet on the raw signal; their probabilities are combined.</span></li>
                <li><b>You get a prediction set.</b><span>The categories that contain the right answer about 90% of the time, plus the leads that drove the result.</span></li>
                <li><b>Triage decision.</b><span>One category: accept. Two: cardiologist review. Three: full manual read.</span></li>
              </ol>
            </div>
          </section>
        )}
      </div>
    </div>
    </div>
  );
}
