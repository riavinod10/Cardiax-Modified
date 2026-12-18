import json
import time

import joblib
import numpy as np
import pandas as pd
import torch

from . import config as C
from . import conformal as CP
from . import data as D
from . import features as FT
from . import figures as FG
from .agent import run_adaptation
from .metrics import summarize
from .models import adabn, embed, head_probs, predict, train_model


def get_features(idx, sig, log=print):
    path = C.CACHE / "features.npy"
    if path.exists():
        X = np.load(path)
        if len(X) == len(idx):
            return X
    log(f"Extracting hand-crafted features for {len(idx)} ECGs...")
    t = time.time()
    X = np.zeros((len(idx), len(FT.feature_names())), np.float32)
    ages, sexes = idx.age.values, idx.sex.values
    for s in range(0, len(idx), 2000):
        e = min(s + 2000, len(idx))
        X[s:e] = FT.extract_batch(sig, ages, sexes, np.arange(s, e))
        log(f"  {e}/{len(idx)}")
    np.save(path, X)
    log(f"  done in {time.time() - t:.0f}s")
    return X


def train_xgb(X, y, tr, va, groups=None):
    from xgboost import XGBClassifier
    g = y[tr] if groups is None else np.asarray(groups)
    _, inv, counts = np.unique(g, return_inverse=True, return_counts=True)
    w = 1.0 / counts[inv]
    w = w * len(w) / w.sum()
    m = XGBClassifier(n_estimators=1000, learning_rate=0.05, max_depth=6, subsample=0.8,
                      colsample_bytree=0.5, tree_method="hist", eval_metric="mlogloss",
                      early_stopping_rounds=50, n_jobs=-1, random_state=C.SEED)
    m.fit(X[tr], y[tr], sample_weight=w, eval_set=[(X[va], y[va])], verbose=False)
    return m


def ensemble_parts(model):
    W = model.head.weight.detach().numpy()
    b = model.head.bias.detach().numpy()
    k = len(b)
    return np.hstack([0.5 * W, 0.5 * np.eye(k)]).astype(np.float32), (0.5 * b).astype(np.float32)


def ens_features(E, p_xgb):
    return np.hstack([E, np.log(np.clip(p_xgb, 1e-6, 1))]).astype(np.float32)


def site_groups(idx, ii, y_all):
    codes = {s: i for i, s in enumerate(C.SITES)}
    return idx.site.iloc[ii].map(codes).values * 10 + y_all[ii]


def roles_for(idx, tgt):
    keep = D.split_mask(idx)
    ok = idx.ok.values.astype(bool)
    src_mask = (idx.site != tgt).values & keep
    tgt_mask = (idx.site == tgt).values & keep
    roles = np.full(len(idx), "", object)
    roles[src_mask] = D.split_ids(idx[src_mask])
    roles[tgt_mask] = D.target_split(idx[tgt_mask])
    I = {r: np.where((roles == r) & ok)[0] for r in ["train", "val", "cal", "pool"]}
    I["target"] = np.where(tgt_mask & ok)[0]
    I["tgt_test"] = np.where((roles == "test") & tgt_mask & ok)[0]
    I["test"] = np.where((roles == "test") & src_mask & ok)[0]
    return I


def adaptation_fold(tgt, model, xgb, X_all, sig, I, y_all, budgets, repeats, log=print):
    log("  Running label-efficient adaptation at the unseen site (ensemble)...")
    pool, test = I["pool"], I["tgt_test"]
    W, b = ensemble_parts(model)
    m_ad = adabn(model, sig, pool)
    px = {k: xgb.predict_proba(X_all[v]) for k, v in [("pool", pool), ("test", test), ("cal", I["cal"])]}
    sets = {"raw": {k: ens_features(embed(model, sig, v), px[k]) for k, v in [("pool", pool), ("test", test), ("cal", I["cal"])]},
            "adabn": {k: ens_features(embed(m_ad, sig, v), px[k]) for k, v in [("pool", pool), ("test", test), ("cal", I["cal"])]}}
    res = run_adaptation(W, b, sets, y_all[I["cal"]], y_all[pool], y_all[test], budgets=budgets, repeats=repeats)
    np.savez_compressed(C.MODELS / f"site_demo_{tgt}.npz", W=W, b=b, y_cal=y_all[I["cal"]], y_pool=y_all[pool],
                        y_test=y_all[test], pool_index=pool, test_index=test,
                        E_raw_pool=sets["raw"]["pool"], E_raw_test=sets["raw"]["test"], E_raw_cal=sets["raw"]["cal"],
                        E_pool=sets["adabn"]["pool"], E_test=sets["adabn"]["test"], E_cal=sets["adabn"]["cal"])
    torch.save(m_ad.state_dict(), C.MODELS / f"resnet_unseen_{tgt}_adabn.pt")
    df = pd.DataFrame(res)
    for k in sorted({0, 50, max(df.labels)}):
        sub = df[df.labels == k].groupby("method", sort=False)[["accuracy", "coverage", "avg_set_size"]].mean()
        if len(sub):
            log(f"    with {k} labels:")
            log("      " + sub.round(3).to_string().replace("\n", "\n      "))
    return res


def readapt(targets=None, budgets=(10, 20, 50, 100, 200), repeats=5, log=print):
    from .models import ECGResNet
    idx, sig = D.load_cache()
    y_all = idx.label.values.astype(np.int64)
    X_all = get_features(idx, sig, log)
    summary = json.load(open(C.RESULTS / "results.json"))
    for tgt in targets or list(summary["folds"]):
        path = C.MODELS / f"resnet_unseen_{tgt}.pt"
        if not path.exists():
            log(f"  no saved model for {tgt}, skipping")
            continue
        log(f"\n=== Re-running adaptation, unseen site: {C.SITES[tgt]['name']} ===")
        model = ECGResNet()
        model.load_state_dict(torch.load(path, map_location="cpu"))
        model.eval()
        I = roles_for(idx, tgt)
        xgb = joblib.load(C.MODELS / f"xgb_unseen_{tgt}.joblib")
        summary["folds"][tgt]["adaptation"] = adaptation_fold(tgt, model, xgb, X_all, sig, I, y_all, budgets, repeats, log)
        with open(C.RESULTS / "results.json", "w") as f:
            json.dump(summary, f, indent=1, default=float)
    FG.summary_figures(summary)
    from .report import write_tables
    write_tables(summary)
    return summary


def evaluate_models(probs, y, I_eval, cal):
    out = {}
    for name, (p_eval, p_cal) in probs.items():
        r = {}
        for split, (p, yy) in p_eval.items():
            r[split] = summarize(p, yy)
        q = CP.quantile(CP.scores(p_cal, y[cal]))
        for split, (p, yy) in p_eval.items():
            r[f"conformal_{split}"] = CP.evaluate(p, yy, q)
        out[name] = r
    return out


def fit_both(idx, sig, X_all, y_all, I, epochs, threads, tag, log):
    g = site_groups(idx, I["train"], y_all)
    log("  Training Features + XGBoost (site- and class-balanced)...")
    xgb = train_xgb(X_all, y_all, I["train"], I["val"], groups=g)
    joblib.dump(xgb, C.MODELS / f"xgb_{tag}.joblib")
    log(f"  Training 1D ResNet ({epochs} epochs, site- and class-balanced sampling from {len(I['train'])} ECGs)...")
    model = train_model(sig, y_all, I["train"], I["val"], epochs=epochs, threads=threads, groups=g, log=log)
    torch.save(model.state_dict(), C.MODELS / f"resnet_{tag}.pt")
    return xgb, model


def model_probs(xgb, model, X_all, sig, ii):
    px = xgb.predict_proba(X_all[ii])
    pr = predict(model, sig, ii)
    W, b = ensemble_parts(model)
    pe = head_probs(W, b, ens_features(embed(model, sig, ii), px))
    return {"Features + XGBoost": px, "1D ResNet": pr, "Ensemble (XGBoost + ResNet)": pe}


def run_pooled(idx, sig, X_all, y_all, epochs, threads, log=print):
    log("\n=== Same-hospital evaluation: train on all three sites, test on held-out patients ===")
    I = D.pooled_roles(idx)
    xgb, model = fit_both(idx, sig, X_all, y_all, I, epochs, threads, "pooled", log)
    pt = model_probs(xgb, model, X_all, sig, I["test"])
    pc = model_probs(xgb, model, X_all, sig, I["cal"])
    out = {"n_train": int(len(I["train"])), "n_test": int(len(I["test"])), "models": {}}
    for name in pt:
        r = {"all_sites": summarize(pt[name], y_all[I["test"]])}
        for s in C.SITES:
            m = (idx.site.values[I["test"]] == s)
            if m.any():
                r[s] = summarize(pt[name][m], y_all[I["test"]][m], ci=False)
        q = CP.quantile(CP.scores(pc[name], y_all[I["cal"]]))
        r["conformal"] = CP.evaluate(pt[name], y_all[I["test"]], q)
        out["models"][name] = r
        log(f"    {name}: accuracy {r['all_sites']['accuracy']:.3f}, balanced {r['all_sites']['balanced_accuracy']:.3f}, "
            f"macro AUC {r['all_sites']['macro_auc']:.3f}, coverage {r['conformal']['coverage']:.3f}")
    return out


def run(targets=None, epochs=20, threads=None, budgets=(10, 20, 50, 100, 200), repeats=5,
        skip_deep=False, pooled=True, log=print):
    C.RESULTS.mkdir(parents=True, exist_ok=True)
    C.MODELS.mkdir(parents=True, exist_ok=True)
    (C.RESULTS / "figures").mkdir(exist_ok=True)
    idx, sig = D.load_cache()
    keep = idx.ok.values.astype(bool)
    y_all = idx.label.values.astype(np.int64)
    X_all = get_features(idx, sig, log)
    sites = [s for s in C.SITES if (idx.site == s).any()]
    targets = targets or sites
    prev = {}
    if (C.RESULTS / "results.json").exists():
        try:
            prev = json.load(open(C.RESULTS / "results.json"))
        except Exception:
            prev = {}
    summary = {"sites": {s: {"n": int(((idx.site == s) & keep).sum()),
                             "class_counts": np.bincount(y_all[(idx.site == s).values & keep], minlength=3).tolist()}
                         for s in sites},
               "folds": prev.get("folds", {}), "pooled": prev.get("pooled")}
    log("Usable ECGs per site: " + ", ".join(f"{s} {summary['sites'][s]['n']}" for s in sites))

    def save():
        with open(C.RESULTS / "results.json", "w") as f:
            json.dump(summary, f, indent=1, default=float)

    for tgt in targets:
        t0 = time.time()
        log(f"\n=== Unseen site: {C.SITES[tgt]['name']}  (train on the other sites) ===")
        I = roles_for(idx, tgt)
        fold = {"train_sites": [s for s in sites if s != tgt], "n_train": int(len(I["train"])),
                "n_target": int(len(I["target"])), "models": {}}
        xgb, model = fit_both(idx, sig, X_all, y_all, I, epochs, threads, f"unseen_{tgt}", log)
        pi = model_probs(xgb, model, X_all, sig, I["test"])
        pu = model_probs(xgb, model, X_all, sig, I["target"])
        pc = model_probs(xgb, model, X_all, sig, I["cal"])
        probs_store = {}
        for name in pi:
            probs_store[(name, "in_domain")] = (pi[name], y_all[I["test"]])
            probs_store[(name, "unseen_site")] = (pu[name], y_all[I["target"]])
            q = CP.quantile(CP.scores(pc[name], y_all[I["cal"]]))
            fold["models"][name] = {
                "in_domain": summarize(pi[name], y_all[I["test"]]),
                "unseen_site": summarize(pu[name], y_all[I["target"]]),
                "conformal_in_domain": CP.evaluate(pi[name], y_all[I["test"]], q),
                "conformal_unseen": CP.evaluate(pu[name], y_all[I["target"]], q),
            }
            r = fold["models"][name]
            log(f"    {name}: same sites {r['in_domain']['accuracy']:.3f} | unseen site {r['unseen_site']['accuracy']:.3f} "
                f"| unseen coverage {r['conformal_unseen']['coverage']:.3f}")
        fold["adaptation"] = adaptation_fold(tgt, model, xgb, X_all, sig, I, y_all, budgets, repeats, log)
        FG.fold_figures(tgt, probs_store, fold)
        summary["folds"][tgt] = fold
        log(f"  fold finished in {(time.time() - t0) / 60:.1f} min")
        save()

    if pooled:
        t0 = time.time()
        summary["pooled"] = run_pooled(idx, sig, X_all, y_all, epochs, threads, log)
        log(f"  finished in {(time.time() - t0) / 60:.1f} min")
        save()

    FG.summary_figures(summary)
    from .report import write_tables
    write_tables(summary)
    return summary


def run_baseline(arch="inception", epochs=15, threads=None, targets=None, pooled=True, log=print):
    from .models import ARCHS
    names = {"inception": "InceptionTime"}
    label = names.get(arch, arch)
    idx, sig = D.load_cache()
    y_all = idx.label.values.astype(np.int64)
    X_all = get_features(idx, sig, log)
    summary = json.load(open(C.RESULTS / "results.json"))

    def save():
        with open(C.RESULTS / "results.json", "w") as f:
            json.dump(summary, f, indent=1, default=float)

    def load_existing(tag):
        out = {}
        xp, rp = C.MODELS / f"xgb_{tag}.joblib", C.MODELS / f"resnet_{tag}.pt"
        if xp.exists() and rp.exists():
            m = ARCHS["resnet"]()
            m.load_state_dict(torch.load(rp, map_location="cpu"))
            m.eval()
            out = (joblib.load(xp), m)
        return out

    for tgt in targets or list(summary["folds"]):
        t0 = time.time()
        log(f"\n=== {label} baseline, unseen site: {C.SITES[tgt]['name']} ===")
        I = roles_for(idx, tgt)
        g = site_groups(idx, I["train"], y_all)
        model = train_model(sig, y_all, I["train"], I["val"], epochs=epochs, threads=threads, groups=g, arch=arch, log=log)
        torch.save(model.state_dict(), C.MODELS / f"{arch}_unseen_{tgt}.pt")
        pi, pu, pc = (predict(model, sig, I[k]) for k in ["test", "target", "cal"])
        q = CP.quantile(CP.scores(pc, y_all[I["cal"]]))
        fold = summary["folds"][tgt]
        fold["models"][label] = {
            "in_domain": summarize(pi, y_all[I["test"]]),
            "unseen_site": summarize(pu, y_all[I["target"]]),
            "conformal_in_domain": CP.evaluate(pi, y_all[I["test"]], q),
            "conformal_unseen": CP.evaluate(pu, y_all[I["target"]], q),
        }
        r = fold["models"][label]
        log(f"    {label}: same sites {r['in_domain']['accuracy']:.3f} | unseen site {r['unseen_site']['accuracy']:.3f} "
            f"| unseen AUC {r['unseen_site']['macro_auc']:.3f} | unseen coverage {r['conformal_unseen']['coverage']:.3f}")
        store = {(label, "in_domain"): (pi, y_all[I["test"]]), (label, "unseen_site"): (pu, y_all[I["target"]])}
        ex = load_existing(f"unseen_{tgt}")
        if ex:
            for name, p in model_probs(ex[0], ex[1], X_all, sig, I["target"]).items():
                store[(name, "unseen_site")] = (p, y_all[I["target"]])
        FG.fold_figures(tgt, store, fold)
        log(f"  finished in {(time.time() - t0) / 60:.1f} min")
        save()

    if pooled and summary.get("pooled"):
        t0 = time.time()
        log(f"\n=== {label} baseline, same-hospital evaluation ===")
        I = D.pooled_roles(idx)
        g = site_groups(idx, I["train"], y_all)
        model = train_model(sig, y_all, I["train"], I["val"], epochs=epochs, threads=threads, groups=g, arch=arch, log=log)
        torch.save(model.state_dict(), C.MODELS / f"{arch}_pooled.pt")
        pt, pc = predict(model, sig, I["test"]), predict(model, sig, I["cal"])
        r = {"all_sites": summarize(pt, y_all[I["test"]])}
        for s in C.SITES:
            m = idx.site.values[I["test"]] == s
            if m.any():
                r[s] = summarize(pt[m], y_all[I["test"]][m], ci=False)
        r["conformal"] = CP.evaluate(pt, y_all[I["test"]], CP.quantile(CP.scores(pc, y_all[I["cal"]])))
        summary["pooled"]["models"][label] = r
        log(f"    {label}: accuracy {r['all_sites']['accuracy']:.3f}, balanced {r['all_sites']['balanced_accuracy']:.3f}, "
            f"macro AUC {r['all_sites']['macro_auc']:.3f}, coverage {r['conformal']['coverage']:.3f}")
        log(f"  finished in {(time.time() - t0) / 60:.1f} min")
        save()

    FG.summary_figures(summary)
    from .report import write_tables
    write_tables(summary)
    return summary


def load_saved(tag):
    from .models import ARCHS
    xgb = joblib.load(C.MODELS / f"xgb_{tag}.joblib")
    res = ARCHS["resnet"]()
    res.load_state_dict(torch.load(C.MODELS / f"resnet_{tag}.pt", map_location="cpu"))
    res.eval()
    inc = None
    p = C.MODELS / f"inception_{tag}.pt"
    if p.exists():
        inc = ARCHS["inception"]()
        inc.load_state_dict(torch.load(p, map_location="cpu"))
        inc.eval()
    return xgb, res, inc


def all_probs(xgb, res, inc, X_all, sig, ii):
    out = model_probs(xgb, res, X_all, sig, ii)
    if inc is not None:
        out["InceptionTime"] = predict(inc, sig, ii)
    return out


def reevaluate(budgets=(10, 20, 50, 100, 200), repeats=5, log=print):
    idx, sig = D.load_cache()
    y_all = idx.label.values.astype(np.int64)
    X_all = get_features(idx, sig, log)
    keep = idx.ok.values.astype(bool)
    sites = [s for s in C.SITES if (idx.site == s).any()]
    summary = {"sites": {s: {"n": int(((idx.site == s) & keep).sum()),
                             "class_counts": np.bincount(y_all[(idx.site == s).values & keep], minlength=3).tolist()}
                         for s in sites}, "folds": {}, "pooled": None}
    log("Usable ECGs per site: " + ", ".join(f"{s} {summary['sites'][s]['n']}" for s in sites))

    def save():
        with open(C.RESULTS / "results.json", "w") as f:
            json.dump(summary, f, indent=1, default=float)

    for tgt in sites:
        t0 = time.time()
        log(f"\n=== Re-scoring saved models, unseen site: {C.SITES[tgt]['name']} ===")
        I = roles_for(idx, tgt)
        xgb, res, inc = load_saved(f"unseen_{tgt}")
        pi, pu, pc = (all_probs(xgb, res, inc, X_all, sig, I[k]) for k in ["test", "target", "cal"])
        fold = {"train_sites": [s for s in sites if s != tgt], "n_train": int(len(I["train"])),
                "n_target": int(len(I["target"])), "models": {}}
        store = {}
        for name in pi:
            store[(name, "in_domain")] = (pi[name], y_all[I["test"]])
            store[(name, "unseen_site")] = (pu[name], y_all[I["target"]])
            q = CP.quantile(CP.scores(pc[name], y_all[I["cal"]]))
            fold["models"][name] = {
                "in_domain": summarize(pi[name], y_all[I["test"]]),
                "unseen_site": summarize(pu[name], y_all[I["target"]]),
                "conformal_in_domain": CP.evaluate(pi[name], y_all[I["test"]], q),
                "conformal_unseen": CP.evaluate(pu[name], y_all[I["target"]], q),
            }
            r = fold["models"][name]
            log(f"    {name}: same sites {r['in_domain']['accuracy']:.3f} | unseen site {r['unseen_site']['accuracy']:.3f} "
                f"| unseen coverage {r['conformal_unseen']['coverage']:.3f}")
        fold["adaptation"] = adaptation_fold(tgt, res, xgb, X_all, sig, I, y_all, budgets, repeats, log)
        FG.fold_figures(tgt, store, fold)
        summary["folds"][tgt] = fold
        log(f"  finished in {(time.time() - t0) / 60:.1f} min")
        save()

    log("\n=== Re-scoring saved models, same-hospital evaluation ===")
    I = D.pooled_roles(idx)
    xgb, res, inc = load_saved("pooled")
    pt, pc = all_probs(xgb, res, inc, X_all, sig, I["test"]), all_probs(xgb, res, inc, X_all, sig, I["cal"])
    out = {"n_train": int(len(I["train"])), "n_test": int(len(I["test"])), "models": {}}
    for name in pt:
        r = {"all_sites": summarize(pt[name], y_all[I["test"]])}
        for s in C.SITES:
            m = idx.site.values[I["test"]] == s
            if m.any():
                r[s] = summarize(pt[name][m], y_all[I["test"]][m], ci=False)
        r["conformal"] = CP.evaluate(pt[name], y_all[I["test"]], CP.quantile(CP.scores(pc[name], y_all[I["cal"]])))
        out["models"][name] = r
        log(f"    {name}: accuracy {r['all_sites']['accuracy']:.3f}, balanced {r['all_sites']['balanced_accuracy']:.3f}, "
            f"macro AUC {r['all_sites']['macro_auc']:.3f}, coverage {r['conformal']['coverage']:.3f}")
    summary["pooled"] = out
    save()
    FG.summary_figures(summary)
    from .report import write_tables
    write_tables(summary)
    return summary
