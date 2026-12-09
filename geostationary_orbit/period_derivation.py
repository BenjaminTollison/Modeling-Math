"""
Deriving the period of an orbit, T = 2*pi*sqrt(a^3/mu), following
Bate, Mueller & White (BMW), Sec. 1.5.3, 1.7.1 and 1.7.2.

Part 1 explains the ellipse's elements: the foci F and F', a, c, b and p.
Part 2 derives the period from angular momentum and swept area.
Part 3 shows the punchline: the period depends only on a.

LaTeX-free (uses Text only), like scenes.py.

    uv run manim -pql period_derivation.py OrbitPeriodDerivation
"""

from __future__ import annotations

import numpy as np
from manim import *
from orbital_mechanics import solve_kepler

# --- colours for each element, reused in the text so eye can match them ---
C_F = BLUE  # prime focus / Earth
C_FV = GRAY_B  # vacant focus
C_A = YELLOW  # a
C_C = RED_C  # c
C_B = GREEN_C  # b
C_P = PURPLE_B  # p
C_SAT = WHITE

PANEL_LEFT = 0.35  # left edge of the text panel (x)
PANEL_TOP = 2.55  # top of the text panel (y)
PANEL_MAX_W = config.frame_width / 2 - PANEL_LEFT - 0.3


def txt(s, size=28, color=WHITE, **kw):
    return Text(s, font_size=size, color=color, **kw)


def ref(s):
    return Text(s, font_size=18, color=GRAY_B, slant=ITALIC)


class OrbitPeriodDerivation(Scene):
    # Ellipse used in parts 1 and 2 (scene units)
    a = 2.6
    e = 0.6

    # ------------------------------------------------------------------ setup
    def setup(self):
        self.c = self.a * self.e
        self.b = self.a * np.sqrt(1 - self.e**2)
        self.p = self.a * (1 - self.e**2)
        self.C = np.array([-3.4, -0.45, 0])  # centre of the ellipse
        self.F = self.C + RIGHT * self.c  # prime focus (Earth)
        self.Fv = self.C + LEFT * self.c  # vacant focus
        self.panel = VGroup()

    def pt_E(self, E, a=None, e=None, center=None):
        """Point on the ellipse at eccentric anomaly E (periapsis on the right)."""
        a = self.a if a is None else a
        e = self.e if e is None else e
        center = self.C if center is None else center
        b = a * np.sqrt(1 - e**2)
        return center + np.array([a * np.cos(E), b * np.sin(E), 0])

    def pt_M(self, M, **kw):
        """Point on the ellipse at mean anomaly M, i.e. Kepler-timed motion."""
        e = kw.get("e", self.e)
        return self.pt_E(float(solve_kepler(np.mod(M, TAU), e)), **kw)

    def show_panel(self, *lines, run_time=1.0, lag=0.25):
        """Replace the right-hand text panel."""
        new = VGroup(*lines).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        if new.width > PANEL_MAX_W:
            new.scale_to_fit_width(PANEL_MAX_W)
        new.move_to([PANEL_LEFT, PANEL_TOP, 0], aligned_edge=UL)
        if len(self.panel):
            self.play(FadeOut(self.panel), run_time=0.5)
        self.play(
            LaggedStart(*[FadeIn(m, shift=RIGHT * 0.2) for m in new], lag_ratio=lag),
            run_time=run_time * len(new) ** 0.5,
        )
        self.panel = new
        return new

    def add_to_panel(self, *lines):
        """Append lines below the current panel."""
        for line in lines:
            if line.width > PANEL_MAX_W:
                line.scale_to_fit_width(PANEL_MAX_W)
            line.next_to(self.panel, DOWN, buff=0.28, aligned_edge=LEFT)
            self.play(FadeIn(line, shift=RIGHT * 0.2))
            self.panel.add(line)

    # -------------------------------------------------------------- construct
    def construct(self):
        self.intro()
        self.foci()
        self.semi_major_axis()
        self.focal_distance_c()
        self.semi_minor_axis()
        self.semi_latus_rectum()
        self.derive_period()
        self.only_a_matters()

    # ---------------------------------------------------------------- 0 intro
    def intro(self):
        title = Text("Where does the orbital period come from?", font_size=38)
        goal = txt("T = 2π √(a³ / μ)", 48, C_A)
        sub = txt("First the geometry of the ellipse, then the derivation.", 26, GRAY_A)
        src = ref("Following Bate, Mueller & White, Sec. 1.5 and 1.7")
        grp = VGroup(title, goal, sub, src).arrange(DOWN, buff=0.45)
        self.play(Write(title))
        self.play(FadeIn(goal, scale=1.2))
        self.play(FadeIn(sub), FadeIn(src))
        self.wait(1.5)
        self.play(
            FadeOut(VGroup(goal, sub, src)),
            title.animate.scale(0.75).to_edge(UP, buff=0.25),
        )
        self.title = title

        self.ellipse = Ellipse(
            width=2 * self.a, height=2 * self.b, color=WHITE, stroke_width=3
        ).move_to(self.C)
        self.play(Create(self.ellipse), run_time=1.5)

    # ------------------------------------------------------------- 1 the foci
    def foci(self):
        F, Fv = self.F, self.Fv
        self.F_dot = Dot(F, radius=0.13, color=C_F)
        self.F_lab = txt("F", 26, C_F).next_to(self.F_dot, UR, buff=0.04)
        self.Fv_dot = Circle(radius=0.08, color=C_FV, stroke_width=3).move_to(Fv)
        self.Fv_lab = txt("F′", 26, C_FV).next_to(self.Fv_dot, UL, buff=0.04)

        self.show_panel(
            txt("1. The two foci", 32, C_F),
            txt("Prime focus F: the central body\n(Earth) sits here.", 26),
            txt("Vacant focus F′: nothing is there,\nbut it fixes the shape.", 26),
        )
        self.play(GrowFromCenter(self.F_dot), FadeIn(self.F_lab))
        self.play(GrowFromCenter(self.Fv_dot), FadeIn(self.Fv_lab))

        # Pins and thread: r + r' is constant
        M = ValueTracker(0.0)
        sat = always_redraw(
            lambda: Dot(self.pt_M(M.get_value()), radius=0.08, color=C_SAT)
        )
        r_line = always_redraw(
            lambda: Line(F, sat.get_center(), color=C_F, stroke_width=3)
        )
        rv_line = always_redraw(
            lambda: Line(Fv, sat.get_center(), color=C_FV, stroke_width=3)
        )

        def readout():
            s = sat.get_center()
            r, rv = np.linalg.norm(s - F), np.linalg.norm(s - Fv)
            return (
                VGroup(
                    txt(f"r  = {r:4.2f}", 24, C_F),
                    txt(f"r′ = {rv:4.2f}", 24, C_FV),
                    txt(f"r + r′ = {r + rv:4.2f}", 24, C_A),
                )
                .arrange(DOWN, aligned_edge=LEFT, buff=0.1)
                .to_corner(DL, buff=0.35)
            )

        nums = always_redraw(readout)

        self.add_to_panel(
            txt(
                "Pins and thread: wherever the satellite\nis, r + r′ stays the same.",
                26,
            ),
        )
        self.play(FadeIn(sat), Create(r_line), Create(rv_line), FadeIn(nums))
        self.play(M.animate.set_value(TAU), run_time=7, rate_func=linear)
        self.add_to_panel(
            VGroup(txt("r + r′ = 2a", 30, C_A), ref("(1.7-1)")).arrange(RIGHT, buff=0.3)
        )
        self.wait()
        self.play(FadeOut(VGroup(sat, r_line, rv_line, nums)))

    # -------------------------------------------------------------- 2 axis a
    def semi_major_axis(self):
        C, a = self.C, self.a
        peri, apo = C + RIGHT * a, C + LEFT * a
        axis = DashedLine(apo, peri, color=GRAY, stroke_width=2)
        center = Dot(C, radius=0.05, color=GRAY_A)
        peri_lab = txt("periapsis", 18, GRAY_A).next_to(peri, DL, buff=0.08)
        apo_lab = txt("apoapsis", 18, GRAY_A).next_to(apo, DR, buff=0.08)
        self.axis, self.center_dot = axis, center
        self.peri_lab, self.apo_lab = peri_lab, apo_lab

        low = C + DOWN * (self.b + 0.15)
        brace_2a = BraceBetweenPoints(low + LEFT * a, low + RIGHT * a, DOWN, color=C_A)
        lab_2a = txt("2a", 26, C_A).next_to(brace_2a, DOWN, buff=0.05)
        brace_a = BraceBetweenPoints(C, peri, UP, color=C_A, buff=0.05)
        lab_a = txt("a", 28, C_A).next_to(brace_a, UP, buff=0.05)

        self.show_panel(
            txt("2. Semi-major axis, a", 32, C_A),
            txt("The longest chord through both foci\nis the major axis, 2a.", 26),
            txt("a is half of it: the 'mean distance'\nof the satellite from F.", 26),
            VGroup(
                MarkupText(
                    "r<sub>p</sub> + r<sub>a</sub> = 2a", font_size=30, color=C_A
                ),
                ref("(1.7-2)"),
            ).arrange(RIGHT, buff=0.3),
            txt("a sets the orbit's size, and (we'll see)\nits period.", 26, GRAY_A),
        )
        self.play(Create(axis), FadeIn(center), FadeIn(peri_lab), FadeIn(apo_lab))
        self.play(GrowFromCenter(brace_2a), FadeIn(lab_2a))
        self.play(GrowFromCenter(brace_a), FadeIn(lab_a))
        self.wait(1.5)
        self.play(FadeOut(VGroup(brace_2a, lab_2a, brace_a, lab_a)))

    # ---------------------------------------------------------------- 3 c, e
    def focal_distance_c(self):
        C, F, Fv = self.C, self.F, self.Fv
        brace_c = BraceBetweenPoints(C, F, DOWN, color=C_C, buff=0.05)
        lab_c = txt("c", 28, C_C).next_to(brace_c, DOWN, buff=0.05)
        brace_2c = BraceBetweenPoints(Fv, F, UP, color=C_C, buff=0.08)
        lab_2c = txt("2c", 24, C_C).next_to(brace_2c, UP, buff=0.05)

        self.show_panel(
            txt("3. Focal distance, c", 32, C_C),
            txt(
                "c is the distance from the centre to\na focus; the foci are 2c apart.",
                26,
            ),
            VGroup(txt("eccentricity  e = c / a", 30, C_C), ref("(1.5-5)")).arrange(
                RIGHT, buff=0.3
            ),
            VGroup(
                MarkupText("r<sub>p</sub> = a − c = a(1 − e)", font_size=28),
                ref("(1.5-7)"),
            ).arrange(RIGHT, buff=0.3),
        )
        self.play(GrowFromCenter(brace_c), FadeIn(lab_c))
        self.play(GrowFromCenter(brace_2c), FadeIn(lab_2c))
        self.wait()

        # --- live demo: change e with a fixed
        static = VGroup(
            self.ellipse,
            self.F_dot,
            self.F_lab,
            self.Fv_dot,
            self.Fv_lab,
            brace_c,
            lab_c,
            brace_2c,
            lab_2c,
            self.peri_lab,
            self.apo_lab,
        )
        e_t = ValueTracker(self.e)

        def live():
            e = e_t.get_value()
            c, b = self.a * e, self.a * np.sqrt(1 - e**2)
            g = VGroup(
                Ellipse(
                    width=2 * self.a, height=2 * b, color=WHITE, stroke_width=3
                ).move_to(self.C),
                Dot(self.C + RIGHT * c, radius=0.13, color=C_F),
                Circle(radius=0.08, color=C_FV, stroke_width=3).move_to(
                    self.C + LEFT * c
                ),
            )
            if c > 0.05:
                g.add(Line(self.C, self.C + RIGHT * c, color=C_C, stroke_width=6))
            g.add(txt(f"e = {e:.2f}", 28, C_C).move_to(self.C + DOWN * (self.b + 0.6)))
            return g

        demo = always_redraw(live)
        self.add_to_panel(
            txt(
                "Same a, different c: changing e\nchanges the shape, not the size.",
                26,
                GRAY_A,
            )
        )
        self.play(FadeOut(static), FadeIn(demo), run_time=0.6)
        self.play(e_t.animate.set_value(0.0), run_time=2.5)
        circ = txt("e = 0: foci merge, c = 0 → a circle", 22, C_C)
        circ.move_to(self.C + UP * (self.a + 0.25))
        self.play(FadeIn(circ))
        self.wait(0.5)
        self.play(FadeOut(circ))
        self.play(e_t.animate.set_value(0.9), run_time=2.5)
        self.play(e_t.animate.set_value(self.e), run_time=1.5)
        self.play(FadeOut(demo), FadeIn(static), run_time=0.6)
        self.play(FadeOut(VGroup(brace_c, lab_c, brace_2c, lab_2c)))

    # ------------------------------------------------------------------- 4 b
    def semi_minor_axis(self):
        C, F, Fv = self.C, self.F, self.Fv
        top = C + UP * self.b
        hyp = Line(F, top, color=C_A, stroke_width=4)
        hyp2 = DashedLine(Fv, top, color=C_A, stroke_width=2)
        leg_b = Line(C, top, color=C_B, stroke_width=4)
        leg_c = Line(C, F, color=C_C, stroke_width=4)
        right = RightAngle(leg_c, leg_b, length=0.22, color=GRAY_A)
        l_a = txt("a", 26, C_A).move_to(hyp.get_center() + np.array([0.22, 0.18, 0]))
        l_a2 = txt("a", 26, C_A).move_to(hyp2.get_center() + np.array([-0.22, 0.18, 0]))
        l_b = txt("b", 26, C_B).next_to(leg_b, LEFT, buff=0.08)
        l_c = txt("c", 26, C_C).next_to(leg_c, DOWN, buff=0.08)

        self.show_panel(
            txt("4. Semi-minor axis, b", 32, C_B),
            txt(
                "At the top of the ellipse r = r′, and\nr + r′ = 2a, so both equal a.",
                26,
            ),
            txt("That makes a right triangle:", 26),
            VGroup(txt("a² = b² + c²", 30, C_B), ref("(1.7-5)")).arrange(
                RIGHT, buff=0.3
            ),
            txt("b = √(a² − c²) = a √(1 − e²)", 28, C_B),
        )
        self.play(Create(hyp), Create(hyp2), FadeIn(l_a), FadeIn(l_a2))
        self.play(Create(leg_c), FadeIn(l_c))
        self.play(Create(leg_b), FadeIn(l_b), Create(right))
        self.wait(1.5)
        self.play(FadeOut(VGroup(hyp, hyp2, leg_b, leg_c, right, l_a, l_a2, l_b, l_c)))

    # ------------------------------------------------------------------- 5 p
    def semi_latus_rectum(self):
        F, p = self.F, self.p
        up_pt, dn_pt = F + UP * p, F + DOWN * p
        p_line = Line(F, up_pt, color=C_P, stroke_width=5)
        p_line_dn = DashedLine(F, dn_pt, color=C_P, stroke_width=3)
        brace_p = BraceBetweenPoints(F, up_pt, RIGHT, color=C_P, buff=0.06)
        lab_p = txt("p", 28, C_P).next_to(brace_p, RIGHT, buff=0.05)
        brace_2p = BraceBetweenPoints(dn_pt, up_pt, LEFT, color=C_P, buff=0.12)
        lab_2p = txt("2p", 22, C_P).next_to(brace_2p, LEFT, buff=0.04)
        nu = Arc(radius=0.4, start_angle=0, angle=PI / 2, arc_center=F, color=GRAY_A)
        nu_lab = (
            txt("ν = 90°", 18, GRAY_A).next_to(nu, UR, buff=0.0).shift(RIGHT * 0.15)
        )

        self.show_panel(
            txt("5. Semi-latus rectum, p", 32, C_P),
            txt(
                "p is the orbit's half-width measured\nthrough the focus, square to the\n"
                "major axis. (Full width 2p = latus rectum.)",
                26,
            ),
            VGroup(txt("p = a (1 − e²)", 30, C_P), ref("(1.5-6)")).arrange(
                RIGHT, buff=0.3
            ),
            txt("It appears in the orbit equation:", 26),
            VGroup(txt("r = p / (1 + e cos ν)", 30), ref("(1.5-4)")).arrange(
                RIGHT, buff=0.3
            ),
            txt("At ν = 90°, cos ν = 0, so r = p.", 26, GRAY_A),
        )
        self.play(Create(p_line), Create(p_line_dn))
        self.play(GrowFromCenter(brace_p), FadeIn(lab_p))
        self.play(GrowFromCenter(brace_2p), FadeIn(lab_2p))
        self.play(Create(nu), FadeIn(nu_lab))
        self.wait(1.5)
        self.play(
            FadeOut(
                VGroup(p_line, p_line_dn, brace_p, lab_p, brace_2p, lab_2p, nu, nu_lab)
            )
        )

        # Recap card of all elements
        self.show_panel(
            txt("Recap", 32),
            txt("F, F′  prime and vacant foci", 26, C_F),
            txt("a  semi-major axis (size)", 26, C_A),
            txt("c  centre to focus,  e = c / a", 26, C_C),
            txt("b  semi-minor axis,  b² = a² − c²", 26, C_B),
            txt("p  semi-latus rectum,  p = a(1 − e²)", 26, C_P),
        )
        self.wait(2)

    # -------------------------------------------------------------- 6 derive
    def wedge(self, M1, M2, color, n=60):
        """Area swept from F between mean anomalies M1 and M2 (equal times = equal M)."""
        E1 = float(solve_kepler(np.mod(M1, TAU), self.e))
        E2 = float(solve_kepler(np.mod(M2, TAU), self.e))
        if E2 < E1:
            E2 += TAU
        pts = [self.F] + [self.pt_E(E) for E in np.linspace(E1, E2, n)]
        return Polygon(
            *pts, color=color, fill_color=color, fill_opacity=0.45, stroke_width=2
        )

    def derive_period(self):
        F = self.F
        self.play(
            FadeOut(VGroup(self.axis, self.center_dot, self.peri_lab, self.apo_lab))
        )

        # --- step A: angular momentum ---------------------------------------
        E0 = 1.25
        s = self.pt_E(E0)
        r_vec = s - F
        r_hat = r_vec / np.linalg.norm(r_vec)
        perp = rotate_vector(r_hat, PI / 2)  # "horizontal" direction
        tang = normalize(np.array([-self.a * np.sin(E0), self.b * np.cos(E0), 0]))
        v_len = 2.0
        v_vec = tang * v_len
        h_vec = perp * np.dot(v_vec, perp)  # v cos(phi), local horizontal

        sat = Dot(s, radius=0.09, color=C_SAT)
        r_line = Line(F, s, color=C_F, stroke_width=3)
        r_lab = txt("r", 26, C_F).next_to(r_line.get_center(), DR, buff=0.05)
        v_arrow = Arrow(s, s + v_vec, buff=0, color=WHITE, stroke_width=4)
        v_lab = txt("v", 26).next_to(v_arrow.get_end(), UP, buff=0.08)
        h_arrow = Arrow(s, s + h_vec, buff=0, color=GREEN_B, stroke_width=4)
        h_lab = txt("v cos φ", 20, GREEN_B).next_to(h_arrow.get_end(), DOWN, buff=0.1)
        a_v, a_h = np.arctan2(v_vec[1], v_vec[0]), np.arctan2(h_vec[1], h_vec[0])
        d = (a_v - a_h + PI) % TAU - PI
        phi = Arc(radius=0.9, start_angle=a_h, angle=d, arc_center=s, color=GRAY_A)
        phi_lab = txt("φ", 22, GRAY_A).move_to(
            s + 1.15 * np.array([np.cos(a_h + d / 2), np.sin(a_h + d / 2), 0])
        )
        local_h = DashedLine(
            s - perp * 0.8, s + perp * 1.6, color=GRAY_D, stroke_width=2
        )

        self.show_panel(
            txt("6. Deriving the period", 32, C_A),
            txt(
                "Velocity has a horizontal part\n(square to r):  v cos φ = r dν/dt", 26
            ),
            VGroup(txt("h = r v cos φ", 30), ref("(1.4-4)")).arrange(RIGHT, buff=0.3),
            txt("h = r² dν/dt", 30, C_A),
            VGroup(txt("dt = (r² / h) dν", 30, C_A), ref("(1.7-6)")).arrange(
                RIGHT, buff=0.3
            ),
        )
        self.play(Create(r_line), FadeIn(r_lab), FadeIn(sat))
        self.play(Create(local_h), GrowArrow(v_arrow), FadeIn(v_lab))
        self.play(GrowArrow(h_arrow), FadeIn(h_lab), Create(phi), FadeIn(phi_lab))
        self.wait(1.5)

        # --- step B: swept area dA = 1/2 r^2 dnu ------------------------------
        dnu = 0.5
        nu0 = np.arctan2(r_vec[1], r_vec[0])
        r_of = lambda nu: self.p / (1 + self.e * np.cos(nu))
        wedge_pts = [F] + [
            F + r_of(n) * np.array([np.cos(n), np.sin(n), 0])
            for n in np.linspace(nu0, nu0 + dnu, 20)
        ]
        dA = Polygon(
            *wedge_pts, color=C_A, fill_color=C_A, fill_opacity=0.5, stroke_width=2
        )
        dnu_arc = Arc(radius=0.55, start_angle=nu0, angle=dnu, arc_center=F, color=C_A)
        dnu_lab = txt("dν", 20, C_A).move_to(
            F + 0.8 * np.array([np.cos(nu0 + dnu + 0.35), np.sin(nu0 + dnu + 0.35), 0])
        )
        mid = nu0 + dnu / 2
        dA_lab = txt("dA", 24, C_A).move_to(
            F + 0.6 * r_of(mid) * np.array([np.cos(mid), np.sin(mid), 0])
        )

        self.show_panel(
            txt("A thin wedge swept in time dt is\nalmost a triangle of area:", 26),
            txt("dA = ½ r² dν", 30, C_A),
            txt("Substitute r² dν = 2 dA:", 26),
            VGroup(txt("dt = (2 / h) dA", 34, C_A), ref("(1.7-7)")).arrange(
                RIGHT, buff=0.3
            ),
            txt(
                "h is constant, so equal areas are swept\nin equal times (Kepler's 2nd law).",
                26,
                GRAY_A,
            ),
        )
        self.play(
            FadeOut(VGroup(v_arrow, v_lab, h_arrow, h_lab, phi, phi_lab, local_h, sat)),
            FadeIn(dA),
            Create(dnu_arc),
            FadeIn(dnu_lab),
            FadeIn(dA_lab),
        )
        self.wait()

        # Equal times -> equal areas: same Delta-M near periapsis and apoapsis
        dM = 0.55
        w1 = self.wedge(-dM / 2, dM / 2, BLUE_C)
        w2 = self.wedge(PI - dM / 2, PI + dM / 2, BLUE_C)
        area = lambda poly: 0.5 * abs(
            sum(
                p0[0] * p1[1] - p1[0] * p0[1]
                for p0, p1 in zip(
                    poly.get_vertices(), np.roll(poly.get_vertices(), -1, axis=0)
                )
            )
        )
        l1 = txt(f"near periapsis:  time Δt,  area = {area(w1):.2f}", 20, BLUE_B)
        l2 = txt(f"near apoapsis:   time Δt,  area = {area(w2):.2f}", 20, BLUE_B)
        VGroup(l2, l1).arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to(
            self.ellipse, DOWN, buff=0.15
        )
        self.play(FadeOut(VGroup(dA, dnu_arc, dnu_lab, dA_lab, r_line, r_lab)))
        self.play(FadeIn(w1), FadeIn(w2), FadeIn(l1), FadeIn(l2))
        self.wait(2)
        self.play(FadeOut(VGroup(w1, w2, l1, l2)))

        # --- step C: integrate over one orbit -------------------------------
        M = ValueTracker(0.001)

        def sweep():
            Mv = M.get_value()
            E_now = float(solve_kepler(min(Mv, TAU - 1e-6), self.e))
            Es = np.linspace(0, E_now, max(3, int(80 * E_now / TAU) + 3))
            return Polygon(
                F,
                *[self.pt_E(E) for E in Es],
                stroke_width=0,
                fill_color=C_A,
                fill_opacity=0.35,
            )

        swept = always_redraw(sweep)
        mover = always_redraw(
            lambda: Dot(self.pt_M(M.get_value()), radius=0.08, color=C_SAT)
        )
        spoke = always_redraw(
            lambda: Line(F, mover.get_center(), color=C_F, stroke_width=2)
        )

        self.show_panel(
            txt("Integrate over one full orbit:", 26),
            txt(
                "the radius sweeps the whole ellipse,\narea = π a b, in one period T.",
                26,
            ),
            VGroup(txt("T = 2π a b / h", 34, C_A), ref("(1.7-8)")).arrange(
                RIGHT, buff=0.3
            ),
        )
        self.add(swept, spoke, mover)
        self.play(M.animate.set_value(TAU), run_time=6, rate_func=linear)
        full = Ellipse(
            width=2 * self.a,
            height=2 * self.b,
            stroke_width=0,
            fill_color=C_A,
            fill_opacity=0.35,
        ).move_to(self.C)
        self.add(full)
        self.remove(swept)
        self.play(FadeOut(spoke), FadeOut(mover))

        # --- step D: substitute b and h --------------------------------------
        self.add_to_panel(
            txt("b = √(a² − c²) = √(a²(1 − e²)) = √(a p)", 26, C_B),
            VGroup(txt("h = √(μ p)", 30, C_P), ref("from p = h²/μ (1.6-1)")).arrange(
                RIGHT, buff=0.3
            ),
        )
        subbed = txt("T = 2π a √(a p) / √(μ p)", 34, C_A, t2c={"p": C_P})
        self.add_to_panel(subbed)
        p_glyphs = [
            g
            for g in subbed.submobjects
            if np.allclose(color_to_rgb(g.get_color()), color_to_rgb(C_P))
        ]
        crosses = VGroup(
            *[Cross(g, stroke_width=4, scale_factor=1.4) for g in p_glyphs]
        )
        self.play(Create(crosses))
        self.wait(0.5)

        final = VGroup(txt("T = 2π √(a³ / μ)", 44, C_A), ref("(1.7-9)")).arrange(
            RIGHT, buff=0.3
        )
        self.add_to_panel(final)
        box = SurroundingRectangle(final[0], color=C_A, buff=0.15)
        self.play(Create(box))
        self.panel.add(box, crosses)
        self.wait(2)
        self.play(FadeOut(full))
        self.final_eq = final[0]

    # --------------------------------------------------------- 7 punchline
    def only_a_matters(self):
        keep = self.final_eq
        self.panel.remove(keep)
        self.play(
            FadeOut(self.panel),
            FadeOut(
                VGroup(self.ellipse, self.F_dot, self.F_lab, self.Fv_dot, self.Fv_lab)
            ),
        )
        self.play(
            keep.animate.scale(0.8).move_to([PANEL_LEFT, PANEL_TOP, 0], aligned_edge=UL)
        )

        a = 2.0
        F2 = np.array([-2.6, -0.45, 0])
        eccs = [0.0, 0.45, 0.75]
        cols = [C_B, C_C, C_P]
        orbits, sats = VGroup(), VGroup()
        M = ValueTracker(0.0)
        for e, col in zip(eccs, cols):
            center = F2 + LEFT * a * e
            b = a * np.sqrt(1 - e**2)
            orbits.add(
                Ellipse(width=2 * a, height=2 * b, color=col, stroke_width=3).move_to(
                    center
                )
            )
            dot = Dot(radius=0.09, color=col)
            dot.add_updater(
                lambda m, e=e, center=center: m.move_to(
                    self.pt_M(M.get_value(), a=a, e=e, center=center)
                )
            )
            sats.add(dot)
        earth = Dot(F2, radius=0.13, color=C_F)

        legend = VGroup(
            *[
                VGroup(Dot(color=c), txt(f"e = {e:.2f}", 24, c)).arrange(
                    RIGHT, buff=0.15
                )
                for e, c in zip(eccs, cols)
            ]
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        info = VGroup(
            txt("Three orbits, same a, different e.", 26),
            legend,
            txt("Same a  →  same period:\nthey all arrive back together.", 26, C_A),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        info.next_to(keep, DOWN, buff=0.5, aligned_edge=LEFT)

        count = always_redraw(
            lambda: txt(
                f"orbits completed: {M.get_value() / TAU:4.2f}", 22, GRAY_A
            ).to_corner(DL, buff=0.35)
        )
        self.play(FadeIn(earth), Create(orbits), FadeIn(info[:2]))
        self.add(sats, count)
        self.play(M.animate.set_value(TAU), run_time=5, rate_func=linear)
        self.play(FadeIn(info[2]))
        self.play(M.animate.set_value(2 * TAU), run_time=5, rate_func=linear)

        geo = (
            VGroup(
                txt(
                    "That's why every geostationary\nsatellite has the same a = 42,164 km:",
                    24,
                ),
                txt("T = 23 h 56 m 4 s fixes a.", 26, C_A),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            .next_to(info, DOWN, buff=0.4, aligned_edge=LEFT)
        )
        self.play(FadeIn(geo))
        self.wait(3)
