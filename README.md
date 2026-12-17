# Change Review Study: unified vs side-by-side diff

Web application and reproduction package for Experiment 2 (Experimentation & Evaluation 2026, Alberto Ghignone).

Research question: does the visualisation of changes (unified diff vs side-by-side diff) affect how accurately and how quickly people identify unintended modifications?

## Files

| File | What it is |
|---|---|
| `index.html`, `style.css`, `app.js` | The experiment (static web page, no build step) |
| `scenarios.js` | The 2 practice and 16 measured scenarios, in a code and a text version |
| `build_scenarios.py` | Generates `scenarios.js` and checks the design constraints |
| `config.js` | URL of the data endpoint and minimum window width |
| `apps_script.gs` | Google Apps Script that stores the results in a Google Sheet |
| `data/participants.csv`, `data/trials.csv` | Raw data exported from the Google Sheet (one row per participant / per task) |
| `analysis/analyze.py` | Descriptive statistics, paired t-tests and figures |
| `results/` | Output of the analysis (11 participants after exclusion) |
| `results_all/` | Sensitivity analysis with all 19 participants |

## Design implemented by the app

- Background questions; the answer to "Can you comfortably read simple code?" assigns the **code** or **text** track.
- Two parts (blocks), one per layout. Each part: a practice task with feedback, 8 measured tasks without feedback (random order), and 3 questions about that layout (ease, confidence, effort; 1-5).
- Each participant is randomly allocated to one of four groups (Latin square): **version** A (scenario set 1 unified, set 2 side-by-side) or B (the opposite) crossed with **block order** unified-first or sbs-first.
- For each task: answer (Yes/No), correctness, response time (from display to the Yes/No click, `performance.now()`), and, after a "No", the line the participant clicks as the unintended change.
- Windows narrower than 1000 px cannot start the study. Adding `?test=1` to the URL marks a run as a test (pilot) run.

## Run locally

```bash
python3 -m http.server 8000
# open http://localhost:8000/?test=1
```

## Data
Data is stored in a Google Sheet with two tabs: `participants` (one row per participant) and `trials` (one row per task). Export each tab with File → Download → CSV.

## Reproduce the analysis

```bash
pip install pandas matplotlib scipy
python3 analysis/analyze.py data/participants.csv data/trials.csv          # -> results/
python3 analysis/analyze.py data/participants.csv data/trials.csv --all    # -> results_all/ (no exclusion)
```
Only runs with `mode = live` are analysed. Participants whose median response time over the 16 tasks is below 2 s are excluded (see the report).
