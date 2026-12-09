# Geostationary vs. other orbits: Manim animations

Four short animations, built with [Manim Community](https://github.com/ManimCommunity/manim),
that explain what makes a geostationary orbit (GEO) different. The physics comes from
Bate, Mueller & White, *Fundamentals of Astrodynamics* (BMW); each scene cites the section
it draws on.

| Scene | What it shows | BMW |
|---|---|---|
| `OrbitPeriods` | LEO, MEO and GEO drawn to scale, first from the fixed stars, then from the rotating Earth, where GEO stands still | eq. 1.7-9, 1.8-1, Sec. 2.9, 3.2.1 |
| `InclinationMatters` | 3D: two 24-hour orbits, one equatorial and one inclined 30°; only the equatorial one stays over the ground station | Sec. 3.2.1 |
| `GroundTracks` | LEO track drifting 23° west each orbit, HEO apogee loops, GEO as a single point, and the inclined synchronous figure-eight | Sec. 2.15, 3.1, Fig. 3.2-1 |
| `OrbitComparison` | A table of altitude, period, speed, e and i for each orbit, plus the three conditions GEO must meet | eq. 1.4-2, 1.8-2 |

All the numbers (periods, speeds, ground tracks) are computed in `orbital_mechanics.py`.
It's plain NumPy and doesn't use Manim. Run `python orbital_mechanics.py` to check its
numbers against the book: the GEO altitude comes out to 19,323 nm (BMW: "19,300 nm, or
about 5.6 earth radii").

**No LaTeX is required.** Every label uses Manim's `Text`, so you don't need MiKTeX.

---

## Setup on Windows 11

### Option A: `uv` (recommended by the Manim docs, and the fastest)

Open **PowerShell** (not as admin) and run:

```powershell
winget install --id=astral-sh.uv -e
```

Close and reopen PowerShell so `uv` is on your PATH. Then, from this folder:

```powershell
cd path\to\geo-orbits
uv sync
uv run manim checkhealth
```

`uv sync` downloads a suitable Python if needed, creates `.venv`, and installs Manim from
`pyproject.toml`. `checkhealth` should report every check as passed, except possibly LaTeX,
which you don't need.

### Option B: standard Python + pip

1. Install Python **3.12** or **3.13** from python.org or the Microsoft Store.
   With the python.org installer, tick **"Add python.exe to PATH"**.
2. In PowerShell:

```powershell
cd path\to\geo-orbits
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install manim
manim checkhealth
```

If PowerShell refuses to run `Activate.ps1`, allow local scripts once with
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

You don't need to install FFmpeg, Cairo or Pango yourself: Manim ≥ 0.19 encodes video
through PyAV, and the Windows wheels bundle Cairo and Pango.

---

## Rendering

With uv, put `uv run` in front of every `manim` command. With the activated venv from
Option B, run `manim` directly.

```powershell
# Quick preview (480p, opens the video when done)
uv run manim -pql scenes.py OrbitPeriods

# One scene in 1080p
uv run manim -pqh scenes.py GroundTracks

# Every scene, 1080p
uv run manim -qh -a scenes.py
```

Videos are written to `media\videos\scenes\<quality>\<SceneName>.mp4`.
Quality flags: `-ql` 480p15, `-qm` 720p30, `-qh` 1080p60, `-qk` 4K.

`InclinationMatters` is a 3D scene and renders much more slowly than the others: about
2 minutes at `-ql` on a typical laptop, and a lot longer at `-qh`. Preview it at `-ql` first.

### Optional: rendered equations

If you'd like book-style equations (for example `MathTex(r"T = 2\pi\sqrt{a^3/\mu}")`),
install MiKTeX (`winget install MiKTeX.MiKTeX`). On the first render, let it install
missing packages when it asks. Note that `DecimalNumber`, `Integer` and axis numbers also
need LaTeX. That's why the clock in `OrbitPeriods` is built with `Text`.

---

## Tweaking

- **Orbits**: edit the `Orbit(...)` definitions at the bottom of `orbital_mechanics.py`.
  For example, change `GSO_INCLINED`'s `i_deg=30` to `5` and the figure-eight shrinks.
- **Pacing**: each scene's `run_time=` values set how long a simulated day takes on screen.
- **Colours**: the `COL` dictionary at the top of `scenes.py`.

## Simplifications

- Pure two-body motion. There are no J2/oblateness, Sun/Moon or drag perturbations, so the
  inclined GSO's figure-eight and the HEO track repeat exactly. The book's Sec. 3.1 covers
  these effects. The HEO uses i = 63.4° because, as BMW explains, that inclination stops
  the major axis from rotating.
- The ground-track map is a plain latitude/longitude grid with no coastlines. Longitude 0
  is arbitrary.
- In `InclinationMatters` the Earth is drawn 1.6× larger than scale so it's easier to see.
  `OrbitPeriods` is drawn fully to scale.
- "LEO / MEO / HEO" here are representative examples (ISS-like, GPS-like, Molniya-like),
  not specific spacecraft.
