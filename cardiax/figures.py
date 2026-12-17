import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve, roc_curve

from . import config as C

INK = "#1f2430"
GRID = "#e3e6ee"
CLASS_COLORS = ["#3b5bdb", "#e8590c", "#2b8a3e"]
METHOD_COLORS = {
    "Source only": "#868e96",
    "AdaBN (no labels)": "#adb5bd",
    "Random labels: recalibrate only": "#74c0fc",
    "Random labels: case-mix correction": "#1c7ed6",
    "Random labels: head refit": "#364fc7",
    "Random labels: AdaBN + head refit": "#5f3dc4",
    "Entropy-selected labels: head refit": "#f59f00",
    "Proposed agent (half conformal-selected labels)": "#f783ac",
    "Proposed agent (random labels)": "#c2255c",
}
MODEL_COLORS = {"Features + XGBoost": "#1c7ed6", "1D ResNet": "#f08c00", "Ensemble (XGBoost + ResNet)": "#c2255c", "InceptionTime": "#2b8a3e"}


def _style(ax):
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color("#9aa1b1")
    ax.tick_params(colors=INK, labelsize=9)


def _save(fig, name):
    path = C.RESULTS / "figures" / name
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path


def fold_figures(tgt, store, fold):
    site = C.SITES[tgt]["name"]
    for kind in ["roc", "pr"]:
        models = sorted({m for m, s in store if s == "unseen_site"})
        fig, axes = plt.subplots(1, len(models), figsize=(4.6 * len(models), 4.2), squeeze=False)
        for ax, m in zip(axes[0], models):
            p, y = store[(m, "unseen_site")]
            for c, name in enumerate(C.CLASSES):
                yb = (y == c).astype(int)
                if yb.min() == yb.max():
                    continue
                if kind == "roc":
                    fpr, tpr, _ = roc_curve(yb, p[:, c])
                    ax.plot(fpr, tpr, color=CLASS_COLORS[c], lw=2, label=f"{name} (AUC {fold['models'][m]['unseen_site']['macro_auc']:.2f} macro)" if c == 0 else name)
                    ax.plot([0, 1], [0, 1], color=GRID, lw=1, ls="--")
                    ax.set_xlabel("False positive rate"); ax.set_ylabel("True positive rate")
                else:
                    pr, rc, _ = precision_recall_curve(yb, p[:, c])
                    ax.plot(rc, pr, color=CLASS_COLORS[c], lw=2, label=f"{name} (AP {fold['models'][m]['unseen_site'][f'auprc_{C.CLASS_SHORT[c]}']:.2f})")
                    ax.set_xlabel("Recall"); ax.set_ylabel("Precision")
            ax.set_title(f"{m}\nunseen site: {site}", fontsize=10, color=INK)
            ax.legend(fontsize=8, frameon=False, loc="lower right" if kind == "roc" else "lower left")
            _style(ax)
        _save(fig, f"{kind}_unseen_{tgt}.png")

    rel = "Ensemble (XGBoost + ResNet)" if ("Ensemble (XGBoost + ResNet)", "unseen_site") in store else "1D ResNet"
    if (rel, "unseen_site") in store:
        p, y = store[(rel, "unseen_site")]
        conf, acc = p.max(1), (p.argmax(1) == y)
        edges = np.linspace(0, 1, 11)
        mids, accs, ns = [], [], []
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = (conf > lo) & (conf <= hi)
            if m.sum() >= 10:
                mids.append(conf[m].mean()); accs.append(acc[m].mean()); ns.append(m.sum())
        fig, ax = plt.subplots(figsize=(4.4, 4.2))
        ax.plot([0, 1], [0, 1], color=GRID, ls="--", lw=1)
        ax.plot(mids, accs, "o-", color=MODEL_COLORS[rel], lw=2, ms=6)
        ax.set_xlabel("Predicted confidence"); ax.set_ylabel("Observed accuracy")
        ax.set_title(f"{rel}: calibration at unseen site\n{site}", fontsize=10, color=INK)
        _style(ax)
        _save(fig, f"reliability_unseen_{tgt}.png")

    for m in fold["models"]:
        cm = np.array(fold["models"][m]["unseen_site"]["confusion"])
        cmn = cm / np.maximum(cm.sum(1, keepdims=True), 1)
        fig, ax = plt.subplots(figsize=(4.2, 3.8))
        ax.imshow(cmn, cmap="Blues", vmin=0, vmax=1)
        for i in range(3):
            for j in range(3):
                ax.text(j, i, f"{cmn[i, j]:.2f}\n({cm[i, j]})", ha="center", va="center", fontsize=8,
                        color="white" if cmn[i, j] > 0.55 else INK)
        ax.set_xticks(range(3), C.CLASS_SHORT); ax.set_yticks(range(3), C.CLASS_SHORT)
        ax.set_xlabel("Predicted"); ax.set_ylabel("True")
        ax.set_title(f"{m}, unseen site: {site}", fontsize=9, color=INK)
        _save(fig, f"confusion_{m.split()[0].lower().replace('+', '')}_unseen_{tgt}.png")


def summary_figures(summary):
    folds = summary["folds"]
    if not folds:
        return
    models = sorted({m for f in folds.values() for m in f["models"]})
    tg = list(folds)
    fig, ax = plt.subplots(figsize=(2.4 + 2.6 * len(tg), 4))
    w = 0.8 / (2 * len(models))
    for i, m in enumerate(models):
        for j, split in enumerate(["in_domain", "unseen_site"]):
            vals = [folds[t]["models"].get(m, {}).get(split, {}).get("balanced_accuracy", np.nan) for t in tg]
            pos = np.arange(len(tg)) + (2 * i + j - len(models) + 0.5) * w
            ax.bar(pos, vals, w * 0.92, color=MODEL_COLORS.get(m, "#888"), alpha=1.0 if j == 0 else 0.45,
                   label=f"{m}, {'same sites' if j == 0 else 'unseen site'}")
    ax.set_xticks(range(len(tg)), [C.SITES[t]["name"].split(" (")[0] for t in tg])
    ax.set_ylabel("Balanced accuracy"); ax.set_ylim(0, 1)
    ax.set_title("Performance drop at an unseen hospital", fontsize=10, color=INK)
    ax.legend(fontsize=7.5, frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, -0.32))
    _style(ax)
    _save(fig, "summary_domain_shift.png")

    for t, f in folds.items():
        if "adaptation" not in f:
            continue
        df = pd.DataFrame(f["adaptation"])
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        for ax, metric, lab in [(axes[0], "accuracy", "Accuracy on held-out target ECGs"),
                                (axes[1], "coverage", "Coverage of prediction sets")]:
            for method, g in df.groupby("method", sort=False):
                g = g.groupby("labels")[metric].agg(["mean", "std"]).reset_index()
                c = METHOD_COLORS.get(method, "#888")
                if len(g) == 1:
                    ax.axhline(g["mean"].iloc[0], color=c, lw=1.5, ls=":", label=method)
                else:
                    ax.plot(g["labels"], g["mean"], "o-", color=c, lw=2 if "Proposed" in method else 1.4, ms=4, label=method)
                    ax.fill_between(g["labels"], g["mean"] - g["std"].fillna(0), g["mean"] + g["std"].fillna(0), color=c, alpha=0.12)
            if metric == "coverage":
                ax.axhline(1 - C.ALPHA, color=INK, lw=1, ls="--")
            ax.set_xscale("log"); ax.set_xlabel("Cardiologist labels requested at the new site")
            ax.set_ylabel(lab); _style(ax)
        axes[0].set_title(f"Unseen site: {C.SITES[t]['name']}", fontsize=10, color=INK, loc="left")
        axes[1].legend(fontsize=7.5, frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5))
        _save(fig, f"adaptation_{t}.png")
