import numpy as np
from scipy.signal import find_peaks
from scipy.stats import kurtosis, skew

from . import config as C

BEAT_PRE = int(0.25 * C.FS)
BEAT_POST = int(0.45 * C.FS)
BEAT_STEP = 2


def r_peaks(x):
    lead = x[1] if np.abs(x[1]).max() > 0 else x.mean(0)
    d = np.abs(np.diff(lead, prepend=lead[0]))
    energy = np.convolve(d, np.ones(5) / 5, mode="same")
    if energy.max() <= 0:
        return np.array([], int)
    peaks, _ = find_peaks(energy, height=0.35 * np.percentile(energy, 99), distance=int(0.27 * C.FS))
    refined = []
    for p in peaks:
        lo, hi = max(0, p - 5), min(len(lead), p + 6)
        refined.append(lo + int(np.argmax(np.abs(lead[lo:hi]))))
    return np.unique(np.array(refined, int))


def rhythm_features(peaks):
    if len(peaks) < 3:
        return [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, float(len(peaks))]
    rr = np.diff(peaks) / C.FS
    d = np.diff(rr)
    hr = 60.0 / rr.mean()
    return [hr, rr.std(), np.sqrt(np.mean(d ** 2)) if len(d) else 0.0,
            float(np.mean(np.abs(d) > 0.05)) if len(d) else 0.0,
            rr.std() / rr.mean(), (rr.max() - rr.min()) / rr.mean(), float(len(peaks))]


def median_beat(x, peaks):
    beats = [x[:, p - BEAT_PRE:p + BEAT_POST] for p in peaks if p - BEAT_PRE >= 0 and p + BEAT_POST <= x.shape[1]]
    if not beats:
        return np.zeros((12, BEAT_PRE + BEAT_POST), np.float32)
    return np.median(np.stack(beats), axis=0)


def morphology_features(mb):
    r = BEAT_PRE
    qrs = mb[:, r - 6:r + 7]
    st = mb[:, r + 8:r + 12].mean(1)
    t_win = mb[:, r + 15:r + 40]
    base = mb[:, :8].mean(1)
    feats = [qrs.max(1) - base, qrs.min(1) - base, qrs.max(1) - qrs.min(1), st - base,
             t_win.max(1) - base, t_win.min(1) - base,
             np.abs(np.diff(mb[:, r - 8:r + 9], axis=1)).sum(1)]
    return np.concatenate(feats)


def spectral_features(x):
    f = np.fft.rfftfreq(x.shape[1], 1 / C.FS)
    p = np.abs(np.fft.rfft(x, axis=1)) ** 2
    tot = p.sum(1) + 1e-9
    bands = [(0.5, 5), (5, 15), (15, 40)]
    return np.concatenate([p[:, (f >= a) & (f < b)].sum(1) / tot for a, b in bands])


def statistical_features(x):
    return np.concatenate([x.std(1), skew(x, axis=1), kurtosis(x, axis=1),
                           np.percentile(x, 5, axis=1), np.percentile(x, 95, axis=1)])


def extract(x, age=np.nan, sex=np.nan):
    x = np.asarray(x, np.float32)
    peaks = r_peaks(x)
    mb = median_beat(x, peaks)
    parts = [rhythm_features(peaks), morphology_features(mb), spectral_features(x),
             statistical_features(x), mb[:, ::BEAT_STEP].ravel(), [age, sex]]
    v = np.concatenate([np.ravel(np.asarray(p, np.float32)) for p in parts])
    return np.nan_to_num(v, nan=np.nan, posinf=0, neginf=0)


def feature_names():
    names = ["hr", "rr_std", "rmssd", "pnn50", "rr_cv", "rr_range", "n_beats"]
    for k in ["qrs_max", "qrs_min", "qrs_pp", "st_level", "t_max", "t_min", "qrs_energy"]:
        names += [f"{k}_{l}" for l in C.LEADS]
    for k in ["pow_low", "pow_mid", "pow_high"]:
        names += [f"{k}_{l}" for l in C.LEADS]
    for k in ["std", "skew", "kurt", "p5", "p95"]:
        names += [f"{k}_{l}" for l in C.LEADS]
    n = len(range(0, BEAT_PRE + BEAT_POST, BEAT_STEP))
    for l in C.LEADS:
        names += [f"beat_{l}_{i}" for i in range(n)]
    return names + ["age", "sex"]


def extract_batch(sig, ages, sexes, idx=None):
    idx = np.arange(len(sig)) if idx is None else idx
    out = np.zeros((len(idx), len(feature_names())), np.float32)
    for j, i in enumerate(idx):
        out[j] = extract(np.asarray(sig[i], np.float32), ages[i], sexes[i])
    return out
