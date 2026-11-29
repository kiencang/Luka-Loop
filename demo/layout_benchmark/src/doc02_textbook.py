"""Build 02_textbook_margin_heat_transfer_4p.pdf (4-page STEM textbook chapter with 70/30 margin sidebar).

All physical laws, material thermal conductivities at 300 K, worked calculations, and transient
error-function profiles follow standard heat transfer physics (Incropera & DeWitt).
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf

from common import (
    BENCHMARK_DIR,
    FONT_ARIAL_BOLD,
    FONT_ARIAL_REG,
    build_pdf_with_overlays,
    draw_arrow,
    img_data_uri,
)

OUT_PDF = BENCHMARK_DIR / "02_textbook_margin_heat_transfer_4p.pdf"


def make_fig42_transient_base(path: Path) -> None:
    """Page 2 — Exact 1D semi-infinite solid transient conduction profiles T(x,t) via erfc (hybrid base)."""
    # Semi-infinite carbon steel bar (alpha = 1.77e-5 m^2/s), T_i = 20 C, T_s = 120 C
    alpha = 1.77e-5
    t_i, t_s = 20.0, 120.0
    x_mm = np.linspace(0.0, 120.0, 300)
    x_m = x_mm / 1000.0

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.6, "axes.linewidth": 0.75})
    fig, ax = plt.subplots(figsize=(4.4, 2.2), dpi=300)
    times = [(10, "#93c5fd", "t = 10 s"), (30, "#3b82f6", "t = 30 s"), (120, "#1d4ed8", "t = 120 s"), (300, "#0f172a", "t = 300 s")]
    for sec, col, lbl in times:
        eta = x_m / (2.0 * math.sqrt(alpha * sec))
        temp = t_s + (t_i - t_s) * np.vectorize(math.erf)(eta)
        ax.plot(x_mm, temp, color=col, lw=1.6, label=lbl)

    ax.axhline(t_i, color="#94a3b8", lw=0.7, ls=":")
    ax.set_title("1D Transient Conduction in Carbon Steel (α = 1.77×10⁻⁵ m²/s)", fontsize=8.0, fontweight="bold", pad=4)
    ax.set_xlabel("Depth x (mm)", fontsize=7.6)
    ax.set_ylabel("Temperature T (°C)", fontsize=7.6)
    ax.set_xlim(0, 120)
    ax.set_ylim(15, 128)
    ax.grid(True, ls="--", lw=0.45, alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper right", fontsize=6.4, frameon=True, framealpha=0.92)
    ax.tick_params(labelsize=6.9)
    fig.tight_layout(pad=0.45)
    fig.savefig(path, dpi=300)
    plt.close(fig)


def make_fig43_conductivity(path: Path) -> None:
    """Page 3 — Exact log-scale engineering thermal conductivity k at 300 K (Group B raster)."""
    materials = [
        ("Still Air", 0.026, "#94a3b8"),
        ("Mineral Wool", 0.040, "#64748b"),
        ("Water (liquid)", 0.613, "#0ea5e9"),
        ("Borosilicate Glass", 1.14, "#0284c7"),
        ("Stainless Steel 304", 14.9, "#6366f1"),
        ("Carbon Steel", 60.5, "#4f46e5"),
        ("Aluminum (pure)", 237.0, "#059669"),
        ("Copper (pure)", 401.0, "#b45309"),
    ]
    labels = [m[0] for m in materials]
    vals = [m[1] for m in materials]
    cols = [m[2] for m in materials]

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.6, "axes.linewidth": 0.75})
    fig, ax = plt.subplots(figsize=(6.4, 2.05), dpi=300)
    y = np.arange(len(labels))
    bars = ax.barh(y, vals, color=cols, height=0.62, edgecolor="#1e293b", linewidth=0.4)
    ax.set_xscale("log")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=7.3)
    ax.set_xlim(0.015, 1200)
    ax.set_xlabel("Thermal Conductivity k at 300 K (W / (m·K), log scale)", fontsize=7.6)
    ax.set_title("Thermal Conductivity Span Across Standard Engineering Materials (300 K)", fontsize=8.4, fontweight="bold", pad=4)
    for bar, v in zip(bars, vals):
        ax.text(v * 1.18, bar.get_y() + bar.get_height() / 2.0, f"{v:g} W/(m·K)", va="center", ha="left", fontsize=6.8, color="#0f172a")
    ax.grid(True, axis="x", which="both", ls="--", lw=0.4, alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=6.9)
    fig.tight_layout(pad=0.5)
    fig.savefig(path, dpi=300)
    plt.close(fig)


def make_table_thumbnails(tmp_dir: Path) -> dict[str, str]:
    """Page 3 — Four crisp schematic PNG thumbnails embedded inside Table 4.1 <td> cells (table_cell)."""
    uris: dict[str, str] = {}

    def _save(name: str, draw_fn) -> None:
        fig, ax = plt.subplots(figsize=(1.45, 1.05), dpi=200)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6)
        ax.axis("off")
        draw_fn(ax)
        out = tmp_dir / f"thumb_{name}.png"
        fig.tight_layout(pad=0.05)
        fig.savefig(out, dpi=200, facecolor="#ffffff")
        plt.close(fig)
        uris[name] = img_data_uri(out)

    def _plane_wall(ax):
        ax.add_patch(plt.Rectangle((3.2, 0.7), 3.6, 4.6, fc="#dbeafe", ec="#1d4ed8", lw=1.4))
        ax.annotate("", xy=(8.6, 3.0), xytext=(1.4, 3.0), arrowprops={"arrowstyle": "->", "color": "#dc2626", "lw": 1.6})
        ax.text(1.5, 4.5, "T1", fontsize=8, fontweight="bold", color="#b91c1c")
        ax.text(7.6, 4.5, "T2", fontsize=8, fontweight="bold", color="#1d4ed8")
        ax.text(5.0, 1.3, "L", fontsize=8, ha="center", color="#0f172a")

    def _cylinder(ax):
        th = np.linspace(0, 2 * np.pi, 100)
        ax.fill(5 + 2.4 * np.cos(th), 3 + 2.4 * np.sin(th), fc="#dcfce7", ec="#047857", lw=1.4)
        ax.fill(5 + 1.15 * np.cos(th), 3 + 1.15 * np.sin(th), fc="#ffffff", ec="#047857", lw=1.2)
        ax.annotate("", xy=(7.3, 3.0), xytext=(5.0, 3.0), arrowprops={"arrowstyle": "->", "color": "#dc2626", "lw": 1.3})
        ax.text(5.0, 2.8, "r1", fontsize=7.5, ha="center", va="center")
        ax.text(7.7, 4.5, "r2", fontsize=7.5, color="#047857")

    def _sphere(ax):
        th = np.linspace(0, 2 * np.pi, 100)
        ax.fill(5 + 2.4 * np.cos(th), 3 + 2.4 * np.sin(th), fc="#fef3c7", ec="#b45309", lw=1.4)
        ax.fill(5 + 1.05 * np.cos(th), 3 + 1.05 * np.sin(th), fc="#ffffff", ec="#b45309", lw=1.1, ls="--")
        ax.plot([5 - 2.4, 5 + 2.4], [3, 3], color="#b45309", lw=0.6, ls=":")
        ax.annotate("", xy=(6.8, 4.5), xytext=(5.0, 3.0), arrowprops={"arrowstyle": "->", "color": "#dc2626", "lw": 1.2})
        ax.text(7.5, 4.6, "q_r", fontsize=7.5, color="#b91c1c")

    def _fin(ax):
        ax.add_patch(plt.Rectangle((1.0, 0.6), 1.6, 4.8, fc="#cbd5e1", ec="#334155", lw=1.2))
        ax.add_patch(plt.Rectangle((2.6, 2.2), 6.2, 1.6, fc="#fee2e2", ec="#b91c1c", lw=1.3))
        for xp in (4.0, 5.7, 7.4):
            ax.annotate("", xy=(xp, 5.1), xytext=(xp, 3.9), arrowprops={"arrowstyle": "->", "color": "#0284c7", "lw": 1.0})
            ax.annotate("", xy=(xp, 0.9), xytext=(xp, 2.1), arrowprops={"arrowstyle": "->", "color": "#0284c7", "lw": 1.0})
        ax.text(5.7, 3.0, "Fin L", fontsize=7.2, ha="center", va="center", color="#7f1d1d")

    _save("wall", _plane_wall)
    _save("cyl", _cylinder)
    _save("sph", _sphere)
    _save("fin", _fin)
    return uris


def build_html(tmp_dir: Path) -> str:
    fig42_path = tmp_dir / "fig42_transient.png"
    fig43_path = tmp_dir / "fig43_conductivity.png"
    make_fig42_transient_base(fig42_path)
    make_fig43_conductivity(fig43_path)
    thumbs = make_table_thumbnails(tmp_dir)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Chapter 4: Fundamentals of Heat Conduction, Convection, and Thermal Resistance Networks</title>
<style>
@page {{ size: A4 portrait; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{
    margin: 0; padding: 0; background: #ffffff; color: #1e293b;
    font-family: Georgia, "Times New Roman", serif; font-size: 9.2pt; line-height: 1.4;
}}
.page {{
    width: 210mm; height: 297mm; padding: 12mm 13mm 12mm 13mm;
    overflow: hidden; page-break-after: always; break-after: page;
    display: flex; flex-direction: column;
}}
.page:last-child {{ page-break-after: auto; break-after: auto; }}
.running-header {{
    font-family: Arial, Helvetica, sans-serif; font-size: 7.4pt; color: #64748b;
    border-bottom: 0.7pt solid #cbd5e1; padding-bottom: 3pt; margin-bottom: 9pt;
    display: flex; justify-content: space-between;
}}
.chapter-opener {{
    border-bottom: 2pt solid #0f172a; padding-bottom: 8pt; margin-bottom: 9pt;
    display: grid; grid-template-columns: 28mm 1fr; gap: 6mm; align-items: end;
}}
.ch-num {{
    font-family: Arial, Helvetica, sans-serif; font-size: 40pt; font-weight: 800;
    line-height: 0.9; color: #0369a1; border-right: 2pt solid #0369a1; padding-right: 5mm;
}}
.ch-kicker {{
    font-family: Arial, Helvetica, sans-serif; font-size: 7.8pt; text-transform: uppercase;
    letter-spacing: 1pt; color: #0369a1; font-weight: 700; margin-bottom: 2pt;
}}
.ch-title {{
    font-family: Arial, Helvetica, sans-serif; font-size: 15.5pt; font-weight: 700;
    line-height: 1.18; color: #0f172a; margin: 0;
}}
.obj-box {{
    background: #f0f9ff; border: 0.7pt solid #bae6fd; border-left: 3pt solid #0284c7;
    border-radius: 3pt; padding: 6pt 9pt; margin-bottom: 9pt; font-size: 8.4pt;
}}
.obj-title {{ font-family: Arial, Helvetica, sans-serif; font-weight: 700; color: #075985; margin-bottom: 3pt; font-size: 8.6pt; }}
.obj-box ol {{ margin: 0; padding-left: 15pt; }}
.obj-box li {{ margin-bottom: 2pt; }}
.margin-grid {{
    display: grid; grid-template-columns: 66% 30%; column-gap: 4%; align-items: start;
}}
.main-col h2 {{
    font-family: Arial, Helvetica, sans-serif; font-size: 10.6pt; color: #0f172a;
    margin: 7pt 0 3.5pt; border-bottom: 0.6pt solid #cbd5e1; padding-bottom: 1.5pt;
}}
.main-col h2.top {{ margin-top: 0; }}
.main-col p {{ margin: 0 0 5pt; text-align: left; }}
.margin-col {{
    border-left: 0.7pt solid #e2e8f0; padding-left: 4mm;
    font-family: Arial, Helvetica, sans-serif; font-size: 7.6pt; line-height: 1.35; color: #475569;
}}
.margin-note {{ margin-bottom: 8pt; }}
.margin-head {{ color: #0f172a; font-weight: 700; display: block; margin-bottom: 1.5pt; font-size: 7.8pt; }}
.eq {{
    display: flex; align-items: center; justify-content: space-between;
    margin: 4.5pt 0; font-family: "Cambria Math", "Times New Roman", serif; font-size: 9.2pt;
}}
.eq-c {{ flex: 1; text-align: center; }}
.eq-n {{ font-size: 8.2pt; color: #475569; }}
.frac {{
    display: inline-flex; flex-direction: column; align-items: center;
    vertical-align: middle; font-size: 8.0pt; line-height: 1.05; margin: 0 1.5pt;
}}
.frac .n {{ border-bottom: 0.6pt solid #1e293b; padding: 0 2pt 1pt; }}
.frac .d {{ padding: 1pt 2pt 0; }}
.ped-box {{
    border-radius: 3pt; padding: 6pt 8pt; margin: 5pt 0 6pt; font-size: 8.3pt; line-height: 1.36;
}}
.ped-head {{ font-family: Arial, Helvetica, sans-serif; font-weight: 700; font-size: 8.5pt; margin-bottom: 2.5pt; }}
.ped-def {{ background: #eff6ff; border: 0.6pt solid #bfdbfe; border-left: 3pt solid #1d4ed8; }}
.ped-def .ped-head {{ color: #1e3a8a; }}
.ped-ex {{ background: #ecfdf5; border: 0.6pt solid #a7f3d0; border-left: 3pt solid #059669; }}
.ped-ex .ped-head {{ color: #065f46; }}
.ped-warn {{ background: #fffbeb; border: 0.6pt solid #fde68a; border-left: 3pt solid #d97706; }}
.ped-warn .ped-head {{ color: #92400e; }}
.ped-key {{ background: #f1f5f9; border: 0.6pt solid #cbd5e1; border-left: 3pt solid #334155; }}
.ped-key .ped-head {{ color: #0f172a; }}
.ped-box ol {{ margin: 2pt 0 0; padding-left: 14pt; }}
.ped-box li {{ margin-bottom: 1.5pt; }}
figure.fig-block {{ margin: 5pt 0; text-align: center; }}
figure.fig-block img {{ max-width: 100%; height: auto; display: block; margin: 0 auto 2.5pt; }}
figcaption {{ font-family: Arial, Helvetica, sans-serif; font-size: 7.4pt; line-height: 1.3; color: #475569; text-align: left; }}
.margin-vec-slot {{ width: 100%; height: 28mm; margin-bottom: 3pt; }}
table.geo-tbl {{
    width: 100%; border-collapse: collapse; font-size: 8.0pt; line-height: 1.3; margin: 4pt 0 6pt;
}}
table.geo-tbl th {{
    font-family: Arial, Helvetica, sans-serif; background: #f1f5f9; color: #0f172a;
    border-top: 1.2pt solid #0f172a; border-bottom: 0.8pt solid #0f172a;
    padding: 4pt 5pt; text-align: left; font-weight: 700;
}}
table.geo-tbl td {{
    border-bottom: 0.6pt solid #cbd5e1; padding: 3pt 5pt; vertical-align: middle;
}}
table.geo-tbl tr:last-child td {{ border-bottom: 1.2pt solid #0f172a; }}
table.geo-tbl td.thumb-cell {{ width: 31mm; text-align: center; padding: 2.5pt; }}
table.geo-tbl td.thumb-cell img {{ width: 28mm; height: auto; display: block; margin: 0 auto; }}
.summary-2col {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 6mm;
    background: #f8fafc; border: 0.8pt solid #cbd5e1; border-top: 2.5pt solid #0369a1;
    padding: 7pt 9pt; margin-bottom: 9pt; font-size: 8.4pt; line-height: 1.38;
}}
.summary-2col h3 {{ font-family: Arial, Helvetica, sans-serif; font-size: 8.8pt; color: #075985; margin: 0 0 3pt; }}
.summary-2col ul {{ margin: 0; padding-left: 13pt; }}
.summary-2col li {{ margin-bottom: 2.5pt; }}
.ex-list {{ margin: 3pt 0 0; padding-left: 16pt; font-size: 8.6pt; line-height: 1.4; }}
.ex-list > li {{ margin-bottom: 6pt; }}
.sub-list {{ list-style-type: lower-alpha; margin: 2.5pt 0 0; padding-left: 15pt; }}
.sub-list li {{ margin-bottom: 2pt; }}
.footnotes {{
    margin-top: auto; border-top: 0.6pt solid #cbd5e1; padding-top: 3pt;
    font-family: Arial, Helvetica, sans-serif; font-size: 7.2pt; color: #64748b;
}}
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<section class="page" id="p1">
  <div class="running-header">
    <span>Engineering Heat Transfer &mdash; Textbook Reference Edition</span>
    <span>Chapter 4 &bull; Page 1</span>
  </div>

  <div class="chapter-opener">
    <div class="ch-num">04</div>
    <div>
      <div class="ch-kicker">Chapter Four &bull; Transport Phenomena</div>
      <h1 class="ch-title">Fundamentals of Heat Conduction, Convection, and Thermal Resistance Networks</h1>
    </div>
  </div>

  <div class="obj-box">
    <div class="obj-title">Learning Objectives</div>
    <ol>
      <li>Apply Fourier's law of conduction, Newton's law of cooling, and the Stefan–Boltzmann radiation law to steady-state thermal systems.</li>
      <li>Construct series and parallel thermal resistance networks for composite walls, insulated pipes, and heat-sink boundaries.</li>
      <li>Quantify transient thermal penetration depth in semi-infinite solids using the complementary error function.</li>
    </ol>
  </div>

  <div class="margin-grid">
    <div class="main-col">
      <h2 class="top">4.1 Physical Modes of Heat Transfer</h2>
      <p>Whenever a spatial temperature gradient exists within a stationary medium—solid or fluid—thermal energy transfers from higher to lower temperature by <strong>conduction</strong>. At the microscopic scale, conduction proceeds via lattice vibrations (phonons) in dielectric solids and via free-electron transport in metals, which explains why pure copper exhibits a thermal conductivity more than 350 times greater than borosilicate glass at 300 K.</p>
      <p>The fundamental rate equation for one-dimensional steady conduction along coordinate <i>x</i> is <strong>Fourier's law</strong>:</p>
      <div class="eq">
        <div class="eq-c"><i>q<sub>x</sub></i>&Prime; = &minus;<i>k</i> <span class="frac"><span class="n"><i>dT</i></span><span class="d"><i>dx</i></span></span>, &nbsp;&nbsp; <i>q<sub>x</sub></i> = <i>q<sub>x</sub></i>&Prime; &middot; <i>A</i></div>
        <span class="eq-n">(4.1)</span>
      </div>
      <p>where <i>q<sub>x</sub></i>&Prime; is the heat flux (W/m<sup>2</sup>), <i>k</i> is thermal conductivity (W/(m&middot;K)), <i>A</i> is the cross-sectional area normal to heat flow (m<sup>2</sup>), and the minus sign enforces the second law of thermodynamics: heat flows down the temperature gradient.</p>
      <h2>4.2 Surface Convection &amp; Radiation</h2>
      <p>Energy transfer between a solid surface at temperature <i>T<sub>s</sub></i> and an adjacent moving fluid at bulk temperature <i>T</i><sub>&infin;</sub> combines fluid diffusion with bulk advection. Regardless of flow complexity, engineering analysis expresses convective heat flux through <strong>Newton's law of cooling</strong>:</p>
      <div class="eq">
        <div class="eq-c"><i>q</i><sub>conv</sub>&Prime; = <i>h</i> (<i>T<sub>s</sub></i> &minus; <i>T</i><sub>&infin;</sub>)</div>
        <span class="eq-n">(4.2)</span>
      </div>
      <p>Unlike thermal conductivity <i>k</i>, which is an intrinsic thermophysical property of a material, the convection coefficient <i>h</i> (W/(m<sup>2</sup>&middot;K)) depends on boundary-layer geometry, fluid velocity, and turbulence intensity. Typical values span 2–25 W/(m<sup>2</sup>&middot;K) for free convection in air, 25–250 W/(m<sup>2</sup>&middot;K) for forced convection in air, and 100–20,000 W/(m<sup>2</sup>&middot;K) for forced liquid convection.</p>
      <p>Simultaneously, every surface at absolute temperature <i>T<sub>s</sub></i> (K) exchanges electromagnetic radiation with large surroundings at <i>T</i><sub>sur</sub> according to the <strong>Stefan–Boltzmann law</strong>:</p>
      <div class="eq">
        <div class="eq-c"><i>q</i><sub>rad</sub>&Prime; = &epsilon;&sigma; (<i>T<sub>s</sub></i><sup>4</sup> &minus; <i>T</i><sub>sur</sub><sup>4</sup>), &nbsp;&nbsp; &sigma; = 5.670 &times; 10<sup>&minus;8</sup> W/(m<sup>2</sup>&middot;K<sup>4</sup>)</div>
        <span class="eq-n">(4.3)</span>
      </div>
    </div>

    <div class="margin-col">
      <div class="margin-note">
        <div class="margin-head">SI Unit Reminder</div>
        Heat rate <i>q</i> is measured in watts (1 W = 1 J/s). Heat flux <i>q</i>&Prime; = <i>q</i>/<i>A</i> has units of W/m<sup>2</sup>. Always convert temperatures to kelvin (K = &deg;C + 273.15) before evaluating radiation in Eq. (4.3).
      </div>
      <div class="margin-note">
        <div class="margin-head">Thermal–Electrical Analogy</div>
        <div class="margin-vec-slot" id="p1-margin-vec"></div>
        <figcaption><strong>Fig. 4.1.</strong> Series thermal resistance equivalence linking heat rate <i>q</i> to temperature drop &Delta;<i>T</i> across a plane wall.</figcaption>
      </div>
      <div class="margin-note">
        <div class="margin-head">Surface Emissivity (&epsilon;)</div>
        An ideal blackbody has &epsilon; = 1. Polished metals typically exhibit &epsilon; = 0.03–0.15, whereas anodized aluminum, painted surfaces, and glass range from 0.80 to 0.95.
      </div>
    </div>
  </div>

  <div class="footnotes">
    Standard reference values compiled at 300 K and atmospheric pressure (101.325 kPa); see Incropera et al., <em>Fundamentals of Heat and Mass Transfer</em>, 7th ed.
  </div>
</section>

<!-- ==================== PAGE 2 ==================== -->
<section class="page" id="p2">
  <div class="running-header">
    <span>Chapter 4: Heat Conduction, Convection &amp; Thermal Resistance Networks</span>
    <span>Page 2</span>
  </div>

  <div class="margin-grid">
    <div class="main-col">
      <h2 class="top">4.3 Thermal Resistance Networks</h2>
      <div class="ped-box ped-def">
        <div class="ped-head">Definition 4.1 &mdash; Steady-State Thermal Resistance</div>
        Under steady, one-dimensional heat transfer with no internal heat generation and constant properties, the thermal resistance between two isothermal surfaces is <i>R</i><sub>th</sub> = &Delta;<i>T</i> / <i>q</i> (K/W). For a plane wall of thickness <i>L</i>, <i>R</i><sub>cond</sub> = <i>L</i> / (<i>kA</i>); for a convective boundary, <i>R</i><sub>conv</sub> = 1 / (<i>hA</i>).
      </div>

      <p>Just as electrical resistors in series sum directly, multilayer barriers such as insulated furnace walls or semiconductor packages combine into a total resistance <i>R</i><sub>tot</sub> = &Sigma;<i>R<sub>i</sub></i>, yielding <i>q</i> = (<i>T</i><sub>&infin;,1</sub> &minus; <i>T</i><sub>&infin;,2</sub>) / <i>R</i><sub>tot</sub>.</p>

      <div class="ped-box ped-ex">
        <div class="ped-head">Worked Example 4.1 &mdash; Composite Furnace Wall Heat Loss</div>
        A flat wall (area <i>A</i> = 2.0 m<sup>2</sup>) consists of a 10 mm carbon steel plate (<i>k</i><sub>1</sub> = 60.5 W/(m&middot;K)) backed by 50 mm mineral wool insulation (<i>k</i><sub>2</sub> = 0.040 W/(m&middot;K)). The inner steel face is held at <i>T</i><sub>1</sub> = 220&deg;C, while outer ambient air is at <i>T</i><sub>&infin;</sub> = 20&deg;C with <i>h</i> = 10 W/(m<sup>2</sup>&middot;K). Find the steady heat loss <i>q</i>.
        <ol>
          <li>Steel conduction resistance: <i>R</i><sub>1</sub> = 0.010 / (60.5 &times; 2.0) = 8.26 &times; 10<sup>&minus;5</sup> K/W.</li>
          <li>Insulation resistance: <i>R</i><sub>2</sub> = 0.050 / (0.040 &times; 2.0) = 0.6250 K/W.</li>
          <li>Outer convection resistance: <i>R</i><sub>conv</sub> = 1 / (10 &times; 2.0) = 0.0500 K/W.</li>
          <li>Total resistance &amp; heat rate: <i>R</i><sub>tot</sub> = 0.6751 K/W &rArr; <i>q</i> = (220 &minus; 20) / 0.6751 = <strong>296.3 W</strong>.</li>
        </ol>
      </div>

      <div class="ped-box ped-warn">
        <div class="ped-head">Engineering Caution &mdash; Contact Resistance &amp; High-Temperature Radiation</div>
        Microscopic surface roughness traps air pockets between bolted metallic layers, creating interfacial thermal contact resistance <i>R</i><sub><i>t,c</i></sub> that can exceed the bulk resistance of thin metal plates. Additionally, above 200&deg;C in still air, linearized radiation <i>h<sub>r</sub></i> = &epsilon;&sigma;(<i>T<sub>s</sub></i> + <i>T</i><sub>sur</sub>)(<i>T<sub>s</sub></i><sup>2</sup> + <i>T</i><sub>sur</sub><sup>2</sup>) often rivals or exceeds free convection and cannot be neglected.
      </div>

      <h2>4.4 Transient Semi-Infinite Conduction</h2>
      <p>When a thick solid initially at uniform temperature <i>T<sub>i</sub></i> experiences a sudden surface temperature change to <i>T<sub>s</sub></i> at <i>t</i> = 0, the exact analytical solution of the 1D heat diffusion equation &part;<i>T</i>/&part;<i>t</i> = &alpha;&part;<sup>2</sup><i>T</i>/&part;<i>x</i><sup>2</sup> is governed by the error function:</p>
      <div class="eq">
        <div class="eq-c"><span class="frac"><span class="n"><i>T</i>(<i>x, t</i>) &minus; <i>T<sub>s</sub></i></span><span class="d"><i>T<sub>i</sub></i> &minus; <i>T<sub>s</sub></i></span></span> = erf(<span class="frac"><span class="n"><i>x</i></span><span class="d">2&radic;(&alpha;<i>t</i>)</span></span>)</div>
        <span class="eq-n">(4.4)</span>
      </div>

      <figure class="fig-block">
        <img src="{img_data_uri(fig42_path)}" alt="Transient temperature profiles in carbon steel" style="width: 96%;">
        <figcaption><strong>Fig. 4.2.</strong> Exact temperature profiles <i>T</i>(<i>x, t</i>) in a semi-infinite carbon steel block (&alpha; = 1.77 &times; 10<sup>&minus;5</sup> m<sup>2</sup>/s) initially at 20&deg;C after stepping the surface to 120&deg;C. Vector callouts identify the boundary condition and thermal penetration depth &delta;<sub>th</sub> &approx; 3.64&radic;(&alpha;<i>t</i>).</figcaption>
      </figure>
    </div>

    <div class="margin-col">
      <div class="margin-note" style="margin-top: 2mm;">
        <div class="margin-head">Dominant Resistance</div>
        In Example 4.1, mineral wool contributes <strong>92.6%</strong> of total thermal resistance, whereas the steel plate contributes only 0.012%. Improving insulation thickness or lowering <i>k</i><sub>2</sub> therefore yields the largest reduction in heat loss.
      </div>
      <div class="margin-note" style="margin-top: 24mm;">
        <div class="margin-head">Thermal Diffusivity (&alpha;)</div>
        Defined as &alpha; = <i>k</i> / (&rho;<i>c<sub>p</sub></i>) (m<sup>2</sup>/s), diffusivity measures how quickly a material adjusts thermally relative to its heat-storage capacity. Copper (&alpha; = 1.17 &times; 10<sup>&minus;4</sup> m<sup>2</sup>/s) responds ~6.6&times; faster than carbon steel.
      </div>
      <div class="ped-box ped-key" style="margin-top: 18mm; font-family: Arial, Helvetica, sans-serif; font-size: 7.5pt;">
        <div class="ped-head" style="font-size: 7.9pt;">Key Takeaway</div>
        A finite slab of thickness <i>L</i> behaves as a semi-infinite solid so long as the Fourier number Fo = &alpha;<i>t</i>/<i>L</i><sup>2</sup> stays below ~0.05.
      </div>
    </div>
  </div>

  <div class="footnotes">
    Error function values: erf(0) = 0, erf(0.5) = 0.5205, erf(1.0) = 0.8427, erf(1.82) = 0.9900 (99% penetration benchmark).
  </div>
</section>

<!-- ==================== PAGE 3 ==================== -->
<section class="page" id="p3">
  <div class="running-header">
    <span>Engineering Heat Transfer &mdash; Textbook Reference Edition</span>
    <span>Chapter 4 &bull; Page 3</span>
  </div>

  <div class="main-col">
    <h2 class="top">4.5 Canonical Geometries &amp; Resistance Summary</h2>
    <p>Engineering components frequently depart from planar slabs into cylindrical piping, spherical vessels, and extended surfaces (fins) that amplify convective surface area. Table 4.1 pairs each geometry's schematic cross-section with its exact steady-state thermal resistance formula and characteristic engineering application.</p>

    <div style="font-family: Arial, Helvetica, sans-serif; font-size: 8.2pt; font-weight: 700; color: #0f172a; margin-bottom: 3pt;">Table 4.1 &mdash; Steady-State Conduction and Fin Resistance Expressions Across Canonical Geometries</div>
    <table class="geo-tbl">
      <thead>
        <tr>
          <th style="width: 31mm; text-align:center;">Schematic</th>
          <th style="width: 30mm;">Geometry</th>
          <th style="width: 50mm;">Thermal Resistance <i>R</i><sub>th</sub> (K/W)</th>
          <th>Key Assumption &amp; Typical Use</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td class="thumb-cell"><img src="{thumbs['wall']}" alt="Plane wall schematic"></td>
          <td><strong>Plane Wall</strong><br>Thickness <i>L</i>, area <i>A</i></td>
          <td><i>R</i><sub>cond</sub> = <i>L</i> / (<i>kA</i>)</td>
          <td>Constant cross-section, 1D steady conduction; building envelopes, furnace linings, PCB heat spreaders.</td>
        </tr>
        <tr>
          <td class="thumb-cell"><img src="{thumbs['cyl']}" alt="Hollow cylinder schematic"></td>
          <td><strong>Hollow Cylinder</strong><br>Radii <i>r</i><sub>1</sub>, <i>r</i><sub>2</sub>; length <i>L</i></td>
          <td><i>R</i><sub>cond</sub> = ln(<i>r</i><sub>2</sub> / <i>r</i><sub>1</sub>) / (2&pi;<i>kL</i>)</td>
          <td>Radial conduction only; insulated steam pipes, coaxial heat exchangers, high-voltage cable sheaths.</td>
        </tr>
        <tr>
          <td class="thumb-cell"><img src="{thumbs['sph']}" alt="Hollow sphere schematic"></td>
          <td><strong>Hollow Sphere</strong><br>Radii <i>r</i><sub>1</sub>, <i>r</i><sub>2</sub></td>
          <td><i>R</i><sub>cond</sub> = (1/<i>r</i><sub>1</sub> &minus; 1/<i>r</i><sub>2</sub>) / (4&pi;<i>k</i>)</td>
          <td>Spherically symmetric radial flow; cryogenic LNG storage dewars, thermal sensor beads.</td>
        </tr>
        <tr>
          <td class="thumb-cell"><img src="{thumbs['fin']}" alt="Straight rectangular fin schematic"></td>
          <td><strong>Adiabatic-Tip Fin</strong><br>Perimeter <i>P</i>, area <i>A<sub>c</sub></i></td>
          <td><i>R</i><sub>fin</sub> = [<i>M</i> tanh(<i>mL</i>)]<sup>&minus;1</sup>,<br><i>M</i> = &radic;(<i>hPkA<sub>c</sub></i>), <i>m</i> = &radic;(<i>hP</i> / <i>kA<sub>c</sub></i>)</td>
          <td>1D conduction along fin with uniform <i>h</i>; air-cooled CPU heat sinks, power-electronics extrusions.</td>
        </tr>
      </tbody>
    </table>

    <h2>4.6 Material Thermal Conductivity Across Four Orders of Magnitude</h2>
    <p>Selecting an appropriate material for either thermal management or insulation requires understanding how strongly <i>k</i> varies across material classes. Fig. 4.3 contrasts representative engineering solids and fluids at 300 K on a logarithmic scale spanning more than four orders of magnitude, from still air (0.026 W/(m&middot;K)) to pure copper (401 W/(m&middot;K)).</p>

    <figure class="fig-block" style="margin-top: 4pt;">
      <img src="{img_data_uri(fig43_path)}" alt="Log-scale bar chart of thermal conductivity at 300 K" style="width: 94%;">
      <figcaption><strong>Fig. 4.3.</strong> Representative thermal conductivities at 300 K across gases, fibrous insulators, liquids, ceramics, alloys, and pure metals. High-conductivity metals (copper, aluminum) minimize spreading resistance, while trapped-gas fibrous mats exploit the low conductivity of still air.</figcaption>
    </figure>
  </div>

  <div class="footnotes">
    For insulated cylinders, adding insulation increases surface area while increasing conduction resistance; heat loss peaks at the critical radius <i>r</i><sub>cr</sub> = <i>k</i>/<i>h</i>.
  </div>
</section>

<!-- ==================== PAGE 4 ==================== -->
<section class="page" id="p4">
  <div class="running-header">
    <span>Chapter 4: Heat Conduction, Convection &amp; Thermal Resistance Networks</span>
    <span>Page 4</span>
  </div>

  <div class="main-col">
    <h2 class="top">Chapter 4 Summary</h2>
    <div class="summary-2col">
      <div>
        <h3>Core Rate Equations</h3>
        <ul>
          <li><strong>Conduction (Fourier):</strong> <i>q<sub>x</sub></i> = &minus;<i>kA</i> (<i>dT</i>/<i>dx</i>); driven by material conductivity <i>k</i>.</li>
          <li><strong>Convection (Newton):</strong> <i>q</i> = <i>hA</i>(<i>T<sub>s</sub></i> &minus; <i>T</i><sub>&infin;</sub>); governed by boundary-layer coefficient <i>h</i>.</li>
          <li><strong>Radiation (Stefan–Boltzmann):</strong> <i>q</i> = &epsilon;&sigma;<i>A</i>(<i>T<sub>s</sub></i><sup>4</sup> &minus; <i>T</i><sub>sur</sub><sup>4</sup>) with absolute temperatures in kelvin.</li>
        </ul>
      </div>
      <div>
        <h3>Analysis Principles</h3>
        <ul>
          <li><strong>Series Networks:</strong> Total thermal resistance sums across adjacent layers; the largest individual resistance controls overall heat rate.</li>
          <li><strong>Curved &amp; Finned Surfaces:</strong> Cross-sectional area varies with radius in cylinders/spheres; fins are most effective when Biot number Bi = <i>ht</i>/(2<i>k</i>) &lt; 0.1.</li>
          <li><strong>Transient Penetration:</strong> Thermal wave depth grows proportionally to &radic;(&alpha;<i>t</i>), not linearly with time.</li>
        </ul>
      </div>
    </div>

    <h2>End-of-Chapter Exercises</h2>
    <ol class="ex-list">
      <li><strong>Double-Pane Window Thermal Resistance.</strong> Consider a vertical window of area <i>A</i> = 1.5 m<sup>2</sup> composed of two 4 mm borosilicate glass panes (<i>k<sub>g</sub></i> = 1.14 W/(m&middot;K)) separated by a 10 mm stagnant air gap (<i>k<sub>a</sub></i> = 0.026 W/(m&middot;K)). Indoor and outdoor convection coefficients are <i>h<sub>i</sub></i> = 10 W/(m<sup>2</sup>&middot;K) and <i>h<sub>o</sub></i> = 30 W/(m<sup>2</sup>&middot;K), with <i>T</i><sub>&infin;,<i>i</i></sub> = 22&deg;C and <i>T</i><sub>&infin;,<i>o</i></sub> = &minus;5&deg;C.
        <ol class="sub-list">
          <li>Draw the equivalent series thermal resistance circuit from indoor air to outdoor air and evaluate each individual resistance (K/W).</li>
          <li>Compute the steady rate of heat loss through the window (W) and the temperature of the inner glass surface facing the room.</li>
          <li>Compare the heat loss to a single 8 mm glass pane under identical boundary conditions and explain why the air gap dominates.</li>
        </ol>
      </li>
      <li><strong>Insulated Steam Pipe &amp; Critical Radius.</strong> A horizontal steel pipe of outer radius <i>r</i><sub>1</sub> = 25 mm carries saturated steam at 140&deg;C through a room at 20&deg;C (<i>h</i> = 12 W/(m<sup>2</sup>&middot;K)). The pipe is wrapped with a 30 mm layer of mineral wool insulation (<i>k</i> = 0.040 W/(m&middot;K)).
        <ol class="sub-list">
          <li>Calculate the critical radius of insulation <i>r</i><sub>cr</sub> = <i>k</i>/<i>h</i> and verify that adding mineral wool reduces heat loss.</li>
          <li>Determine the steady heat loss per meter of pipe length (W/m) assuming negligible pipe-wall and inner-steam resistance.</li>
        </ol>
      </li>
      <li><strong>Transient Surface Heating of Steel.</strong> A thick carbon steel slab (&alpha; = 1.77 &times; 10<sup>&minus;5</sup> m<sup>2</sup>/s) initially at 20&deg;C has its surface suddenly exposed to 120&deg;C. Using Eq. (4.4), find the depth <i>x</i> (mm) at which the temperature reaches 68&deg;C after <i>t</i> = 120 s, and determine how long it takes for the same temperature to reach twice that depth.</li>
    </ol>

    <h2 style="margin-top: 10pt;">Suggested Textbook References</h2>
    <ul style="font-size: 8.1pt; line-height: 1.4; padding-left: 15pt; margin: 3pt 0 0;">
      <li><strong>T. L. Bergman, A. S. Lavine, F. P. Incropera, and D. P. DeWitt</strong>, <em>Fundamentals of Heat and Mass Transfer</em>, 7th ed., John Wiley &amp; Sons, 2011. ISBN: 978-0-470-50197-9.</li>
      <li><strong>Y. A. &Ccedil;engel and A. J. Ghajar</strong>, <em>Heat and Mass Transfer: Fundamentals and Applications</em>, 5th ed., McGraw-Hill Education, 2015. ISBN: 978-0-07-339818-1.</li>
      <li><strong>J. H. Lienhard IV and J. H. Lienhard V</strong>, <em>A Heat Transfer Textbook</em>, 5th ed., Phlogiston Press, 2019 (open textbook: <a href="https://ahtt.mit.edu/">https://ahtt.mit.edu/</a>).</li>
    </ul>
  </div>

  <div class="footnotes">
    End of Chapter 4 &bull; All thermophysical constants verified against standard SI engineering property tables at 300 K.
  </div>
</section>

</body>
</html>
"""


def _overlay_vectors(doc: pymupdf.Document) -> None:
    # 1) Page 1: Small vector thermal-resistance circuit in right margin (source="vector")
    p1 = doc[0]
    hits = p1.search_for("Fig. 4.1.")
    if not hits:
        raise RuntimeError("Missing 'Fig. 4.1.' anchor on Page 1")
    cap_rect = hits[0]
    p1.insert_font(fontname="fb1", fontfile=FONT_ARIAL_BOLD)
    p1.insert_font(fontname="fr1", fontfile=FONT_ARIAL_REG)

    x0 = cap_rect.x0 + 2.0
    x1 = p1.rect.width - 39.0
    y1 = cap_rect.y0 - 6.0
    y0 = y1 - 66.0
    ym = (y0 + y1) / 2.0 + 4.0

    sh = p1.new_shape()
    # Left node T1, central resistor box R_cond = L/(kA), right node T2
    sh.draw_circle(pymupdf.Point(x0 + 9, ym), 4.0)
    sh.finish(color=(0.72, 0.14, 0.18), fill=(0.99, 0.90, 0.90), width=1.0)
    r_box = pymupdf.Rect(x0 + 34, ym - 12, x1 - 34, ym + 12)
    sh.draw_rect(r_box)
    sh.finish(color=(0.01, 0.41, 0.63), fill=(0.94, 0.98, 1.0), width=1.0)
    sh.draw_circle(pymupdf.Point(x1 - 9, ym), 4.0)
    sh.finish(color=(0.01, 0.41, 0.63), fill=(0.90, 0.96, 1.0), width=1.0)

    sh.draw_line(pymupdf.Point(x0 + 13, ym), pymupdf.Point(r_box.x0, ym))
    sh.finish(color=(0.20, 0.25, 0.33), width=1.0)
    sh.draw_line(pymupdf.Point(r_box.x1, ym), pymupdf.Point(x1 - 13, ym))
    sh.finish(color=(0.20, 0.25, 0.33), width=1.0)

    # Top heat-rate arrow q
    draw_arrow(sh, pymupdf.Point(x0 + 18, y0 + 12), pymupdf.Point(x1 - 18, y0 + 12), (0.78, 0.16, 0.16), width=1.1)
    sh.commit()

    p1.insert_textbox(pymupdf.Rect(x0, y0 + 1, x1, y0 + 11), "Heat Rate q (W)", fontname="fb1", fontsize=6.7, color=(0.75, 0.15, 0.15), align=pymupdf.TEXT_ALIGN_CENTER)
    p1.insert_textbox(pymupdf.Rect(r_box.x0 + 2, r_box.y0 + 6, r_box.x1 - 2, r_box.y1 - 2), "R = L / (kA)", fontname="fb1", fontsize=7.0, color=(0.01, 0.41, 0.63), align=pymupdf.TEXT_ALIGN_CENTER)
    p1.insert_textbox(pymupdf.Rect(x0, ym + 8, x0 + 22, ym + 19), "T1", fontname="fb1", fontsize=7.0, color=(0.72, 0.14, 0.18), align=pymupdf.TEXT_ALIGN_CENTER)
    p1.insert_textbox(pymupdf.Rect(x1 - 22, ym + 8, x1, ym + 19), "T2", fontname="fb1", fontsize=7.0, color=(0.01, 0.41, 0.63), align=pymupdf.TEXT_ALIGN_CENTER)

    # 2) Page 2: Vector callouts overlaid on Fig. 4.2 transient plot (-> source="hybrid")
    p2 = doc[1]
    imgs = p2.get_images(full=True)
    if not imgs:
        raise RuntimeError("Missing Fig. 4.2 raster on Page 2")
    bb = p2.get_image_rects(imgs[0][0])[0]
    p2.insert_font(fontname="fb2", fontfile=FONT_ARIAL_BOLD)

    sh2 = p2.new_shape()
    # Vertical dashed penetration depth marker at t = 120 s (~ x = 100 mm -> ~0.80 across plot)
    pen_x = bb.x0 + 0.72 * bb.width
    sh2.draw_line(pymupdf.Point(pen_x, bb.y0 + 0.17 * bb.height), pymupdf.Point(pen_x, bb.y0 + 0.80 * bb.height))
    sh2.finish(color=(0.72, 0.16, 0.16), width=1.0, dashes="[3 2] 0")

    box_a = pymupdf.Rect(bb.x0 + 0.34 * bb.width, bb.y0 + 0.17 * bb.height, bb.x0 + 0.65 * bb.width, bb.y0 + 0.31 * bb.height)
    sh2.draw_rect(box_a)
    sh2.finish(color=(0.06, 0.14, 0.28), fill=(1.0, 1.0, 1.0), fill_opacity=1.0, width=0.8)
    draw_arrow(sh2, pymupdf.Point(box_a.x0, (box_a.y0 + box_a.y1) / 2.0), pymupdf.Point(bb.x0 + 0.155 * bb.width, bb.y0 + 0.20 * bb.height), (0.06, 0.14, 0.28), width=0.9)

    box_b = pymupdf.Rect(bb.x0 + 0.41 * bb.width, bb.y0 + 0.56 * bb.height, bb.x0 + 0.69 * bb.width, bb.y0 + 0.70 * bb.height)
    sh2.draw_rect(box_b)
    sh2.finish(color=(0.72, 0.16, 0.16), fill=(1.0, 0.96, 0.96), fill_opacity=1.0, width=0.8)
    draw_arrow(sh2, pymupdf.Point(box_b.x1, (box_b.y0 + box_b.y1) / 2.0), pymupdf.Point(pen_x - 1.5, (box_b.y0 + box_b.y1) / 2.0), (0.72, 0.16, 0.16), width=0.9)
    sh2.commit()

    p2.insert_textbox(pymupdf.Rect(box_a.x0 + 1, box_a.y0 + 4.0, box_a.x1 - 1, box_a.y1 - 1), "Surface Ts = 120°C", fontname="fb2", fontsize=6.7, color=(0.06, 0.14, 0.28), align=pymupdf.TEXT_ALIGN_CENTER)
    p2.insert_textbox(pymupdf.Rect(box_b.x0 + 1, box_b.y0 + 4.0, box_b.x1 - 1, box_b.y1 - 1), "Penetration Depth", fontname="fb2", fontsize=6.7, color=(0.72, 0.16, 0.16), align=pymupdf.TEXT_ALIGN_CENTER)


def build() -> Path:
    return build_pdf_with_overlays(OUT_PDF, expected_pages=4, build_html_fn=build_html, overlay_fn=_overlay_vectors)


if __name__ == "__main__":
    build()
