"""
How is a geostationary orbit different from other orbits?
Manim Community scenes, based on Bate, Mueller & White,
"Fundamentals of Astrodynamics" (BMW).

No LaTeX needed: every label uses Text, so a plain `pip install manim` works.

Render one scene (low quality, preview when done):
    manim -pql scenes.py OrbitPeriods

Render every scene in high quality:
    manim -qh -a scenes.py

Scenes, in suggested viewing order:
    1. OrbitPeriods       Kepler's 3rd law; inertial view, then the Earth's view
    2. InclinationMatters 3D: an equatorial vs an inclined 24-hour orbit
    3. GroundTracks       Ground tracks of LEO, HEO, GEO and inclined GSO
    4. OrbitComparison    Summary table + the three GEO conditions
"""

from __future__ import annotations

import numpy as np
from manim import *
from orbital_mechanics import (
    A_GEO,
    GEO,
    GSO_INCLINED,
    HEO,
    LEO,
    MEO,
    OMEGA_EARTH,
    R_EARTH,
    SIDEREAL_DAY,
    circular_speed,
    fmt_period,
    ground_track,
    vis_viva_speed,
)

# Colour per orbit type, used consistently in every scene
COL = {
    "LEO": "#58C4DD",  # blue
    "MEO": "#83C167",  # green
    "HEO": "#FF862F",  # orange
    "GSO": "#C55F73",  # maroon
    "GEO": "#FFFF00",  # yellow: the star of the show
    "EARTH": "#2A5DB0",
    "GROUND": "#FC6255",  # ground station marker
}
HOUR = 3600.0


def caption(text: str, size: int = 26, **kw) -> Text:
    return Text(text, font_size=size, **kw)


def book_ref(text: str) -> Text:
    return Text(text, font_size=18, color=GRAY_B, slant=ITALIC)


# =============================================================================
# 1. OrbitPeriods
# =============================================================================
class OrbitPeriods(Scene):
    """
    Earth, LEO, MEO and GEO drawn to scale. Run one sidereal day in the inertial
    frame (Earth turns, GEO keeps pace), then switch to the Earth-fixed frame,
    where the GEO satellite stands still over the ground station.
    """

    def construct(self):
        earth_center = LEFT * 2.9 + DOWN * 0.3
        scale = 3.25 / A_GEO  # scene units per km (to scale)
        orbits = [(LEO, COL["LEO"]), (MEO, COL["MEO"]), (GEO, COL["GEO"])]

        title = Text("Why does a geostationary satellite hover?", font_size=36)
        title.to_edge(UP, buff=0.3)
        self.play(Write(title))

        # --- trackers: time (seconds) and frame blend (0 inertial, 1 Earth-fixed)
        t = ValueTracker(0.0)
        k = ValueTracker(0.0)

        def earth_angle():
            return OMEGA_EARTH * t.get_value()

        def shown_angle(true_angle):
            # In the rotating frame we subtract the Earth's rotation angle
            return true_angle - k.get_value() * earth_angle()

        # --- Earth with spokes so its rotation is visible
        r_e = R_EARTH * scale
        earth_disk = Circle(
            radius=r_e,
            color=BLUE_E,
            fill_color=COL["EARTH"],
            fill_opacity=1,
            stroke_width=2,
        ).move_to(earth_center)
        spokes = VGroup(
            *[
                Line(
                    ORIGIN,
                    r_e * 0.95 * np.array([np.cos(a), np.sin(a), 0]),
                    stroke_width=1.5,
                    color=BLUE_B,
                )
                for a in np.linspace(0, 2 * np.pi, 6, endpoint=False)
            ]
        )
        station = Triangle(color=COL["GROUND"], fill_opacity=1).scale(0.09)
        station.rotate(-PI / 2).move_to(RIGHT * (r_e + 0.07))
        earth_body = VGroup(spokes, station)
        earth_body.move_to(earth_center, aligned_edge=ORIGIN)
        earth_body.shift(earth_center - spokes.get_center())

        body_ref = earth_body.copy()

        def turn_earth(m):
            m.become(
                body_ref.copy().rotate(
                    shown_angle(earth_angle()), about_point=earth_center
                )
            )

        earth_body.add_updater(turn_earth)

        station_label = always_redraw(
            lambda: caption("ground\nstation", 16, color=COL["GROUND"]).next_to(
                earth_center
                + (r_e + 0.25)
                * np.array(
                    [
                        np.cos(shown_angle(earth_angle())),
                        np.sin(shown_angle(earth_angle())),
                        0,
                    ]
                ),
                DOWN,
                buff=0.05,
            )
        )

        # --- orbit rings and satellites
        rings, sats, labels = VGroup(), VGroup(), VGroup()
        for orb, color in orbits:
            ring = DashedVMobject(
                Circle(radius=orb.a * scale, color=color, stroke_width=2), num_dashes=60
            )
            ring.move_to(earth_center)
            rings.add(ring)

            def sat_pos(orb=orb):
                ang = shown_angle(orb.mean_motion * t.get_value())
                return earth_center + orb.a * scale * np.array(
                    [np.cos(ang), np.sin(ang), 0]
                )

            dot = Dot(radius=0.09 if orb is GEO else 0.06, color=color)
            dot.add_updater(lambda m, f=sat_pos: m.move_to(f()))
            sats.add(dot)
            lab = caption(orb.name, 18, color=color)
            lab.add_updater(
                lambda m, f=sat_pos: m.next_to(
                    f(), normalize(f() - earth_center) * 0.6 + UP * 0.4, buff=0.05
                )
            )
            labels.add(lab)

        # GEO "tether": centre -> station -> GEO satellite; stays straight
        def tether_end():
            ang = shown_angle(GEO.mean_motion * t.get_value())
            return earth_center + A_GEO * scale * np.array(
                [np.cos(ang), np.sin(ang), 0]
            )

        tether = always_redraw(
            lambda: DashedLine(
                earth_center,
                tether_end(),
                color=COL["GEO"],
                stroke_width=2,
                stroke_opacity=0.6,
                dash_length=0.08,
            )
        )

        # Text-based clock (DecimalNumber would need LaTeX)
        clock_anchor = title.get_corner(DL) + DOWN * 0.45
        clock_anchor[0] = -config.frame_width / 2 + 0.5
        clock = always_redraw(
            lambda: caption(f"t = {t.get_value() / HOUR:5.1f} h", 24).move_to(
                clock_anchor, aligned_edge=LEFT
            )
        )

        frame_tag = always_redraw(
            lambda: caption(
                (
                    "View: inertial (fixed stars)"
                    if k.get_value() < 0.5
                    else "View: riding with the rotating Earth"
                ),
                22,
                color=GRAY_A,
            ).next_to(clock, DOWN, aligned_edge=LEFT)
        )

        scale_note = caption("Drawn to scale", 16, color=GRAY_B).to_corner(DL, buff=0.3)

        self.play(
            FadeIn(earth_disk),
            FadeIn(earth_body),
            FadeIn(station_label),
            Create(rings),
            FadeIn(scale_note),
            run_time=1.5,
        )
        self.play(FadeIn(sats), FadeIn(labels), FadeIn(clock), FadeIn(frame_tag))

        # --- right-hand panel: Kepler's 3rd law and the resulting periods
        panel_x = 3.4
        law = (
            VGroup(
                caption("Period depends only on size:", 24),
                Text("T = 2π √(a³ / μ)", font_size=34, color=YELLOW_A),
                book_ref("BMW eq. (1.7-9), (1.8-1)"),
            )
            .arrange(DOWN, buff=0.18)
            .move_to([panel_x, 2.0, 0])
        )

        rows = VGroup()
        for orb, color in orbits:
            alt = orb.a - R_EARTH
            row = VGroup(
                caption(orb.name, 22, color=color),
                caption(f"{alt:,.0f} km", 22),
                caption(fmt_period(orb.period), 22),
            )
            rows.add(row)
        for row in rows:
            for j, x in enumerate([-1.7, 0.0, 1.8]):
                row[j].move_to([panel_x + x, 0, 0])
        rows.arrange(DOWN, buff=0.22).next_to(law, DOWN, buff=0.45)
        head = VGroup(
            caption("orbit", 18, color=GRAY_B),
            caption("altitude", 18, color=GRAY_B),
            caption("period", 18, color=GRAY_B),
        )
        for j, x in enumerate([-1.7, 0.0, 1.8]):
            head[j].move_to([panel_x + x, rows.get_top()[1] + 0.3, 0])
        for row in rows:
            for j, x in enumerate([-1.7, 0.0, 1.8]):
                row[j].set_x(panel_x + x)

        self.play(Write(law))
        self.play(FadeIn(head), LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.3))

        sid = caption(
            "Earth turns once (sidereal day): 23 h 56 m 4 s", 20, color=COL["GROUND"]
        )
        sid_ref = book_ref("BMW Sec. 2.9")
        sid_grp = (
            VGroup(sid, sid_ref).arrange(DOWN, buff=0.1).next_to(rows, DOWN, buff=0.4)
        )
        self.play(FadeIn(sid_grp))

        # --- Part A: one sidereal day in the inertial frame
        note = caption(
            "GEO's period equals Earth's rotation period,\n"
            "so it keeps pace with the ground station.",
            22,
        )
        note.next_to(sid_grp, DOWN, buff=0.35)
        self.add(tether)
        self.play(t.animate.set_value(SIDEREAL_DAY), run_time=14, rate_func=linear)
        self.play(FadeIn(note))
        self.wait()

        # --- Part B: switch to the Earth-fixed frame
        switch = caption("Now look from the rotating Earth...", 24, color=GRAY_A)
        switch.move_to(note)
        self.play(FadeOut(note), FadeIn(switch))
        self.play(k.animate.set_value(1.0), run_time=2.5)
        t.set_value(0)  # restart clock; positions identical after one sidereal day
        self.play(t.animate.set_value(SIDEREAL_DAY), run_time=14, rate_func=linear)

        quote = (
            VGroup(
                caption(
                    "“it will appear to hover motionless over a point\n"
                    "on the equator. This, of course, is an illusion...”",
                    20,
                    slant=ITALIC,
                ),
                book_ref("BMW Sec. 3.2.1, The Synchronous Satellite"),
            )
            .arrange(DOWN, buff=0.12)
            .move_to(switch)
        )
        self.play(FadeOut(switch), FadeIn(quote))
        self.play(Indicate(sats[2], scale_factor=1.8, color=WHITE))
        self.wait(2)


# =============================================================================
# 2. InclinationMatters (3D)
# =============================================================================
class InclinationMatters(ThreeDScene):
    """
    Two 24-hour circular orbits: one equatorial (GEO), one inclined 30 degrees.
    Same period, but only the equatorial one stays above the ground station.
    """

    def construct(self):
        s = 2.6 / A_GEO
        r_e = R_EARTH * s * 1.6  # Earth enlarged slightly for visibility
        r_o = A_GEO * s
        incl = np.radians(GSO_INCLINED.i_deg)
        # LEO and MEO. LEO is lifted to just above the enlarged Earth (NOT to scale),
        # MEO is to scale. RAAN turns each plane so they don't all overlap.
        r_leo = r_e + 0.25
        r_meo = MEO.a * s
        LEO_RAAN, MEO_RAAN = 60 * DEGREES, -40 * DEGREES

        self.set_camera_orientation(phi=68 * DEGREES, theta=-50 * DEGREES, zoom=1.1)

        title = Text("Orbits in different planes and periods", font_size=34)
        title.to_edge(UP, buff=0.3)
        self.add_fixed_in_frame_mobjects(title)
        self.play(Write(title))

        t = ValueTracker(0.0)

        earth = Sphere(radius=r_e, resolution=(16, 32))
        earth.set_color(COL["EARTH"])
        earth.set_fill_by_checkerboard(BLUE_D, BLUE_E, opacity=1)
        equator = Circle(radius=r_e * 1.01, color=WHITE, stroke_width=2)
        axis = Line3D(IN * r_e * 1.5, OUT * r_e * 1.5, color=GRAY_B, thickness=0.01)

        def station_pos():
            a = OMEGA_EARTH * t.get_value()
            return r_e * 1.02 * np.array([np.cos(a), np.sin(a), 0])

        station = Dot3D(color=COL["GROUND"], radius=0.07)
        station.add_updater(lambda m: m.move_to(station_pos()))

        earth_grp = VGroup(earth, equator)
        earth_ref = earth_grp.copy()
        earth_grp.add_updater(
            lambda m: m.become(
                earth_ref.copy().rotate(
                    OMEGA_EARTH * t.get_value(), axis=OUT, about_point=ORIGIN
                )
            )
        )

        geo_ring = Circle(radius=r_o, color=COL["GEO"], stroke_width=3)
        gso_ring = Circle(radius=r_o, color=COL["GSO"], stroke_width=3).rotate(
            incl, axis=RIGHT, about_point=ORIGIN
        )
        eq_plane = Circle(
            radius=r_o * 1.15, stroke_width=0, fill_color=GRAY, fill_opacity=0.12
        )

        def geo_pos():
            a = GEO.mean_motion * t.get_value()
            return r_o * np.array([np.cos(a), np.sin(a), 0])

        def gso_pos():
            a = GSO_INCLINED.mean_motion * t.get_value()
            p = r_o * np.array([np.cos(a), np.sin(a), 0])
            return rotate_vector(p, incl, axis=RIGHT)

        def tilted_pos(radius, orbit, raan):
            """Position on a circular orbit with inclination orbit.i_deg and node angle raan."""
            a = np.radians(orbit.M0_deg) + orbit.mean_motion * t.get_value()
            p = radius * np.array([np.cos(a), np.sin(a), 0])
            p = rotate_vector(p, np.radians(orbit.i_deg), axis=RIGHT)
            return rotate_vector(p, raan, axis=OUT)

        def tilted_ring(radius, orbit, raan, color):
            return (
                Circle(radius=radius, color=color, stroke_width=2)
                .rotate(np.radians(orbit.i_deg), axis=RIGHT, about_point=ORIGIN)
                .rotate(raan, axis=OUT, about_point=ORIGIN)
            )

        leo_ring = tilted_ring(r_leo, LEO, LEO_RAAN, COL["LEO"])
        meo_ring = tilted_ring(r_meo, MEO, MEO_RAAN, COL["MEO"])
        leo_sat = Dot3D(color=COL["LEO"], radius=0.07)
        leo_sat.add_updater(lambda m: m.move_to(tilted_pos(r_leo, LEO, LEO_RAAN)))
        meo_sat = Dot3D(color=COL["MEO"], radius=0.08)
        meo_sat.add_updater(lambda m: m.move_to(tilted_pos(r_meo, MEO, MEO_RAAN)))
        geo_sat = Dot3D(color=COL["GEO"], radius=0.1)
        geo_sat.add_updater(lambda m: m.move_to(geo_pos()))
        gso_sat = Dot3D(color=COL["GSO"], radius=0.1)
        gso_sat.add_updater(lambda m: m.move_to(gso_pos()))

        geo_line = always_redraw(
            lambda: Line(station_pos(), geo_pos(), color=COL["GEO"], stroke_width=2)
        )
        gso_trail = TracedPath(
            gso_sat.get_center,
            stroke_color=COL["GSO"],
            stroke_width=2,
            dissipating_time=4,
        )

        self.play(FadeIn(earth_grp), FadeIn(axis), FadeIn(eq_plane))
        self.add(station)

        legend = (
            VGroup(
                VGroup(
                    Dot(color=COL["GEO"]),
                    caption("GEO: i = 0°, sits above the station", 20),
                ).arrange(RIGHT, buff=0.15),
                VGroup(
                    Dot(color=COL["GSO"]),
                    caption("Inclined GSO: i = 30°, swings N and S", 20),
                ).arrange(RIGHT, buff=0.15),
                VGroup(
                    Dot(color=COL["GROUND"]),
                    caption("Ground station on the equator", 20),
                ).arrange(RIGHT, buff=0.15),
                VGroup(
                    Dot(color=COL["MEO"]), caption("MEO: 12 h period, i = 55°", 20)
                ).arrange(RIGHT, buff=0.15),
                VGroup(
                    Dot(color=COL["LEO"]),
                    caption("LEO: 93 min period, i = 51.6° (not to scale)", 20),
                ).arrange(RIGHT, buff=0.15),
            )
            .arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            .to_corner(DL, buff=0.35)
        )
        self.add_fixed_in_frame_mobjects(legend)
        self.play(
            FadeIn(legend),
            Create(geo_ring),
            Create(gso_ring),
            Create(leo_ring),
            Create(meo_ring),
        )
        self.add(geo_sat, gso_sat, geo_line, gso_trail, leo_sat, meo_sat)

        self.begin_ambient_camera_rotation(rate=0.08)
        self.play(t.animate.set_value(SIDEREAL_DAY), run_time=12, rate_func=linear)
        self.stop_ambient_camera_rotation()

        msg = (
            VGroup(
                caption(
                    "A synchronous orbit only looks stationary if it is\n"
                    "equatorial.",
                    22,
                ),
                book_ref("BMW Sec. 3.2.1, Fig. 3.2-1"),
            )
            .arrange(DOWN, buff=0.1)
            .to_corner(DR, buff=0.35)
        )
        self.add_fixed_in_frame_mobjects(msg)
        self.play(FadeIn(msg))
        self.play(t.animate.set_value(2 * SIDEREAL_DAY), run_time=8, rate_func=linear)
        self.wait()


# =============================================================================
# 3. GroundTracks
# =============================================================================
class MapAxes(VGroup):
    """A simple longitude/latitude grid (equirectangular projection)."""

    def __init__(
        self,
        lon_range=(-180, 180),
        lat_range=(-90, 90),
        width=11.5,
        height=5.6,
        lon_step=30,
        lat_step=30,
        **kw,
    ):
        super().__init__(**kw)
        self.lon_range, self.lat_range = lon_range, lat_range
        self.w, self.h = width, height
        self.frame = Rectangle(
            width=width,
            height=height,
            stroke_color=GRAY_B,
            fill_color="#0d1b2a",
            fill_opacity=1,
        )
        self.add(self.frame)
        grid = VGroup()
        for lon in np.arange(lon_range[0], lon_range[1] + 1e-9, lon_step):
            grid.add(
                Line(
                    self.c2p(lon, lat_range[0]),
                    self.c2p(lon, lat_range[1]),
                    stroke_width=1,
                    color=GRAY_D,
                )
            )
            grid.add(
                caption(f"{lon:.0f}°", 14, color=GRAY_B).next_to(
                    self.c2p(lon, lat_range[0]), DOWN, buff=0.08
                )
            )
        for lat in np.arange(lat_range[0], lat_range[1] + 1e-9, lat_step):
            is_eq = abs(lat) < 1e-9
            grid.add(
                Line(
                    self.c2p(lon_range[0], lat),
                    self.c2p(lon_range[1], lat),
                    stroke_width=2.5 if is_eq else 1,
                    color=WHITE if is_eq else GRAY_D,
                )
            )
            grid.add(
                caption(f"{lat:.0f}°", 14, color=GRAY_B).next_to(
                    self.c2p(lon_range[0], lat), LEFT, buff=0.08
                )
            )
        self.add(grid)

    def c2p(self, lon, lat):
        """(lon, lat) in degrees -> scene point, relative to the map centre."""
        x = (
            (lon - np.mean(self.lon_range))
            / (self.lon_range[1] - self.lon_range[0])
            * self.w
        )
        y = (
            (lat - np.mean(self.lat_range))
            / (self.lat_range[1] - self.lat_range[0])
            * self.h
        )
        return self.frame.get_center() + np.array([x, y, 0])


def track_mobject(map_axes: MapAxes, lat, lon, color, width=3) -> VGroup:
    """Polyline(s) of a ground track, broken where longitude wraps +-180."""
    pieces, start = VGroup(), 0
    jumps = np.where(np.abs(np.diff(lon)) > 180)[0]
    for j in list(jumps) + [len(lon) - 1]:
        seg = slice(start, j + 1)
        if j + 1 - start >= 2:
            pts = [map_axes.c2p(a, b) for a, b in zip(lon[seg], lat[seg])]
            pieces.add(
                VMobject(stroke_color=color, stroke_width=width).set_points_as_corners(
                    pts
                )
            )
        start = j + 1
    return pieces


class GroundTracks(Scene):
    """BMW Sec. 2.15 ground tracks: LEO drifts west, HEO loops, GEO is a point."""

    def draw_track(
        self,
        map_axes,
        orbit,
        duration_s,
        color,
        run_time,
        n=1500,
        lon0=0.0,
        head_radius=0.07,
    ):
        times = np.linspace(0, duration_s, n)
        lat, lon = ground_track(orbit, times, lon0_deg=lon0)
        frac = ValueTracker(0.0)

        def build():
            idx = max(2, int(frac.get_value() * (n - 1)) + 1)
            return track_mobject(map_axes, lat[:idx], lon[:idx], color)

        def head_pos():
            idx = min(n - 1, int(frac.get_value() * (n - 1)))
            return map_axes.c2p(lon[idx], lat[idx])

        path = always_redraw(build)
        head = Dot(radius=head_radius, color=color).add_updater(
            lambda m: m.move_to(head_pos())
        )
        self.add(path, head)
        self.play(frac.animate.set_value(1.0), run_time=run_time, rate_func=linear)
        path.clear_updaters()
        head.clear_updaters()
        return VGroup(path, head), (lat, lon)

    def construct(self):
        title = Text("Ground tracks: where is the satellite overhead?", font_size=34)
        title.to_edge(UP, buff=0.25)
        self.play(Write(title))

        world = MapAxes().shift(DOWN * 0.35)
        self.play(FadeIn(world))

        def bottom_caption(text, ref):
            g = VGroup(caption(text, 22), book_ref(ref)).arrange(RIGHT, buff=0.4)
            if g.width > config.frame_width - 0.6:
                g.arrange(DOWN, buff=0.05)
                world_bottom = world.frame.get_bottom()[1] - 0.3
                return g.move_to([0, (world_bottom - config.frame_height / 2) / 2, 0])
            return g.to_edge(DOWN, buff=0.12)

        # --- LEO: three revolutions, drifting west
        cap = bottom_caption(
            "LEO (400 km, i = 51.6°): track shifts west every orbit", "BMW Sec. 2.15.3"
        )
        self.play(FadeIn(cap))
        leo_grp, (lat, lon) = self.draw_track(world, LEO, 3 * LEO.period, COL["LEO"], 9)
        shift = np.degrees(OMEGA_EARTH * LEO.period)
        # Mark two successive southbound... use ascending equator crossings
        asc = np.where((lat[:-1] < 0) & (lat[1:] >= 0))[0]
        if len(asc) >= 2:
            p1, p2 = world.c2p(lon[asc[0]], 0), world.c2p(lon[asc[1]], 0)
            arrow = Arrow(
                p1,
                p2,
                buff=0,
                color=WHITE,
                stroke_width=4,
                max_tip_length_to_length_ratio=0.25,
            )
            lbl = caption(
                f"{shift:.1f}° west per orbit\n"
                f"(Earth turns 15.04°/h × {LEO.period / 60:.1f} min)",
                18,
            )
            lbl.next_to(arrow, DOWN, buff=0.12).set_stroke(BLACK, 4, background=True)
            self.play(GrowArrow(arrow), FadeIn(lbl))
            self.wait(1.5)
            self.play(FadeOut(arrow), FadeOut(lbl))
        self.play(leo_grp.animate.set_stroke(opacity=0.25), FadeOut(cap))

        # --- HEO (Molniya-like): long dwell over the north
        cap = bottom_caption(
            "HEO (e = 0.72, i = 63.4°, 12 h): lingers near apogee",
            "63.4°: no apsidal rotation, BMW Sec. 3.1",
        )
        self.play(FadeIn(cap))
        heo_grp, _ = self.draw_track(world, HEO, SIDEREAL_DAY, COL["HEO"], 9, lon0=40)
        self.wait()
        self.play(
            FadeOut(cap),
            leo_grp.animate.set_stroke(opacity=0.15),
            heo_grp.animate.set_stroke(opacity=0.25),
        )

        # --- GEO on the world map: a single point
        cap = bottom_caption(
            "GEO: one full day passes... and the track is a single point",
            "BMW Sec. 3.2.1",
        )
        self.play(FadeIn(cap))
        geo_dot = Dot(world.c2p(0, 0), radius=0.11, color=COL["GEO"])
        ring = Circle(radius=0.11, color=COL["GEO"]).move_to(geo_dot)
        self.play(FadeIn(geo_dot, scale=3))
        self.play(
            Broadcast(ring, focal_point=geo_dot.get_center(), n_mobs=4), run_time=3
        )
        self.wait()
        self.play(FadeOut(cap))

        # --- Zoom in: GEO vs inclined GSO
        zoom = MapAxes(
            lon_range=(-30, 30),
            lat_range=(-45, 45),
            width=8,
            height=5.6,
            lon_step=10,
            lat_step=15,
        ).shift(DOWN * 0.35 + LEFT * 2.3)
        zoom_title = caption("Zoomed in: 60° of longitude", 20, color=GRAY_A)
        zoom_title.next_to(zoom, UP, buff=0.08)
        self.play(
            FadeOut(VGroup(world, leo_grp, heo_grp, geo_dot)),
            FadeIn(zoom),
            FadeIn(zoom_title),
        )

        side = VGroup(
            VGroup(Dot(color=COL["GEO"]), caption("GEO  (i = 0°)", 22)).arrange(RIGHT),
            VGroup(Dot(color=COL["GSO"]), caption("GSO  (i = 30°)", 22)).arrange(RIGHT),
        ).arrange(DOWN, aligned_edge=LEFT)
        side.next_to(zoom, RIGHT, buff=0.5).align_to(zoom, UP)
        self.play(FadeIn(side))

        geo_grp, _ = self.draw_track(
            zoom, GEO, SIDEREAL_DAY, COL["GEO"], 3, head_radius=0.12
        )
        gso_grp, (lat, lon) = self.draw_track(
            zoom, GSO_INCLINED, SIDEREAL_DAY, COL["GSO"], 8
        )

        expl = VGroup(
            caption("Both have a 23 h 56 m period,\nso both are geosynchronous.", 20),
            caption(
                f"Only the equatorial one is\ngeostationary. The inclined one\n"
                f"swings ±{GSO_INCLINED.i_deg:.0f}° in latitude and\n"
                f"±{np.max(np.abs(lon)):.1f}° in longitude: a figure-eight.",
                20,
            ),
            book_ref("BMW Fig. 3.2-1"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        max_w = config.frame_width / 2 - side.get_left()[0] - 0.3
        if expl.width > max_w:
            expl.scale_to_fit_width(max_w)
        expl.next_to(side, DOWN, buff=0.5, aligned_edge=LEFT)
        self.play(FadeIn(expl, lag_ratio=0.3), run_time=2)
        self.play(Indicate(geo_grp[1], color=WHITE, scale_factor=2))
        self.wait(2)


# =============================================================================
# 4. OrbitComparison
# =============================================================================
class OrbitComparison(Scene):
    """Summary table with values computed from BMW's equations."""

    def construct(self):
        title = Text("What makes GEO special?", font_size=38).to_edge(UP, buff=0.3)
        self.play(Write(title))

        def alt_str(o):
            if o.e == 0:
                return f"{o.a - R_EARTH:,.0f}"
            return f"{o.perigee_alt:,.0f} to {o.apogee_alt:,.0f}"

        def speed_str(o):
            if o.e == 0:
                return f"{circular_speed(o.a):.2f}"
            vp = vis_viva_speed(o.a * (1 - o.e), o.a)
            va = vis_viva_speed(o.a * (1 + o.e), o.a)
            return f"{va:.1f} to {vp:.1f}"

        seen = {
            "LEO": "races overhead",
            "MEO": "rises and sets",
            "HEO": "hangs high, then dives",
            "Inclined GSO": "figure-eight",
            "GEO": "fixed point in the sky",
        }
        order = [LEO, MEO, HEO, GSO_INCLINED, GEO]
        colors = [COL["LEO"], COL["MEO"], COL["HEO"], COL["GSO"], COL["GEO"]]
        data = [
            [
                o.name,
                alt_str(o),
                fmt_period(o.period),
                speed_str(o),
                f"{o.e:g}",
                f"{o.i_deg:g}°",
                seen[o.name],
            ]
            for o in order
        ]

        table = Table(
            data,
            col_labels=[
                Text(s, font_size=30, weight=BOLD)
                for s in [
                    "Orbit",
                    "Altitude (km)",
                    "Period",
                    "Speed (km/s)",
                    "e",
                    "i",
                    "From the ground",
                ]
            ],
            include_outer_lines=True,
            line_config={"stroke_width": 1, "color": GRAY_C},
            element_to_mobject_config={"font_size": 30},
            h_buff=0.55,
            v_buff=0.35,
        )
        table.scale_to_fit_width(config.frame_width - 0.8).next_to(
            title, DOWN, buff=0.3
        )
        for r, c in enumerate(colors, start=2):
            table.get_entries((r, 1)).set_color(c)
        table.get_col_labels().set_color(GRAY_A)

        self.play(table.create(), run_time=3)
        note = book_ref(
            "Periods: eq. (1.7-9). Circular speed: eq. (1.8-2). "
            "Speeds on the ellipse: energy eq. (1.4-2)."
        )
        note.next_to(table, DOWN, buff=0.15)
        self.play(FadeIn(note))
        self.wait()

        geo_row = table.get_rows()[5]
        box = SurroundingRectangle(geo_row, color=COL["GEO"], buff=0.05)
        self.play(Create(box))

        conds = VGroup(
            caption(
                "1. Period = one sidereal day (23 h 56 m 4 s)   → rules out LEO, MEO, HEO",
                22,
            ),
            caption(
                "2. Circular (e = 0), so the speed never changes   → rules out HEO", 22
            ),
            caption("3. Equatorial (i = 0°), direct   → rules out inclined GSO", 22),
            caption(
                "Only one radius works: r = 42,164 km, altitude ≈ 35,786 km "
                "≈ 5.6 Earth radii",
                22,
                color=COL["GEO"],
            ),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        conds.next_to(note, DOWN, buff=0.3)
        if conds.get_bottom()[1] < -config.frame_height / 2 + 0.15:
            conds.scale_to_fit_height(conds.height * 0.9).to_edge(DOWN, buff=0.15)

        for line in conds:
            self.play(FadeIn(line, shift=RIGHT * 0.3))
            self.wait(0.6)
        self.wait(3)
