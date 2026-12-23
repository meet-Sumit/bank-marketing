"""Build the executive PDF and editable slides from saved SQL evidence."""
from pathlib import Path
import csv
import os
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent / "packages"))
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache/mpl"))
from matplotlib.figure import Figure
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.dml.color import RGBColor
from pypdf import PdfReader

OUT = ROOT / "reports"
NAVY, TEAL, INK, PALE = "102C44", "00786D", "304D61", "EAF3F4"


def query(i):
    with (ROOT / f"_internal/evidence/sql/Q{i:02}.csv").open() as source:
        return list(csv.DictReader(source))


def build():
    baseline, = query(1)
    n, attempts, wins = [int(baseline[k]) for k in ("n", "attempts", "wins")]
    scenarios = [tuple(int(row[k]) for k in ("k", "affected", "wins", "excess"))
                 for row in query(26)]
    assert (n, attempts, wins) == (45211, 124956, 5289)
    assert scenarios[2] == (5, 4355, 253, 21156)
    deck = Presentation()
    deck.slide_width, deck.slide_height = Pt(960), Pt(540)
    pages = []

    def box(x, y, w, h, color):
        fig.add_artist(Rectangle((x/960, 1-(y+h)/540), w/960, h/540,
                                 transform=fig.transFigure, color="#"+color, lw=0))
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(x), Pt(y), Pt(w), Pt(h))
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor.from_string(color)
        shape.line.fill.background()
        shape.shadow.inherit = False

    def label(x, y, text, size=16, color=INK, bold=False, width=None):
        artist = fig.text(x/960, 1-y/540, text, fontsize=size, color="#"+color,
                          va="center", weight="bold" if bold else "normal")
        limit = width or 930-x
        assert artist.get_window_extent(renderer).width <= limit, text
        frame = slide.shapes.add_textbox(Pt(x), Pt(y-size), Pt(limit), Pt(2*size)).text_frame
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
        frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        frame.word_wrap = False
        frame.auto_size = None
        run = frame.paragraphs[0].add_run()
        run.text = text
        run.font.name, run.font.size, run.font.bold = "Arial", Pt(size), bold
        run.font.color.rgb = RGBColor.from_string(color)

    def page(title, subtitle, takeaway):
        nonlocal fig, slide, renderer
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        fig = Figure(figsize=(960/72, 540/72), dpi=72)
        renderer = FigureCanvasAgg(fig).get_renderer()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        pages.append(fig)
        box(0, 0, 960, 7, TEAL)
        label(44, 38, f"BANK MARKETING     /     OPERATIONS REVIEW                                  {len(pages):02}   /   06", 12, TEAL, True)
        label(44, 84, title, 30, NAVY, True)
        label(44, 126, subtitle)
        box(42, 428, 876, 55, NAVY)
        label(58, 455, takeaway, 15, "FFFFFF", True)
        label(44, 510, "Source   /   UCI Bank Marketing    •    Moro, Rita & Cortez (2014)    •    CC BY 4.0    •    doi.org/10.24432/C5K306", 11)

    def rows(items):
        for i, (name, description) in enumerate(items):
            y = 194 + 86*i
            box(44, y-28, 5, 56, TEAL)
            label(66, y-12, name, 19, NAVY, True)
            label(66, y+16, description, 15)

    fig = slide = renderer = None
    page("Should follow-up stop after five attempts?",
         "Test a pause in outbound calls for eligible people after five unsuccessful attempts.",
         "Keep current practice until a controlled pilot measures the effect on subscriptions.")
    rows([(f"{attempts:,} attempts", f"{n:,} campaign observations produced {wins:,} term-deposit subscriptions ({wins/n:.2%})."),
          ("21,156 attempts above five", "These attempts account for 16.93% of recorded workload across the campaign."),
          ("253 observed subscriptions", "We cannot tell how many of these outcomes would change under a stopping rule.")])
    page("Where does the workload fall?",
         "Share of all attempts (teal) and all subscriptions (navy) by attempts per observation.",
         "The 6+ group accounts for 34.4% of attempts and 4.8% of subscriptions.")
    for i, band in enumerate(("1-2", "3-5", "6+")):
        y = 179+i*82
        label(55, y+21, band, 19, NAVY, True)
        for j, (q, key, total, color) in enumerate([(5,"attempts",attempts,TEAL),(21,"wins",wins,NAVY)]):
            share = int(next(r[key] for r in query(q) if r["frequency"] == band))/total
            w = 785*share
            box(145, y+j*26, w, 18, color)
            label(155+w, y+j*26+9, f"{share:.1%}", 14, color, True)
    page("What changes with the threshold?",
         "Count attempts above each limit and subscriptions on observations that cross it.",
         "Moving from five to four includes 6,119 more attempts and 139 more subscriptions.")
    for i, values in enumerate([("Limit", "Rows affected", "Subscriptions", "Excess calls", "Workload")] +
                               [(str(k), f"{a:,}", f"{s:,}", f"{e:,}", f"{e/attempts:.2%}") for k,a,s,e in scenarios]):
        y = 177+42*i
        if i == 3:
            box(43, y-20, 874, 40, PALE)
        for x, value in zip([57,168,370,575,758], values):
            label(x, y, value, 16, TEAL if i==3 else NAVY, i in (0,3))
    page("Why the pattern needs a pilot",
         "The dataset summarizes campaign observations. It does not show a sequence of call outcomes.",
         "Compare randomly assigned policies before changing how agents follow up.")
    rows([("Selection", "Harder-to-reach people may receive more attempts. A quick yes may end outreach early."),
          ("Timing", "Duration describes only the last contact. It cannot measure total handling time."),
          ("Identity", "A row number identifies an observation. A pilot needs stable IDs to avoid repeat enrollment.")])
    page("The financial result depends on margin",
         "Illustration only. Assume half the excess calls disappear and 25% of exposed subscriptions are lost.",
         "Measure actual call costs, contribution and implementation costs before budgeting.")
    rows([("10,578 call costs avoided", "Half of 21,156 attempts. The assumed loss is 0.25 × 253 = 63.25 expected subscriptions."),
          ("+4,253 call-cost units", "At 100 call costs per subscription, the calculation is 10,578 − 63.25 × 100."),
          ("−5,234.5 call-cost units", "At 250 call costs per subscription, lost contribution exceeds avoided workload costs.")])
    page("Approve a feasibility study first",
         "Start with people eligible for another call after five unsuccessful attempts. Respect all opt-outs.",
         "Advance only if response stays within tolerance, workload falls and net value improves.")
    rows([("Operations   /   Confirm eligibility", "Log consent, timestamps and outcomes. Exclude completed decisions and duplicate enrollments."),
          ("Analytics   /   Randomize once per person", "Split 1:1 within channel and history groups. Compare a pause with usual permitted outreach."),
          ("Risk   /   Define the decision rule", "Predefine response tolerance, sample size and follow-up. Track complaints and opt-outs.")])

    pdf, ppt = OUT / "Briefing.pdf", OUT / "Campaign_Review.pptx"
    a, b = pdf.with_suffix(".pdf.tmp"), ppt.with_suffix(".pptx.tmp")
    with PdfPages(a) as stream:
        for fig in pages:
            stream.savefig(fig)
    deck.save(str(b))
    reader = PdfReader(str(a))
    assert len(reader.pages) == len(Presentation(str(b)).slides) == 6
    for p, token in zip(reader.pages, ["21,156", "34.4%", "4,355", "Selection", "5,234.5", "Randomize"]):
        assert token in p.extract_text(), token
    a.replace(pdf)
    b.replace(ppt)
    print("Verified six PDF pages and six editable slides")


if __name__ == "__main__":
    build()
