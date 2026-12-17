import { useEffect, useState } from "react";
import { api } from "../api.js";
import Heart from "../components/Heart.jsx";

const TABLES = [
  ["datasets", "Datasets"],
  ["pooled", "Same-hospital results"],
  ["loso", "Leave-one-site-out results"],
  ["class_metrics", "Per-class results at the unseen site"],
  ["conformal", "Prediction-set coverage"],
  ["adaptation", "Adaptation with cardiologist labels"],
  ["latency", "Latency"],
  ["shap_groups", "Feature groups (SHAP)"],
  ["error_heart_rate", "Heart rate behind the errors"],
];

const CAPTIONS = {
  summary_domain_shift: "Balanced accuracy at the training sites vs the unseen site",
  adaptation: "Accuracy and coverage as the agent requests more labels",
  roc: "ROC curves per class at the unseen site",
  pr: "Precision-recall curves per class at the unseen site",
  reliability: "Calibration of the ensemble at the unseen site",
  confusion: "Confusion matrix at the unseen site",
  failures: "Most confident errors at the unseen site",
  shap: "Feature importance (SHAP) of the XGBoost model",
};

const SITE_NAMES = { ptbxl: "PTB-XL (Germany)", china: "Chapman-Shaoxing / Ningbo (China)", georgia: "Georgia (USA)" };
const MODEL_NAMES = { ensemble: "Ensemble", "1d": "1D ResNet", features: "XGBoost", inceptiontime: "InceptionTime" };

function fmt(v) {
  if (typeof v === "number") return Number.isInteger(v) ? v : v.toFixed(3);
  return v ?? "–";
}

function caption(name) {
  const stem = name.replace(".png", "");
  const key = Object.keys(CAPTIONS).find((k) => stem === k || stem.startsWith(k + "_"));
  const parts = stem.split("_");
  const site = SITE_NAMES[parts[parts.length - 1]] || "";
  let cap = CAPTIONS[key] || stem;
  if (key === "confusion") cap = `Confusion matrix at the unseen site (${MODEL_NAMES[parts[1]] || parts[1]})`;
  return [cap, site];
}

export default function Results() {
  const [res, setRes] = useState(null);
  const [error, setError] = useState("");
  const [tab, setTab] = useState("loso");
  const [zoom, setZoom] = useState(null);

  useEffect(() => {
    api.results().then(setRes).catch((e) => setError(e.message));
  }, []);

  if (error) return <p className="error">{error}</p>;
  if (!res) return <div style={{ display: "grid", placeItems: "center", padding: 40 }}><Heart mood="loading" size={100} /></div>;
  if (!Object.keys(res.tables).length) {
    return (
      <section className="card"><div className="body row" style={{ gap: 18 }}>
        <Heart mood="thinking" size={110} />
        <p>No results yet. Run <code>python -m cardiax.run all</code> and refresh.</p>
      </div></section>
    );
  }
  const t = res.tables[tab];
  return (
    <div className="stack">
      <div className="hero-head">
        <span className="tag">For reviewers</span>
        <h1>How well it <span className="serif">holds up</span></h1>
        <p>Every number here comes from patient-wise splits. Each hospital is held out in turn, and the model is tested on it without having seen any of its ECGs.</p>
      </div>
      <section className="card">
        <header>
          <div className="seg wrap">
            {TABLES.filter(([k]) => res.tables[k]).map(([k, l]) => (
              <button key={k} aria-pressed={tab === k} onClick={() => setTab(k)}>{l}</button>
            ))}
          </div>
        </header>
        <div className="body scroll-x">
          {t && (
            <table className="t tight">
              <thead><tr>{t.columns.map((c) => <th key={c}>{c}</th>)}</tr></thead>
              <tbody>{t.rows.map((r, i) => <tr key={i}>{r.map((v, j) => <td key={j}>{fmt(v)}</td>)}</tr>)}</tbody>
            </table>
          )}
        </div>
      </section>
      <section className="card">
        <header><h2>Figures</h2><span className="aside">{res.figures.length} figures · click to enlarge</span></header>
        <div className="body figs">
          {[...res.figures].sort((a, b) => {
            const order = ["summary", "adaptation", "roc", "pr_", "confusion", "reliability", "shap", "failures"];
            const r = (n) => order.findIndex((o) => n.startsWith(o));
            return r(a) - r(b) || a.localeCompare(b);
          }).map((f) => {
            const [cap, site] = caption(f);
            return (
              <figure className="fig" key={f} onClick={() => setZoom(f)}>
                <img src={`/api/figures/${f}`} alt={cap} loading="lazy" />
                <figcaption><b>{cap}</b>{site && ` · ${site}`}</figcaption>
              </figure>
            );
          })}
        </div>
      </section>
      {zoom && (
        <div className="lightbox" onClick={() => setZoom(null)} role="dialog" aria-label="Enlarged figure">
          <img src={`/api/figures/${zoom}`} alt="" />
        </div>
      )}
    </div>
  );
}
