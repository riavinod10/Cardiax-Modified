import numpy as np

from . import config as C


def scores(probs, y):
    return 1.0 - probs[np.arange(len(y)), y]


def quantile(s, alpha=C.ALPHA):
    n = len(s)
    if n == 0:
        return 1.0
    k = int(np.ceil((n + 1) * (1 - alpha)))
    if k > n:
        return 1.0
    return float(np.sort(s)[k - 1])


def sets(probs, qhat):
    m = probs >= 1.0 - qhat - 1e-12
    empty = ~m.any(1)
    m[empty, probs[empty].argmax(1)] = True
    return m


def evaluate(probs, y, qhat):
    m = sets(probs, qhat)
    size = m.sum(1)
    single = size == 1
    pred = probs.argmax(1)
    out = {
        "coverage": float(m[np.arange(len(y)), y].mean()),
        "avg_set_size": float(size.mean()),
        "singleton_rate": float(single.mean()),
        "singleton_accuracy": float((pred[single] == y[single]).mean()) if single.any() else float("nan"),
        "qhat": float(qhat),
    }
    for c, name in enumerate(C.CLASS_SHORT):
        mask = y == c
        out[f"coverage_{name}"] = float(m[mask, c].mean()) if mask.any() else float("nan")
    return out
