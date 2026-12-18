import glob
import io
import json
import os
import time

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch

from . import config as C
from . import conformal as CP
from . import data as D
from . import features as FT
from .experiments import ens_features, ensemble_parts, get_features, model_probs, roles_for
from .figures import CLASS_COLORS, INK, _save, _style
from .models import ECGResNet, embed, head_probs


def load_pair(tag):
    xgb = joblib.load(C.MODELS / f"xgb_{tag}.joblib")
    m = ECGResNet()
    m.load_state_dict(torch.load(C.MODELS / f"resnet_{tag}.pt", map_location="cpu"))
    m.eval()
    return xgb, m


def pooled_roles(idx):
    return D.pooled_roles(idx)


def shap_analysis(idx, sig, X_all, y_all, n=3000, top=20, log=print):
    import xgboost as xgb_lib
    log("SHAP feature importance (same-hospital XGBoost, held-out patients)...")
    xgb, _ = load_pair("pooled")
    I = pooled_roles(idx)
    rng = np.random.default_rng(C.SEED)
    ii = rng.choice(I["test"], min(n, len(I["test"])), replace=False)
    names = FT.feature_names()
    contrib = xgb.get_booster().predict(xgb_lib.DMatrix(X_all[ii], feature_names=names), pred_contribs=True)
    contrib = contrib[:, :, :-1]
    mean_abs = np.abs(contrib).mean(0)
    df = pd.DataFrame(mean_abs.T, index=names, columns=C.CLASSES)
    df["total"] = df.sum(1)
    df = df.sort_values("total", ascending=False)
    (C.RESULTS / "tables").mkdir(parents=True, exist_ok=True)
    df.round(5).to_csv(C.RESULTS / "tables" / "shap_importance.csv", index_label="feature")

    groups = {"Rhythm (RR, heart rate)": ["hr", "rr_", "rmssd", "pnn50", "n_beats"],
              "QRS amplitude and shape": ["qrs_"], "ST level": ["st_level"], "T wave": ["t_max", "t_min"],
              "Median-beat waveform": ["beat_"], "Spectral power": ["pow_"],
              "Signal statistics": ["std_", "skew_", "kurt_", "p5_", "p95_"], "Age and sex": ["age", "sex"]}
    gsum = {g: df[[any(f.startswith(p) for p in ps) for f in df.index]][C.CLASSES].sum() for g, ps in groups.items()}
    gdf = pd.DataFrame(gsum).T
    gdf["total"] = gdf.sum(1)
    gdf = gdf.sort_values("total", ascending=False)
    gdf.round(4).to_csv(C.RESULTS / "tables" / "shap_groups.csv", index_label="feature group")

    fig, axes = plt.subplots(1, 2, figsize=(13, 6.2), gridspec_kw={"width_ratios": [1.25, 1]})
    d = df.head(top).iloc[::-1]
    left = np.zeros(len(d))
    for c, name in enumerate(C.CLASSES):
        axes[0].barh(d.index, d[name], left=left, color=CLASS_COLORS[c], label=name, height=0.7, edgecolor="white", lw=1)
        left += d[name].values
    axes[0].set_xlabel("Mean |SHAP| (log-odds)")
    axes[0].set_title(f"Top {top} features", fontsize=10, color=INK, loc="left")
    axes[0].legend(frameon=False, fontsize=8, loc="lower right")
    _style(axes[0])
    g = gdf.iloc[::-1]
    left = np.zeros(len(g))
    for c, name in enumerate(C.CLASSES):
        axes[1].barh(g.index, g[name], left=left, color=CLASS_COLORS[c], height=0.7, edgecolor="white", lw=1)
        left += g[name].values
    axes[1].set_xlabel("Summed mean |SHAP| (log-odds)")
    axes[1].set_title("By feature group", fontsize=10, color=INK, loc="left")
    _style(axes[1])
    fig.suptitle(f"SHAP feature importance, XGBoost trained on all sites ({len(ii)} held-out ECGs)", fontsize=11, color=INK)
    fig.tight_layout()
    _save(fig, "shap_importance.png")
    log("  top features: " + ", ".join(df.index[:8]))
    return {"n": int(len(ii)), "top": df.head(top)["total"].round(4).to_dict(), "groups": gdf["total"].round(4).to_dict()}


def latency(idx, n=50, url=None, log=print):
    log("End-to-end latency (raw WFDB file to triage decision)...")
    xgb, model = load_pair("unseen_georgia")
    W, b = ensemble_parts(model)
    z = np.load(C.MODELS / "site_demo_georgia.npz")
    q = CP.quantile(CP.scores(head_probs(W, b, z["E_raw_cal"]), z["y_cal"]))
    recs = idx[idx.site == "georgia"].record.values[:n]
    torch.set_num_threads(max(1, (os.cpu_count() or 2) // 2))
    stages = {k: [] for k in ["read file", "preprocess", "features", "XGBoost", "ResNet", "ensemble + conformal", "total"]}
    for r in recs:
        t0 = time.perf_counter()
        x, fs, h = D.read_record(r, "georgia")
        t1 = time.perf_counter()
        x = D.preprocess(D.order_leads(x, h["names"]), fs)
        t2 = time.perf_counter()
        f = FT.extract(x)[None]
        t3 = time.perf_counter()
        px = xgb.predict_proba(f)
        t4 = time.perf_counter()
        with torch.no_grad():
            e = model.embed(torch.from_numpy(x[None])).numpy()
        t5 = time.perf_counter()
        p = head_probs(W, b, ens_features(e, px))
        CP.sets(p, q)
        t6 = time.perf_counter()
        for k, v in zip(stages, [t1 - t0, t2 - t1, t3 - t2, t4 - t3, t5 - t4, t6 - t5, t6 - t0]):
            stages[k].append(v * 1000)
    rows = [{"stage": k, "median_ms": float(np.median(v)), "p95_ms": float(np.percentile(v, 95))} for k, v in stages.items()]
    out = {"pipeline": rows, "n": int(len(recs))}

    try:
        from fastapi.testclient import TestClient
        from backend.app import app
        client = TestClient(app)
        payload = []
        for r in recs[:20]:
            files = [("files", (os.path.basename(r) + ext, open(r + ext, "rb").read())) for ext in (".hea", ".mat")]
            payload.append(files)
        times = []
        for files in payload:
            t0 = time.perf_counter()
            resp = client.post("/api/analyze", files=files)
            times.append((time.perf_counter() - t0) * 1000)
            resp.raise_for_status()
        size = np.mean([sum(len(f[1][1]) for f in files) for files in payload]) / 1024
        out["server"] = {"median_ms": float(np.median(times)), "p95_ms": float(np.percentile(times, 95)),
                         "upload_kb": float(size), "note": "full API call in-process: upload parsing, model, lead attributions, note"}
    except Exception as ex:
        out["server"] = {"error": str(ex)}

    if url:
        import urllib.request
        times = []
        for r in recs[:20]:
            boundary = "cardiaxboundary"
            body = io.BytesIO()
            for ext in (".hea", ".mat"):
                name = os.path.basename(r) + ext
                body.write(f"--{boundary}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"{name}\"\r\n"
                           f"Content-Type: application/octet-stream\r\n\r\n".encode())
                body.write(open(r + ext, "rb").read())
                body.write(b"\r\n")
            body.write(f"--{boundary}--\r\n".encode())
            req = urllib.request.Request(url.rstrip("/") + "/api/analyze", data=body.getvalue(),
                                         headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
            t0 = time.perf_counter()
            with urllib.request.urlopen(req, timeout=60) as resp:
                resp.read()
            times.append((time.perf_counter() - t0) * 1000)
        out["network"] = {"url": url, "median_ms": float(np.median(times)), "p95_ms": float(np.percentile(times, 95))}

    pd.DataFrame(rows).round(2).to_csv(C.RESULTS / "tables" / "latency.csv", index=False)
    with open(C.RESULTS / "latency.json", "w") as fh:
        json.dump(out, fh, indent=1)
    log("  " + ", ".join(f"{r['stage']} {r['median_ms']:.1f} ms" for r in rows))
    if "median_ms" in out.get("server", {}):
        log(f"  full API call: median {out['server']['median_ms']:.0f} ms, p95 {out['server']['p95_ms']:.0f} ms, upload {out['server']['upload_kb']:.0f} KB")
    if "network" in out:
        log(f"  over the network to {url}: median {out['network']['median_ms']:.0f} ms, p95 {out['network']['p95_ms']:.0f} ms")
    return out


def failures(idx, sig, X_all, y_all, per_site=6, log=print):
    log("Failure examples at each unseen site...")
    rows = []
    for tgt in C.SITES:
        if not (C.MODELS / f"resnet_unseen_{tgt}.pt").exists():
            continue
        xgb, model = load_pair(f"unseen_{tgt}")
        I = roles_for(idx, tgt)
        ii = I["target"]
        p = model_probs(xgb, model, X_all, sig, ii)["Ensemble (XGBoost + ResNet)"]
        pc = model_probs(xgb, model, X_all, sig, I["cal"])["Ensemble (XGBoost + ResNet)"]
        q = CP.quantile(CP.scores(pc, y_all[I["cal"]]))
        m = CP.sets(p, q)
        y = y_all[ii]
        pred = p.argmax(1)
        wrong = np.where(pred != y)[0]
        picks = []
        for t in range(3):
            for pr in range(3):
                if t == pr:
                    continue
                cand = wrong[(y[wrong] == t) & (pred[wrong] == pr)]
                if len(cand):
                    picks.append((len(cand), cand[np.argmax(p[cand, pr])], t, pr))
        picks = sorted(picks, key=lambda z: -z[0])[:per_site]
        if not picks:
            log(f"  {tgt}: no errors to show")
            continue
        n_cols = 3
        n_rows = int(np.ceil(len(picks) / n_cols))
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(5.2 * n_cols, 3.1 * n_rows), squeeze=False)
        t_axis = np.arange(C.N_SAMPLES) / C.FS
        for ax, (count, j, t, pr) in zip(axes.ravel(), picks):
            gi = ii[j]
            x = np.asarray(sig[gi], np.float32)
            ax.plot(t_axis, x[1] + 1.6, color=INK, lw=0.8)
            ax.plot(t_axis, x[7] - 1.6, color="#5c677d", lw=0.8)
            ax.text(0.05, 2.6, "II", fontsize=8, color=INK)
            ax.text(0.05, -0.6, "V2", fontsize=8, color="#5c677d")
            st = [C.CLASS_SHORT[c] for c in range(3) if m[j, c]]
            covered = bool(m[j, t])
            ax.set_title(f"True {C.CLASS_SHORT[t]}, predicted {C.CLASS_SHORT[pr]} ({p[j, pr]:.0%})\n"
                         f"set {{{', '.join(st)}}} {'contains' if covered else 'misses'} truth; {count} such errors",
                         fontsize=8.5, color=CLASS_COLORS[t] if covered else "#c92a2a", loc="left")
            ax.set_ylim(-4.5, 4.5)
            ax.set_yticks([])
            ax.set_xlabel("s", fontsize=8)
            _style(ax)
            codes = idx.codes.iloc[gi]
            rows.append({"site": tgt, "record": os.path.basename(idx.record.iloc[gi]), "true": C.CLASSES[t],
                         "predicted": C.CLASSES[pr], "confidence": float(p[j, pr]), "prediction_set": ", ".join(st),
                         "set_contains_truth": covered, "codes": codes, "errors_of_this_type": int(count),
                         "share_of_site_errors": float(count / max(len(wrong), 1))})
        for ax in axes.ravel()[len(picks):]:
            ax.axis("off")
        fig.suptitle(f"Most confident errors of each common type, ensemble at unseen site: {C.SITES[tgt]['name']}",
                     fontsize=10.5, color=INK)
        fig.tight_layout()
        _save(fig, f"failures_unseen_{tgt}.png")
        log(f"  {tgt}: {len(wrong)} errors of {len(y)}; most common: " +
            ", ".join(f"{C.CLASS_SHORT[t]}->{C.CLASS_SHORT[pr]} {c}" for c, _, t, pr in picks[:3]))
    df = pd.DataFrame(rows)
    df.to_csv(C.RESULTS / "tables" / "failure_examples.csv", index=False)
    return df


def run_extras(url=None, log=print):
    (C.RESULTS / "figures").mkdir(parents=True, exist_ok=True)
    idx, sig = D.load_cache()
    y_all = idx.label.values.astype(np.int64)
    X_all = get_features(idx, sig, log)
    out = {"shap": shap_analysis(idx, sig, X_all, y_all, log=log)}
    out["latency"] = latency(idx, url=url, log=log)
    failures(idx, sig, X_all, y_all, log=log)
    with open(C.RESULTS / "extras.json", "w") as fh:
        json.dump(out, fh, indent=1, default=float)
    log(f"\nSaved: results/tables/shap_importance.csv, shap_groups.csv, latency.csv, failure_examples.csv")
    log("       results/figures/shap_importance.png, failures_unseen_<site>.png")


def code_names():
    names = {}
    path = C.SITES["china"]["path"] / "ConditionNames_SNOMED-CT.csv"
    if path.exists():
        df = pd.read_csv(path)
        code_col = next((c for c in df.columns if "snomed" in c.lower()), None)
        name_col = next((c for c in df.columns if "acronym" in c.lower()), None) or next((c for c in df.columns if "name" in c.lower()), None)
        if code_col and name_col:
            names = {str(k).strip(): str(v).strip() for k, v in zip(df[code_col], df[name_col])}
    return names


def label_check(top=8, log=print):
    log("Which diagnosis codes sit behind the main errors at each unseen site...")
    idx, sig = D.load_cache()
    y_all = idx.label.values.astype(np.int64)
    X_all = get_features(idx, sig, log)
    hr = X_all[:, FT.feature_names().index("hr")]
    names = code_names()
    nm = lambda c: f"{names.get(c, c)} ({c})" if c in names else c
    rows, hr_rows = [], []
    for tgt in C.SITES:
        if not (C.MODELS / f"resnet_unseen_{tgt}.pt").exists():
            continue
        xgb, model = load_pair(f"unseen_{tgt}")
        ii = roles_for(idx, tgt)["target"]
        p = model_probs(xgb, model, X_all, sig, ii)["Ensemble (XGBoost + ResNet)"]
        pred, y = p.argmax(1), y_all[ii]
        codes = idx.codes.iloc[ii].fillna("").str.split().values
        n_err = int((pred != y).sum())
        log(f"\n  {C.SITES[tgt]['name']}: {n_err} errors in {len(y)} ECGs")
        types = sorted([(int(((y == t) & (pred == q)).sum()), t, q) for t in range(3) for q in range(3) if t != q], reverse=True)[:3]
        types = [x for x in types if x[0] > 0]
        for count, t, q in types:
            in_true = np.where(y == t)[0]
            err = set(np.where((y == t) & (pred == q))[0].tolist())
            stats = {}
            for j in in_true:
                for c in set(codes[j]):
                    s = stats.setdefault(c, [0, 0])
                    s[0] += 1
                    s[1] += j in err
            tab = sorted([(v[1], v[0], c) for c, v in stats.items() if v[0] >= 20], reverse=True)[:top]
            log(f"    true {C.CLASS_SHORT[t]} called {C.CLASS_SHORT[q]}: {count} ({count / max(n_err, 1):.0%} of errors). Codes most involved:")
            for e, n, c in tab:
                log(f"      {nm(c):45s} in {e:5d} of these errors; {e / n:5.0%} of the {n} true-{C.CLASS_SHORT[t]} ECGs with this code")
                rows.append({"site": tgt, "true": C.CLASSES[t], "predicted": C.CLASSES[q], "code": c, "name": names.get(c, c),
                             "errors_with_code": e, "ecgs_with_code": n, "error_rate": e / n})
            h_err = hr[ii][list(err)]
            h_ok = hr[ii][[j for j in in_true if j not in err]]
            hr_rows.append({"site": tgt, "true": C.CLASSES[t], "predicted": C.CLASSES[q],
                            "median_hr_errors": float(np.median(h_err)) if len(h_err) else np.nan,
                            "median_hr_correct": float(np.median(h_ok)) if len(h_ok) else np.nan})
            log(f"      median heart rate: {hr_rows[-1]['median_hr_errors']:.0f} bpm in these errors vs "
                f"{hr_rows[-1]['median_hr_correct']:.0f} bpm in correctly classified true-{C.CLASS_SHORT[t]} ECGs")

    log("\n  How each site labels heart rate (median bpm of ECGs carrying a code, all records):")
    probe = {"426783006": "SR / NORM", "426177001": "SB", "427084000": "STach"}
    ptb = {"SBRAD": "SB", "STACH": "STach", "SR": "SR / NORM"}
    allc = idx.codes.fillna("").str.split()
    for s in C.SITES:
        m = (idx.site == s).values
        if not m.any():
            continue
        parts = []
        for code, lab in list(probe.items()) + list(ptb.items()):
            has = m & allc.apply(lambda cs: code in cs).values
            if has.sum() >= 20:
                parts.append(f"{lab} {np.median(hr[has]):.0f} (n={int(has.sum())})")
        log(f"    {s}: " + ", ".join(parts))
        for code, lab in list(probe.items()) + list(ptb.items()):
            has = m & allc.apply(lambda cs: code in cs).values
            if has.sum() >= 20:
                q = np.percentile(hr[has], [10, 50, 90])
                hr_rows.append({"site": s, "true": f"label {lab}", "predicted": "", "median_hr_errors": np.nan,
                                "median_hr_correct": float(q[1]), "p10": float(q[0]), "p90": float(q[2]), "n": int(has.sum())})
    pd.DataFrame(rows).to_csv(C.RESULTS / "tables" / "error_codes.csv", index=False)
    pd.DataFrame(hr_rows).to_csv(C.RESULTS / "tables" / "error_heart_rate.csv", index=False)
    log("\nSaved results/tables/error_codes.csv and error_heart_rate.csv")
