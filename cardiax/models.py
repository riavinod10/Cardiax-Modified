import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from . import config as C


class ResBlock(nn.Module):
    def __init__(self, cin, cout, stride, k=9, drop=0.1):
        super().__init__()
        self.c1 = nn.Conv1d(cin, cout, k, stride, k // 2, bias=False)
        self.b1 = nn.BatchNorm1d(cout)
        self.c2 = nn.Conv1d(cout, cout, k, 1, k // 2, bias=False)
        self.b2 = nn.BatchNorm1d(cout)
        self.drop = nn.Dropout(drop)
        self.skip = None
        if stride != 1 or cin != cout:
            self.skip = nn.Sequential(nn.Conv1d(cin, cout, 1, stride, bias=False), nn.BatchNorm1d(cout))

    def forward(self, x):
        h = self.drop(F.relu(self.b1(self.c1(x))))
        h = self.b2(self.c2(h))
        return F.relu(h + (x if self.skip is None else self.skip(x)))


class ECGResNet(nn.Module):
    def __init__(self, n_leads=12, n_classes=3, widths=(32, 64, 96, 128)):
        super().__init__()
        self.stem = nn.Sequential(nn.Conv1d(n_leads, widths[0], 15, 2, 7, bias=False),
                                  nn.BatchNorm1d(widths[0]), nn.ReLU())
        blocks, cin = [], widths[0]
        for w in widths:
            blocks += [ResBlock(cin, w, 2), ResBlock(w, w, 1)]
            cin = w
        self.blocks = nn.Sequential(*blocks)
        self.emb_dim = 2 * cin
        self.drop = nn.Dropout(0.3)
        self.head = nn.Linear(self.emb_dim, n_classes)

    def embed(self, x):
        h = self.blocks(self.stem(x))
        return torch.cat([h.mean(-1), h.amax(-1)], 1)

    def forward(self, x):
        return self.head(self.drop(self.embed(x)))


class InceptionModule(nn.Module):
    def __init__(self, cin, nf=32, kernels=(39, 19, 9), bottleneck=32):
        super().__init__()
        self.bottleneck = nn.Conv1d(cin, bottleneck, 1, bias=False) if cin > 1 else nn.Identity()
        bc = bottleneck if cin > 1 else cin
        self.convs = nn.ModuleList([nn.Conv1d(bc, nf, k, padding=k // 2, bias=False) for k in kernels])
        self.pool = nn.Sequential(nn.MaxPool1d(3, 1, 1), nn.Conv1d(cin, nf, 1, bias=False))
        self.bn = nn.BatchNorm1d(nf * (len(kernels) + 1))

    def forward(self, x):
        b = self.bottleneck(x)
        return F.relu(self.bn(torch.cat([c(b) for c in self.convs] + [self.pool(x)], 1)))


class InceptionTime(nn.Module):
    def __init__(self, n_leads=12, n_classes=3, nf=32, depth=6):
        super().__init__()
        self.pre = nn.Sequential(nn.Conv1d(n_leads, n_leads, 3, 2, 1, groups=n_leads, bias=False))
        mods, shortcuts, cin, res_in = [], [], n_leads, n_leads
        out = nf * 4
        for d in range(depth):
            mods.append(InceptionModule(cin, nf))
            cin = out
            if d % 3 == 2:
                shortcuts.append(nn.Sequential(nn.Conv1d(res_in, out, 1, bias=False), nn.BatchNorm1d(out)))
                res_in = out
        self.mods = nn.ModuleList(mods)
        self.shortcuts = nn.ModuleList(shortcuts)
        self.emb_dim = 2 * out
        self.drop = nn.Dropout(0.3)
        self.head = nn.Linear(self.emb_dim, n_classes)

    def embed(self, x):
        x = self.pre(x)
        res = x
        for d, m in enumerate(self.mods):
            x = m(x)
            if d % 3 == 2:
                x = F.relu(x + self.shortcuts[d // 3](res))
                res = x
        return torch.cat([x.mean(-1), x.amax(-1)], 1)

    def forward(self, x):
        return self.head(self.drop(self.embed(x)))


ARCHS = {"resnet": ECGResNet, "inception": InceptionTime}


def augment(x, lead_drop=0.1):
    b, l, n = x.shape
    x = x * (0.8 + 0.4 * torch.rand(b, 1, 1)) * (0.9 + 0.2 * torch.rand(b, l, 1))
    x = x + (0.01 + 0.03 * torch.rand(b, 1, 1)) * torch.randn_like(x)
    t = torch.linspace(0, 1, n)
    x = x + 0.1 * torch.rand(b, 1, 1) * torch.sin(2 * np.pi * (1 + 4 * torch.rand(b, 1, 1)) * t + 6.28 * torch.rand(b, 1, 1))
    x = x * (torch.rand(b, l, 1) > lead_drop).float()
    return torch.roll(x, np.random.randint(0, n), -1)


def balanced_draw(groups, n, rng):
    g = np.asarray(groups)
    uniq, inv, counts = np.unique(g, return_inverse=True, return_counts=True)
    p = 1.0 / counts[inv]
    return rng.choice(len(g), n, replace=True, p=p / p.sum())


def batches(sig, idx, bs, shuffle=False):
    idx = np.array(idx)
    if shuffle:
        idx = np.random.permutation(idx)
    for s in range(0, len(idx), bs):
        b = np.sort(idx[s:s + bs])
        yield b, torch.from_numpy(np.asarray(sig[b], np.float32))


def train_model(sig, y, tr_idx, va_idx, epochs=20, bs=128, lr=2e-3, threads=None, groups=None,
                samples_per_epoch=20000, arch="resnet", log=print):
    from sklearn.metrics import balanced_accuracy_score
    if threads:
        torch.set_num_threads(threads)
    torch.manual_seed(C.SEED)
    rng = np.random.default_rng(C.SEED)
    np.random.seed(C.SEED)
    tr_idx = np.asarray(tr_idx)
    groups = y[tr_idx] if groups is None else np.asarray(groups)
    per_epoch = min(samples_per_epoch, max(len(tr_idx), bs)) if samples_per_epoch else len(tr_idx)
    model = ARCHS[arch]()
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-3)
    steps = epochs * int(np.ceil(per_epoch / bs))
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=max(steps, 1))
    best, best_state, yt = -1, None, torch.from_numpy(np.asarray(y, dtype=np.int64))
    for ep in range(epochs):
        model.train()
        t0, tot, n = time.time(), 0.0, 0
        draw = tr_idx[balanced_draw(groups, per_epoch, rng)]
        for s in range(0, len(draw), bs):
            b = np.sort(draw[s:s + bs])
            xb = torch.from_numpy(np.asarray(sig[b], np.float32))
            loss = F.cross_entropy(model(augment(xb)), yt[b], label_smoothing=0.05)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot += loss.item() * len(b)
            n += len(b)
        p = predict(model, sig, va_idx, bs=256)
        score = balanced_accuracy_score(y[va_idx], p.argmax(1))
        log(f"    epoch {ep + 1}/{epochs}  loss {tot / max(n, 1):.3f}  val balanced acc {score:.3f}  ({time.time() - t0:.0f}s)")
        if score > best:
            best, best_state = score, {k: v.detach().clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_state)
    model.eval()
    return model


@torch.no_grad()
def predict(model, sig, idx, bs=256):
    model.eval()
    out = [F.softmax(model(xb), 1).numpy() for _, xb in batches(sig, idx, bs)]
    return np.concatenate(out) if out else np.zeros((0, len(C.CLASSES)))


@torch.no_grad()
def embed(model, sig, idx, bs=256):
    model.eval()
    out = [model.embed(xb).numpy() for _, xb in batches(sig, idx, bs)]
    return np.concatenate(out) if out else np.zeros((0, model.emb_dim))


@torch.no_grad()
def adabn(model, sig, idx, bs=256, max_batches=60):
    import copy
    m = copy.deepcopy(model)
    for mod in m.modules():
        if isinstance(mod, nn.BatchNorm1d):
            mod.reset_running_stats()
            mod.momentum = None
    m.train()
    for mod in m.modules():
        if isinstance(mod, nn.Dropout):
            mod.eval()
    for i, (_, xb) in enumerate(batches(sig, idx, bs, shuffle=True)):
        m(xb)
        if i + 1 >= max_batches:
            break
    m.eval()
    return m


def head_probs(W, b, E):
    z = E @ W.T + b
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def finetune_head(W0, b0, E_lab, y_lab, E_pseudo=None, y_pseudo=None, pseudo_weight=0.3,
                  steps=200, lr=0.01, l2=1.0):
    W = torch.tensor(W0, dtype=torch.float32, requires_grad=True)
    b = torch.tensor(b0, dtype=torch.float32, requires_grad=True)
    W0t, b0t = torch.tensor(W0, dtype=torch.float32), torch.tensor(b0, dtype=torch.float32)
    Xs, ys, ws = [], [], []
    if E_lab is not None and len(E_lab):
        Xs.append(E_lab); ys.append(y_lab); ws.append(np.ones(len(y_lab)))
    if E_pseudo is not None and len(E_pseudo):
        Xs.append(E_pseudo); ys.append(y_pseudo); ws.append(np.full(len(y_pseudo), pseudo_weight * max(1, len(E_lab) if E_lab is not None else 1) / len(y_pseudo)))
    if not Xs:
        return W0, b0
    X = torch.tensor(np.concatenate(Xs), dtype=torch.float32)
    Y = torch.tensor(np.concatenate(ys), dtype=torch.long)
    Wt = torch.tensor(np.concatenate(ws), dtype=torch.float32)
    opt = torch.optim.Adam([W, b], lr=lr)
    for _ in range(steps):
        loss = (F.cross_entropy(X @ W.T + b, Y, reduction="none") * Wt).sum() / Wt.sum()
        loss = loss + l2 * 1e-3 * ((W - W0t) ** 2).sum() + l2 * 1e-3 * ((b - b0t) ** 2).sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return W.detach().numpy(), b.detach().numpy()
