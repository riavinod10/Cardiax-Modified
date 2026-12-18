import io
import json
import os
import tempfile
import urllib.request

import numpy as np
import pandas as pd
import joblib
import torch

from cardiax import config as C
from cardiax import conformal as CP
from cardiax import data as D
from cardiax import features as FT
from cardiax.agent import SiteAgent
from cardiax.experiments import ens_features
from cardiax.metrics import summarize
from cardiax.models import ECGResNet, head_probs

DEPLOY_SITE = os.environ.get("CARDIAX_DEMO_SITE", "georgia")
DECISION_TEXT = {
    "accept": "Confident single answer. Can be reported with routine sign-off.",
    "review": "Two categories remain plausible. Send to a cardiologist for review.",
    "defer": "The model cannot narrow this down. Defer to a full manual read.",
}


class Engine:
    def __init__(self):
        self.ready = False
        self.error = ""
        self.site = DEPLOY_SITE
        try:
            self._load()
            self.ready = True
        except FileNotFoundError as e:
            self.error = f"Model files not found ({e.filename}). Run: python -m cardiax.run all"
        except Exception as e:
            self.error = f"Could not load the model: {e}"

    def _load(self):
        torch.set_num_threads(max(1, (os.cpu_count() or 2) // 2))
        self.model = ECGResNet()
        self.model.load_state_dict(torch.load(C.MODELS / f"resnet_unseen_{self.site}.pt", map_location="cpu"))
        self.model.eval()
        self.model_site = ECGResNet()
        self.model_site.load_state_dict(torch.load(C.MODELS / f"resnet_unseen_{self.site}_adabn.pt", map_location="cpu"))
        self.model_site.eval()
        self.xgb = joblib.load(C.MODELS / f"xgb_unseen_{self.site}.joblib")
        z = np.load(C.MODELS / f"site_demo_{self.site}.npz")
        self.demo = {k: z[k] for k in z.files}
        self.W, self.b = self.demo["W"], self.demo["b"]
        src = head_probs(self.W, self.b, self.demo["E_raw_cal"])
        self.qhat = CP.quantile(CP.scores(src, self.demo["y_cal"]))
        self.train_sites = [s for s in C.SITES if s != self.site]
        self.train_accuracy = None
        try:
            t = pd.read_csv(C.RESULTS / "tables" / "loso.csv")
            row = t[(t["Unseen site"] == C.SITES[self.site]["name"]) & t["Model"].str.startswith("Ensemble")]
            if len(row):
                self.train_accuracy = float(row["Acc (same sites)"].iloc[0])
        except Exception:
            pass
        self.reset_site()

    def info(self):
        return {"ready": self.ready, "error": self.error, "classes": C.CLASSES, "short": C.CLASS_SHORT,
                "alpha": C.ALPHA, "trained_on": [C.SITES[s]["name"] for s in getattr(self, "train_sites", [])],
                "new_site": C.SITES[self.site]["name"], "leads": C.LEADS, "fs": C.FS}

    def read_upload(self, files, fs=None):
        names = {f[0].lower(): f for f in files}
        hea = next((f for n, f in names.items() if n.endswith(".hea")), None)
        if hea:
            with tempfile.TemporaryDirectory() as d:
                for name, data in files:
                    with open(os.path.join(d, os.path.basename(name)), "wb") as fh:
                        fh.write(data)
                base = os.path.join(d, os.path.basename(hea[0])[:-4])
                x, rate, h = D.read_record(base)
                x = D.order_leads(x, h["names"])
                meta = h["meta"]
                age, sex = D._num(meta.get("age")), D._sex(meta.get("sex"))
                return D.preprocess(x, rate), {"age": age, "sex": sex, "source_fs": rate}
        name, data = files[0]
        df = pd.read_csv(io.BytesIO(data))
        cols = {c.strip().upper(): c for c in df.columns}
        if all(l.upper() in cols for l in C.LEADS):
            arr = df[[cols[l.upper()] for l in C.LEADS]].to_numpy(float).T
        else:
            num = df.select_dtypes("number")
            if num.shape[1] < 1:
                raise ValueError("The CSV has no numeric lead columns.")
            arr = num.to_numpy(float).T[:12]
        if np.nanpercentile(np.abs(arr), 99) > 50:
            arr = arr / 1000.0
        n = arr.shape[1]
        rate = float(fs) if fs else (100.0 if n <= 1500 else 250.0 if n <= 3000 else 500.0)
        return D.preprocess(arr, rate), {"age": np.nan, "sex": np.nan, "source_fs": rate}

    @torch.no_grad()
    def _probs(self, x, W=None, b=None, model=None, meta=None):
        meta = meta or {}
        t = torch.from_numpy(x[None].astype(np.float32))
        e = (model or self.model).embed(t).numpy()
        f = FT.extract(x, meta.get("age", np.nan), meta.get("sex", np.nan))[None]
        px = self.xgb.predict_proba(f)
        E = ens_features(e, px)
        return head_probs(self.W if W is None else W, self.b if b is None else b, E)[0], E[0]

    @torch.no_grad()
    def lead_importance(self, x, cls, W=None, b=None, model=None, meta=None):
        base, _ = self._probs(x, W, b, model, meta)
        out = []
        for i, lead in enumerate(C.LEADS):
            z = x.copy()
            z[i] = 0
            p, _ = self._probs(z, W, b, model, meta)
            out.append({"lead": lead, "impact": float(base[cls] - p[cls])})
        return sorted(out, key=lambda r: -r["impact"])

    def analyze(self, x, meta, use_site_model=False):
        if use_site_model:
            m = self.agent.model
            W, b, q = m.W, m.b + m.bias, self.agent.qhat
            net = self.model_site if m.emb == "adabn" else self.model
        else:
            W, b, q, net = self.W, self.b, self.qhat, self.model
        p, _ = self._probs(x, W, b, net, meta)
        fid = self._remember(x, meta)
        m = CP.sets(p[None], q)[0]
        size = int(m.sum())
        decision = "accept" if size == 1 else "review" if size == 2 else "defer"
        top = int(p.argmax())
        peaks = FT.r_peaks(x)
        rh = FT.rhythm_features(peaks)
        res = {
            "probabilities": {C.CLASSES[i]: float(p[i]) for i in range(3)},
            "prediction": C.CLASSES[top],
            "prediction_set": [C.CLASSES[i] for i in range(3) if m[i]],
            "set_size": size,
            "decision": decision,
            "decision_text": DECISION_TEXT[decision],
            "threshold": float(q),
            "coverage_target": 1 - C.ALPHA,
            "heart_rate": round(float(rh[0]), 1) if rh[0] else None,
            "rr_irregularity": round(float(rh[4]), 3),
            "beats": int(rh[6]),
            "lead_importance": self.lead_importance(x, top, W, b, net, meta),
            "preview": {"fs": C.FS, "leads": C.LEADS, "signals": [np.round(x[i], 4).tolist() for i in range(12)],
                        "r_peaks": peaks.tolist()},
            "meta": {k: (None if (isinstance(v, float) and np.isnan(v)) else v) for k, v in meta.items()},
            "model": "site-adapted" if use_site_model else "base",
            "model_detail": self.model_detail() if use_site_model else "trained at the other hospitals only",
            "feedback_id": fid,
        }
        res["note"] = self.note(res)
        return res

    def note(self, r):
        facts = (f"Prediction set at {int(r['coverage_target'] * 100)}% coverage: {', '.join(r['prediction_set'])}. "
                 f"Most likely: {r['prediction']} ({r['probabilities'][r['prediction']] * 100:.0f}%). "
                 f"Heart rate about {r['heart_rate']} bpm, RR irregularity {r['rr_irregularity']}. "
                 f"Leads that most influenced the result: {', '.join(l['lead'] for l in r['lead_importance'][:3])}.")
        model = os.environ.get("CARDIAX_OLLAMA_MODEL")
        if model:
            prompt = ("Write a 3-sentence note for a clinician about an automated ECG triage result. Use only these facts, "
                      "do not add diagnoses or numbers that are not listed, and say it needs clinician confirmation.\n" + facts)
            try:
                req = urllib.request.Request("http://localhost:11434/api/generate",
                                             data=json.dumps({"model": model, "prompt": prompt, "stream": False}).encode(),
                                             headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    text = json.loads(resp.read())["response"].strip()
                if text:
                    return {"text": text, "source": f"local LLM ({model}), grounded on the prediction set"}
            except Exception:
                pass
        action = {"accept": "No further narrowing needed; routine sign-off.",
                  "review": "Cardiologist review recommended to choose between the remaining categories.",
                  "defer": "All categories remain plausible; a full manual read is needed."}[r["decision"]]
        return {"text": facts + " " + action + " This is decision support and needs clinician confirmation.",
                "source": "template"}

    @torch.no_grad()
    def _remember(self, x, meta):
        t = torch.from_numpy(x[None].astype(np.float32))
        f = FT.extract(x, meta.get("age", np.nan), meta.get("sex", np.nan))[None]
        px = self.xgb.predict_proba(f)
        item = {"raw": ens_features(self.model.embed(t).numpy(), px)[0],
                "adabn": ens_features(self.model_site.embed(t).numpy(), px)[0], "label": None}
        self.uploads.append(item)
        if len(self.uploads) > 500:
            self.uploads.pop(0)
            self.upload_offset += 1
        return self.upload_offset + len(self.uploads) - 1

    def add_feedback(self, fid, label):
        i = int(fid) - self.upload_offset
        if i < 0 or i >= len(self.uploads):
            raise KeyError(fid)
        self.uploads[i]["label"] = C.CLASSES.index(label)
        return self.feedback_count()

    def feedback_count(self):
        return sum(u["label"] is not None for u in self.uploads)

    def model_detail(self):
        n = len(self.history) - 1
        if n <= 0:
            return "not tuned to this hospital yet"
        return f"tuned to this hospital with {self.history[-1]['labels']} cardiologist reads"

    def _sets(self, part):
        d = self.demo
        return {"raw": d[f"E_raw_{part}"], "adabn": d[f"E_{part}"]}

    def reset_site(self):
        d = self.demo
        src = head_probs(self.W, self.b, d["E_raw_cal"])
        self.agent = SiteAgent(self.W, self.b, src, d["y_cal"])
        self.labels = {}
        self.queue = []
        self.uploads = getattr(self, "uploads", [])
        self.upload_offset = getattr(self, "upload_offset", 0)
        for u in self.uploads:
            u["label"] = None
        self.history = []
        self.rng = np.random.default_rng(C.SEED)
        self.history.append({"round": 0, "labels": 0, "choice": "original model",
                             **self._site_metrics("Before tuning")})

    def _site_metrics(self, label):
        d = self.demo
        p = self.agent.probs(self._sets("test"))
        s = summarize(p, d["y_test"], ci=False)
        c = CP.evaluate(p, d["y_test"], self.agent.qhat)
        return {"stage": label, "accuracy": s["accuracy"], "balanced_accuracy": s["balanced_accuracy"],
                "macro_f1": s["macro_f1"], "coverage": c["coverage"], "avg_set_size": c["avg_set_size"],
                "singleton_rate": c["singleton_rate"], "singleton_accuracy": c["singleton_accuracy"]}

    def site_status(self):
        d = self.demo
        mon = self.agent.monitor(self._sets("pool")[self.agent.model.emb])
        return {"site": C.SITES[self.site]["name"], "pool_size": int(len(d["y_pool"])), "test_size": int(len(d["y_test"])),
                "monitor": mon, "queue": self.queue, "labelled": len(self.labels), "history": self.history,
                "choice": self.agent.model.describe(), "candidates": self.agent.choice_log,
                "feedback": self.feedback_count(), "adapted": len(self.history) > 1, "model_detail": self.model_detail(),
                "train_accuracy": self.train_accuracy}

    def _preview_for(self, pool_i):
        try:
            _, sig = D.load_cache()
            x = np.asarray(sig[int(self.demo["pool_index"][pool_i])], np.float32)
            return [np.round(x[1], 3).tolist(), np.round(x[7], 3).tolist()]
        except Exception:
            return None

    def request_labels(self, k=10):
        d = self.demo
        done = set(self.labels) | {q["id"] for q in self.queue}
        avail = np.setdiff1d(np.arange(len(d["y_pool"])), np.array(sorted(done), int))
        n_rand = k - k // 2
        rnd = self.rng.choice(avail, min(n_rand, len(avail)), replace=False)
        pool = self._sets("pool")[self.agent.model.emb]
        inf = self.agent.select(pool, k - len(rnd), "conformal", self.rng, exclude=done | set(rnd.tolist()))
        p = self.agent.model.probs(pool)
        m = CP.sets(p, self.agent.qhat)
        for i, purpose in [(int(i), "calibration") for i in rnd] + [(int(i), "adaptation") for i in inf]:
            self.queue.append({"id": i, "purpose": purpose,
                               "reason": "random (for checking and recalibration)" if purpose == "calibration" else "most informative",
                               "probabilities": {C.CLASSES[c]: float(p[i, c]) for c in range(3)},
                               "prediction_set": [C.CLASSES[c] for c in range(3) if m[i, c]],
                               "reference_label": C.CLASSES[int(d["y_pool"][i])], "preview": self._preview_for(i)})
        return self.queue

    def add_label(self, i, label):
        purpose = next((q["purpose"] for q in self.queue if q["id"] == i), "adaptation")
        self.labels[int(i)] = (C.CLASSES.index(label), purpose)
        self.queue = [q for q in self.queue if q["id"] != i]
        return len(self.labels)

    def adapt(self):
        ids = np.array(sorted(self.labels), int)
        y = np.array([self.labels[i][0] for i in ids], np.int64)
        mask = np.array([self.labels[i][1] == "calibration" for i in ids], bool)
        pool = self._sets("pool")
        X = {e: pool[e][ids] for e in pool}
        fb = [u for u in self.uploads if u["label"] is not None]
        if fb:
            X = {e: np.concatenate([X[e], np.stack([u[e] for u in fb])]) for e in X}
            y = np.concatenate([y, np.array([u["label"] for u in fb], np.int64)])
            mask = np.concatenate([mask, np.zeros(len(fb), bool)])
        n = len(y)
        self.agent.adapt(X, y, random_mask=mask)
        self.history.append({"round": len(self.history), "labels": n, "choice": self.agent.model.describe(),
                             **self._site_metrics(f"After {n} reads: {self.agent.model.describe()}")})
        return self.site_status()

    def results(self):
        out = {"tables": {}, "figures": []}
        tdir = C.RESULTS / "tables"
        if tdir.exists():
            for f in sorted(tdir.glob("*.csv")):
                df = pd.read_csv(f)
                out["tables"][f.stem] = {"columns": list(df.columns), "rows": json.loads(df.to_json(orient="values"))}
        fdir = C.RESULTS / "figures"
        if fdir.exists():
            out["figures"] = sorted(p.name for p in fdir.glob("*.png"))
        return out
