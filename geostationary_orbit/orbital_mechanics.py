"""
Two-body orbital mechanics helpers used by the Manim scenes.

Equation numbers refer to Bate, Mueller & White,
"Fundamentals of Astrodynamics" (Dover, 1971):

  (1.4-2)  specific mechanical energy   E = v^2/2 - mu/r = -mu/(2a)
  (1.7-9)  period of an ellipse         T = 2*pi*sqrt(a^3/mu)
  (1.8-1)  period of a circle           T = 2*pi*sqrt(r^3/mu)
  (1.8-2)  circular speed               v = sqrt(mu/r)
  Sec 2.9  sidereal day                 23h 56m 4s
  Sec 2.15 ground track = orbit plane traced on a rotating Earth
  Sec 3.2.1 the synchronous satellite

Nothing here depends on Manim, so you can import it in a notebook or test it
on its own:   python orbital_mechanics.py
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

# ---------------------------------------------------------------------------
# Constants (km, s)
# ---------------------------------------------------------------------------
MU_EARTH = 398600.4418           # km^3/s^2, Earth's gravitational parameter
R_EARTH = 6378.137               # km, equatorial radius
SIDEREAL_DAY = 86164.0905        # s, 23h 56m 4.09s (BMW Sec 2.9)
OMEGA_EARTH = 2 * np.pi / SIDEREAL_DAY   # rad/s, Earth's inertial spin rate


# ---------------------------------------------------------------------------
# Basic relationships
# ---------------------------------------------------------------------------
def period(a_km: float) -> float:
    """Orbital period in seconds, BMW eq. (1.7-9). Depends only on a."""
    return 2 * np.pi * np.sqrt(a_km**3 / MU_EARTH)


def semi_major_axis_for_period(T_s: float) -> float:
    """Invert (1.7-9): the semi-major axis that gives period T."""
    return (MU_EARTH * (T_s / (2 * np.pi)) ** 2) ** (1 / 3)


def circular_speed(r_km: float) -> float:
    """Circular orbit speed in km/s, BMW eq. (1.8-2)."""
    return np.sqrt(MU_EARTH / r_km)


def vis_viva_speed(r_km: float, a_km: float) -> float:
    """Speed anywhere on a conic, from the energy equation (1.4-2)."""
    return np.sqrt(MU_EARTH * (2 / r_km - 1 / a_km))


# ---------------------------------------------------------------------------
# Orbit description and propagation
# ---------------------------------------------------------------------------
@dataclass
class Orbit:
    name: str
    a: float              # semi-major axis, km
    e: float = 0.0        # eccentricity
    i_deg: float = 0.0    # inclination
    raan_deg: float = 0.0     # right ascension of ascending node
    argp_deg: float = 0.0     # argument of periapsis
    M0_deg: float = 0.0       # mean anomaly at t = 0

    @property
    def period(self) -> float:
        return period(self.a)

    @property
    def mean_motion(self) -> float:
        return 2 * np.pi / self.period

    @property
    def perigee_alt(self) -> float:
        return self.a * (1 - self.e) - R_EARTH

    @property
    def apogee_alt(self) -> float:
        return self.a * (1 + self.e) - R_EARTH


def solve_kepler(M: np.ndarray, e: float, iters: int = 30) -> np.ndarray:
    """Solve Kepler's equation M = E - e sin E for E (Newton's method)."""
    M = np.asarray(M, dtype=float)
    E = M.copy() if e < 0.8 else np.full_like(M, np.pi)
    for _ in range(iters):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def eci_position(orbit: Orbit, t: np.ndarray) -> np.ndarray:
    """
    Inertial (IJK, BMW Sec 2.2) position in km at times t (seconds).
    Returns an array of shape (len(t), 3).
    """
    t = np.atleast_1d(np.asarray(t, dtype=float))
    M = np.radians(orbit.M0_deg) + orbit.mean_motion * t
    E = solve_kepler(np.mod(M, 2 * np.pi), orbit.e)

    # Position in the perifocal (PQW) frame
    xp = orbit.a * (np.cos(E) - orbit.e)
    yp = orbit.a * np.sqrt(1 - orbit.e**2) * np.sin(E)

    # Rotate PQW -> IJK  (Rz(-raan) * Rx(-i) * Rz(-argp))
    O, i, w = np.radians([orbit.raan_deg, orbit.i_deg, orbit.argp_deg])
    cO, sO, ci, si, cw, sw = np.cos(O), np.sin(O), np.cos(i), np.sin(i), np.cos(w), np.sin(w)
    R = np.array([
        [cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci],
        [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci],
        [sw * si,                 cw * si],
    ])
    return (R @ np.vstack([xp, yp])).T


def ground_track(orbit: Orbit, t: np.ndarray, lon0_deg: float = 0.0):
    """
    Sub-satellite latitude and longitude (degrees) at times t, BMW Sec 2.15.
    The Earth turns east at OMEGA_EARTH, so the track drifts west.
    Longitude is wrapped to [-180, 180).
    """
    r = eci_position(orbit, t)
    lat = np.degrees(np.arcsin(r[:, 2] / np.linalg.norm(r, axis=1)))
    lon_inertial = np.degrees(np.arctan2(r[:, 1], r[:, 0]))
    lon = lon_inertial - np.degrees(OMEGA_EARTH * np.atleast_1d(t)) + lon0_deg
    lon = (lon + 180) % 360 - 180
    return lat, lon


# ---------------------------------------------------------------------------
# The cast of orbits used in the animations
# ---------------------------------------------------------------------------
A_GEO = semi_major_axis_for_period(SIDEREAL_DAY)          # ~42,164 km
A_HALF_DAY = semi_major_axis_for_period(SIDEREAL_DAY / 2)  # ~26,560 km

LEO = Orbit("LEO", R_EARTH + 400, i_deg=51.6)                  # space-station-like
MEO = Orbit("MEO", A_HALF_DAY, i_deg=55, M0_deg=120)           # GPS-like, 12 h
HEO = Orbit("HEO", A_HALF_DAY, e=0.72, i_deg=63.4,             # Molniya-like, 12 h
            argp_deg=270, raan_deg=0, M0_deg=180)
GSO_INCLINED = Orbit("Inclined GSO", A_GEO, i_deg=30)          # BMW Fig 3.2-1
GEO = Orbit("GEO", A_GEO)                                       # i = 0, e = 0

ALL_ORBITS = [LEO, MEO, HEO, GSO_INCLINED, GEO]


def fmt_period(T_s: float) -> str:
    """Human-friendly period: minutes below 2 h, else h + m."""
    if T_s < 7200:
        return f"{T_s / 60:.1f} min"
    h = int(T_s // 3600)
    m = int(round((T_s - 3600 * h) / 60))
    return f"{h} h {m:02d} m"


if __name__ == "__main__":
    print(f"GEO radius   : {A_GEO:,.0f} km  (altitude {A_GEO - R_EARTH:,.0f} km"
          f" = {(A_GEO - R_EARTH) / 1.852:,.0f} nm; BMW quotes ~19,300 nm)")
    print(f"GEO altitude : {(A_GEO - R_EARTH) / R_EARTH:.2f} Earth radii (BMW: ~5.6)")
    for o in ALL_ORBITS:
        print(f"{o.name:13s} a={o.a:9,.0f} km  T={fmt_period(o.period):>10s}  "
              f"v_peri={vis_viva_speed(o.a * (1 - o.e), o.a):5.2f} km/s")
    lat, lon = ground_track(GEO, np.linspace(0, SIDEREAL_DAY, 7))
    print("GEO ground track lon/lat over one day:", np.round(lon, 6), np.round(lat, 6))
