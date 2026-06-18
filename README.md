# Marketing Mix Modeling — Channel ROI & Budget Optimisation

A **Marketing Mix Model (MMM)** that measures the return on investment of each
marketing channel and recommends how to reallocate the budget — built in
**Python** (adstock + saturation + regression + constrained optimisation).

> Validated against known ground truth, the model **recovers each channel's true
> ROI in the correct rank order (within ~22%)**, and a budget reallocation at the
> **same total spend** is projected to lift revenue by **+5.6%**.

---

## 🔗 Read it
**[▶ Web summary](https://kingsley-amg.github.io/marketing-mix-modeling/)** · full **[PDF report](report/Marketing_Mix_Modeling_Report.pdf)** (with code).

## 🎯 Problem
Where should the next marketing dollar go? Last-click attribution over-credits
lower-funnel channels and ignores **carryover (adstock)** and **diminishing
returns (saturation)**. The business needs one comparable measure of each
channel's incremental ROI — and a concrete budget recommendation.

## 🔬 Method
- **Adstock** (geometric carryover) + **log saturation** per channel, hyperparameters chosen by validation R².
- **Bounded least-squares regression** (media effects constrained non-negative) decomposes weekly revenue into baseline, controls (trend, seasonality, price) and per-channel contributions → **ROI**.
- **Constrained optimiser** reallocates a fixed budget to maximise predicted revenue.
- **Validation:** because channel-level spend+revenue data is rarely public, the project uses a realistic dataset with **known ground-truth effects**, so the recovered ROIs can be checked against the truth — a step most MMM demos skip.

## 🔑 Results & recommendation
- Model fit **R² 0.96**; ROI recovered in correct order, ~22% mean error.
- **Email and search** are the most efficient channels; **TV and social** are near the flat part of their saturation curves.
- **Shift budget from TV/social to search/email** → **+5.6% revenue at no extra cost**; validate with a geo/holdout experiment before roll-out.

## 🗂️ Structure
```
marketing-mix-modeling/
├── 01_generate_data.py   # simulate weekly data with known ground-truth ROI
├── 02_mmm.py             # adstock + saturation + regression + ROI + budget optimiser
├── 03_make_report.py     # build the PDF report
├── data/                 # mmm_weekly.csv + true_params.json
├── outputs/              # figures + metrics.json
├── docs/                 # web summary (GitHub Pages)
└── report/               # PDF report
```

## 🔁 Reproduce
```bash
pip install pandas numpy scipy scikit-learn matplotlib seaborn reportlab pillow
python 01_generate_data.py && python 02_mmm.py && python 03_make_report.py
```

## ⚠️ Note
Uses simulated data with known effects to demonstrate the method end to end and
validate ROI recovery. MMM estimates carry real uncertainty and rest on
assumptions (chosen channels/controls, adstock and saturation forms); production
MMM should be calibrated with experiments.

## 🧰 Tools
Python · pandas · scikit-learn · scipy (optimisation) · matplotlib

## 👤 Author
**Kingsley Amegah** — Data Scientist · GitHub: [@Kingsley-amg](https://github.com/Kingsley-amg)
