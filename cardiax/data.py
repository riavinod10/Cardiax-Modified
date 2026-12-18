import ast
import glob
import os
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.signal import butter, resample_poly, sosfiltfilt

from . import config as C

_SOS = butter(2, [0.5, 40.0], btype="band", fs=C.FS, output="sos")


def read_header(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = [l.strip() for l in f if l.strip()]
    first = lines[0].split()
    n_sig, fs = int(first[1]), float(first[2].split("/")[0])
    n_samp = int(first[3]) if len(first) > 3 else 0
    gains, names = [], []
    for s in lines[1:1 + n_sig]:
        parts = s.split()
        g = parts[2].split("(")[0].split("/")[0] if len(parts) > 2 else ""
        try:
            gains.append(float(g) or 200.0)
        except ValueError:
            gains.append(200.0)
        names.append(parts[-1] if len(parts) > 8 else "")
    meta = {}
    for l in lines:
        if l.startswith("#") and ":" in l:
            k, v = l[1:].split(":", 1)
            meta[k.strip().lower()] = v.strip()
    return {"n_sig": n_sig, "fs": fs, "n_samp": n_samp, "gains": np.array(gains), "names": names, "meta": meta}


def read_record(base, site=None):
    h = read_header(base + ".hea")
    if os.path.exists(base + ".mat"):
        raw = loadmat(base + ".mat")["val"].astype(np.float32)
    else:
        raw = np.fromfile(base + ".dat", dtype="<i2").reshape(-1, h["n_sig"]).T.astype(np.float32)
    gains = h["gains"][:, None]
    if site == "georgia":
        gains = np.full_like(gains, 1000.0)
    x = raw / gains
    if site is None and np.nanpercentile(np.abs(x), 99) < 0.05 and np.nanpercentile(np.abs(raw), 99) > 50:
        x = raw / 1000.0
    return x, h["fs"], h


def order_leads(x, names):
    if not names or len(names) != x.shape[0]:
        return x
    lookup = {n.upper(): i for i, n in enumerate(names)}
    idx = [lookup.get(l.upper()) for l in C.LEADS]
    if any(i is None for i in idx):
        return x
    return x[idx]


def preprocess(x, fs):
    x = np.nan_to_num(np.asarray(x, dtype=np.float64))
    if x.shape[0] < 12:
        x = np.vstack([x, np.zeros((12 - x.shape[0], x.shape[1]))])
    x = x[:12]
    if abs(fs - C.FS) > 1e-6:
        fr = Fraction(C.FS / fs).limit_denominator(1000)
        x = resample_poly(x, fr.numerator, fr.denominator, axis=1)
    if x.shape[1] >= 3 * 13:
        x = sosfiltfilt(_SOS, x, axis=1)
    n = C.N_SAMPLES
    if x.shape[1] >= n:
        x = x[:, :n]
    else:
        x = np.pad(x, ((0, 0), (0, n - x.shape[1])))
    return np.clip(x, -5, 5).astype(np.float32)


def label_from_sets(is_norm, is_rhy, is_str):
    if is_rhy and is_str:
        return -1, "mixed"
    if is_str:
        return 2, "ok"
    if is_rhy:
        return 1, "ok"
    if is_norm:
        return 0, "ok"
    return -1, "unmapped"


def snomed_label(codes):
    codes = set(codes)
    return label_from_sets(bool(codes & C.SNOMED_NORMAL), bool(codes & C.SNOMED_RHYTHM), bool(codes & C.SNOMED_STRUCTURAL))


def _num(v):
    try:
        f = float(v)
        return f if np.isfinite(f) else np.nan
    except (TypeError, ValueError):
        return np.nan


def _sex(v):
    v = str(v).strip().lower()
    if v in ("male", "m", "0"):
        return 0
    if v in ("female", "f", "1"):
        return 1
    return np.nan


def index_ptbxl(root):
    db = pd.read_csv(os.path.join(root, "ptbxl_database.csv"))
    st = pd.read_csv(os.path.join(root, "scp_statements.csv"), index_col=0)
    dclass = st["diagnostic_class"].to_dict()
    rows = []
    for r in db.itertuples():
        codes = list(ast.literal_eval(r.scp_codes).keys())
        classes = {dclass.get(c) for c in codes if isinstance(dclass.get(c), str)}
        is_str = bool(classes & C.PTBXL_STRUCTURAL_CLASSES)
        is_rhy = bool(classes & C.PTBXL_RHYTHM_CLASSES) or bool(set(codes) & C.PTBXL_RHYTHM)
        is_norm = bool(classes & C.PTBXL_NORMAL_CLASSES)
        y, why = label_from_sets(is_norm, is_rhy, is_str)
        rows.append({
            "site": "ptbxl", "record": os.path.join(root, r.filename_hr.replace("/", os.sep)),
            "patient": f"ptbxl_{int(r.patient_id)}", "age": _num(r.age) if _num(r.age) < 120 else np.nan,
            "sex": 0 if r.sex == 0 else 1, "codes": " ".join(codes), "label": y, "label_note": why,
        })
    return pd.DataFrame(rows)


def index_snomed(site, root):
    rows = []
    for hea in sorted(glob.glob(os.path.join(root, "**", "*.hea"), recursive=True)):
        try:
            h = read_header(hea)
        except Exception:
            continue
        codes = [c.strip() for c in h["meta"].get("dx", "").split(",") if c.strip()]
        y, why = snomed_label(codes)
        base = hea[:-4]
        rows.append({
            "site": site, "record": base, "patient": f"{site}_{os.path.basename(base)}",
            "age": _num(h["meta"].get("age")), "sex": _sex(h["meta"].get("sex")),
            "codes": " ".join(codes), "label": y, "label_note": why,
        })
    return pd.DataFrame(rows)


def build_index(sites=None):
    sites = sites or list(C.SITES)
    parts = []
    for s in sites:
        root = str(C.SITES[s]["path"])
        if not os.path.isdir(root):
            print(f"  {s}: folder not found at {root}, skipping")
            continue
        df = index_ptbxl(root) if s == "ptbxl" else index_snomed(s, root)
        print(f"  {s}: {len(df)} records, {int((df.label >= 0).sum())} usable "
              f"({int((df.label_note == 'mixed').sum())} mixed, {int((df.label_note == 'unmapped').sum())} unmapped)")
        parts.append(df)
    return pd.concat(parts, ignore_index=True)


def _load_one(args):
    base, site = args
    try:
        x, fs, h = read_record(base, site)
        x = order_leads(x, h["names"])
        return preprocess(x, fs), True
    except Exception:
        return np.zeros((12, C.N_SAMPLES), np.float32), False


def build_cache(workers=None, sites=None, limit=None):
    C.CACHE.mkdir(parents=True, exist_ok=True)
    print("Indexing records...")
    idx = build_index(sites)
    idx = idx[idx.label >= 0].reset_index(drop=True)
    if limit:
        parts = [g.sample(min(len(g), limit), random_state=C.SEED) for _, g in idx.groupby("site", sort=False)]
        idx = pd.concat(parts).sort_index().reset_index(drop=True)
    n = len(idx)
    print(f"Caching {n} usable records at {C.FS} Hz to {C.CACHE} ...")
    sig = np.lib.format.open_memmap(C.CACHE / "signals.npy", mode="w+", dtype=np.float16, shape=(n, 12, C.N_SAMPLES))
    ok = np.zeros(n, bool)
    jobs = list(zip(idx.record, idx.site))
    workers = workers or max(1, (os.cpu_count() or 2) - 1)
    with ProcessPoolExecutor(workers) as ex:
        for i, (x, good) in enumerate(ex.map(_load_one, jobs, chunksize=64)):
            sig[i] = x.astype(np.float16)
            ok[i] = good and float(np.abs(x).max()) > 0.01
            if (i + 1) % 2000 == 0 or i + 1 == n:
                print(f"  {i + 1}/{n}", flush=True)
    sig.flush()
    idx["ok"] = ok
    idx.to_csv(C.CACHE / "index.csv", index=False)
    print(f"Done. {int(ok.sum())} good records, {int((~ok).sum())} unreadable or flat.")
    return idx


def ptbxl_label(codes, dclass):
    classes = {dclass.get(c) for c in codes if isinstance(dclass.get(c), str)}
    is_str = bool(classes & C.PTBXL_STRUCTURAL_CLASSES)
    is_rhy = bool(classes & C.PTBXL_RHYTHM_CLASSES) or bool(set(codes) & C.PTBXL_RHYTHM)
    is_norm = bool(classes & C.PTBXL_NORMAL_CLASSES)
    return label_from_sets(is_norm, is_rhy, is_str)


def relabel(log=print):
    path = C.CACHE / "index.csv"
    idx = pd.read_csv(path)
    if "ok_split" not in idx:
        idx["ok_split"] = idx.ok.astype(bool)
        idx["label_original"] = idx.label
    st = pd.read_csv(os.path.join(str(C.SITES["ptbxl"]["path"]), "scp_statements.csv"), index_col=0)
    dclass = st["diagnostic_class"].to_dict()
    labels, notes = [], []
    for site, codes in zip(idx.site, idx.codes.fillna("")):
        cs = codes.split()
        y, why = ptbxl_label(cs, dclass) if site == "ptbxl" else snomed_label(cs)
        labels.append(y)
        notes.append(why)
    idx["label"] = labels
    idx["label_note"] = notes
    idx["ok"] = idx.ok_split.astype(bool) & (idx.label >= 0)
    idx.to_csv(path, index=False)
    changed = idx.ok_split & (idx.label != idx.label_original)
    for s, g in idx[changed].groupby("site"):
        moves = g.groupby(["label_original", "label"]).size()
        log(f"  {s}: {len(g)} labels changed: " + ", ".join(
            f"{C.CLASS_SHORT[a]}->{C.CLASS_SHORT[b] if b >= 0 else 'excluded (mixed)'} {n}" for (a, b), n in moves.items()))
    log(f"  usable ECGs now {int(idx.ok.sum())} (was {int(idx.ok_split.sum())})")
    return idx


def split_mask(idx):
    return (idx.ok_split if "ok_split" in idx else idx.ok).values.astype(bool)


def pooled_roles(idx):
    base = split_mask(idx)
    ok = idx.ok.values.astype(bool)
    roles = np.full(len(idx), "", object)
    roles[base] = split_ids(idx[base])
    return {r: np.where((roles == r) & ok)[0] for r in ["train", "val", "cal", "test"]}


def load_cache():
    idx = pd.read_csv(C.CACHE / "index.csv")
    sig = np.load(C.CACHE / "signals.npy", mmap_mode="r")
    return idx, sig


def split_ids(df, frac_val=0.1, frac_cal=0.1, frac_test=0.1, seed=C.SEED):
    rng = np.random.default_rng(seed)
    pats = np.array(df.patient.unique(), dtype=object)
    rng.shuffle(pats)
    n = len(pats)
    nv, nc, nt = int(n * frac_val), int(n * frac_cal), int(n * frac_test)
    role = {p: "val" for p in pats[:nv]}
    role.update({p: "cal" for p in pats[nv:nv + nc]})
    role.update({p: "test" for p in pats[nv + nc:nv + nc + nt]})
    return df.patient.map(lambda p: role.get(p, "train")).values


def target_split(df, seed=C.SEED):
    rng = np.random.default_rng(seed + 7)
    pats = np.array(df.patient.unique(), dtype=object)
    rng.shuffle(pats)
    pool = set(pats[: len(pats) // 2])
    return np.where(df.patient.isin(pool), "pool", "test")
