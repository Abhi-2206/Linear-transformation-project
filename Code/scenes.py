"""Manim scenes for "Linear Transformations: what a 2x2 matrix does to the plane".

Render one scene:   manim -qh scenes.py S3_Intuition
Render everything:  python build_video.py

Running example:
    A = [[2, -1],
         [1,  1]]       columns: T(i) = (2, 1),  T(j) = (-1, 1)
    v = (1, 2)  ->  A v = (0, 3)          det A = 2*1 - (-1)*1 = 3

Colour code (same in every scene):
    GREEN  i-hat and its image      RED     j-hat and its image
    YELLOW input vector v           ORANGE  output vector A v
    BLUE   the moving grid          GOLD    area (unit square / parallelogram)
"""
import json
import os

import numpy as np
from manim import *

from config import STUDENT_ID, STUDENT_NAME
from timing import TIMINGS

HERE = os.path.dirname(os.path.abspath(__file__))
CUE_DIR = os.path.join(HERE, "build", "cues")

BG = "#101820"
I_COL, J_COL = GREEN_C, RED_C
V_COL, TV_COL = YELLOW, ORANGE
AREA = GOLD_C
config.background_color = BG

A = [[2, -1], [1, 1]]
A_NP = np.array(A, dtype=float)


# --------------------------------------------------------------------------
# Timing: keep visuals in step with the narration script
# --------------------------------------------------------------------------
class Synced:
    """Mixin. Call self.cue(i) right before the visuals for narration segment i."""

    def init_sync(self):
        self.T = TIMINGS[type(self).__name__]
        self.drift = 0.0
        self.cue_times = []

    def cue(self, i):
        target = self.T["segments"][i]["start"] + self.drift
        now = self.renderer.time
        if target - now > 1 / 30:
            self.wait(target - now)
        elif now - target > 0.05:
            self.drift += now - target
        self.cue_times.append(round(self.renderer.time, 2))

    def pause(self, t):
        if t > 1 / 30:
            self.wait(t)

    def slot(self, i):
        return self.T["segments"][i]["dur"]

    def finish(self):
        target = self.T["total"] + self.drift
        now = self.renderer.time
        if target - now > 1 / 30:
            self.wait(target - now)
        os.makedirs(CUE_DIR, exist_ok=True)
        with open(os.path.join(CUE_DIR, type(self).__name__ + ".json"), "w") as f:
            json.dump({"cues": self.cue_times, "total": round(self.renderer.time, 2)}, f)


def title_bar(text):
    t = Text(text, font_size=40, weight=BOLD).to_edge(UP, buff=0.32)
    line = Line(LEFT * 6.6, RIGHT * 6.6, stroke_width=2, color=GREY_B).next_to(t, DOWN, buff=0.16)
    return VGroup(t, line)


def on_top(m, z=10):
    m.set_z_index(z)
    return m


# --------------------------------------------------------------------------
# A coordinate plane that can be transformed, drawn at a chosen origin/scale
# --------------------------------------------------------------------------
class Kit:
    def __init__(self, origin=(-2.9, -0.55, 0), unit=0.8, xr=12, yr=10):
        self.O = np.array(origin, dtype=float)
        self.u = unit
        self.xr, self.yr = xr, yr

    def P(self, x, y):
        return self.O + self.u * np.array([x, y, 0.0])

    def grid(self, faint=False):
        style = {"stroke_color": GREY_D if faint else BLUE_D,
                 "stroke_width": 1.5 if faint else 2.2,
                 "stroke_opacity": 0.55 if faint else 0.9}
        g = NumberPlane(x_range=[-self.xr, self.xr, 1], y_range=[-self.yr, self.yr, 1],
                        x_length=2 * self.xr * self.u, y_length=2 * self.yr * self.u,
                        background_line_style=style,
                        axis_config={"stroke_color": GREY_B if faint else WHITE,
                                     "stroke_width": 2 if faint else 3,
                                     "stroke_opacity": 0.6 if faint else 1},
                        faded_line_ratio=0)
        return g.shift(self.O - g.c2p(0, 0))

    def vec(self, x, y, color, start=(0, 0), sw=7):
        return Arrow(self.P(*start), self.P(x, y), buff=0, color=color, stroke_width=sw,
                     max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=12,
                     tip_length=0.26)

    def apply(self, M, *mobs, **kw):
        return ApplyMatrix(np.array(M, dtype=float), VGroup(*mobs), about_point=self.O, **kw)


def right_panel(left=1.05):
    """Opaque panel on the right so text never sits on the grid."""
    w = 7.2 - left
    r = Rectangle(width=w, height=8.2, fill_color=BG, fill_opacity=1, stroke_width=0)
    r.move_to([left + w / 2, 0, 0])
    edge = Line([left, -4.1, 0], [left, 3.0, 0], stroke_color=GREY_D, stroke_width=2)
    return on_top(VGroup(r, edge), 5)


def top_strip():
    r = Rectangle(width=14.4, height=1.15, fill_color=BG, fill_opacity=1, stroke_width=0).to_edge(UP, buff=0)
    return on_top(r, 5)


def A_matrix(font_size=44, label=True):
    m = Matrix(A, h_buff=1.0, element_to_mobject_config={"font_size": font_size})
    cols = m.get_columns()
    cols[0].set_color(I_COL)
    cols[1].set_color(J_COL)
    if label:
        g = VGroup(MathTex("A =", font_size=font_size + 4), m).arrange(RIGHT, buff=0.2)
        return g, m
    return m, m


PX = 1.45   # left edge of text in the right panel


def panel_text(tex, y, font_size=40, color=WHITE):
    return on_top(MathTex(tex, font_size=font_size, color=color).move_to([PX, y, 0], aligned_edge=LEFT))


def panel_words(s, y, font_size=28, color=WHITE, **kw):
    return on_top(Text(s, font_size=font_size, color=color, **kw).move_to([PX, y, 0], aligned_edge=LEFT))


def hat_labels(kit, i_pos=(1, 0), j_pos=(0, 1)):
    li = MathTex(r"\hat{\imath}", font_size=44, color=I_COL).move_to(kit.P(*i_pos) + np.array([0.05, -0.38, 0]))
    lj = MathTex(r"\hat{\jmath}", font_size=44, color=J_COL).move_to(kit.P(*j_pos) + np.array([-0.38, 0.05, 0]))
    return li, lj


# ==========================================================================
# Scene 0 - Opening frame
# ==========================================================================
class S0_Title(Synced, Scene):
    def construct(self):
        self.init_sync()
        self.cue(0)
        kit = Kit(origin=(0, -0.85, 0), unit=0.45, xr=4, yr=2)
        g = kit.grid()
        sq = Polygon(kit.P(0, 0), kit.P(1, 0), kit.P(1, 1), kit.P(0, 1), fill_color=AREA,
                     fill_opacity=0.5, stroke_color=AREA, stroke_width=2)
        title = Text("Linear Transformations", font_size=76, weight=BOLD)
        sub = Text("What a 2 × 2 matrix does to the plane", font_size=36, color=GREY_A)
        top = VGroup(title, sub).arrange(DOWN, buff=0.3).to_edge(UP, buff=0.75)
        course = Text("M3 · Linear Algebra and Calculus · Animation Video Project", font_size=26, color=GREY_B)
        who = Text(f"{STUDENT_NAME}   |   {STUDENT_ID}", font_size=32, color=V_COL)
        bottom = VGroup(course, who).arrange(DOWN, buff=0.22).to_edge(DOWN, buff=0.45)
        self.play(Write(title), run_time=1.4)
        self.play(FadeIn(sub, shift=UP * 0.2), Create(g), FadeIn(sq), run_time=1.2)
        self.play(FadeIn(bottom), run_time=0.8)
        self.play(kit.apply([[1, 0.6], [0, 1]], g, sq), run_time=2.0)
        self.finish()


# ==========================================================================
# Scene 1 - Hook: the whole plane moves, but stays a grid
# ==========================================================================
class S1_Hook(Synced, Scene):
    def construct(self):
        self.init_sync()
        kit = Kit(origin=(-1.2, -1.6, 0), unit=0.9, xr=14, yr=10)
        faint = kit.grid(faint=True)
        g = kit.grid()
        pts = [(0.5, 0), (1.5, 0), (1.5, 1), (1, 1.6), (0.5, 1)]
        house = Polygon(*[kit.P(*p) for p in pts], fill_color=V_COL, fill_opacity=0.55,
                        stroke_color=V_COL, stroke_width=4)
        door = Polygon(kit.P(0.85, 0), kit.P(1.15, 0), kit.P(1.15, 0.5), kit.P(0.85, 0.5),
                       fill_color=BG, fill_opacity=0.9, stroke_width=0)
        # --- cue 0
        self.cue(0)
        self.add(faint)
        self.play(Create(g), run_time=1.5)
        self.play(DrawBorderThenFill(house), FadeIn(door), run_time=1.2)
        # --- cue 1
        self.cue(1)
        self.play(kit.apply(A, g, house, door), run_time=4.0)
        # --- cue 2
        self.cue(2)
        grp, m = A_matrix(52)
        box = SurroundingRectangle(grp, color=GREY_B, buff=0.3, fill_color=BG, fill_opacity=0.92, corner_radius=0.1)
        card = on_top(VGroup(box, grp)).to_corner(UR, buff=0.45)
        self.play(FadeIn(card, shift=DOWN * 0.2), run_time=0.9)
        four = Text("just 4 numbers", font_size=30, color=GREY_A)
        four.add_background_rectangle(color=BG, opacity=0.92, buff=0.1)
        on_top(four).next_to(card, DOWN, buff=0.2)
        self.play(FadeIn(four), Circumscribe(m.get_entries(), color=V_COL), run_time=1.4)
        self.pause(max(0.0, self.slot(2) * 0.55 - 2.3))
        q = Text("How can 4 numbers move every point of the plane?", font_size=34, color=V_COL)
        qb = SurroundingRectangle(q, buff=0.25, fill_color=BG, fill_opacity=0.92, stroke_width=0)
        qq = on_top(VGroup(qb, q)).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(qq, shift=UP * 0.2), run_time=0.8)
        self.finish()


# ==========================================================================
# Scene 2 - Concept: definition, basis vectors, matrix columns
# ==========================================================================
class S2_Concept(Synced, Scene):
    def construct(self):
        self.init_sync()
        head = title_bar("What is a linear transformation?")
        self.add(head)
        # --- cue 0: input -> output
        self.cue(0)
        k1 = Kit(origin=(-4.4, 0.35, 0), unit=0.5, xr=2, yr=2)
        k2 = Kit(origin=(1.4, 0.35, 0), unit=0.5, xr=2, yr=2)
        p1, p2 = k1.grid(), k2.grid()
        v_in = k1.vec(1, 1.5, V_COL, sw=5)
        v_out = k2.vec(1.8, 0.6, TV_COL, sw=5)
        l_in = MathTex(r"\mathbf{v}", font_size=42, color=V_COL).next_to(v_in.get_end(), UR, buff=0.08)
        l_out = MathTex(r"T(\mathbf{v})", font_size=42, color=TV_COL).next_to(v_out.get_end(), UR, buff=0.08)
        arr = CurvedArrow(k1.P(2.3, 1.2), k2.P(-2.3, 1.2), angle=-TAU / 6, color=GREY_A)
        tl = MathTex("T", font_size=48).next_to(arr, UP, buff=0.1)
        sig = MathTex(r"T:\ \mathbb{R}^2 \to \mathbb{R}^2", font_size=46).move_to([4.9, 0.35, 0])
        self.play(FadeIn(p1), GrowArrow(v_in), Write(l_in), run_time=1.2)
        self.play(Create(arr), Write(tl), run_time=0.8)
        self.play(FadeIn(p2), GrowArrow(v_out), Write(l_out), run_time=1.2)
        self.play(Write(sig), run_time=0.8)
        # --- cue 1: linearity
        self.cue(1)
        rules = VGroup(
            MathTex(r"T(\mathbf{u} + \mathbf{v}) = T(\mathbf{u}) + T(\mathbf{v})", font_size=44),
            MathTex(r"T(c\,\mathbf{v}) = c\,T(\mathbf{v})", font_size=44),
        ).arrange(RIGHT, buff=1.0).move_to([0, -2.1, 0])
        lab = Text("Linear means:", font_size=30, color=GREY_A).next_to(rules, UP, buff=0.3)
        box = SurroundingRectangle(VGroup(rules, lab), color=BLUE_C, buff=0.25, corner_radius=0.1)
        self.play(FadeIn(lab), Create(box), run_time=0.7)
        for r in rules:
            self.play(Write(r), run_time=1.3)
        # --- cue 2: basis vectors
        self.cue(2)
        self.play(FadeOut(VGroup(p1, p2, v_in, v_out, l_in, l_out, arr, tl, sig, rules, lab, box)), run_time=0.6)
        kb = Kit(origin=(-5.0, -0.4, 0), unit=0.85, xr=2, yr=3)
        gb = kb.grid()
        ih, jh = kb.vec(1, 0, I_COL), kb.vec(0, 1, J_COL)
        li, lj = hat_labels(kb)
        defs = VGroup(
            MathTex(r"\hat{\imath} = \begin{bmatrix}1\\0\end{bmatrix}", font_size=44, color=I_COL),
            MathTex(r"\hat{\jmath} = \begin{bmatrix}0\\1\end{bmatrix}", font_size=44, color=J_COL),
        ).arrange(RIGHT, buff=0.8).move_to([-2.0, 1.55, 0], aligned_edge=LEFT)
        comb = MathTex(r"\begin{bmatrix}x\\y\end{bmatrix} = x\,", r"\hat{\imath}", r" + y\,", r"\hat{\jmath}",
                       font_size=46).next_to(defs, DOWN, buff=0.4).align_to(defs, LEFT)
        comb[1].set_color(I_COL)
        comb[3].set_color(J_COL)
        self.play(FadeIn(gb), GrowArrow(ih), GrowArrow(jh), Write(li), Write(lj), run_time=1.2)
        self.play(Write(defs), run_time=1.2)
        self.play(Write(comb), run_time=1.3)
        # --- cue 3: T(v) = x T(i) + y T(j) = A v
        self.cue(3)
        d1 = MathTex(r"T(\mathbf{v}) = x\,", r"T(\hat{\imath})", r" + y\,", r"T(\hat{\jmath})", font_size=46)
        d1[1].set_color(I_COL)
        d1[3].set_color(J_COL)
        d1.next_to(comb, DOWN, buff=0.45).align_to(defs, LEFT)
        d2 = MathTex(r"= \Bigg[\; T(\hat{\imath}) \;\; T(\hat{\jmath}) \;\Bigg] \begin{bmatrix}x\\y\end{bmatrix}",
                     r"= A\mathbf{v}", font_size=46)
        d2.next_to(d1, DOWN, buff=0.35).align_to(defs, LEFT).shift(RIGHT * 1.6)
        d2[0][2:6].set_color(I_COL)
        d2[0][6:10].set_color(J_COL)
        d2[1].set_color(V_COL)
        note = Text("columns of A = where î and ĵ land", font_size=28, color=GREY_A).next_to(d2, DOWN, buff=0.3).align_to(d1, LEFT)
        self.play(Write(d1), run_time=1.5)
        self.pause(self.slot(3) * 0.35 - 1.5)
        self.play(Write(d2[0]), run_time=1.5)
        self.play(Write(d2[1]), FadeIn(note), run_time=1.0)
        # --- cue 4: learning objective
        self.cue(4)
        txt = Paragraph("Learning objective: by the end of this video you will be able to read a",
                        "transformation from its matrix, compute where any vector lands, and",
                        "explain how the determinant measures the change in area and orientation.",
                        font_size=30, alignment="center", line_spacing=0.9)
        if txt.width > 12.2:
            txt.scale_to_fit_width(12.2)
        bx = SurroundingRectangle(txt, color=GREEN_C, buff=0.22, corner_radius=0.1, fill_color=BG, fill_opacity=1)
        obj = on_top(VGroup(bx, txt)).move_to([0, -0.4, 0])
        self.play(FadeOut(VGroup(gb, ih, jh, li, lj, defs, comb, d1, d2, note)), run_time=0.6)
        self.play(FadeIn(obj, shift=UP * 0.2), run_time=1.2)
        self.finish()


# ==========================================================================
# Scene 3 - Visual intuition: apply A to the grid
# ==========================================================================
class S3_Intuition(Synced, Scene):
    def construct(self):
        self.init_sync()
        kit = Kit()
        faint, g = kit.grid(faint=True), kit.grid()
        ih, jh = kit.vec(1, 0, I_COL), kit.vec(0, 1, J_COL)
        li, lj = hat_labels(kit)
        self.add(faint, right_panel(), top_strip(), on_top(title_bar("Watching A act on the plane")))
        grp, m = A_matrix(48)
        on_top(grp).move_to([PX, 1.75, 0], aligned_edge=LEFT)
        # --- cue 0
        self.cue(0)
        self.play(Create(g), run_time=1.2)
        self.play(GrowArrow(ih), GrowArrow(jh), Write(li), Write(lj), run_time=1.0)
        self.play(FadeIn(grp), run_time=0.8)
        # --- cue 1: where the basis vectors will land
        self.cue(1)
        ti = on_top(MathTex(r"T(\hat{\imath}) = \begin{bmatrix}2\\1\end{bmatrix}", font_size=40, color=I_COL))
        tj = on_top(MathTex(r"T(\hat{\jmath}) = \begin{bmatrix}-1\\1\end{bmatrix}", font_size=40, color=J_COL))
        VGroup(ti, tj).arrange(RIGHT, buff=0.5).move_to([PX, 0.15, 0], aligned_edge=LEFT)
        gi = DashedVMobject(kit.vec(2, 1, I_COL, sw=4), num_dashes=12)
        gj = DashedVMobject(kit.vec(-1, 1, J_COL, sw=4), num_dashes=10)
        self.play(Indicate(m.get_columns()[0], color=I_COL), FadeIn(ti), Create(gi), run_time=1.4)
        self.play(Indicate(m.get_columns()[1], color=J_COL), FadeIn(tj), Create(gj), run_time=1.4)
        # --- cue 2: transform
        self.cue(2)
        li2 = MathTex(r"T(\hat{\imath})", font_size=38, color=I_COL).move_to(kit.P(2, 1) + np.array([0.35, -0.35, 0]))
        lj2 = MathTex(r"T(\hat{\jmath})", font_size=38, color=J_COL).move_to(kit.P(-1, 1) + np.array([-0.5, 0.3, 0]))
        self.play(kit.apply(A, g),
                  Transform(ih, kit.vec(2, 1, I_COL)), Transform(jh, kit.vec(-1, 1, J_COL)),
                  Transform(li, li2), Transform(lj, lj2), run_time=4.0)
        dot = Dot(kit.O, color=WHITE, radius=0.09)
        self.play(FadeIn(dot), Flash(dot, color=WHITE), run_time=0.8)
        facts = VGroup(
            Text("• origin stays fixed", font_size=27),
            Text("• lines stay straight, parallel", font_size=27),
            Text("• even spacing is kept", font_size=27),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([PX, -1.65, 0], aligned_edge=LEFT)
        on_top(facts)
        for f in facts:
            self.play(FadeIn(f, shift=RIGHT * 0.15), run_time=0.6)
            self.pause(0.6)
        # --- cue 3: they landed on the columns
        self.cue(3)
        self.play(FadeOut(gi), FadeOut(gj), Indicate(ih, color=I_COL), Indicate(jh, color=J_COL),
                  Circumscribe(m.get_columns()[0], color=I_COL), Circumscribe(m.get_columns()[1], color=J_COL),
                  run_time=1.6)
        self.finish()


# ==========================================================================
# Scene 4 - Worked example: where does v = (1, 2) land?
# ==========================================================================
class S4_Example(Synced, Scene):
    def construct(self):
        self.init_sync()
        kit = Kit()
        faint, g = kit.grid(faint=True), kit.grid()
        self.add(faint, g, right_panel(), top_strip(), on_top(title_bar("Worked example: A v")))
        # --- cue 0: the vector v
        self.cue(0)
        v = kit.vec(1, 2, V_COL)
        lv = MathTex(r"\mathbf{v}", font_size=44, color=V_COL).next_to(v.get_end(), RIGHT, buff=0.12)
        t0 = panel_text(r"\mathbf{v} = \begin{bmatrix}1\\2\end{bmatrix}", 2.05, 42, V_COL)
        self.play(GrowArrow(v), Write(lv), Write(t0), run_time=1.3)
        # --- cue 1: recipe 1 i + 2 j
        self.cue(1)
        s1 = kit.vec(1, 0, I_COL, start=(0, 0))
        s2 = kit.vec(1, 1, J_COL, start=(1, 0))
        s3 = kit.vec(1, 2, J_COL, start=(1, 1))
        t1 = panel_text(r"\mathbf{v} = 1\,\hat{\imath} + 2\,\hat{\jmath}", 1.1, 42)
        t1[0][3:5].set_color(I_COL)
        t1[0][7:9].set_color(J_COL)
        self.play(v.animate.set_opacity(0.35), Write(t1), run_time=0.8)
        self.play(GrowArrow(s1), run_time=0.7)
        self.play(GrowArrow(s2), run_time=0.6)
        self.play(GrowArrow(s3), run_time=0.6)
        # --- cue 2: transform and follow the same recipe
        self.cue(2)
        tv = kit.vec(0, 3, TV_COL)
        ltv = MathTex(r"A\mathbf{v}", font_size=44, color=TV_COL).next_to(kit.P(0, 3), RIGHT, buff=0.15)
        self.play(kit.apply(A, g),
                  Transform(s1, kit.vec(2, 1, I_COL, start=(0, 0))),
                  Transform(s2, kit.vec(1, 2, J_COL, start=(2, 1))),
                  Transform(s3, kit.vec(0, 3, J_COL, start=(1, 2))),
                  Transform(v, tv.copy().set_opacity(0.35)), FadeOut(lv), run_time=3.5)
        t2 = panel_text(r"A\mathbf{v} = 1\begin{bmatrix}2\\1\end{bmatrix} + 2\begin{bmatrix}-1\\1\end{bmatrix}", 0.0, 40)
        t2[0][4:7].set_color(I_COL)
        t2[0][8:14].set_color(J_COL)
        t3 = panel_text(r"= \begin{bmatrix}2\\1\end{bmatrix} + \begin{bmatrix}-2\\2\end{bmatrix} = \begin{bmatrix}0\\3\end{bmatrix}", -1.25, 40)
        t3[0][-5:].set_color(TV_COL)
        self.play(Write(t2), run_time=1.6)
        self.play(Write(t3), run_time=1.6)
        self.play(GrowArrow(tv), Write(ltv), run_time=0.8)
        # --- cue 3: matrix product
        self.cue(3)
        self.play(FadeOut(VGroup(t1, t2, t3)), run_time=0.5)
        prod = MathTex(r"\begin{bmatrix}2&-1\\1&1\end{bmatrix}\begin{bmatrix}1\\2\end{bmatrix}", font_size=40)
        prod2 = MathTex(r"= \begin{bmatrix}2(1)+(-1)(2)\\1(1)+1(2)\end{bmatrix}", font_size=40)
        prod3 = MathTex(r"= \begin{bmatrix}0\\3\end{bmatrix}", font_size=44, color=TV_COL)
        on_top(prod).move_to([PX, 0.85, 0], aligned_edge=LEFT)
        on_top(prod2).move_to([PX, -0.55, 0], aligned_edge=LEFT)
        on_top(prod3).next_to(prod2, RIGHT, buff=0.25)
        if prod3.get_right()[0] > 7.0:
            VGroup(prod2, prod3).scale_to_fit_width(7.0 - PX).move_to([PX, -0.55, 0], aligned_edge=LEFT)
        self.play(Write(prod), run_time=1.2)
        self.play(Write(prod2), run_time=2.0)
        self.play(Write(prod3), Indicate(tv, color=TV_COL), run_time=1.2)
        # --- cue 4: length and direction changed
        self.cue(4)
        ghost = DashedVMobject(kit.vec(1, 2, V_COL, sw=4).shift(ORIGIN), num_dashes=10)
        lens = VGroup(
            MathTex(r"\|\mathbf{v}\| = \sqrt{5} \approx 2.24", font_size=36, color=V_COL),
            MathTex(r"\|A\mathbf{v}\| = 3", font_size=36, color=TV_COL),
        ).arrange(RIGHT, buff=0.6)
        on_top(lens).move_to([PX, -1.95, 0], aligned_edge=LEFT)
        lt = panel_words("new length, new direction", -2.85, 26, GREY_A)
        self.play(Create(ghost), run_time=0.8)
        self.play(FadeIn(lens), FadeIn(lt), run_time=1.0)
        self.finish()


# ==========================================================================
# Scene 5 - Interpretation: determinant = area scale, sign = orientation
# ==========================================================================
class S5_Determinant(Synced, Scene):
    def construct(self):
        self.init_sync()
        kit = Kit()
        faint, g = kit.grid(faint=True), kit.grid()
        ih, jh = kit.vec(1, 0, I_COL), kit.vec(0, 1, J_COL)
        sq = Polygon(kit.P(0, 0), kit.P(1, 0), kit.P(1, 1), kit.P(0, 1), fill_color=AREA, fill_opacity=0.55,
                     stroke_color=AREA, stroke_width=3)
        panel, strip, head = right_panel(), top_strip(), on_top(title_bar("Area and orientation: the determinant"))
        self.add(faint, g, panel, strip, head)
        # --- cue 0: unit square -> parallelogram
        self.cue(0)
        a1 = MathTex(r"\text{area} = 1", font_size=34, color=AREA).next_to(sq, RIGHT, buff=0.15)
        self.play(FadeIn(sq), GrowArrow(ih), GrowArrow(jh), Write(a1), run_time=1.3)
        p0 = panel_words("unit square → parallelogram", 2.0, 26, AREA)
        self.play(FadeIn(p0), run_time=0.5)
        self.pause(self.slot(0) * 0.35 - 1.8)
        self.play(kit.apply(A, g, sq), Transform(ih, kit.vec(2, 1, I_COL)), Transform(jh, kit.vec(-1, 1, J_COL)),
                  FadeOut(a1), run_time=3.5)
        # --- cue 1: det formula
        self.cue(1)
        d1 = panel_text(r"\det A = \begin{vmatrix}2&-1\\1&1\end{vmatrix}", 0.9, 42)
        d2 = panel_text(r"= (2)(1) - (-1)(1) = 3", -0.35, 42)
        d2[0][-1].set_color(AREA)
        a3 = MathTex(r"\text{area} = 3", font_size=32, color=AREA).move_to(kit.P(0.5, 1.15))
        a3.add_background_rectangle(color=BG, opacity=0.7)
        self.play(Write(d1), run_time=1.2)
        self.play(Write(d2), run_time=1.6)
        self.play(FadeIn(a3, scale=1.3), run_time=0.8)
        sc = panel_words("every area is multiplied by 3", -1.3, 26, AREA)
        self.play(FadeIn(sc), run_time=0.6)
        # --- cue 2: orientation
        self.cue(2)
        ang_i = np.arctan2(1, 2)
        ang_j = np.arctan2(1, -1)
        arc = Arc(radius=0.5, start_angle=ang_i, angle=ang_j - ang_i, arc_center=kit.O, color=WHITE, stroke_width=4)
        arc.add_tip(tip_length=0.2)
        o1 = panel_words("det > 0: orientation kept", -2.2, 28, GREEN_C)
        o2 = panel_words("det < 0: orientation flips", -2.85, 28, RED_C)
        self.play(Create(arc), run_time=1.2)
        self.play(FadeIn(o1), run_time=0.6)
        self.pause(self.slot(2) * 0.5 - 1.8)
        self.play(FadeIn(o2), run_time=0.6)
        # --- cue 3: gallery of four classic transformations
        self.cue(3)
        self.play(FadeOut(Group(*self.mobjects)), run_time=0.7)
        head2 = title_bar("Four classic transformations")
        self.add(head2)
        specs = [
            ("Rotation 90°", [[0, -1], [1, 0]], "1", GREEN_C),
            ("Shear", [[1, 1], [0, 1]], "1", GREEN_C),
            ("Reflection", [[1, 0], [0, -1]], "-1", RED_C),
            ("Projection", [[1, 0], [0, 0]], "0", GREY_A),
        ]
        cells, anims, dets = [], [], []
        for k, (name, M, d, col) in enumerate(specs):
            cx = -5.3 + k * 3.55
            mk = Kit(origin=(cx, -0.85, 0), unit=0.72, xr=1.5, yr=1.5)
            mg = mk.grid()
            msq = Polygon(mk.P(0, 0), mk.P(1, 0), mk.P(1, 1), mk.P(0, 1), fill_color=AREA, fill_opacity=0.6,
                          stroke_color=AREA, stroke_width=2)
            mi, mj = mk.vec(1, 0, I_COL, sw=6), mk.vec(0, 1, J_COL, sw=6)
            nm = Text(name, font_size=28, weight=BOLD).move_to([cx, 2.05, 0])
            mat = Matrix(M, h_buff=0.75, element_to_mobject_config={"font_size": 34}).scale(0.85).next_to(nm, DOWN, buff=0.2)
            dl = MathTex(r"\det = " + d, font_size=40, color=col).move_to([cx, -2.9, 0])
            cells.append(VGroup(mg, msq, mi, mj, nm, mat))
            Mi = np.array(M, dtype=float)
            new_i = Mi @ np.array([1.0, 0.0])
            new_j = Mi @ np.array([0.0, 1.0])
            ai = [mk.apply(M, mg, msq)]
            ai.append(Transform(mi, mk.vec(*new_i, I_COL, sw=6)) if np.linalg.norm(new_i) > 0 else FadeOut(mi))
            ai.append(Transform(mj, mk.vec(*new_j, J_COL, sw=6)) if np.linalg.norm(new_j) > 0 else FadeOut(mj))
            anims.append(ai)
            dets.append(dl)
        self.play(LaggedStart(*[FadeIn(c) for c in cells], lag_ratio=0.15), run_time=1.2)
        self.play(*anims[0], *anims[1], run_time=2.2)
        self.play(FadeIn(dets[0]), FadeIn(dets[1]), run_time=0.6)
        self.play(*anims[2], run_time=1.8)
        self.play(FadeIn(dets[2]), run_time=0.5)
        self.play(*anims[3], run_time=1.8)
        self.play(FadeIn(dets[3]), run_time=0.5)
        self.finish()


# ==========================================================================
# Scene 6 - Summary & credits (closing frame)
# ==========================================================================
class S6_Summary(Synced, Scene):
    def construct(self):
        self.init_sync()
        head = title_bar("Summary")
        self.add(head)
        items = [
            ("1", "A linear map fixes the origin; grid lines stay straight, parallel, evenly spaced."),
            ("2", "Columns of A = images of î and ĵ, so A v is a combination of the columns."),
            ("3", "det A = area scale factor; its sign tells whether orientation flips."),
        ]
        rows = VGroup()
        for n, s in items:
            badge = VGroup(Circle(0.28, color=V_COL, fill_opacity=0.2), Text(n, font_size=28, color=V_COL))
            rows.add(VGroup(badge, Text(s, font_size=27)).arrange(RIGHT, buff=0.35))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.32).next_to(head, DOWN, buff=0.4)
        if rows.width > 13.0:
            rows.scale_to_fit_width(13.0)
        rows.set_x(0)
        # --- cue 0
        self.cue(0)
        per = (self.slot(0) - 0.8) / 3
        for r in rows:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.8)
            self.pause(per - 0.8)
        # --- cue 1: credits
        self.cue(1)
        sep = Line(LEFT * 6.6, RIGHT * 6.6, stroke_width=1.5, color=GREY_B).next_to(rows, DOWN, buff=0.45)
        cred = VGroup(
            Text("References", font_size=26, weight=BOLD, color=GREY_A),
            Text("G. Strang, Introduction to Linear Algebra, 5th ed., Wellesley-Cambridge Press, 2016 (Ch. 5, 8).", font_size=20),
            Text("D. C. Lay, S. R. Lay, J. J. McDonald, Linear Algebra and Its Applications, 6th ed., Pearson, 2021 (§1.8–1.9, §3.3).", font_size=20),
            Text("Grid-transformation visual style inspired by 3Blue1Brown, \"Essence of Linear Algebra\" (YouTube series).", font_size=20),
            Text("Tools: Manim Community Edition (Python) for all animation.   Music: none.", font_size=20),
            Text("AI disclosure: script, storyboard and animation code drafted with Claude (Anthropic);", font_size=20, color=TV_COL),
            Text("narration recorded by the student; all calculations checked independently.", font_size=20, color=TV_COL),
            Text(f"{STUDENT_NAME}   |   {STUDENT_ID}", font_size=26, color=V_COL),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(sep, DOWN, buff=0.3).align_to(rows, LEFT)
        cred[-1].shift(DOWN * 0.12)
        if cred.width > 13.0:
            cred.scale_to_fit_width(13.0).align_to(rows, LEFT)
        self.play(Create(sep), FadeIn(cred, shift=UP * 0.2), run_time=1.2)
        self.finish()
