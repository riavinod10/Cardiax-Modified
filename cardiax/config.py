import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = Path(os.environ.get("CARDIAX_DATA", r"D:\Datasets"))
CACHE = Path(os.environ.get("CARDIAX_CACHE", str(DATA_ROOT / "cardiax_cache")))
RESULTS = ROOT / "results"
MODELS = ROOT / "models"

SITES = {
    "ptbxl": {"name": "PTB-XL (Germany)", "path": DATA_ROOT / "ptb-xl"},
    "china": {"name": "Chapman-Shaoxing / Ningbo (China)", "path": DATA_ROOT / "chapman"},
    "georgia": {"name": "Georgia (USA)", "path": DATA_ROOT / "georgia"},
}

FS = 100
SECONDS = 10
N_SAMPLES = FS * SECONDS
LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]

CLASSES = ["Normal", "Rhythm / conduction", "Structural / ischemic"]
CLASS_SHORT = ["NORM", "RHY", "STR"]

SNOMED_NORMAL = {"426783006"}
SNOMED_RHYTHM = {
    "164889003", "164890007", "195080001", "426627000", "427084000", "426177001",
    "427393009", "713422000", "426761007", "164895002", "427172004", "17338001",
    "284470004", "63593006", "164909002", "733534002", "59118001", "713427006",
    "713426002", "270492004", "445118002", "445211001", "698252002", "10370003",
    "74390002", "164947007", "233917008", "195042002", "54016002", "28189009",
    "27885002", "251170000", "164896001", "111288001", "426648003", "251173003",
    "251180001", "251164006", "61277005", "426995002", "251268003",
}
SNOMED_STRUCTURAL = {
    "164934002", "59931005", "164931005", "429622005", "55930002", "164861001",
    "164865005", "426434006", "413444003", "54329005", "164873001", "89792004",
    "67741000119109", "446358003", "428750005", "164917005", "164930006",
    "164937009", "57054005", "413844008", "425419005", "425623009", "266249003",
    "446813000", "164867002",
}

PTBXL_RHYTHM = {"AFIB", "AFLT", "STACH", "SBRAD", "SARRH", "SVARR", "SVTAC", "PSVT",
                "PACE", "BIGU", "TRIGU", "PVC", "PAC", "PRC(S)", "LPR"}
PTBXL_STRUCTURAL_CLASSES = {"MI", "STTC", "HYP"}
PTBXL_RHYTHM_CLASSES = {"CD"}
PTBXL_NORMAL_CLASSES = {"NORM"}

ALPHA = 0.10
SEED = 2026
