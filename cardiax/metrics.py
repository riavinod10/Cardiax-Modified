import numpy as np
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, f1_score, roc_auc_score,
                             roc_curve, average_precision_score, confusion_matrix)

from . import config as C


def ece(probs, y, bins=15):
    conf = probs.max(1)
    acc = (probs.argmax(1) == y).astype(float)
    edges = np.linspace(0, 1, bins + 1)
    e = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            e += m.mean() * abs(acc[m].mean() - conf[m].mean())
    return float(e)


def sens_at_spec(y_bin, score, spec=0.9):
    if y_bin.min() == y_bin.max():
        return float("nan")
    fpr, tpr, _ = roc_curve(y_bin, score)
    ok = fpr <= 1 - spec
    return float(tpr[ok].max()) if ok.any() else 0.0


def bootstrap_ci(y, pred, fn, n=300, seed=C.SEED):
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        vals.append(fn(y[i], pred[i]))
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def summarize(probs, y, ci=True):
    pred = probs.argmax(1)
    out = {
        "n": int(len(y)),
        "accuracy": float(accuracy_score(y, pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
        "macro_f1": float(f1_score(y, pred, average="macro")),
        "ece": ece(probs, y),
        "brier": float(np.mean(np.sum((probs - np.eye(probs.shape[1])[y]) ** 2, 1))),
    }
    try:
        out["macro_auc"] = float(roc_auc_score(y, probs, multi_class="ovr", average="macro"))
    except ValueError:
        out["macro_auc"] = float("nan")
    cm = confusion_matrix(y, pred, labels=range(len(C.CLASSES)))
    for c, name in enumerate(C.CLASS_SHORT):
        tp = cm[c, c]
        fn = cm[c].sum() - tp
        fp = cm[:, c].sum() - tp
        tn = cm.sum() - tp - fn - fp
        yb = (y == c).astype(int)
        out[f"sens_{name}"] = float(tp / max(tp + fn, 1))
        out[f"spec_{name}"] = float(tn / max(tn + fp, 1))
        out[f"sens@90spec_{name}"] = sens_at_spec(yb, probs[:, c], 0.90)
        out[f"sens@95spec_{name}"] = sens_at_spec(yb, probs[:, c], 0.95)
        out[f"auprc_{name}"] = float(average_precision_score(yb, probs[:, c])) if yb.any() else float("nan")
    out["confusion"] = cm.tolist()
    if ci:
        out["accuracy_ci"] = bootstrap_ci(y, pred, accuracy_score)
        out["balanced_accuracy_ci"] = bootstrap_ci(y, pred, balanced_accuracy_score)
    return out
