import numpy as np
import torch
import torch.nn.functional as F
from sklearn.model_selection import KFold

from . import config as C
from . import conformal as CP

STRATEGIES = ["keep", "bias", "head_1", "head_10"]
EMBEDDINGS = ["raw", "adabn"]


def softmax(z):
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def entropy(p):
    return -(p * np.log(np.clip(p, 1e-12, 1))).sum(1)


def fit_bias(Z, y, reg=1.0, steps=200):
    Zt = torch.tensor(Z, dtype=torch.float32)
    yt = torch.tensor(np.asarray(y, np.int64))
    a = torch.zeros(Z.shape[1], requires_grad=True)
    opt = torch.optim.LBFGS([a], lr=0.5, max_iter=steps, line_search_fn="strong_wolfe")

    def closure():
        opt.zero_grad()
        loss = F.cross_entropy(Zt + a, yt) + reg * a.pow(2).sum() / len(y)
        loss.backward()
        return loss

    opt.step(closure)
    return a.detach().numpy()


def fit_head(E, y, W0, b0, lam=1.0, steps=100):
    X = torch.tensor(E, dtype=torch.float32)
    yt = torch.tensor(np.asarray(y, np.int64))
    W0t = torch.tensor(W0, dtype=torch.float32)
    W = W0t.clone().requires_grad_(True)
    b = torch.tensor(b0, dtype=torch.float32).requires_grad_(True)
    opt = torch.optim.LBFGS([W, b], lr=0.5, max_iter=steps, line_search_fn="strong_wolfe")

    def closure():
        opt.zero_grad()
        loss = F.cross_entropy(X @ W.T + b, yt) + lam * (W - W0t).pow(2).sum() / len(y)
        loss.backward()
        return loss

    opt.step(closure)
    return W.detach().numpy(), b.detach().numpy()


class Predictor:
    def __init__(self, W, b, emb, strategy="keep", bias=None):
        self.W, self.b, self.emb, self.strategy = W, b, emb, strategy
        self.bias = np.zeros(len(b)) if bias is None else bias

    def probs(self, E):
        return softmax(E @ self.W.T + self.b + self.bias)

    def describe(self):
        names = {"keep": "no change", "bias": "case-mix correction", "head_1": "head refit (light)",
                 "head_10": "head refit (strong prior)"}
        return f"{'batch-norm adapted' if self.emb == 'adabn' else 'original'} features, {names[self.strategy]}"


def fit_strategy(strategy, emb, E, y, W0, b0):
    if strategy == "keep" or len(y) == 0:
        return Predictor(W0, b0, emb, "keep")
    if strategy == "bias":
        return Predictor(W0, b0, emb, "bias", fit_bias(E @ W0.T + b0, y))
    lam = float(strategy.split("_")[1])
    W, b = fit_head(E, y, W0, b0, lam)
    return Predictor(W, b, emb, strategy)


class SiteAgent:
    def __init__(self, W, b, src_probs_cal, y_src_cal, alpha=C.ALPHA):
        self.W0, self.b0, self.alpha = W, b, alpha
        self.q_src = CP.quantile(CP.scores(src_probs_cal, y_src_cal), alpha)
        self.ref = self._stats(src_probs_cal, self.q_src)
        self.model = Predictor(W, b, "raw")
        self.qhat = self.q_src
        self.choice_log = {}
        self.log = []

    @staticmethod
    def _stats(probs, q):
        m = CP.sets(probs, q)
        return {"mean_confidence": float(probs.max(1).mean()), "singleton_rate": float((m.sum(1) == 1).mean()),
                "mean_entropy": float(entropy(probs).mean())}

    def monitor(self, E_window):
        cur = self._stats(self.model.probs(E_window), self.qhat)
        drop_single = self.ref["singleton_rate"] - cur["singleton_rate"]
        drop_conf = self.ref["mean_confidence"] - cur["mean_confidence"]
        drift = abs(drop_single) > 0.10 or abs(drop_conf) > 0.05
        rep = {"reference": self.ref, "current": cur, "singleton_drop": float(drop_single),
               "confidence_drop": float(drop_conf), "drift": bool(drift)}
        self.log.append(("monitor", "drift detected" if drift else "no drift", rep))
        return rep

    def triage(self, probs):
        m = CP.sets(probs, self.qhat)
        size = m.sum(1)
        return np.where(size == 1, "accept", np.where(size == 2, "review", "defer")), m

    def select(self, E_pool, k, strategy, rng, exclude=()):
        avail = np.setdiff1d(np.arange(len(E_pool)), np.array(sorted(exclude), int))
        k = min(k, len(avail))
        if k <= 0:
            return np.array([], int)
        if strategy == "random":
            return rng.choice(avail, k, replace=False)
        p = self.model.probs(E_pool[avail])
        if strategy == "entropy":
            return avail[np.argsort(-entropy(p))[:k]]
        m = CP.sets(p, self.qhat)
        srt = np.sort(p, 1)
        margin = srt[:, -1] - srt[:, -2]
        groups = {}
        for i in np.argsort(margin):
            key = tuple(np.where(m[i])[0]) if m[i].sum() > 1 else tuple(np.argsort(-p[i])[:2])
            groups.setdefault(key, []).append(i)
        order, keys = [], sorted(groups, key=lambda g: -len(groups[g]))
        while len(order) < k and any(groups[g] for g in keys):
            for g in keys:
                if groups[g] and len(order) < k:
                    order.append(groups[g].pop(0))
        return avail[np.array(order, int)]

    def adapt(self, E_by_emb, y, random_mask=None, strategies=STRATEGIES, embeddings=EMBEDDINGS, folds=5, seed=C.SEED):
        y = np.asarray(y, np.int64)
        n = len(y)
        random_mask = np.ones(n, bool) if random_mask is None else np.asarray(random_mask, bool)
        if n < 4:
            self.model = Predictor(self.W0, self.b0, "raw")
            self.qhat = self.q_src
            return self.model
        kf = KFold(min(folds, n), shuffle=True, random_state=seed)
        cv, oof = {}, {}
        for emb in embeddings:
            if emb not in E_by_emb:
                continue
            E = E_by_emb[emb]
            for s in strategies:
                o = np.zeros((n, len(self.b0)))
                for tr, va in kf.split(E):
                    o[va] = fit_strategy(s, emb, E[tr], y[tr], self.W0, self.b0).probs(E[va])
                rm = random_mask
                cv[(emb, s)] = float(-np.mean(np.log(np.clip(o[rm, y[rm]] if rm.any() else o[np.arange(n), y], 1e-9, 1))))
                oof[(emb, s)] = o
        best = min(cv, key=cv.get)
        self.choice_log = {f"{e}+{s}": v for (e, s), v in cv.items()}
        self.model = fit_strategy(best[1], best[0], E_by_emb[best[0]], y, self.W0, self.b0)
        rm = random_mask
        o = oof[best]
        need = int(np.ceil(1 / self.alpha - 1))
        if rm.sum() >= need:
            q_t = CP.quantile(1.0 - o[np.where(rm)[0], y[rm]], self.alpha)
            self.qhat = q_t
        else:
            self.qhat = self.q_src
        self.log.append(("adapt", f"chose {self.model.describe()} from {n} labels; threshold {self.qhat:.3f}", {}))
        return self.model

    def probs(self, E_by_emb):
        return self.model.probs(E_by_emb[self.model.emb])


def run_adaptation(W, b, sets, y_src_cal, y_pool, y_test, budgets=(10, 20, 50, 100, 200), repeats=5,
                   alpha=C.ALPHA, seed=C.SEED):
    from .metrics import summarize
    res = []
    n_pool = len(y_pool)
    src_raw = softmax(sets["raw"]["cal"] @ W.T + b)
    src_ad = softmax(sets["adabn"]["cal"] @ W.T + b)
    test = {e: sets[e]["test"] for e in sets}
    pool = {e: sets[e]["pool"] for e in sets}

    def record(method, k, rep, p, q, choice=""):
        r = summarize(p, y_test, ci=False)
        r.update(CP.evaluate(p, y_test, q))
        r.update({"method": method, "labels": k, "repeat": rep, "choice": choice})
        res.append(r)

    p = softmax(test["raw"] @ W.T + b)
    record("Source only", 0, 0, p, CP.quantile(CP.scores(src_raw, y_src_cal), alpha))
    p = softmax(test["adabn"] @ W.T + b)
    record("AdaBN (no labels)", 0, 0, p, CP.quantile(CP.scores(src_ad, y_src_cal), alpha))

    for k in [k for k in budgets if k <= n_pool // 2]:
        for rep in range(repeats):
            rng = np.random.default_rng(seed + 1000 * k + rep)
            rnd = rng.choice(n_pool, k, replace=False)
            y_r = y_pool[rnd]
            need = int(np.ceil(1 / alpha - 1))

            q_src = CP.quantile(CP.scores(src_raw, y_src_cal), alpha)
            p0 = softmax(pool["raw"][rnd] @ W.T + b)
            q = CP.quantile(1 - p0[np.arange(k), y_r], alpha) if k >= need else q_src
            record("Random labels: recalibrate only", k, rep, softmax(test["raw"] @ W.T + b), q)

            for name, emb, strat in [("Random labels: case-mix correction", "raw", "bias"),
                                     ("Random labels: head refit", "raw", "head_10"),
                                     ("Random labels: AdaBN + head refit", "adabn", "head_10")]:
                ag = SiteAgent(W, b, src_raw, y_src_cal, alpha)
                ag.adapt({emb: pool[emb][rnd]}, y_r, strategies=[strat], embeddings=[emb], seed=seed + rep)
                record(name, k, rep, ag.probs(test), ag.qhat, ag.model.describe())

            ag = SiteAgent(W, b, src_raw, y_src_cal, alpha)
            ent = ag.select(pool["raw"], k, "entropy", rng)
            ag.adapt({"raw": pool["raw"][ent]}, y_pool[ent], random_mask=np.zeros(k, bool),
                     strategies=["head_10"], embeddings=["raw"], seed=seed + rep)
            ag.qhat = q_src
            record("Entropy-selected labels: head refit", k, rep, ag.probs(test), ag.qhat, ag.model.describe())

            ag = SiteAgent(W, b, src_raw, y_src_cal, alpha)
            ag.adapt({e: pool[e][rnd] for e in pool}, y_r, seed=seed + rep)
            record("Proposed agent (random labels)", k, rep, ag.probs(test), ag.qhat, ag.model.describe())

            ag = SiteAgent(W, b, src_raw, y_src_cal, alpha)
            half = rnd[: k // 2]
            ag.adapt({e: pool[e][half] for e in pool}, y_pool[half], seed=seed + rep)
            inf = ag.select(pool[ag.model.emb], k - len(half), "conformal", rng, exclude=set(half.tolist()))
            lab = np.concatenate([half, inf])
            mask = np.r_[np.ones(len(half), bool), np.zeros(len(inf), bool)]
            ag2 = SiteAgent(W, b, src_raw, y_src_cal, alpha)
            ag2.adapt({e: pool[e][lab] for e in pool}, y_pool[lab], random_mask=mask, seed=seed + rep)
            record("Proposed agent (half conformal-selected labels)", k, rep, ag2.probs(test), ag2.qhat, ag2.model.describe())
    return res
