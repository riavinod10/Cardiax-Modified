import argparse
import os
import time

import numpy as np

from . import config as C


def export_samples(n_per_class=2, site="georgia"):
    import pandas as pd
    from . import data as D
    idx, sig = D.load_cache()
    demo = C.MODELS / f"site_demo_{site}.npz"
    pool = set()
    if demo.exists():
        test = np.load(demo)["test_index"]
    else:
        test = np.where(idx.site == site)[0]
    out = C.ROOT / "samples"
    out.mkdir(exist_ok=True)
    rng = np.random.default_rng(C.SEED)
    rows = []
    for c in range(3):
        cand = [i for i in test if idx.label.iloc[i] == c and idx.ok.iloc[i] and i not in pool]
        for i in rng.choice(cand, min(n_per_class, len(cand)), replace=False) if cand else []:
            x = np.asarray(sig[i], np.float32).T
            name = f"{site}_{os.path.basename(idx.record.iloc[i])}_{C.CLASS_SHORT[c].lower()}.csv"
            pd.DataFrame(x, columns=C.LEADS).to_csv(out / name, index=False, float_format="%.4f")
            rows.append({"file": name, "site": site, "true_class": C.CLASSES[c],
                         "age": idx.age.iloc[i], "sex": idx.sex.iloc[i]})
    pd.DataFrame(rows).to_csv(out / "samples.csv", index=False)
    print(f"Wrote {len(rows)} sample ECGs (100 Hz CSV, mV) to {out}")


def label_report():
    from . import data as D
    idx = D.build_index()
    print()
    for s, g in idx.groupby("site"):
        counts = g.label.value_counts().reindex([0, 1, 2, -1], fill_value=0)
        print(f"{s}: normal {counts[0]}, rhythm/conduction {counts[1]}, structural/ischemic {counts[2]}, "
              f"excluded {counts[-1]} (mixed {int((g.label_note == 'mixed').sum())}, unmapped {int((g.label_note == 'unmapped').sum())})")
        un = g[g.label_note == "unmapped"].codes.str.split().explode().value_counts().head(10)
        if len(un):
            print("   most common codes in unmapped records: " + ", ".join(f"{k} ({v})" for k, v in un.items()))


def main():
    ap = argparse.ArgumentParser(prog="python -m cardiax.run")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare", help="index the datasets and build the 100 Hz cache")
    p.add_argument("--workers", type=int)
    p.add_argument("--limit", type=int, help="max ECGs per site, for a quick trial")
    sub.add_parser("labels", help="show how records map to the three classes")
    t = sub.add_parser("train", help="leave-one-site-out training, testing and adaptation")
    t.add_argument("--targets", nargs="+", choices=list(C.SITES))
    t.add_argument("--epochs", type=int, default=20)
    t.add_argument("--skip-pooled", action="store_true")
    t.add_argument("--threads", type=int)
    t.add_argument("--repeats", type=int, default=5)
    t.add_argument("--features-only", action="store_true")
    bl = sub.add_parser("baseline", help="train an extra deep baseline on the same splits and add it to the results")
    bl.add_argument("--arch", default="inception", choices=["inception"])
    bl.add_argument("--epochs", type=int, default=15)
    bl.add_argument("--threads", type=int)
    bl.add_argument("--targets", nargs="+", choices=list(C.SITES))
    bl.add_argument("--skip-pooled", action="store_true")
    ex = sub.add_parser("extras", help="SHAP importance, end-to-end latency and failure examples (no retraining)")
    ex.add_argument("--url", help="time API calls to a running Cardiax server, e.g. http://localhost:8000")
    sub.add_parser("final", help="apply the corrected label mapping and re-score every saved model, then extras and label check")
    sub.add_parser("labelcheck", help="diagnosis codes and heart rates behind the main errors at each unseen site")
    ad = sub.add_parser("adapt", help="re-run only the adaptation experiments with the saved models")
    ad.add_argument("--targets", nargs="+", choices=list(C.SITES))
    ad.add_argument("--repeats", type=int, default=5)
    sub.add_parser("report", help="print the results in the terminal")
    sub.add_parser("samples", help="export sample ECG files for the app")
    a = sub.add_parser("all", help="prepare, train, report and export samples")
    a.add_argument("--epochs", type=int, default=20)
    a.add_argument("--skip-pooled", action="store_true")
    a.add_argument("--limit", type=int)
    a.add_argument("--threads", type=int)
    args = ap.parse_args()

    t0 = time.time()
    if args.cmd in ("prepare", "all"):
        from .data import build_cache
        build_cache(workers=getattr(args, "workers", None), limit=args.limit)
    if args.cmd == "labels":
        label_report()
    if args.cmd in ("train", "all"):
        from .experiments import run
        run(targets=getattr(args, "targets", None), epochs=args.epochs, threads=args.threads,
            repeats=getattr(args, "repeats", 5), skip_deep=getattr(args, "features_only", False),
            pooled=not getattr(args, "skip_pooled", False))
    if args.cmd == "baseline":
        from .experiments import run_baseline
        run_baseline(arch=args.arch, epochs=args.epochs, threads=args.threads, targets=args.targets,
                     pooled=not args.skip_pooled)
    if args.cmd == "extras":
        from .extras import run_extras
        run_extras(url=args.url)
    if args.cmd == "final":
        from .data import relabel
        from .experiments import reevaluate
        from .extras import label_check, run_extras
        print("Applying the corrected label mapping...")
        relabel()
        reevaluate()
        run_extras()
        label_check()
    if args.cmd == "labelcheck":
        from .extras import label_check
        label_check()
    if args.cmd == "adapt":
        from .experiments import readapt
        readapt(targets=args.targets, repeats=args.repeats)
    if args.cmd in ("report", "train", "all", "adapt", "baseline", "final"):
        from .report import print_report
        print_report()
    if args.cmd in ("samples", "all", "adapt", "final"):
        export_samples()
    print(f"\nFinished in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
