import { useEffect, useState } from "react";
import { api } from "./api.js";
import Analyze from "./pages/Analyze.jsx";
import Site from "./pages/Site.jsx";
import Results from "./pages/Results.jsx";
import Heart, { LogoMark } from "./components/Heart.jsx";

const NAV = [
  { id: "analyze", label: "Analyze ECG" },
  { id: "site", label: "Tune to hospital" },
  { id: "results", label: "Model performance" },
];

function pageFromHash() {
  const h = window.location.hash.replace("#", "");
  return NAV.some((n) => n.id === h) ? h : "analyze";
}

export default function App() {
  const [page, setPage] = useState(pageFromHash());
  const [health, setHealth] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const on = () => setPage(pageFromHash());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);

  useEffect(() => {
    api.health().then(setHealth).catch((e) => setError(e.message));
  }, []);

  const go = (id) => {
    window.location.hash = id;
    setPage(id);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <>
      <header className="topbar">
        <button className="logo" onClick={() => go("analyze")} aria-label="Cardiax home">
          <LogoMark size={36} />
          <b>CARDIAX</b>
          <i>heart check</i>
        </button>
        <nav className="nav" aria-label="Sections">
          {NAV.map((n) => (
            <button key={n.id} aria-current={page === n.id ? "page" : undefined} onClick={() => go(n.id)}>
              {n.label}
            </button>
          ))}
        </nav>
        <div className="user">
          {health?.ready ? (
            <span className="badge ok"><span className="pip" />Model ready</span>
          ) : (
            <span className="badge warn"><span className="pip" />{health ? "Not trained yet" : "Connecting"}</span>
          )}
        </div>
      </header>
      <main>
        {(error || (health && !health.ready)) && (
          <section className="card notice">
            <div className="body row" style={{ gap: 18, alignItems: "center" }}>
              <Heart mood="worried" size={110} />
              <div>
                <h2>The model isn't available yet</h2>
                <p className="muted">{error || health.error}</p>
              </div>
            </div>
          </section>
        )}
        <div className="page" key={page}>
          {page === "analyze" && <Analyze health={health} />}
          {page === "site" && <Site health={health} />}
          {page === "results" && <Results />}
        </div>
      </main>
    </>
  );
}
