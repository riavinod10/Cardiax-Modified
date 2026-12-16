import argparse
import glob
import os

import numpy as np
from scipy.io import loadmat


def read_header(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = [l.strip() for l in f if l.strip()]
    first = lines[0].split()
    n_sig, fs, n_samp = int(first[1]), float(first[2]), int(first[3])
    sigs = lines[1 : 1 + n_sig]
    comments = [l[1:].strip() for l in lines if l.startswith("#")]
    gains = []
    for s in sigs:
        g = s.split()[2].split("(")[0].split("/")[0]
        gains.append(float(g) if g else 200.0)
    dx = next((c.split(":", 1)[1].strip() for c in comments if c.lower().startswith("dx")), "")
    return n_sig, fs, n_samp, np.array(gains), dx, sigs


def read_signal(hea):
    n_sig, fs, n_samp, gains, dx, sigs = read_header(hea)
    base = hea[:-4]
    if os.path.exists(base + ".mat"):
        x = loadmat(base + ".mat")["val"].astype(np.float32)
    else:
        x = np.fromfile(base + ".dat", dtype="<i2").reshape(-1, n_sig).T.astype(np.float32)
    return x / gains[:, None], fs, dx


def check(name, root, pattern, show_dx=True):
    print(f"\n[{name}] {root}")
    if not os.path.isdir(root):
        print("  folder not found")
        return
    heas = glob.glob(os.path.join(root, pattern), recursive=True)
    print(f"  records: {len(heas)}")
    if not heas:
        return
    x, fs, dx = read_signal(sorted(heas)[0])
    print(f"  first record: {os.path.basename(sorted(heas)[0])}, leads {x.shape[0]}, samples {x.shape[1]}, {fs:.0f} Hz, {x.shape[1] / fs:.1f} s")
    print(f"  amplitude range (mV): {x.min():.2f} to {x.max():.2f}")
    if show_dx:
        print(f"  diagnosis codes: {dx or 'none in header'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=r"D:\Datasets")
    ap.add_argument("--georgia", default=r"D:\Datasets\georgia")
    a = ap.parse_args()

    ptb = os.path.join(a.data, "ptb-xl")
    check("ptb-xl", ptb, os.path.join("records500", "**", "*.hea"), show_dx=False)
    for f in ["ptbxl_database.csv", "scp_statements.csv"]:
        print(f"  {f}: {'ok' if os.path.exists(os.path.join(ptb, f)) else 'MISSING'}")
    ch = os.path.join(a.data, "chapman")
    check("chapman", ch, os.path.join("**", "*.hea"))
    print(f"  ConditionNames_SNOMED-CT.csv: {'ok' if os.path.exists(os.path.join(ch, 'ConditionNames_SNOMED-CT.csv')) else 'MISSING'}")
    check("georgia", a.georgia, os.path.join("**", "*.hea"))


if __name__ == "__main__":
    main()
