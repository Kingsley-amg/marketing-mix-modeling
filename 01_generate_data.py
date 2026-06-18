"""
Step 1 - Simulate a realistic weekly marketing dataset with KNOWN ground truth.
Real channel-level spend+revenue data is rarely public, so MMM work commonly uses
simulated data with known effects - which lets us verify the model RECOVERS each
channel's true ROI.

Each channel has a true adstock (carryover) decay and a log (diminishing-returns)
response. Channels vary independently (low collinearity) so effects are
identifiable. Revenue = baseline + seasonality + price effect + contributions + noise.

Run:  python 01_generate_data.py  ->  data/mmm_weekly.csv, data/true_params.json
"""
import json
from pathlib import Path
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
DATA = Path("data"); DATA.mkdir(exist_ok=True)
N = 157
dates = pd.date_range("2022-01-02", periods=N, freq="W")
t = np.arange(N)

def adstock(x, decay):
    out = np.zeros_like(x, float); c = 0.0
    for i, v in enumerate(x): c = v + decay*c; out[i] = c
    return out
def sat(x, scale):            # log saturation (diminishing returns)
    return np.log1p(x/scale)

CH = {
 "tv":     dict(decay=0.5, scale=150, beta=520),
 "search": dict(decay=0.2, scale=60,  beta=380),
 "social": dict(decay=0.4, scale=90,  beta=350),
 "email":  dict(decay=0.3, scale=25,  beta=200),
}

# independent, stationary spend dynamics (low collinearity)
spend = {}
spend["tv"]     = np.clip(np.where(((t//6)%2)==0, 320, 90) + rng.normal(0,25,N), 5, None)   # flighting
spend["search"] = np.clip(95 + 55*np.sin(2*np.pi*t/17) + rng.normal(0,15,N), 5, None)        # ~17wk cycle
spend["social"] = np.clip(110 + (rng.random(N)<0.25)*rng.gamma(3,40,N) + rng.normal(0,12,N), 5, None)
spend["email"]  = np.clip(30 + (rng.random(N)<0.30)*rng.gamma(3,18,N) + rng.normal(0,5,N), 3, None)

contrib = {ch: CH[ch]["beta"]*sat(adstock(spend[ch], CH[ch]["decay"]), CH[ch]["scale"]) for ch in CH}

baseline = 5500 + 4*t
seasonality = 500*np.sin(2*np.pi*t/52 - 0.6)
price_index = 1 + 0.05*np.sin(2*np.pi*t/52) + rng.normal(0,0.02,N)
price_effect = -2500*(price_index - 1)
noise = rng.normal(0, 90, N)
revenue = baseline + seasonality + price_effect + sum(contrib.values()) + noise

df = pd.DataFrame({"date": dates, "revenue": revenue.round(2), "price_index": price_index.round(3)})
for ch in CH: df[f"{ch}_spend"] = spend[ch].round(2)
df.to_csv(DATA/"mmm_weekly.csv", index=False)

true = {ch: {"roi": round(float(contrib[ch].sum()/spend[ch].sum()),2), "decay": CH[ch]["decay"],
             "total_contribution": round(float(contrib[ch].sum())),
             "total_spend": round(float(spend[ch].sum()))} for ch in CH}
json.dump(true, open(DATA/"true_params.json","w"), indent=2)
print(f"Weeks: {N} ({df.date.min().date()}..{df.date.max().date()}) | revenue {revenue.sum():,.0f}")
print("media share of revenue:", round(sum(c.sum() for c in contrib.values())/revenue.sum(),2))
print("True ROI:", {ch: true[ch]["roi"] for ch in CH})
