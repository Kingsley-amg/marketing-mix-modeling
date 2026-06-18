"""Square (1080x1080) LinkedIn walkthrough video for the MMM project.
Warm deep-teal / gold / coral palette (no blue). Renders slides + an animated
ROI-validation segment; ffmpeg stitches them (see shell after).
Run: python 04_make_video.py"""
import json
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import seaborn as sns
sns.set_theme(style="whitegrid")

V = Path("video"); (V/"bars").mkdir(parents=True, exist_ok=True)
m = json.load(open("outputs/metrics.json"))
# palette
INK="#0f342e"; ACC="#f4b942"; MUT="#9ec7bd"          # teal bg, gold, mint
TEAL="#2a9d8f"; CORAL="#e76f51"; GOLD="#e9c46a"; GREEN="#8ab17d"
CH=["tv","search","social","email"]
up=m["predicted_revenue_uplift_same_budget"]*100; err=m["roi_mean_abs_pct_error"]*100

def card(file, lines):
    sizes=[l[1] for l in lines]; cum=np.cumsum(sizes)-np.array(sizes)
    yp=0.86 - cum/sum(sizes)*0.72
    fig=plt.figure(figsize=(10,10),dpi=108); ax=fig.add_axes([0,0,1,1]); ax.axis("off")
    ax.set_xlim(0,1); ax.set_ylim(0,1)
    ax.add_patch(Rectangle((0.07,0.875),0.13,0.02,color=ACC))
    for (t,s,c,f),y in zip(lines,yp): ax.text(0.07,y,t,fontsize=s,color=c,fontweight=f,va="top")
    fig.savefig(V/file,facecolor=INK); plt.close(fig)

def slide(file, draw, title):
    fig,ax=plt.subplots(figsize=(10,10),dpi=108)
    draw(ax); ax.set_title(title,fontsize=21,fontweight="bold",loc="left",pad=16,color=INK)
    for s in ax.spines.values(): s.set_visible(False)
    fig.savefig(V/file,facecolor="white",bbox_inches="tight"); plt.close(fig)

# 1 title
card("01_title.png",[("MARKETING MIX MODELING",8,ACC,"bold"),
    ("Which marketing",17,"white","bold"),("channels actually pay off?",17,"white","bold"),
    ("",5,"white","normal"),
    ("Measure channel ROI, then reallocate budget",8,MUT,"normal"),
    ("to earn more without spending more",8,MUT,"normal"),
    ("",4,"white","normal"),("Python  .  Kingsley Amegah",7,MUT,"normal")])

# 2 problem
card("02_problem.png",[("THE PROBLEM",8,ACC,"bold"),
    ("Spend is split across TV,",15,"white","bold"),("search, social and email,",15,"white","bold"),
    ("but which ones drive sales?",15,"white","bold"),("",5,"white","normal"),
    ("'Last click' credit is misleading: it ignores",8,MUT,"normal"),
    ("carryover (ads keep working) and saturation",8,MUT,"normal"),
    ("(the 10th ad does far less than the first).",8,MUT,"normal")])

# 3 saturation concept (static)
def d_sat(ax):
    x=np.linspace(0,100,200); y=x**1.6/(x**1.6+40**1.6)
    ax.plot(x,y,color=TEAL,lw=3)
    ax.fill_between(x,y,color=TEAL,alpha=0.12)
    ax.scatter([30],[30**1.6/(30**1.6+40**1.6)],color=CORAL,s=120,zorder=5)
    ax.annotate("more spend here\nbarely moves sales",(80,0.86),color=INK,fontsize=13,ha="center")
    ax.set_xlabel("Spend"); ax.set_ylabel("Sales contribution"); ax.set_yticks([]); ax.set_xticks([])
slide("03_saturation.png",d_sat,"Every channel saturates (diminishing returns)")

# 4 animated ROI validation (bars grow)
xt=np.arange(len(CH)); w=0.38
tru=[m["roi_true"][c] for c in CH]; est=[m["roi_estimated"][c] for c in CH]
prog=np.concatenate([np.linspace(0.05,1,22),np.ones(12)])
for i,pr in enumerate(prog,1):
    fig,ax=plt.subplots(figsize=(10,10),dpi=108)
    ax.bar(xt-w/2,[v*pr for v in tru],w,label="True ROI",color=MUT)
    ax.bar(xt+w/2,[v*pr for v in est],w,label="Model estimate",color=TEAL)
    ax.set_xticks(xt); ax.set_xticklabels(CH,fontsize=14); ax.set_ylim(0,max(tru)*1.15)
    ax.set_ylabel("ROI (revenue per $ spent)"); ax.legend(fontsize=13,loc="upper left")
    ax.set_title(f"The model recovers true channel ROI (within ~{err:.0f}%)",
                 fontsize=21,fontweight="bold",loc="left",pad=16,color=INK)
    for s in ax.spines.values(): s.set_visible(False)
    fig.savefig(V/f"bars/f_{i:03d}.png",facecolor="white"); plt.close(fig)

# 5 budget reallocation (static)
def d_budget(ax):
    cur=[m["alloc_current"][c] for c in CH]; opt=[m["alloc_optimised"][c] for c in CH]
    ax.bar(xt-w/2,cur,w,label="Current spend",color=MUT)
    ax.bar(xt+w/2,opt,w,label="Optimised spend",color=CORAL)
    ax.set_xticks(xt); ax.set_xticklabels(CH,fontsize=14); ax.set_ylabel("Weekly spend ($)")
    ax.legend(fontsize=13)
slide("05_budget.png",d_budget,f"Reallocate the same budget for +{up:.1f}% revenue")

# 6 end
card("06_end.png",[("THE RECOMMENDATION",8,ACC,"bold"),
    ("Shift budget from saturated",15,"white","bold"),("channels into the efficient ones",15,"white","bold"),
    ("",4,"white","normal"),
    (f"Same total spend, about +{up:.1f}% more revenue",9,MUT,"normal"),
    (f"Model fit R-squared {m['model_r2']:.2f}, validated vs ground truth",8,MUT,"normal"),
    ("",4,"white","normal"),
    ("Live: kingsley-amg.github.io/marketing-mix-modeling",7,ACC,"bold"),
    ("Code: github.com/Kingsley-amg/marketing-mix-modeling",7,"white","normal"),
    ("",3,"white","normal"),("Kingsley Amegah . Data Scientist",7,MUT,"normal")])

print("rendered slides +",len(prog),"bar frames")
