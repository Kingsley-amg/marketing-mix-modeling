"""Comprehensive PDF report for the Marketing Mix Modeling project.
Run: python 03_make_report.py -> report/Marketing_Mix_Modeling_Report.pdf"""
import json
from pathlib import Path
from PIL import Image as PILImage
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table,
                                TableStyle, PageBreak, Preformatted, ListFlowable, ListItem)

FIG=Path("outputs"); OUT=Path("report"); OUT.mkdir(exist_ok=True)
m=json.load(open(FIG/"metrics.json")); A="Kingsley Amegah"
INK=colors.HexColor("#1f2a44"); ACC=colors.HexColor("#d1495b"); MUT=colors.HexColor("#5b6573")
ss=getSampleStyleSheet()
body=ParagraphStyle("b",parent=ss["BodyText"],fontSize=10.5,leading=15.5,alignment=TA_JUSTIFY,spaceAfter=8,textColor=colors.HexColor("#222a31"))
h1=ParagraphStyle("h1",parent=ss["Heading1"],fontSize=15,leading=19,textColor=INK,spaceBefore=14,spaceAfter=6)
h2=ParagraphStyle("h2",parent=ss["Heading2"],fontSize=12,leading=16,textColor=ACC,spaceBefore=10,spaceAfter=4)
cap=ParagraphStyle("c",parent=ss["BodyText"],fontSize=8.5,leading=11,textColor=MUT,alignment=TA_CENTER,spaceBefore=3,spaceAfter=12)
codest=ParagraphStyle("code",parent=ss["BodyText"],fontName="Courier",fontSize=7,leading=9,textColor=INK,
   backColor=colors.HexColor("#f4f5f7"),borderColor=colors.HexColor("#e0e3e8"),borderWidth=0.5,borderPadding=5,spaceAfter=12)
def P(t):return Paragraph(t,body)
def H1(t):return Paragraph(t,h1)
def H2(t):return Paragraph(t,h2)
def bl(items):return ListFlowable([ListItem(Paragraph(t,body),value="•") for t in items],bulletType="bullet",leftIndent=14,spaceAfter=8)
def fig(path,c,mh=3.6*inch):
    iw,ih=PILImage.open(path).size; w=6.4*inch; h=w*ih/iw
    if h>mh: h=mh; w=h*iw/ih
    im=Image(str(path),width=w,height=h); im.hAlign="CENTER"; return [im,Paragraph(c,cap)]

re=m["roi_estimated"]; rt=m["roi_true"]; ac=m["alloc_current"]; ao=m["alloc_optimised"]
s=[Spacer(1,1.4*inch),
  Paragraph("BUSINESS ANALYTICS REPORT",ParagraphStyle("k",parent=body,alignment=TA_CENTER,textColor=ACC,fontSize=11)),
  Spacer(1,.15*inch),
  Paragraph("Marketing Mix Modeling",ParagraphStyle("t",parent=ss["Title"],fontSize=26,leading=32,textColor=INK)),
  Spacer(1,.1*inch),
  Paragraph("Measuring channel ROI and optimising the marketing budget",ParagraphStyle("su",parent=ss["Title"],fontSize=13,textColor=MUT,fontName="Helvetica")),
  Spacer(1,1.5*inch),
  Paragraph(f"<b>{A}</b>",ParagraphStyle("a",parent=ss["Title"],fontSize=15,textColor=INK)),
  Paragraph("Data Scientist",ParagraphStyle("r",parent=ss["Title"],fontSize=11,textColor=MUT,fontName="Helvetica")),
  Spacer(1,.3*inch),
  Paragraph("Python &middot; adstock + saturation + regression &middot; budget optimisation &nbsp;|&nbsp; github.com/Kingsley-amg/marketing-mix-modeling",
            ParagraphStyle("f",parent=ss["Title"],fontSize=9,textColor=MUT,fontName="Helvetica")),
  PageBreak()]

s.append(H1("Executive summary"))
s.append(P("Marketing teams spend across many channels without a clear, comparable measure of what each "
           "delivers. This project builds a <b>Marketing Mix Model (MMM)</b> on three years of weekly data to "
           "estimate each channel's return on investment and to recommend how the budget should be reallocated."))
s.append(bl([
  f"The model fits well (R-squared {m['model_r2']:.2f}) and, validated against known ground truth, "
  f"<b>recovers each channel's true ROI to within ~{m['roi_mean_abs_pct_error']*100:.0f}% and in the correct "
  "rank order.</b>",
  f"Estimated ROI: email {re['email']:.1f}x and search {re['search']:.1f}x are the most efficient; "
  f"social {re['social']:.1f}x the least.",
  f"<b>Reallocating the same weekly budget</b> toward the higher-ROI channels is projected to lift revenue by "
  f"<b>{m['predicted_revenue_uplift_same_budget']*100:.1f}%</b> at no extra cost.",
  "Saturation curves show TV and social are near the flat part of their response - extra spend there buys little."]))

s.append(H1("1. Problem"))
s.append(P("<b>Where should the next marketing dollar go?</b> Last-click attribution over-credits lower-funnel "
           "channels and ignores carryover and diminishing returns. The business needs a single, comparable view "
           "of each channel's incremental contribution, plus a concrete budget recommendation."))

s.append(H1("2. Data and method"))
s.append(P("Three years of weekly data (revenue, price, and spend on TV, search, social and email). Because "
           "channel-level spend-and-revenue data is rarely public, a <b>realistic dataset with known ground-truth "
           "effects</b> is used, which lets us verify the model recovers the true ROIs. Each channel's spend is "
           "transformed by <b>adstock</b> (carryover) and a <b>log saturation</b> (diminishing returns), with "
           "hyperparameters chosen by validation R-squared; a bounded regression (media effects constrained "
           "non-negative) decomposes revenue and yields ROI. A constrained optimiser then reallocates the budget. "
           "Full code is in the appendix."))

s.append(H1("3. Results"))
s += fig(FIG/"01_fit.png","Figure 1. The model tracks weekly revenue closely.",2.7*inch)
s += fig(FIG/"02_decomposition.png","Figure 2. Revenue decomposed into baseline, controls and each channel.",2.9*inch)
s.append(H2("3.1 Channel ROI (validated)"))
tbl=Table([["Channel","True ROI","Estimated ROI"]]+[[c.title(), f"{rt[c]:.2f}x", f"{re[c]:.2f}x"] for c in ["tv","search","social","email"]],
          colWidths=[2*inch,1.6*inch,1.6*inch])
tbl.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),INK),("TEXTCOLOR",(0,0),(-1,0),colors.white),
  ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),9.5),
  ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f3f5f7")]),
  ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#d6dbe0")),("ALIGN",(1,0),(-1,-1),"CENTER"),
  ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
s += [tbl, Spacer(1,8)]
s += fig(FIG/"03_roi_validation.png","Figure 3. Estimated vs. true ROI - correct ranking, modest underestimation.",2.9*inch)
s.append(H2("3.2 Saturation and diminishing returns"))
s += fig(FIG/"04_response_curves.png","Figure 4. Response curves; dots mark current average spend.",2.9*inch)

s.append(H1("4. Recommendation: budget reallocation"))
s.append(P(f"Holding the weekly budget fixed at about ${m['budget_total_weekly']:,}, the optimiser moves money "
           f"out of the saturated, lower-ROI channels (TV ${ac['tv']}->${ao['tv']}, social ${ac['social']}->"
           f"${ao['social']}) and into the higher-ROI ones (search ${ac['search']}->${ao['search']}, email "
           f"${ac['email']}->${ao['email']}). This is projected to raise revenue by "
           f"<b>{m['predicted_revenue_uplift_same_budget']*100:.1f}% with no increase in spend.</b>"))
s += fig(FIG/"05_budget_reallocation.png","Figure 5. Current vs. optimised weekly allocation.",2.9*inch)
s.append(bl([
  "<b>Shift budget</b> from TV and social toward search and email.",
  "<b>Stop over-investing</b> in channels on the flat part of their saturation curve.",
  "<b>Test, don't just trust:</b> validate the reallocation with a holdout-region or geo experiment before full roll-out."]))

s.append(H1("5. Limitations"))
s.append(bl([
  "MMM estimates carry real uncertainty (here ~20% error vs truth) and assume the right channels and controls are included.",
  "Correlated spend across channels reduces identifiability; clean, varied spend is essential.",
  "Adstock and saturation forms are assumptions; results should be pressure-tested and, ideally, calibrated with experiments.",
  "This uses simulated data with known effects to demonstrate the method end to end."]))

s.append(H1("6. Conclusion"))
s.append(P("The MMM turns disconnected spend and revenue into a comparable ROI for every channel and a concrete, "
           f"costless way to lift revenue by ~{m['predicted_revenue_uplift_same_budget']*100:.0f}% through "
           "reallocation. Validating against ground truth shows the approach recovers the true ranking and "
           "approximate magnitude of channel effects - while being honest about the uncertainty that always "
           "accompanies marketing measurement."))

s.append(PageBreak()); s.append(H1("Appendix A - Data simulation (01_generate_data.py)"))
s.append(Preformatted(Path("01_generate_data.py").read_text(),codest))
s.append(PageBreak()); s.append(H1("Appendix B - MMM (02_mmm.py)"))
s.append(Preformatted(Path("02_mmm.py").read_text(),codest))

def footer(c,d):
    c.saveState(); c.setStrokeColor(colors.HexColor("#d6dbe0")); c.setLineWidth(.5)
    c.line(.8*inch,.7*inch,letter[0]-.8*inch,.7*inch)
    c.setFont("Helvetica",8); c.setFillColor(MUT)
    c.drawString(.8*inch,.55*inch,f"Marketing Mix Modeling  |  {A}")
    c.drawRightString(letter[0]-.8*inch,.55*inch,f"Page {d.page}"); c.restoreState()

doc=SimpleDocTemplate(str(OUT/"Marketing_Mix_Modeling_Report.pdf"),pagesize=letter,
    leftMargin=.8*inch,rightMargin=.8*inch,topMargin=.8*inch,bottomMargin=.9*inch,
    title="Marketing Mix Modeling",author=A,subject="MMM business analytics report",creator=A)
doc.build(s,onLaterPages=footer)
print("Wrote",OUT/"Marketing_Mix_Modeling_Report.pdf")
