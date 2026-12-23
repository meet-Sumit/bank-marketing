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
    page("Which follow-up limits merit a trial?",
         "Six leads overall in one scenario. Four leads among records without previous contact.",
         "Keep current practice. Confirm costs and recruitment capacity before testing a pause.")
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
         "At six, 4,355 fewer attempts and 92 fewer subscriptions fall above the limit than at five.")
    for i, values in enumerate([("Limit", "Rows affected", "Subscriptions", "Excess calls", "Workload")] +
                               [(str(k), f"{a:,}", f"{s:,}", f"{e:,}", f"{e/attempts:.2%}") for k,a,s,e in scenarios]):
        y = 177+42*i
        if i == 3:
            box(43, y-20, 874, 40, PALE)
        for x, value in zip([57,168,370,575,758], values):
            label(x, y, value, 16, TEAL if i==3 else NAVY, i in (0,3))
    segment = {(r["prior"],int(r["k"])):float(r["net"]) for r in query(12)}
    net = {k:e*.5-w*25 for k,a,w,e in scenarios}
    assert max(net,key=net.get)==6 and net[6]-net[5]==122.5
    assert segment["none",4]==4857.5 and max(segment["prior",k] for k in net)<0
    page("History changes the ranking",
         "Assume 50% of excess calls avoided, 25% of exposed wins lost and 100 call costs per win.",
         "Treat these as scenarios. A change in assumptions can reverse the ranking.")
    rows([("All observations   /   Six leads by 122.5 units", "Six yields 4,375.5 versus 4,253 at five. That narrow lead depends on the loss assumption."),
          ("No previous contact   /   Four leads", "At four, 25,815 excess attempts and 322 exposed wins imply 4,857.5 net call-cost units."),
          ("Previous contact   /   Keep current practice", "All five limits are negative. Even seven gives minus 49.5 units against zero for no change.")])
    page("How much risk can the business absorb?",
         "At five, half of 21,156 excess attempts gives 10,578 call costs of potential benefit.",
         "Obtain actual handling costs and margins. The data records only last-contact duration.")
    rows([("63.25 subscriptions at risk in the illustration", "One quarter of 253 is an expected loss under the assumption. Actual losses are unknown."),
          ("Break-even contribution   /   167.24 call costs", "Divide 10,578 by 63.25. Above this value the assumed lost contribution outweighs the benefit."),
          ("At 250 call costs per subscription", "Net value falls to ?5,234.5 units. The model excludes fixed and implementation costs.")])
    page("Check recruitment before a pilot",
         "A quick yes can end outreach early. These historical groups cannot measure a causal effect.",
         "Require acceptable response, lower workload, positive net value and safe outcomes.")
    rows([("Log eligibility and consent", "Only 5,491 no-history rows exceeded four calls. These are observations, not unique recruits."),
          ("Size the trial with local rates", "At 6% response, equal rates and a one-point margin, plan for about 8,854 people per arm."),
          ("Randomize once per eligible person", "Compare a pause with usual outreach. Track 30-day outcomes, opt-outs and complaints.")])

    pdf, ppt = OUT / "Briefing.pdf", OUT / "Campaign_Review.pptx"
    a, b = pdf.with_suffix(".pdf.tmp"), ppt.with_suffix(".pptx.tmp")
    with PdfPages(a) as stream:
        for fig in pages:
            stream.savefig(fig)
    deck.save(str(b))
    reader = PdfReader(str(a))
    assert len(reader.pages) == len(Presentation(str(b)).slides) == 6
    for p, token in zip(reader.pages, ["21,156", "34.4%", "4,355", "4,857.5", "5,234.5", "Randomize"]):
        assert token in p.extract_text(), token
    a.replace(pdf)
    b.replace(ppt)
    print("Verified six PDF pages and six editable slides")


if __name__ == "__main__":
    build()
