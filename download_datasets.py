import argparse
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed

S3 = "https://physionet-open.s3.amazonaws.com/"
SOURCES = {
    "ptb-xl": "ptb-xl/",
    "chapman": "ecg-arrhythmia/",
    "challenge-2021": "challenge-2021/",
}
DEFAULT_SETS = ["ptb-xl", "chapman"]
SKIP_PARTS = {"ptb-xl": ["/records100/"]}
HEADERS = {"User-Agent": "Mozilla/5.0 (ecg-dataset-downloader)"}
TIMEOUT = 120
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"


def fetch(url, retries=6, quiet=False):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                raise
            last = e
        except Exception as e:
            last = e
        wait = 3 * (attempt + 1)
        if not quiet:
            print(f"    slow response ({type(last).__name__}), retrying in {wait}s", flush=True)
        time.sleep(wait)
    raise last


def s3_list(prefix, delimiter=None, max_pages=None, label=None):
    keys, prefixes, token, pages = [], [], None, 0
    while True:
        pages += 1
        q = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
        if delimiter:
            q["delimiter"] = delimiter
        if token:
            q["continuation-token"] = token
        root = ET.fromstring(fetch(S3 + "?" + urllib.parse.urlencode(q)))
        for c in root.iter(NS + "Contents"):
            keys.append((c.find(NS + "Key").text, int(c.find(NS + "Size").text)))
        for p in root.iter(NS + "CommonPrefixes"):
            prefixes.append(p.find(NS + "Prefix").text)
        if label and pages % 10 == 0:
            print(f"  [{label}] listed {len(keys)} files so far", flush=True)
        if root.findtext(NS + "IsTruncated") == "true" and (max_pages is None or pages < max_pages):
            token = root.findtext(NS + "NextContinuationToken")
        else:
            return keys, prefixes


def version_key(v):
    return [int(p) if p.isdigit() else p for p in v.replace("-", ".").split(".")]


def latest_version(project):
    _, prefixes = s3_list(project, "/")
    versions = [p[len(project):].strip("/") for p in prefixes]
    versions = [v for v in versions if v and v[0].isdigit()]
    if not versions:
        return None
    return sorted(versions, key=version_key)[-1]


def download(key, size, prefix, dest_root):
    rel = key[len(prefix):]
    path = os.path.join(dest_root, *rel.split("/"))
    if os.path.exists(path) and os.path.getsize(path) == size:
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = fetch(S3 + urllib.parse.quote(key), quiet=True)
    tmp = path + ".part"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)
    return len(data)


def run_set(name, dest, workers):
    project = SOURCES[name]
    version = latest_version(project)
    if not version:
        print(f"[{name}] not on the mirror under {project}, skipping", flush=True)
        return
    prefix = f"{project}{version}/"
    print(f"[{name}] using {prefix}, listing files...", flush=True)
    keys, _ = s3_list(prefix, label=name)
    skip = SKIP_PARTS.get(name, [])
    keys = [(k, s) for k, s in keys if not any(part in "/" + k[len(prefix):] for part in skip)]
    total_mb = sum(s for _, s in keys) / 1e6
    print(f"[{name}] {len(keys)} files, {total_mb:.0f} MB", flush=True)
    if not keys:
        return
    out = os.path.join(dest, name)
    done = failed = got = 0
    start = time.time()
    ex = ThreadPoolExecutor(workers)
    try:
        futs = {ex.submit(download, k, s, prefix, out): k for k, s in keys}
        for f in as_completed(futs):
            try:
                got += f.result()
            except Exception as e:
                failed += 1
                print(f"  failed: {futs[f]} ({e})", flush=True)
            done += 1
            if done % 1000 == 0 or done == len(keys):
                rate = got / 1e6 / max(time.time() - start, 1)
                print(f"  [{name}] {done}/{len(keys)} files, {rate:.1f} MB/s", flush=True)
    except KeyboardInterrupt:
        print("Stopping. Run the script again to resume.", flush=True)
        ex.shutdown(wait=False, cancel_futures=True)
        os._exit(1)
    ex.shutdown(wait=True)
    print(f"[{name}] finished, {failed} failed (rerun the script to retry those)", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", default=r"D:\Datasets")
    ap.add_argument("--sets", nargs="+", default=DEFAULT_SETS, choices=list(SOURCES))
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--find", nargs="*", help="list mirror folders starting with these words")
    args = ap.parse_args()

    if args.find is not None:
        for word in args.find or ["ptb", "ecg", "challenge", "cpsc", "georgia", "chapman", "ningbo"]:
            _, prefixes = s3_list(word, "/")
            print(f"{word}: {prefixes}", flush=True)
        return

    os.makedirs(args.dest, exist_ok=True)
    print(f"Saving to {args.dest}", flush=True)
    for name in args.sets:
        run_set(name, args.dest, args.workers)
    print("All done.", flush=True)


if __name__ == "__main__":
    sys.exit(main())
