import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from cardiax import config as C
from backend.engine import Engine

app = FastAPI(title="Cardiax v2")
engine = Engine()
SAMPLES = ROOT / "samples"


def clean(o):
    if isinstance(o, float):
        return None if o != o or o in (float("inf"), float("-inf")) else o
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if hasattr(o, "item"):
        return clean(o.item())
    return o


def need_model():
    if not engine.ready:
        raise HTTPException(503, engine.error)


@app.get("/api/health")
def health():
    return {"status": "ok", **engine.info()}


@app.post("/api/analyze")
async def analyze(files: List[UploadFile] = File(...), fs: Optional[float] = Form(None),
                  site_model: bool = Form(False)):
    need_model()
    data = [(f.filename or "upload.csv", await f.read()) for f in files]
    t0 = time.perf_counter()
    try:
        x, meta = engine.read_upload(data, fs)
    except Exception as e:
        raise HTTPException(400, f"Could not read that ECG: {e}")
    r = engine.analyze(x, meta, use_site_model=site_model)
    r["latency_ms"] = round((time.perf_counter() - t0) * 1000, 1)
    r["file"] = data[0][0]
    return clean(r)


@app.get("/api/samples")
def samples():
    import pandas as pd
    f = SAMPLES / "samples.csv"
    return pd.read_csv(f).fillna("").to_dict(orient="records") if f.exists() else []


@app.get("/api/samples/{name}")
def sample_file(name: str):
    p = (SAMPLES / name).resolve()
    if p.parent != SAMPLES.resolve() or not p.exists():
        raise HTTPException(404, "No such sample")
    return FileResponse(p)


@app.get("/api/site")
def site():
    need_model()
    return clean(engine.site_status())


class LabelIn(BaseModel):
    id: int
    label: str


@app.post("/api/site/request")
def site_request(k: int = 10):
    need_model()
    engine.request_labels(max(2, min(k, 50)))
    return clean(engine.site_status())


@app.post("/api/site/label")
def site_label(body: LabelIn):
    need_model()
    if body.label not in C.CLASSES:
        raise HTTPException(400, "Unknown label")
    engine.add_label(body.id, body.label)
    return clean(engine.site_status())


class FeedbackIn(BaseModel):
    id: int
    label: str


@app.post("/api/feedback")
def feedback(body: FeedbackIn):
    need_model()
    if body.label not in C.CLASSES:
        raise HTTPException(400, "Unknown label")
    try:
        engine.add_feedback(body.id, body.label)
    except KeyError:
        raise HTTPException(404, "That ECG is no longer in this session")
    return clean(engine.site_status())


@app.post("/api/site/adapt")
def site_adapt():
    need_model()
    return clean(engine.adapt())


@app.post("/api/site/reset")
def site_reset():
    need_model()
    engine.reset_site()
    return clean(engine.site_status())


@app.get("/api/results")
def results():
    return clean(engine.results())


@app.get("/api/figures/{name}")
def figure(name: str):
    d = (C.RESULTS / "figures").resolve()
    p = (d / name).resolve()
    if p.parent != d or not p.exists():
        raise HTTPException(404, "No such figure")
    return FileResponse(p)


DIST = ROOT / "frontend" / "dist"
if DIST.exists():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="app")
