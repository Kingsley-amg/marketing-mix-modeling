"""
Step 2 - Marketing Mix Model.
Adstock (carryover) + log saturation (diminishing returns) per channel, with
hyperparameters (decay, saturation scale) chosen by validation R^2. A bounded
least-squares regression (media effects constrained non-negative) decomposes
revenue into baseline, controls and per-channel contributions. We then:
  * compute each channel's ROI and validate it against the known ground truth,
  * draw saturation response curves, and
  * optimise the media budget to maximise predicted revenue.

Run:  python 02_mmm.py  ->  figures + metrics.json in ./outputs
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
from scipy.optimize import lsq_linear, minimize
from sklearn.metrics import r2_score

sns.set_theme(style="whitegrid")
OUT = Path("outputs"); OUT.mkdir(exist_ok=True)
M = {}
df = pd.read_csv("data/mmm_weekly.csv", parse_dates=["date"])
true = json.load(open("data/true_params.json"))
CH = ["tv","search","social","email"]
y = df["revenue"].values; N = len(df); t = np.arange(N)

def adstock(x, decay):
    out = np.zeros_like(x, float); c = 0.0
    for i, v in enumerate(x): c = v + decay*c; out[i] = c
    return out

controls = np.column_stack([np.ones(N), t/N, np.sin(2*np.pi*t/52), np.cos(2*np.pi*t/52),
                            df["price_index"].values])
nc = controls.shape[1]

def design(params):
    cols=[controls]; meta={}
    for ch in CH:
        dcy, spct = params[ch]
        ad = adstock(df[f"{ch}_spend"].values, dcy)
        scale = np.percentile(ad, spct)
        cols.append(np.log1p(ad/scale).reshape(-1,1)); meta[ch]=(dcy, scale)
    X = np.hstack(cols)
    lb = np.r_[np.full(nc, -np.inf), np.zeros(len(CH))]; ub = np.full(X.shape[1], np.inf)
    return X, lb, ub, meta

def fit(X, lb, ub, ytr=y): return lsq_linear(X, ytr, bounds=(lb,ub), method="trf").x

def val_r2(params):
    X, lb, ub, _ = design(params); k=int(N*0.8)
    return r2_score(y[k:], X[k:] @ fit(X[:k], lb, ub, y[:k]))

grid = [(d,s) for d in (0.1,0.3,0.5,0.7) for s in (25,50,75)]
params = {ch:(0.4,50) for ch in CH}
for _ in range(3):
    for ch in CH:
        params[ch] = max(grid, key=lambda ds: val_r2({**params, ch: ds}))

X, lb, ub, meta = design(params)
coef = fit(X, lb, ub); pred = X @ coef
M["model_r2"] = round(float(r2_score(y, pred)),3)
mcoef = dict(zip(CH, coef[nc:]))

contrib, roi = {}, {}
for ch in CH:
    dcy, scale = meta[ch]
    c = mcoef[ch]*np.log1p(adstock(df[f"{ch}_spend"].values, dcy)/scale)
    contrib[ch] = c; roi[ch] = float(c.sum()/df[f"{ch}_spend"].sum())
M["roi_estimated"] = {ch: round(roi[ch],2) for ch in CH}
M["roi_true"] = {ch: true[ch]["roi"] for ch in CH}
M["roi_mean_abs_pct_error"] = round(float(np.mean([abs(roi[ch]-true[ch]["roi"])/true[ch]["roi"] for ch in CH])),3)

# 1. fit
plt.figure(figsize=(10,4.5))
plt.plot(df.date, y, color="#1f2a44", label="Actual revenue")
plt.plot(df.date, pred, color="#d1495b", label=f"Model fit (R²={M['model_r2']:.2f})")
plt.legend(); plt.title("MMM fit: actual vs. modelled weekly revenue"); plt.ylabel("Revenue")
plt.tight_layout(); plt.savefig(OUT/"01_fit.png", dpi=120); plt.close()

# 2. decomposition
base = controls @ coef[:nc]
plt.figure(figsize=(10,5))
plt.stackplot(df.date, base.clip(min=0), *[contrib[c] for c in CH],
              labels=["Baseline+controls"]+CH,
              colors=["#b0b7c3","#4e79a7","#59a14f","#e15759","#edc948"])
plt.legend(loc="upper left", fontsize=8); plt.title("Revenue decomposition by source"); plt.ylabel("Revenue")
plt.tight_layout(); plt.savefig(OUT/"02_decomposition.png", dpi=120); plt.close()

# 3. ROI validation
x=np.arange(len(CH)); w=0.38
plt.figure(figsize=(8,5))
plt.bar(x-w/2, [true[c]["roi"] for c in CH], w, label="True ROI", color="#b0b7c3")
plt.bar(x+w/2, [roi[c] for c in CH], w, label="MMM estimate", color="#d1495b")
plt.xticks(x, CH); plt.ylabel("ROI (revenue per $)"); plt.legend()
plt.title(f"Model recovers true channel ROI (mean abs error {M['roi_mean_abs_pct_error']*100:.0f}%)")
plt.tight_layout(); plt.savefig(OUT/"03_roi_validation.png", dpi=120); plt.close()

# 4. response curves
plt.figure(figsize=(8,5)); cols={"tv":"#4e79a7","search":"#59a14f","social":"#e15759","email":"#edc948"}
for ch in CH:
    dcy, scale = meta[ch]; s=np.linspace(1, df[f"{ch}_spend"].max()*1.5, 100)
    plt.plot(s, mcoef[ch]*np.log1p((s/(1-dcy))/scale), label=ch, color=cols[ch])
    cur=df[f"{ch}_spend"].mean(); plt.scatter([cur],[mcoef[ch]*np.log1p((cur/(1-dcy))/scale)], color=cols[ch], zorder=5)
plt.xlabel("Weekly spend ($)"); plt.ylabel("Predicted weekly contribution")
plt.title("Saturation curves (dots = current average spend)"); plt.legend()
plt.tight_layout(); plt.savefig(OUT/"04_response_curves.png", dpi=120); plt.close()

# 5. budget optimisation
cur=np.array([df[f"{ch}_spend"].mean() for ch in CH]); total=cur.sum()
def rt(a):
    r=0
    for s,ch in zip(a,CH): dcy,scale=meta[ch]; r+=mcoef[ch]*np.log1p((s/(1-dcy))/scale)
    return r
opt=minimize(lambda a:-rt(a), cur, method="SLSQP", bounds=[(total*0.02,total*0.8)]*len(CH),
             constraints={"type":"eq","fun":lambda a:a.sum()-total})
new=opt.x; uplift=rt(new)/rt(cur)-1
M["budget_total_weekly"]=round(float(total))
M["alloc_current"]={ch:round(float(c)) for ch,c in zip(CH,cur)}
M["alloc_optimised"]={ch:round(float(c)) for ch,c in zip(CH,new)}
M["predicted_revenue_uplift_same_budget"]=round(float(uplift),3)
plt.figure(figsize=(8,5))
plt.bar(x-w/2, cur, w, label="Current avg spend", color="#b0b7c3")
plt.bar(x+w/2, new, w, label="Optimised spend", color="#2a9d8f")
plt.xticks(x, CH); plt.ylabel("Weekly spend ($)"); plt.legend()
plt.title(f"Recommended reallocation (+{uplift*100:.1f}% revenue, same budget)")
plt.tight_layout(); plt.savefig(OUT/"05_budget_reallocation.png", dpi=120); plt.close()

json.dump(M, open(OUT/"metrics.json","w"), indent=2)
print(json.dumps(M, indent=2)); print("\nDone.")
