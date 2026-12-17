# Cardiax v2

12-lead ECG triage that stays reliable when it is moved to a hospital it was never trained on.

Three categories: **Normal**, **Rhythm / conduction** (AF, flutter, bundle branch blocks, AV blocks, brady/tachycardia, ectopy) and **Structural / ischemic** (MI, ST/T changes, hypertrophy). Records that carry both a rhythm and a structural finding are excluded so each ECG has one label; `python -m cardiax.run labels` prints how many records each rule keeps or drops.

## Data

| Site | Records | Source |
|---|---|---|
| PTB-XL (Germany) | 21,799 | physionet.org/content/ptb-xl |
| Chapman-Shaoxing / Ningbo (China) | 45,152 | physionet.org/content/ecg-arrhythmia |
| Georgia (USA) | 10,344 | PhysioNet/CinC Challenge 2021 |

Expected layout (change with the `CARDIAX_DATA` environment variable):

```
D:\Datasets\ptb-xl      ptbxl_database.csv, scp_statements.csv, records500\...
D:\Datasets\chapman     WFDBRecords\..., ConditionNames_SNOMED-CT.csv
D:\Datasets\georgia     g1\E00001.hea / .mat ...
```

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

```powershell
& "$env:USERPROFILE\anaconda3\python.exe" -m venv D:\venvs\cardiax-v2
D:\venvs\cardiax-v2\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt

python -m cardiax.run all --limit 1500 --epochs 2
python -m cardiax.run all
python -m cardiax.run report
```

The first `all` is a quick trial on 1,500 ECGs per site. The second runs everything (about 2–3 hours on a laptop CPU; `--epochs 15` is faster): it builds a 100 Hz cache in `D:\Datasets\cardiax_cache`, extracts features, trains and tests one fold per hospital, runs the adaptation experiments, trains the same-hospital models, writes `results/` and exports sample ECGs for the app.

Single steps: `prepare`, `labels`, `train [--targets georgia] [--epochs 10]`, `adapt` (re-runs only the adaptation experiments with the saved models), `baseline` (trains InceptionTime on the same splits and adds it to every table), `report`, `samples`.

## App

```powershell
cd frontend
npm install
npm run build
cd ..
uvicorn backend.app:app --port 8000
```

Open http://localhost:8000.

- **Analyze**: upload a 12-lead CSV (columns I … V6, in mV) or a WFDB `.hea` with its `.mat`/`.dat`. Shows the prediction set, the triage decision, the lead-by-lead influence and a short note.
- **New hospital**: the deployment agent on Georgia: drift report, label requests, adaptation, and accuracy and coverage after each round on held-out Georgia ECGs.
- **Results**: every table and figure from the experiments.

For development, run `npm run dev` in `frontend` (port 5173, proxied to the backend on 8000).

Set `CARDIAX_OLLAMA_MODEL` (for example `llama3.2`) to have the note written by a local Ollama model. It is given only the prediction set, probabilities, heart rate and lead influence, and falls back to a fixed template.
