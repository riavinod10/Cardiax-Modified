import json

import numpy as np
import pandas as pd

from . import config as C


def _site(t):
    return C.SITES[t]["name"]


def tables(summary):
    out = {}
    rows = [{"Site": _site(s), "ECGs": v["n"], **{C.CLASSES[i]: v["class_counts"][i] for i in range(3)}}
            for s, v in summary["sites"].items()]
    out["datasets"] = pd.DataFrame(rows)

    rows, cls, conf = [], [], []
    for t, f in summary["folds"].items():
        for m, r in f["models"].items():
            ind, un = r["in_domain"], r["unseen_site"]
            rows.append({"Unseen site": _site(t), "Model": m,
                         "Acc (same sites)": ind["accuracy"], "Acc (unseen)": un["accuracy"],
                         "Acc 95% CI (unseen)": f"{un['accuracy_ci'][0]:.3f}-{un['accuracy_ci'][1]:.3f}",
                         "Bal acc (same)": ind["balanced_accuracy"], "Bal acc (unseen)": un["balanced_accuracy"],
                         "Macro F1 (unseen)": un["macro_f1"], "Macro AUC (unseen)": un["macro_auc"],
                         "ECE (unseen)": un["ece"]})
            for c, n in enumerate(C.CLASS_SHORT):
                cls.append({"Unseen site": _site(t), "Model": m, "Class": C.CLASSES[c],
                            "Sensitivity": un[f"sens_{n}"], "Specificity": un[f"spec_{n}"],
                            "Sens @ 90% spec": un[f"sens@90spec_{n}"], "Sens @ 95% spec": un[f"sens@95spec_{n}"],
                            "AUPRC": un[f"auprc_{n}"]})
            for key, lab in [("conformal_in_domain", "same sites"), ("conformal_unseen", "unseen site")]:
                if key in r:
                    k = r[key]
                    conf.append({"Unseen site": _site(t), "Model": m, "Evaluated on": lab,
                                 "Coverage": k["coverage"], "Avg set size": k["avg_set_size"],
                                 "Singleton rate": k["singleton_rate"], "Singleton accuracy": k["singleton_accuracy"],
                                 **{f"Coverage {n}": k[f"coverage_{n}"] for n in C.CLASS_SHORT}})
    out["loso"] = pd.DataFrame(rows)
    out["class_metrics"] = pd.DataFrame(cls)
    out["conformal"] = pd.DataFrame(conf)

    if summary.get("pooled"):
        rows = []
        for m, r in summary["pooled"]["models"].items():
            a = r["all_sites"]
            row = {"Model": m, "Accuracy": a["accuracy"], "Acc 95% CI": f"{a['accuracy_ci'][0]:.3f}-{a['accuracy_ci'][1]:.3f}",
                   "Balanced acc": a["balanced_accuracy"], "Macro F1": a["macro_f1"], "Macro AUC": a["macro_auc"],
                   "ECE": a["ece"], "Coverage (90% target)": r["conformal"]["coverage"],
                   "Accepted automatically": r["conformal"]["singleton_rate"],
                   "Accuracy when accepted": r["conformal"]["singleton_accuracy"]}
            for s_ in C.SITES:
                if s_ in r:
                    row[f"Acc {C.SITES[s_]['name'].split(' (')[0]}"] = r[s_]["accuracy"]
            rows.append(row)
        out["pooled"] = pd.DataFrame(rows)

    ad = []
    for t, f in summary["folds"].items():
        if "adaptation" not in f:
            continue
        df = pd.DataFrame(f["adaptation"])
        g = df.groupby(["method", "labels"], sort=False).agg(
            acc=("accuracy", "mean"), acc_sd=("accuracy", "std"), bal=("balanced_accuracy", "mean"),
            f1=("macro_f1", "mean"), cov=("coverage", "mean"), cov_sd=("coverage", "std"),
            size=("avg_set_size", "mean"), single=("singleton_rate", "mean"),
            single_acc=("singleton_accuracy", "mean")).reset_index()
        g.insert(0, "Unseen site", _site(t))
        ad.append(g)
    if ad:
        out["adaptation"] = pd.concat(ad, ignore_index=True)
    return out


def write_tables(summary):
    d = C.RESULTS / "tables"
    d.mkdir(parents=True, exist_ok=True)
    for name, df in tables(summary).items():
        df.to_csv(d / f"{name}.csv", index=False)
        try:
            text = df.to_markdown(index=False, floatfmt=".3f")
        except ImportError:
            text = df.round(3).to_string(index=False)
        with open(d / f"{name}.md", "w") as f:
            f.write(text)


def print_report(path=None):
    path = path or C.RESULTS / "results.json"
    summary = json.load(open(path))
    t = tables(summary)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 30)
    print("\nDATASETS (usable ECGs per class)")
    print(t["datasets"].to_string(index=False))
    if "pooled" in t:
        print("\nSAME-HOSPITAL: trained on all three sites, tested on held-out patients")
        print(t["pooled"].round(3).to_string(index=False))
    print("\nLEAVE-ONE-SITE-OUT: train on the other sites, test on the unseen one")
    print(t["loso"].round(3).to_string(index=False))
    print("\nPER-CLASS RESULTS AT THE UNSEEN SITE")
    print(t["class_metrics"].round(3).to_string(index=False))
    if len(t["conformal"]):
        print(f"\nCONFORMAL PREDICTION SETS (target coverage {1 - C.ALPHA:.0%})")
        print(t["conformal"].round(3).to_string(index=False))
    if "adaptation" in t:
        a = t["adaptation"]
        top = int(a.labels.max())
        print("\nADAPTATION AT THE UNSEEN SITE (held-out half of the site's ECGs)")
        for k in sorted({0, 20, 50, top}):
            sub = a[a.labels.isin([0, k])] if k else a[a.labels == 0]
            sub = sub[(sub.labels == k) | (sub.method.str.contains("no labels|Source only", regex=True))]
            print(f"\n  with {k} labels")
            print(sub[["Unseen site", "method", "labels", "acc", "bal", "f1", "cov", "size", "single"]].round(3).to_string(index=False))
    print(f"\nFigures: {C.RESULTS / 'figures'}")
    print(f"Tables:  {C.RESULTS / 'tables'}")
