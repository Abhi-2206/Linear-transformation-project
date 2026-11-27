"""Build the two supporting PDFs from the rendered video.

  ../Storyboard.pdf               6-scene storyboard (purpose, visuals, maths, narration, stills)
  ../Script_with_timestamps.pdf   narration to read while recording, with exact start times

Run after build_video.py (it reads build/cues/*.json and grabs stills from the video).
"""
import json
import os
import subprocess
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

from config import STUDENT_ID, STUDENT_NAME
from narration import NARRATION, SCENE_ORDER

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VIDEO = os.path.join(ROOT, "LinearTransformations_Video.mp4")
CUES = os.path.join(HERE, "build", "cues")
STILLS = os.path.join(HERE, "build", "stills")

cues = {s: json.load(open(os.path.join(CUES, s + ".json"))) for s in SCENE_ORDER}
offset, t = {}, 0.0
for s in SCENE_ORDER:
    offset[s] = t
    t += cues[s]["total"]
TOTAL = t


def mmss(x):
    return f"{int(x // 60)}:{x % 60:04.1f}"


def still(scene, k):
    """Frame near the end of cue k of a scene."""
    c = cues[scene]
    ends = c["cues"][1:] + [c["total"]]
    tt = offset[scene] + ends[k] - 0.2
    os.makedirs(STILLS, exist_ok=True)
    out = os.path.join(STILLS, f"{scene}_{k}.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", VIDEO, "-frames:v", "1",
                    "-vf", "scale=640:-1", "-q:v", "3", out], check=True)
    return out


from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

_D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DejaVu", _D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", _D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Oblique", _D + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-BoldOblique", _D + "DejaVuSans-BoldOblique.ttf"))
addMapping("DejaVu", 0, 0, "DejaVu")
addMapping("DejaVu", 1, 0, "DejaVu-Bold")
addMapping("DejaVu", 0, 1, "DejaVu-Oblique")
addMapping("DejaVu", 1, 1, "DejaVu-BoldOblique")

ss = getSampleStyleSheet()
for _st in [x for x in ss.byName.values() if hasattr(x, "fontName")]:
    _st.fontName = "DejaVu-Bold" if "Bold" in _st.fontName or _st.name.startswith(("Heading", "Title")) else "DejaVu"
H1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=20, spaceAfter=4)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=13, spaceBefore=6, spaceAfter=4)
B = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=12.5)
SM = ParagraphStyle("sm", parent=B, fontSize=8.5, leading=11)

# --------------------------------------------------------------------------------------
# Storyboard
# --------------------------------------------------------------------------------------
BOARD = [
    ("1. Hook / Context", ["S0_Title", "S1_Hook"], [("S0_Title", 0), ("S1_Hook", 2)],
     "Opening frame (title, concept, name, ID). A grid with a small house shape; the whole plane "
     "stretches and tilts and the house moves with it, while grid lines stay straight and evenly spaced. "
     "The 2×2 matrix appears: how can four numbers move every point?",
     "The motion shown is x ↦ Ax with A = [[2, −1], [1, 1]] (the same matrix used throughout)."),
    ("2. Concept Introduction", ["S2_Concept"], [("S2_Concept", 1), ("S2_Concept", 3)],
     "Input vector v on one grid, output T(v) on another, joined by an arrow labelled T. The two "
     "linearity rules in a box. Basis vectors î (green) and ĵ (red); the derivation that T(v) is a "
     "combination of T(î) and T(ĵ), i.e. A v. Learning-objective box.",
     "T: R² → R²; T(u+v) = T(u)+T(v), T(cv) = cT(v); î = (1,0), ĵ = (0,1); (x,y) = xî + yĵ ⇒ "
     "T(v) = xT(î) + yT(ĵ) = [T(î) T(ĵ)](x,y)ᵀ = Av."),
    ("3. Visual Intuition", ["S3_Intuition"], [("S3_Intuition", 1), ("S3_Intuition", 2)],
     "Grid with î, ĵ; dashed arrows preview where the columns of A say they will land. The grid is "
     "transformed (faint original stays behind for comparison); origin flashes; three properties listed. "
     "î and ĵ land exactly on the dashed targets.",
     "T(î) = (2, 1) = column 1, T(ĵ) = (−1, 1) = column 2. Origin fixed; lines remain straight, "
     "parallel and evenly spaced."),
    ("4. Worked Example", ["S4_Example"], [("S4_Example", 2), ("S4_Example", 4)],
     "v = (1, 2) drawn as a recipe: one green step along î, two red steps along ĵ. The grid is "
     "transformed and the steps follow, ending at A v. Panel shows the column picture, then the "
     "row-by-row matrix product, then the change in length.",
     "Av = 1(2,1) + 2(−1,1) = (2,1) + (−2,2) = (0,3). Matrix product: 2(1)+(−1)(2) = 0, "
     "1(1)+1(2) = 3. |v| = √5 ≈ 2.24, |Av| = 3."),
    ("5. Interpretation", ["S5_Determinant"], [("S5_Determinant", 1), ("S5_Determinant", 3)],
     "Unit square (gold) becomes the parallelogram on the columns; det computed and the area label "
     "changes to 3. An arc from T(î) to T(ĵ) shows orientation is kept. Gallery of four classic "
     "matrices transforming small grids with their determinants.",
     "det A = (2)(1) − (−1)(1) = 3 = area scale factor; det > 0 keeps orientation, det < 0 flips it. "
     "Rotation 90° and shear: det 1; reflection: det −1; projection: det 0 (plane squashed to a line)."),
    ("6. Summary & Credits", ["S6_Summary"], [("S6_Summary", 0), ("S6_Summary", 1)],
     "Closing frame: three numbered takeaways, references, visual-style credit, music statement, "
     "AI disclosure, student name and ID.",
     "Origin fixed and grid structure kept; columns = images of î, ĵ; determinant = signed area factor."),
]


def storyboard():
    doc = SimpleDocTemplate(os.path.join(ROOT, "Storyboard.pdf"), pagesize=landscape(A4),
                            leftMargin=1.4 * cm, rightMargin=1.4 * cm, topMargin=1.2 * cm, bottomMargin=1.2 * cm)
    el = [Paragraph("Storyboard — Linear Transformations: what a 2 × 2 matrix does to the plane", H1),
          Paragraph(f"M3 Animation Video Project · {escape(STUDENT_NAME)} · {escape(STUDENT_ID)} · "
                    f"final length {mmss(TOTAL)} · 1920×1080, 30 fps · made with Manim (Python)", B),
          Spacer(1, 6),
          Paragraph("<b>Learning objective.</b> By the end of this video, the viewer will be able to carry out "
                    "read a 2 × 2 linear transformation from its matrix (columns = images of î and ĵ), compute where "
                    "any vector lands, and explain how the determinant measures the change in area and orientation.", B),
          Spacer(1, 4),
          Paragraph("<b>Colour code (same in every scene).</b> Green = î and its image · Red = ĵ and its image · "
                    "Yellow = input vector v · Orange = output A v · Blue = the moving grid · Gold = area.", B),
          Spacer(1, 8)]
    for i, (name, scenes, shots, visual, maths) in enumerate(BOARD):
        start = offset[scenes[0]]
        end = offset[scenes[-1]] + cues[scenes[-1]]["total"]
        narr = " ".join(" ".join(NARRATION[s]) for s in scenes)
        imgs = [Image(still(s, k), width=8.2 * cm, height=8.2 * cm * 9 / 16) for s, k in shots]
        left = [Paragraph(f"<b>{name}</b>  <font color='#666666'>({mmss(start)} – {mmss(end)})</font>", H2),
                Paragraph("<b>Visual plan.</b> " + escape(visual), B), Spacer(1, 3),
                Paragraph("<b>Mathematics.</b> " + escape(maths), B), Spacer(1, 3),
                Paragraph("<b>Narration.</b> <i>" + escape(narr) + "</i>", SM)]
        t = Table([[left, imgs]], colWidths=[15.8 * cm, 9.0 * cm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("BOX", (0, 0), (-1, -1), 0.6, colors.grey),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
        el.append(t)
        el.append(PageBreak() if i % 2 == 1 and i < len(BOARD) - 1 else Spacer(1, 10))
    el += [Paragraph("References & credits", H2),
           Paragraph("G. Strang, <i>Introduction to Linear Algebra</i>, 5th ed., Wellesley-Cambridge Press, 2016, Ch. 5 and 8. "
                     "D. C. Lay, S. R. Lay, J. J. McDonald, <i>Linear Algebra and Its Applications</i>, 6th ed., Pearson, 2021, §1.8–1.9, §3.3. "
                     "Grid-transformation visual style inspired by 3Blue1Brown, <i>Essence of Linear Algebra</i>. "
                     "Animation: Manim Community Edition (Python). Music: none. "
                     "AI disclosure: script, storyboard and animation code were drafted with Claude (Anthropic); "
                     "narration recorded by the student; all calculations verified independently (Code/verify_math.py and by hand).", B)]
    doc.build(el)


def script():
    doc = SimpleDocTemplate(os.path.join(ROOT, "Script_with_timestamps.pdf"), pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm)
    TS = ParagraphStyle("ts", parent=B, fontSize=10.5, leading=15)
    el = [Paragraph("Voice-over script with timestamps", H1),
          Paragraph(f"Video length {mmss(TOTAL)}. Each line starts at the time shown, when its visuals begin. "
                    "Read at a relaxed pace (about 150 words per minute); short pauses after each line are built in. "
                    "Tip: play the video muted while recording so you can follow the animation.", B),
          Spacer(1, 10)]
    names = {"S0_Title": "Opening frame", "S1_Hook": "Scene 1 · Hook", "S2_Concept": "Scene 2 · Concept",
             "S3_Intuition": "Scene 3 · Visual intuition", "S4_Example": "Scene 4 · Worked example",
             "S5_Determinant": "Scene 5 · Interpretation: determinant", "S6_Summary": "Scene 6 · Summary & credits"}
    for s in SCENE_ORDER:
        el.append(Paragraph(names[s], H2))
        rows = [[Paragraph(f"<b>{mmss(offset[s] + c)}</b>", TS), Paragraph(escape(txt), TS)]
                for c, txt in zip(cues[s]["cues"], NARRATION[s])]
        t = Table(rows, colWidths=[2.0 * cm, 15.0 * cm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LINEBELOW", (0, 0), (-1, -2), 0.3, colors.lightgrey),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        el.append(t)
    doc.build(el)


if __name__ == "__main__":
    storyboard()
    script()
    print("total", mmss(TOTAL))
