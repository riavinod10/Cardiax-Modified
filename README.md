# Cardiax v2

12-lead ECG triage that stays reliable when it is moved to a hospital it was never trained on.

Three categories: **Normal**, **Rhythm / conduction** (AF, flutter, bundle branch blocks, AV blocks, brady/tachycardia, ectopy) and **Structural / ischemic** (MI, ST/T changes, hypertrophy). Records that carry both a rhythm and a structural finding are excluded so each ECG has one label; `python -m cardiax.run labels` prints how many records each rule keeps or drops.

## Data

| Site | Records | Source |
|---|---|---|
| PTB-XL (Germany) | 21,799 | physionet.org/content/ptb-xl |
| Chapman-Shaoxing / Ningbo (China) | 45,152 | physionet.org/content/ecg-arrhythmia |
| Georgia (USA) | 10,344 | PhysioNet/CinC Challenge 2021 |

Put the three datasets in folders named `ptb-xl`, `chapman` and `georgia` inside one data folder, and point `CARDIAX_DATA` at it.

`download_datasets.py` fetches PTB-XL and Chapman from PhysioNet's open S3 mirror. `verify_datasets.py` checks all three folders.

## Method

1. **Leave-one-site-out evaluation.** Train on two hospitals, test on the third, which the model never sees. Patient-wise splits throughout.
2. **Models.** Hand-crafted features (rhythm, median-beat morphology, spectra) with XGBoost, a 12-lead 1D ResNet, InceptionTime as a second end-to-end deep baseline, and the ensemble of XGBoost and the ResNet (geometric mean of the two models' probabilities). Training draws equally from every hospital and class, so the largest hospital's case mix does not dominate, with amplitude, noise, baseline and lead-dropout augmentation.
3. **Same-hospital evaluation.** The same models trained on all three hospitals and tested on held-out patients, for comparison with published single-dataset results.
4. **Conformal prediction sets.** Each ECG gets the set of categories that contains the true one with 90% probability at the training sites. The set size drives triage: one category = accept, two = cardiologist review, three = defer.
5. **Site agent.** It works on the ensemble. At the new hospital the agent
   - detects drift from the change in confident answers,
   - asks a cardiologist for a small number of labels: half picked at random, half from ECGs whose prediction sets show the model is torn between categories,
   - tries eight ways to adapt (original or batch-norm-adapted features, combined with no change, a case-mix correction of the output, or a lightly or strongly regularised refit of the last layer),
   - keeps the one with the best cross-validated log-loss on the random labels, so it cannot pick a method that only looks good on hand-picked cases,
   - resets the conformal threshold from the out-of-fold scores of the random labels, so the 90% coverage target is checked on the new hospital itself.
6. **Baselines compared at every label budget (10–200):** source model, batch-norm adaptation, random labels used only for recalibration, a case-mix correction, a fixed last-layer refit (with and without batch-norm adaptation), entropy-selected labels, and the agent with all-random labels.

## Run

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt

python -m cardiax.run all --limit 1500 --epochs 2
python -m cardiax.run all
python -m cardiax.run report
```

The first `all` is a quick trial on 1,500 ECGs per site. The second runs everything (about 2–3 hours on a laptop CPU; `--epochs 15` is faster): it builds a 100 Hz cache in the data folder, extracts features, trains and tests one fold per hospital, runs the adaptation experiments, trains the same-hospital models, writes `results/` and exports sample ECGs for the app.

Single steps: `prepare`, `labels`, `train [--targets georgia] [--epochs 10]`, `adapt` (re-runs only the adaptation experiments with the saved models), `baseline` (trains InceptionTime on the same splits and adds it to every table), `extras [--url <server>]` (SHAP importance, end-to-end latency, failure examples), `final` (applies the corrected label mapping, re-scores every saved model, then runs `extras` and `labelcheck`), `labelcheck` (diagnosis codes and heart rates behind the main errors at each unseen site), `report`, `samples`.

## Project structure

```
cardiax-v2/
├── cardiax/                  core library
│   ├── config.py             sites, label code sets, settings
│   ├── data.py               reading WFDB records, labels, preprocessing, cache, patient-wise splits
│   ├── features.py           609 ECG features (rhythm, median beat, spectra, statistics)
│   ├── models.py             1D ResNet, InceptionTime, training, AdaBN
│   ├── conformal.py          conformal prediction sets
│   ├── agent.py              site-adaptation agent and baselines
│   ├── metrics.py            accuracy, AUC, calibration, sensitivity at fixed specificity
│   ├── experiments.py        leave-one-site-out and same-hospital experiments
│   ├── extras.py             SHAP, latency, failure examples, label check
│   ├── figures.py            result figures
│   ├── report.py             result tables
│   └── run.py                command-line entry point
├── backend/                  FastAPI server (app.py, engine.py)
├── frontend/                 React + Vite app (src/pages, src/components)
├── samples/                  sample Georgia ECGs for the app
├── results/                  results.json, tables/, figures/
├── paper/figures/            figures and tables used in the paper
├── models/                   trained models (created by training, not in the repo)
├── download_datasets.py
├── verify_datasets.py
└── requirements.txt
```

## App

```bash
cd frontend
npm install
npm run build
cd ..
uvicorn backend.app:app
```

Then open the address that uvicorn prints. The app needs the trained models in `models/`, which are not in the repository: run the training steps above first.

- **Analyze ECG**: upload a 12-lead CSV (columns I … V6, in mV) or a WFDB `.hea` with its `.mat`/`.dat`, or pick a sample. Shows the prediction set, the triage decision (accept, review or defer), the lead-by-lead influence and a short note. The doctor can agree with or correct each result; those reads are used the next time the model is tuned. The result always comes from the hospital's current model.
- **Tune to hospital**: the site agent at the new hospital (Georgia). It shows how well the model does there, picks ECGs for the doctor to read, and updates the model and its confidence threshold from those reads and the ones given on the Analyze page.
- **Model performance**: every table and figure from the experiments.

For development, keep the backend running and run `npm run dev` in `frontend`; the dev server forwards API calls to the backend.

Set `CARDIAX_OLLAMA_MODEL` (for example `llama3.2`) to have the note written by a local Ollama model. It is given only the prediction set, probabilities, heart rate and lead influence, and falls back to a fixed template.
