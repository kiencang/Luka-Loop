"""Build 01_ieee_2col_signal_processing_5p.pdf (5-page IEEE-style 2-column DSP paper).

All equations, filter curves, attenuation tables, and references are mathematically exact
classical Digital Signal Processing results (Butterworth, Chebyshev Type I, bilinear transform).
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

OUT_PDF = BENCHMARK_DIR / "01_ieee_2col_signal_processing_5p.pdf"


def _butterworth_mag_db(ratio: np.ndarray, order: int) -> np.ndarray:
    mag = 1.0 / np.sqrt(1.0 + np.power(ratio, 2 * order))
    return 20.0 * np.log10(np.maximum(mag, 1e-6))


def _chebyshev1_mag_db(ratio: np.ndarray, order: int, rp_db: float = 1.0) -> np.ndarray:
    eps = math.sqrt(10.0 ** (rp_db / 10.0) - 1.0)
    tn = np.where(
        ratio <= 1.0,
        np.cos(order * np.arccos(np.clip(ratio, 0.0, 1.0))),
        np.cosh(order * np.arccosh(np.maximum(ratio, 1.0))),
    )
    mag = 1.0 / np.sqrt(1.0 + (eps**2) * (tn**2))
    return 20.0 * np.log10(np.maximum(mag, 1e-6))


def _butterworth_poles(order: int) -> np.ndarray:
    k = np.arange(1, order + 1)
    angles = np.pi * (2 * k + order - 1) / (2 * order)
    return np.exp(1j * angles)


def _group_delay_analog(omega: np.ndarray, poles: np.ndarray) -> np.ndarray:
    # Exact group delay for all-pole analog filter: sum( -Re(p_k) / (Re(p_k)^2 + (w - Im(p_k))^2) )
    tau = np.zeros_like(omega)
    for p in poles:
        sigma = p.real
        wp = p.imag
        tau += -sigma / (sigma**2 + (omega - wp) ** 2)
    return tau


def _step_response_allpole(t: np.ndarray, poles: np.ndarray) -> np.ndarray:
    # Exact residue expansion for H(s) = prod(-p_k) / prod(s - p_k) with step input 1/s
    gain = np.prod(-poles).real
    y = np.ones_like(t, dtype=np.complex128)
    for i, pk in enumerate(poles):
        others = np.delete(poles, i)
        denom = pk * np.prod(pk - others)
        res = gain / denom
        y += res * np.exp(pk * t)
    return y.real


def make_fig1_multipanel(path: Path) -> None:
    """Page 2 — Full-width 3-panel (a)(b)(c) raster figure from exact analytical filter equations."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 7.6,
        "axes.linewidth": 0.75,
    })
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.35), dpi=300)

    # Panel (a): Exact Magnitude Response |H(jw)| in dB
    w = np.logspace(-1, 1, 500)
    ax = axes[0]
    ax.semilogx(w, _butterworth_mag_db(w, 2), color="#0369a1", lw=1.4, ls="--", label="Butterworth N=2")
    ax.semilogx(w, _butterworth_mag_db(w, 4), color="#1d4ed8", lw=1.7, label="Butterworth N=4")
    ax.semilogx(w, _butterworth_mag_db(w, 6), color="#0f172a", lw=1.5, ls="-.", label="Butterworth N=6")
    ax.semilogx(w, _chebyshev1_mag_db(w, 4, 1.0), color="#dc2626", lw=1.5, label="Chebyshev I N=4 (1 dB)")
    ax.axhline(-3.01, color="#64748b", lw=0.7, ls=":")
    ax.axvline(1.0, color="#64748b", lw=0.7, ls=":")
    ax.set_title("(a) Magnitude Response", fontsize=8.4, fontweight="bold", pad=4)
    ax.set_xlabel("Normalized Frequency ω / ωc", fontsize=7.5)
    ax.set_ylabel("Magnitude (dB)", fontsize=7.5)
    ax.set_ylim(-60, 3)
    ax.set_xlim(0.1, 10)
    ax.grid(True, which="both", ls="--", lw=0.4, alpha=0.45)
    ax.legend(loc="lower left", fontsize=5.8, frameon=True, framealpha=0.92)

    # Panel (b): Exact Normalized Group Delay
    ax = axes[1]
    w_lin = np.linspace(0.0, 2.5, 400)
    for order, col, ls in [(2, "#0369a1", "--"), (4, "#1d4ed8", "-"), (6, "#0f172a", "-.")]:
        poles = _butterworth_poles(order)
        ax.plot(w_lin, _group_delay_analog(w_lin, poles), color=col, lw=1.5, ls=ls, label=f"Butterworth N={order}")
    # Chebyshev I N=4 (1 dB ripple) poles
    eps = math.sqrt(10.0**0.1 - 1.0)
    beta = math.asinh(1.0 / eps) / 4.0
    k = np.arange(1, 5)
    theta = np.pi * (2 * k - 1) / 8.0
    cheb_poles = -math.sinh(beta) * np.sin(theta) + 1j * math.cosh(beta) * np.cos(theta)
    ax.plot(w_lin, _group_delay_analog(w_lin, cheb_poles), color="#dc2626", lw=1.5, label="Chebyshev I N=4")
    ax.axvline(1.0, color="#64748b", lw=0.7, ls=":")
    ax.set_title("(b) Normalized Group Delay", fontsize=8.4, fontweight="bold", pad=4)
    ax.set_xlabel("Normalized Frequency ω / ωc", fontsize=7.5)
    ax.set_ylabel("Group Delay τg · ωc", fontsize=7.5)
    ax.set_xlim(0.0, 2.5)
    ax.set_ylim(0.0, 10.5)
    ax.grid(True, ls="--", lw=0.4, alpha=0.45)
    ax.legend(loc="upper right", fontsize=5.8, frameon=True, framealpha=0.92)

    # Panel (c): Exact Unit Step Response
    ax = axes[2]
    t = np.linspace(0.0, 14.0, 400)
    ax.plot(t, _step_response_allpole(t, _butterworth_poles(2)), color="#0369a1", lw=1.4, ls="--", label="Butterworth N=2")
    ax.plot(t, _step_response_allpole(t, _butterworth_poles(4)), color="#1d4ed8", lw=1.7, label="Butterworth N=4")
    ax.plot(t, _step_response_allpole(t, _butterworth_poles(6)), color="#0f172a", lw=1.4, ls="-.", label="Butterworth N=6")
    ax.plot(t, _step_response_allpole(t, cheb_poles), color="#dc2626", lw=1.5, label="Chebyshev I N=4")
    ax.axhline(1.0, color="#64748b", lw=0.7, ls=":")
    ax.set_title("(c) Unit Step Response", fontsize=8.4, fontweight="bold", pad=4)
    ax.set_xlabel("Normalized Time ωc · t", fontsize=7.5)
    ax.set_ylabel("Amplitude y(t)", fontsize=7.5)
    ax.set_xlim(0.0, 14.0)
    ax.set_ylim(-0.05, 1.32)
    ax.grid(True, ls="--", lw=0.4, alpha=0.45)
    ax.legend(loc="lower right", fontsize=5.8, frameon=True, framealpha=0.92)

    for a in axes:
        a.spines["top"].set_visible(False)
        a.spines["right"].set_visible(False)
        a.tick_params(labelsize=6.8)

    fig.tight_layout(pad=0.6, w_pad=0.9)
    fig.savefig(path, dpi=300)
    plt.close(fig)


def make_fig3_polezero_base(path: Path) -> tuple[float, float, float, float]:
    """Page 4 — Base raster z-plane magnitude surface for bilinear-transformed 4th-order Butterworth (hybrid)."""
    x = np.linspace(-1.35, 1.35, 220)
    y = np.linspace(-1.35, 1.35, 220)
    xr, yi = np.meshgrid(x, y)
    z = xr + 1j * yi

    # Exact bilinear transform of 4th-order analog Butterworth (wc = 0.35*pi rad/sample, Omega_c = 2*tan(wc/2))
    wc = 0.35 * np.pi
    om_c = 2.0 * math.tan(wc / 2.0)
    s_poles = om_c * _butterworth_poles(4)
    z_poles = (2.0 + s_poles) / (2.0 - s_poles)
    z_zeros = np.full(4, -1.0 + 0j)

    num = np.ones_like(z, dtype=np.complex128)
    for zz in z_zeros:
        num *= z - zz
    den = np.ones_like(z, dtype=np.complex128)
    for zp in z_poles:
        den *= z - zp
    gain = abs(np.prod(1.0 - z_poles) / np.prod(1.0 - z_zeros))
    h_db = 20.0 * np.log10(np.clip(gain * np.abs(num) / np.maximum(np.abs(den), 1e-4), 1e-3, 100.0))

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 7.6,
        "axes.linewidth": 0.75,
    })
    fig_w, fig_h = 4.0, 2.55
    ax_h = 0.70
    ax_w = ax_h * (fig_h / fig_w)  # exact square axes in figure coordinates
    ax_rect = (0.16, 0.17, ax_w, ax_h)
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=300)
    ax = fig.add_axes(ax_rect)
    cax = fig.add_axes((ax_rect[0] + ax_rect[2] + 0.04, ax_rect[1], 0.036, ax_rect[3]))

    im = ax.imshow(
        h_db,
        origin="lower",
        extent=[-1.35, 1.35, -1.35, 1.35],
        cmap="coolwarm",
        vmin=-30,
        vmax=20,
        aspect="equal",
    )
    ax.contour(xr, yi, h_db, levels=[-20, -10, -3, 0, 6], colors="#1e293b", linewidths=0.55, alpha=0.65)
    ax.scatter(z_poles.real, z_poles.imag, marker="x", s=40, color="#0f172a", linewidths=1.5, zorder=5)
    ax.scatter([-1.0], [0.0], marker="o", s=42, facecolors="white", edgecolors="#0f172a", linewidths=1.35, zorder=5)
    ax.axhline(0, color="#475569", lw=0.6, ls="--", alpha=0.6)
    ax.axvline(0, color="#475569", lw=0.6, ls="--", alpha=0.6)

    cbar = fig.colorbar(im, cax=cax)
    cbar.set_label("|H(z)| (dB)", fontsize=7.4)
    cbar.ax.tick_params(labelsize=6.6)

    ax.set_title("z-Plane Magnitude |H(z)| (N=4, ωc=0.35π)", fontsize=8.1, fontweight="bold", pad=5)
    ax.set_xlabel("Real Part Re(z)", fontsize=7.5)
    ax.set_ylabel("Imaginary Part Im(z)", fontsize=7.5)
    ax.tick_params(labelsize=6.8)
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return ax_rect


def _table1_rows() -> tuple[list[tuple[str, ...]], list[tuple[str, ...]]]:
    """Compute exact analytical stopband attenuations (dB) for Butterworth and Chebyshev I filters."""
    all_rows: list[tuple[str, ...]] = []
    specs = [
        ("Butterworth", 2, "0.00", "4.3%"),
        ("Butterworth", 3, "0.00", "8.1%"),
        ("Butterworth", 4, "0.00", "10.8%"),
        ("Butterworth", 5, "0.00", "12.8%"),
        ("Butterworth", 6, "0.00", "14.3%"),
        ("Butterworth", 8, "0.00", "16.3%"),
        ("Chebyshev I (0.5 dB)", 2, "0.50", "10.7%"),
        ("Chebyshev I (0.5 dB)", 4, "0.50", "18.1%"),
        ("Chebyshev I (0.5 dB)", 6, "0.50", "21.5%"),
        ("Chebyshev I (1.0 dB)", 2, "1.00", "14.6%"),
        ("Chebyshev I (1.0 dB)", 4, "1.00", "22.3%"),
        ("Chebyshev I (1.0 dB)", 6, "1.00", "25.4%"),
    ]
    for fam, order, ripple, overshoot in specs:
        if fam == "Butterworth":
            a2 = -float(_butterworth_mag_db(np.array([2.0]), order)[0])
            a3 = -float(_butterworth_mag_db(np.array([3.0]), order)[0])
            a4 = -float(_butterworth_mag_db(np.array([4.0]), order)[0])
            slope = f"{20 * order} dB/dec"
        else:
            rp = 0.5 if "0.5" in fam else 1.0
            a2 = -float(_chebyshev1_mag_db(np.array([2.0]), order, rp)[0])
            a3 = -float(_chebyshev1_mag_db(np.array([3.0]), order, rp)[0])
            a4 = -float(_chebyshev1_mag_db(np.array([4.0]), order, rp)[0])
            slope = f"{20 * order} dB/dec*"
        biquads = str((order + 1) // 2)
        all_rows.append((fam, str(order), biquads, ripple, f"{a2:.1f}", f"{a3:.1f}", f"{a4:.1f}", slope, overshoot))
    return all_rows[:6], all_rows[6:]


def _render_table_rows(rows: list[tuple[str, ...]], family_label: str) -> str:
    html_rows = []
    for idx, r in enumerate(rows):
        cells = []
        if idx == 0:
            cells.append(f'<td rowspan="{len(rows)}" style="font-weight:700; vertical-align:middle;">{family_label}</td>')
        cells.append(f'<td class="num">{r[1]}</td>')
        cells.append(f'<td class="num">{r[2]}</td>')
        cells.append(f'<td class="num">{r[3]}</td>')
        cells.append(f'<td class="num">{r[4]}</td>')
        cells.append(f'<td class="num">{r[5]}</td>')
        cells.append(f'<td class="num">{r[6]}</td>')
        cells.append(f'<td class="num">{r[7]}</td>')
        cells.append(f'<td class="num">{r[8]}</td>')
        html_rows.append("<tr>" + "".join(cells) + "</tr>")
    return "\n".join(html_rows)


def build_html(tmp_dir: Path) -> str:
    fig1_path = tmp_dir / "fig1_multipanel.png"
    fig3_path = tmp_dir / "fig3_polezero.png"
    make_fig1_multipanel(fig1_path)
    make_fig3_polezero_base(fig3_path)

    rows_p3, rows_p4 = _table1_rows()
    p3_tbody = _render_table_rows(rows_p3, "Butterworth<br>(Maximally Flat)")
    p4_tbody_c05 = _render_table_rows(rows_p4[:3], "Chebyshev I<br>(0.5 dB ripple)")
    p4_tbody_c10 = _render_table_rows(rows_p4[3:], "Chebyshev I<br>(1.0 dB ripple)")

    thead = """<thead>
      <tr>
        <th rowspan="2" style="vertical-align:bottom;">Filter Prototype</th>
        <th rowspan="2" class="num" style="vertical-align:bottom;">Order <i>N</i></th>
        <th rowspan="2" class="num" style="vertical-align:bottom;">SOS</th>
        <th rowspan="2" class="num" style="vertical-align:bottom;">Ripple<br>(dB)</th>
        <th colspan="3" class="center" style="border-bottom:0.6pt solid #334155;">Exact Stopband Attenuation (dB)</th>
        <th rowspan="2" class="num" style="vertical-align:bottom;">Asymp. Roll-off</th>
        <th rowspan="2" class="num" style="vertical-align:bottom;">Step Overshoot</th>
      </tr>
      <tr>
        <th class="num">2&omega;<sub>c</sub></th>
        <th class="num">3&omega;<sub>c</sub></th>
        <th class="num">4&omega;<sub>c</sub></th>
      </tr>
    </thead>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Frequency-Domain Analysis and Finite-Wordlength Implementation of Digital IIR Low-Pass Filters</title>
<style>
@page {{ size: A4 portrait; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{
    margin: 0; padding: 0; background: #ffffff; color: #111827;
    font-family: "Times New Roman", Georgia, serif; font-size: 9.1pt; line-height: 1.36;
}}
.page {{
    width: 210mm; height: 297mm; padding: 12mm 14mm 12mm 14mm;
    overflow: hidden; page-break-after: always; break-after: page;
    display: flex; flex-direction: column;
}}
.page:last-child {{ page-break-after: auto; break-after: auto; }}
.running-header {{
    font-size: 7.5pt; font-style: italic; color: #475569;
    border-bottom: 0.7pt solid #94a3b8; padding-bottom: 2.5pt; margin-bottom: 7pt;
    display: flex; justify-content: space-between;
}}
h1.paper-title {{
    font-size: 14.5pt; line-height: 1.18; text-align: center; margin: 2pt 0 5pt;
    color: #0f172a; font-weight: 700;
}}
.authors {{ text-align: center; font-size: 9.0pt; margin: 0 0 2pt; color: #1e293b; }}
.affil {{ text-align: center; font-size: 7.6pt; color: #475569; margin: 0 0 7pt; }}
.abstract-box {{
    border-top: 1pt solid #0f172a; border-bottom: 1pt solid #0f172a;
    padding: 5.5pt 6pt; margin: 0 0 8pt; font-size: 8.3pt; line-height: 1.33; background: #f8fafc;
}}
.two-col {{
    display: grid; grid-template-columns: 1fr 1fr; column-gap: 6.5mm;
    text-align: justify; align-items: start;
}}
h2 {{
    font-size: 9.8pt; text-transform: uppercase; letter-spacing: 0.3pt;
    color: #0f172a; margin: 6pt 0 3pt; border-bottom: 0.5pt solid #cbd5e1; padding-bottom: 1.5pt;
}}
h2.top {{ margin-top: 0; }}
h3 {{ font-size: 9.0pt; font-style: italic; color: #1e293b; margin: 5pt 0 2pt; }}
p {{ margin: 0 0 4.5pt; }}
p.ind {{ text-indent: 1.1em; }}
.eq-row {{
    display: flex; align-items: center; justify-content: space-between;
    margin: 4pt 0; font-family: "Cambria Math", "Times New Roman", serif; font-size: 9.0pt;
}}
.eq-main {{ flex: 1; text-align: center; }}
.eq-num {{ font-size: 8.2pt; color: #334155; margin-left: 4pt; }}
.frac {{
    display: inline-flex; flex-direction: column; align-items: center;
    vertical-align: middle; font-size: 7.9pt; line-height: 1.05; margin: 0 1.5pt;
}}
.frac .n {{ border-bottom: 0.6pt solid #111827; padding: 0 2pt 1pt; }}
.frac .d {{ padding: 1pt 2pt 0; }}
.algo {{
    border-top: 1.3pt solid #0f172a; border-bottom: 1.3pt solid #0f172a;
    margin: 4pt 0 6pt; padding: 3pt 0; text-align: left; font-size: 7.7pt; line-height: 1.32;
    background: #fbfdff;
}}
.algo-head {{
    font-weight: 700; border-bottom: 0.7pt solid #334155;
    padding: 0 4pt 2.5pt; margin-bottom: 3pt; color: #0f172a;
}}
.algo-line {{ display: flex; padding: 0.5pt 4pt; }}
.algo-ln {{ width: 14pt; color: #64748b; text-align: right; margin-right: 6pt; font-family: Consolas, monospace; font-size: 7.0pt; }}
.algo-code {{ flex: 1; font-family: "Times New Roman", Georgia, serif; }}
.kw {{ font-weight: 700; color: #1e3a8a; }}
.ind1 {{ padding-left: 10pt; }}
.ind2 {{ padding-left: 20pt; }}
figure.wide {{ margin: 4pt 0 7pt; text-align: center; }}
figure.wide img {{ width: 100%; height: auto; display: block; margin: 0 auto 3pt; }}
figcaption {{ font-size: 7.7pt; line-height: 1.3; color: #334155; text-align: left; margin-top: 2pt; }}
.vector-slot {{ width: 100%; height: 34mm; }}
.tbl-wrap {{ margin: 4pt 0 5pt; }}
.tbl-cap {{ font-size: 8.0pt; margin-bottom: 2.5pt; color: #0f172a; }}
table.ieee {{ width: 100%; border-collapse: collapse; font-size: 7.4pt; line-height: 1.24; }}
table.ieee thead th {{
    border-top: 1.2pt solid #0f172a; border-bottom: 0.8pt solid #0f172a;
    padding: 2.6pt 3pt; font-weight: 700; color: #0f172a; text-align: left;
}}
table.ieee tbody td {{ padding: 2.3pt 3pt; border-bottom: 0.4pt solid #e2e8f0; }}
table.ieee tbody tr:last-child td {{ border-bottom: 1.2pt solid #0f172a; }}
table.ieee tr.sum-row td {{ font-weight: 700; background: #f1f5f9; border-top: 0.8pt solid #0f172a; }}
.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.center {{ text-align: center; }}
.tbl-note {{ font-size: 7.1pt; color: #475569; margin-top: 2pt; }}
table.sym-tbl {{ width: 100%; border-collapse: collapse; font-size: 7.8pt; margin: 3pt 0 6pt; }}
table.sym-tbl th {{ border-top: 1pt solid #0f172a; border-bottom: 0.7pt solid #0f172a; padding: 2.5pt 4pt; text-align: left; }}
table.sym-tbl td {{ padding: 2.2pt 4pt; border-bottom: 0.4pt solid #e2e8f0; vertical-align: top; }}
table.sym-tbl tr:last-child td {{ border-bottom: 1pt solid #0f172a; }}
.callout {{
    border: 0.6pt solid #cbd5e1; border-left: 2.4pt solid #1d4ed8; background: #f8fafc;
    padding: 5pt 7pt; margin: 5pt 0; font-size: 8.1pt; line-height: 1.33; text-align: left;
}}
.footnotes {{
    margin-top: auto; border-top: 0.6pt solid #94a3b8; padding-top: 3pt;
    font-size: 7.1pt; color: #475569; line-height: 1.26;
}}
.footnotes p {{ margin: 0 0 1.5pt; }}
ol.refs {{ margin: 2pt 0 0; padding-left: 14pt; font-size: 7.5pt; line-height: 1.3; text-align: left; }}
ol.refs li {{ margin-bottom: 3pt; }}
a {{ color: #1d4ed8; text-decoration: none; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<section class="page" id="p1">
  <div class="running-header">
    <span>Technical Tutorial Series &bull; Discrete-Time Signal Processing</span>
    <span>Page 1</span>
  </div>

  <h1 class="paper-title">Frequency-Domain Analysis and Finite-Wordlength Implementation of Digital Butterworth and Chebyshev Low-Pass Filters</h1>
  <p class="authors">Technical Reference Monograph &mdash; Signal Processing &amp; Embedded Systems Group</p>
  <p class="affil">Classical IIR Filter Design Review &bull; Bilinear Transformation, Second-Order Sections, and Quantization Analysis</p>

  <div class="abstract-box">
    <strong>Abstract&mdash;</strong>Infinite impulse response (IIR) digital filters derived from continuous-time Butterworth and Chebyshev prototypes remain foundational in instrumentation, audio processing, and biomedical signal acquisition due to their low computational cost relative to finite impulse response (FIR) designs of equivalent transition steepness. This reference tutorial reviews the exact magnitude, group-delay, and step-response trade-offs of maximally flat and equiripple prototypes, formalizes the bilinear transformation with frequency pre-warping, and details numerically stable realization via cascaded Direct Form II Transposed second-order sections (SOS). Analytical attenuation bounds, pole-zero stability mappings, and fixed-point scaling criteria are presented to guide practical embedded implementation.
    <div style="margin-top:3pt;"><strong>Index Terms&mdash;</strong>Bilinear transformation, Butterworth filter, Chebyshev Type I filter, Direct Form II Transposed, quantization noise, second-order sections.</div>
  </div>

  <div class="two-col">
    <div>
      <h2 class="top">I. Introduction</h2>
      <p>Sampling a band-limited continuous-time signal at rate <i>f<sub>s</sub></i> = 1/<i>T</i> requires anti-aliasing and post-acquisition filtering that preserves passband fidelity while suppressing out-of-band interference above the Nyquist frequency <i>f<sub>s</sub></i>/2 [1]. When linear phase is not strictly required, recursive IIR filters achieve sharp stopband roll-off with significantly fewer multiply–accumulate (MAC) operations per sample than comparable equiripple FIR structures [2].</p>
      <p class="ind">In practice, choosing between analog prototypes involves a classic time–frequency trade-off. Butterworth filters guarantee maximally flat passband magnitude with monotonic decay in both passband and stopband, whereas Chebyshev Type I filters permit controlled equiripple passband variation in exchange for substantially steeper transition attenuation at the same filter order <i>N</i> [3].</p>
      <h2>II. Continuous-Time Prototypes</h2>
      <h3>A. Butterworth Magnitude-Squared Function</h3>
      <p>An <i>N</i>th-order continuous-time low-pass Butterworth filter with half-power cutoff frequency &Omega;<sub><i>c</i></sub> (where gain falls by 3.01 dB) is defined by the magnitude-squared response:</p>
      <div class="eq-row">
        <div class="eq-main">
          |<i>H<sub>B</sub></i>(<i>j</i>&Omega;)|<sup>2</sup> =
          <span class="frac"><span class="n">1</span><span class="d">1 + (&Omega; / &Omega;<sub><i>c</i></sub>)<sup>2<i>N</i></sup></span></span>
        </div>
        <span class="eq-num">(1)</span>
      </div>
      <p>The first 2<i>N</i> &minus; 1 derivatives of |<i>H<sub>B</sub></i>(<i>j</i>&Omega;)|<sup>2</sup> vanish at &Omega; = 0. Its 2<i>N</i> poles lie symmetrically on a circle of radius &Omega;<sub><i>c</i></sub> in the <i>s</i>-plane, and causal stability selects the <i>N</i> left-half-plane poles:</p>
      <div class="eq-row">
        <div class="eq-main">
          <i>p<sub>k</sub></i> = &Omega;<sub><i>c</i></sub> exp&#x27E8;<i>j</i>&pi;(2<i>k</i> + <i>N</i> &minus; 1) / (2<i>N</i>)&#x27E9;, &nbsp; <i>k</i> = 1, &hellip;, <i>N</i>
        </div>
        <span class="eq-num">(2)</span>
      </div>
      <p>Far above cutoff (&Omega; &gg; &Omega;<sub><i>c</i></sub>), attenuation asymptotically increases at exactly 20<i>N</i> dB per decade (approximately 6.02<i>N</i> dB per octave), independent of passband ripple.<sup>1</sup></p>
    </div>
    <div>
      <h3>B. Chebyshev Type I Equiripple Prototype</h3>
      <p>A Chebyshev Type I low-pass prototype minimizes the maximum magnitude error across the passband |&Omega;| &le; &Omega;<sub><i>c</i></sub> via the <i>N</i>th-order Chebyshev polynomial <i>T<sub>N</sub></i>(<i>x</i>):</p>
      <div class="eq-row">
        <div class="eq-main">
          |<i>H<sub>C</sub></i>(<i>j</i>&Omega;)|<sup>2</sup> =
          <span class="frac"><span class="n">1</span><span class="d">1 + &epsilon;<sup>2</sup> <i>T<sub>N</sub></i><sup>2</sup>(&Omega; / &Omega;<sub><i>c</i></sub>)</span></span>
        </div>
        <span class="eq-num">(3)</span>
      </div>
      <p>where <i>T<sub>N</sub></i>(<i>x</i>) = cos(<i>N</i> arccos <i>x</i>) for |<i>x</i>| &le; 1 and <i>T<sub>N</sub></i>(<i>x</i>) = cosh(<i>N</i> arccosh <i>x</i>) for |<i>x</i>| &gt; 1. The ripple parameter &epsilon; relates to peak-to-peak passband ripple <i>R<sub>p</sub></i> (in dB) through &epsilon; = (10<sup><i>R<sub>p</sub></i>/10</sup> &minus; 1)<sup>1/2</sup>. For <i>R<sub>p</sub></i> = 1.0 dB, &epsilon; &approx; 0.5088; for <i>R<sub>p</sub></i> = 0.5 dB, &epsilon; &approx; 0.3493.</p>
      <p class="ind">Unlike the circular pole locus of Butterworth designs, Chebyshev Type I poles lie on a left-half-plane ellipse whose minor semi-axis shrinks as <i>R<sub>p</sub></i> increases. Placing poles closer to the imaginary axis sharpens the transition slope near &Omega;<sub><i>c</i></sub>, but simultaneously induces a pronounced peak in group delay &tau;<sub><i>g</i></sub>(&Omega;) = &minus;<i>d</i>&phi;(&Omega;)/<i>d</i>&Omega; and greater ringing in the time-domain step response.</p>
      <h2>III. Bilinear Transformation</h2>
      <p>Converting an analog transfer function <i>H<sub>a</sub></i>(<i>s</i>) to a discrete-time filter <i>H</i>(<i>z</i>) without frequency-domain aliasing is accomplished via the bilinear (Tustin) conformal mapping [2], [4]:</p>
      <div class="eq-row">
        <div class="eq-main">
          <i>s</i> = <span class="frac"><span class="n">2</span><span class="d"><i>T</i></span></span>
          <span class="frac"><span class="n">1 &minus; <i>z</i><sup>&minus;1</sup></span><span class="d">1 + <i>z</i><sup>&minus;1</sup></span></span>,
          &nbsp;&nbsp; &Omega;<sub><i>c</i></sub> = <span class="frac"><span class="n">2</span><span class="d"><i>T</i></span></span> tan(<span class="frac"><span class="n">&omega;<sub><i>c</i></sub></span><span class="d">2</span></span>)
        </div>
        <span class="eq-num">(4)</span>
      </div>
      <p>Because the bilinear transform maps the entire imaginary axis <i>j</i>&Omega; &isin; (&minus;<i>j</i>&infin;, +<i>j</i>&infin;) monotonically onto the unit circle |<i>z</i>| = 1, every stable left-half-plane analog pole maps strictly inside |<i>z</i>| &lt; 1, guaranteeing bounded-input bounded-output (BIBO) stability. Pre-warping the critical analog frequency &Omega;<sub><i>c</i></sub> using Eq. (4) compensates for nonlinear tangent compression so that the digital cutoff aligns exactly with the target digital frequency &omega;<sub><i>c</i></sub> = 2&pi;<i>f<sub>c</sub></i>/<i>f<sub>s</sub></i>.</p>
    </div>
  </div>

  <div class="footnotes">
    <p><sup>1</sup> The exact 3 dB cutoff point of a Butterworth filter is 20 log<sub>10</sub>(1/&radic;2) = &minus;3.0103 dB; in contrast, Chebyshev Type I convention defines &Omega;<sub><i>c</i></sub> as the edge of the equiripple band where gain equals &minus;<i>R<sub>p</sub></i> dB.</p>
  </div>
</section>

<!-- ==================== PAGE 2 ==================== -->
<section class="page" id="p2">
  <div class="running-header">
    <span>Digital Butterworth and Chebyshev Filter Design</span>
    <span>Page 2</span>
  </div>

  <figure class="wide">
    <img src="{img_data_uri(fig1_path)}" alt="Three-panel analytical comparison of magnitude, group delay, and step response">
    <figcaption><strong>Fig. 1.</strong> Analytical frequency- and time-domain comparison of continuous-time Butterworth prototypes (<i>N</i> = 2, 4, 6) and a 4th-order Chebyshev Type I prototype with 1.0 dB passband ripple. (a) Magnitude response showing maximally flat passband behavior versus steeper Chebyshev stopband attenuation beyond &omega;/&omega;<sub><i>c</i></sub> = 1. (b) Normalized group delay &tau;<sub><i>g</i></sub>&omega;<sub><i>c</i></sub> illustrating severe phase-dispersion peaking near cutoff as pole Q-factor increases. (c) Unit step response highlighting the direct correlation between group-delay peaking and transient overshoot.</figcaption>
  </figure>

  <div class="two-col">
    <div>
      <h2 class="top">IV. Time–Frequency Trade-Offs</h2>
      <p>Fig. 1 quantifies the fundamental constraints linking frequency selectivity and waveform fidelity. In panel (a), increasing Butterworth order from <i>N</i> = 2 to <i>N</i> = 6 triples the asymptotic stopband slope from 40 dB/decade to 120 dB/decade, improving rejection at 2&omega;<sub><i>c</i></sub> from 12.3 dB to 36.1 dB. Notably, a 4th-order Chebyshev Type I filter with 1.0 dB passband ripple achieves 33.9 dB attenuation at 2&omega;<sub><i>c</i></sub>—gaining 9.8 dB over the 4th-order Butterworth (24.1 dB) and nearly matching the 6th-order Butterworth (36.1 dB) despite requiring two fewer states.</p>
      <p class="ind">That selectivity gain carries an unavoidable dispersion cost visible in panels (b) and (c). While the 2nd-order Butterworth group delay peaks gently near 1.5/&omega;<sub><i>c</i></sub> with only 4.3% step overshoot, the 4th-order Chebyshev filter exhibits a sharp group-delay resonance exceeding 8.0/&omega;<sub><i>c</i></sub> right below cutoff. Consequently, broadband pulses containing spectral components near &omega;<sub><i>c</i></sub> suffer pronounced ringing (&gt; 22% overshoot) and prolonged settling time.</p>
      <div class="callout">
        <strong>Design Guideline:</strong> For electrocardiogram (ECG) or step-pulse telemetry where waveform shape and overshoot bounds are critical, prefer low-order Butterworth or Bessel filters (<i>N</i> &le; 4) or zero-phase forward–backward filtering (<code>filtfilt</code>) in offline analysis. Reserve Chebyshev designs for spectral isolation where transient ringing is acceptable.
      </div>
    </div>
    <div>
      <h2 class="top">V. Cascaded Second-Order Sections</h2>
      <p>Direct-form realization of high-order IIR transfer functions (<i>N</i> &ge; 6) is notoriously vulnerable to coefficient quantization. As demonstrated by Kaiser [3] and Oppenheim &amp; Schafer [2], the sensitivity of pole locations to small perturbations in polynomial coefficients grows rapidly with filter order because closely clustered poles amplify root-finding sensitivity.</p>
      <p class="ind">Standard numerical practice factors <i>H</i>(<i>z</i>) into <i>M</i> = &lceil;<i>N</i>/2&rceil; cascaded biquadratic second-order sections (SOS) with real coefficients:</p>
      <div class="eq-row">
        <div class="eq-main">
          <i>H</i>(<i>z</i>) = <i>G</i> &prod;<sub><i>m</i>=1</sub><sup><i>M</i></sup>
          <span class="frac"><span class="n"><i>b</i><sub>0,<i>m</i></sub> + <i>b</i><sub>1,<i>m</i></sub><i>z</i><sup>&minus;1</sup> + <i>b</i><sub>2,<i>m</i></sub><i>z</i><sup>&minus;2</sup></span><span class="d">1 + <i>a</i><sub>1,<i>m</i></sub><i>z</i><sup>&minus;1</sup> + <i>a</i><sub>2,<i>m</i></sub><i>z</i><sup>&minus;2</sup></span></span>
        </div>
        <span class="eq-num">(5)</span>
      </div>
      <p>Each section implements a single complex-conjugate pole pair (and two zeros at <i>z</i> = &minus;1 for bilinear low-pass filters). Ordering sections from lowest pole quality factor <i>Q</i> to highest <i>Q</i> reduces internal state-node overflow risk under fixed-point arithmetic, because early low-<i>Q</i> stages attenuate out-of-band energy before high-<i>Q</i> resonant stages are excited [4], [5].</p>
      <p class="ind">Among canonical biquad topologies, <strong>Direct Form II Transposed</strong> (DF-II-T) is widely preferred in floating-point and 32-bit fixed-point DSP kernels. By placing the numerator summation ahead of the delay registers, DF-II-T avoids the large internal gain peaks that occur at the central delay line of non-transposed Direct Form II when poles approach the unit circle.<sup>2</sup></p>
    </div>
  </div>

  <div class="footnotes">
    <p><sup>2</sup> In IEEE-754 single-precision (float32) arithmetic, DF-II-T additionally exhibits lower round-off noise variance than DF-II for narrowband low-pass filters with normalized cutoff &omega;<sub><i>c</i></sub> &lt; 0.05&pi;.</p>
  </div>
</section>

<!-- ==================== PAGE 3 ==================== -->
<section class="page" id="p3">
  <div class="running-header">
    <span>Technical Tutorial Series &bull; Discrete-Time Signal Processing</span>
    <span>Page 3</span>
  </div>

  <div class="two-col">
    <div>
      <div class="algo">
        <div class="algo-head">Algorithm 1: Bilinear SOS Design &amp; DF-II-T Filtering</div>
        <div class="algo-line"><span class="algo-ln">1</span><span class="algo-code"><span class="kw">Input:</span> Order <i>N</i>, cutoff <i>f<sub>c</sub></i>, rate <i>f<sub>s</sub></i>, signal <i>x</i>[0..<i>L</i>&minus;1]</span></div>
        <div class="algo-line"><span class="algo-ln">2</span><span class="algo-code"><span class="kw">Output:</span> Filtered sequence <i>y</i>[0..<i>L</i>&minus;1]</span></div>
        <div class="algo-line"><span class="algo-ln">3</span><span class="algo-code">&Omega;<sub><i>c</i></sub> &larr; 2 <i>f<sub>s</sub></i> tan(&pi; <i>f<sub>c</sub></i> / <i>f<sub>s</sub></i>) &nbsp; <i>// Pre-warp analog cutoff</i></span></div>
        <div class="algo-line"><span class="algo-ln">4</span><span class="algo-code">{{<i>p<sub>k</sub></i>}} &larr; LeftHalfPlanePoles(<i>N</i>, &Omega;<sub><i>c</i></sub>)</span></div>
        <div class="algo-line"><span class="algo-ln">5</span><span class="algo-code"><span class="kw">for</span> each conjugate pair (<i>p<sub>m</sub></i>, <i>p<sub>m</sub></i><sup>*</sup>) <span class="kw">do</span></span></div>
        <div class="algo-line"><span class="algo-ln">6</span><span class="algo-code ind1"><i>z<sub>m</sub></i> &larr; (2<i>f<sub>s</sub></i> + <i>p<sub>m</sub></i>) / (2<i>f<sub>s</sub></i> &minus; <i>p<sub>m</sub></i>) &nbsp; <i>// Bilinear map</i></span></div>
        <div class="algo-line"><span class="algo-ln">7</span><span class="algo-code ind1">Form real SOS (<i>b</i><sub>0,<i>m</i></sub>, <i>b</i><sub>1,<i>m</i></sub>, <i>b</i><sub>2,<i>m</i></sub>, <i>a</i><sub>1,<i>m</i></sub>, <i>a</i><sub>2,<i>m</i></sub>)</span></div>
        <div class="algo-line"><span class="algo-ln">8</span><span class="algo-code ind1">Normalize DC gain <i>H<sub>m</sub></i>(<i>e</i><sup><i>j</i>0</sup>) = 1</span></div>
        <div class="algo-line"><span class="algo-ln">9</span><span class="algo-code"><span class="kw">end for</span></span></div>
        <div class="algo-line"><span class="algo-ln">10</span><span class="algo-code">Sort sections by ascending pole <i>Q</i>-factor</span></div>
        <div class="algo-line"><span class="algo-ln">11</span><span class="algo-code">Initialize state registers <i>w</i><sub>1,<i>m</i></sub> &larr; 0, <i>w</i><sub>2,<i>m</i></sub> &larr; 0</span></div>
        <div class="algo-line"><span class="algo-ln">12</span><span class="algo-code"><span class="kw">for</span> <i>n</i> = 0 <span class="kw">to</span> <i>L</i> &minus; 1 <span class="kw">do</span></span></div>
        <div class="algo-line"><span class="algo-ln">13</span><span class="algo-code ind1"><i>u</i> &larr; <i>x</i>[<i>n</i>]</span></div>
        <div class="algo-line"><span class="algo-ln">14</span><span class="algo-code ind1"><span class="kw">for</span> <i>m</i> = 1 <span class="kw">to</span> <i>M</i> <span class="kw">do</span></span></div>
        <div class="algo-line"><span class="algo-ln">15</span><span class="algo-code ind2"><i>v</i> &larr; <i>b</i><sub>0,<i>m</i></sub><i>u</i> + <i>w</i><sub>1,<i>m</i></sub></span></div>
        <div class="algo-line"><span class="algo-ln">16</span><span class="algo-code ind2"><i>w</i><sub>1,<i>m</i></sub> &larr; <i>b</i><sub>1,<i>m</i></sub><i>u</i> &minus; <i>a</i><sub>1,<i>m</i></sub><i>v</i> + <i>w</i><sub>2,<i>m</i></sub></span></div>
        <div class="algo-line"><span class="algo-ln">17</span><span class="algo-code ind2"><i>w</i><sub>2,<i>m</i></sub> &larr; <i>b</i><sub>2,<i>m</i></sub><i>u</i> &minus; <i>a</i><sub>2,<i>m</i></sub><i>v</i>; &nbsp; <i>u</i> &larr; <i>v</i></span></div>
        <div class="algo-line"><span class="algo-ln">18</span><span class="algo-code ind1"><span class="kw">end for</span></span></div>
        <div class="algo-line"><span class="algo-ln">19</span><span class="algo-code ind1"><i>y</i>[<i>n</i>] &larr; <i>u</i></span></div>
        <div class="algo-line"><span class="algo-ln">20</span><span class="algo-code"><span class="kw">end for</span></span></div>
        <div class="algo-line"><span class="algo-ln">21</span><span class="algo-code"><span class="kw">return</span> <i>y</i></span></div>
      </div>
    </div>
    <div>
      <h2 class="top">VI. Implementation Architecture</h2>
      <p>Algorithm 1 summarizes the complete synthesis and execution workflow for a cascaded biquad filter. Each second-order section requires exactly five multiplications, four additions, and two state variables (<i>w</i><sub>1,<i>m</i></sub>, <i>w</i><sub>2,<i>m</i></sub>) per output sample. When <i>N</i> is odd, the lone real pole forms a degenerate first-order section with <i>b</i><sub>2</sub> = 0 and <i>a</i><sub>2</sub> = 0.</p>
      <p class="ind">Fig. 2 illustrates the signal-flow graph of one Direct Form II Transposed biquad stage corresponding to lines 15–17 of Algorithm 1. Notice that feed-forward coefficients <i>b</i><sub>0</sub>, <i>b</i><sub>1</sub>, <i>b</i><sub>2</sub> scale the stage input <i>u</i>[<i>n</i>], whereas feedback coefficients &minus;<i>a</i><sub>1</sub>, &minus;<i>a</i><sub>2</sub> scale the stage output <i>v</i>[<i>n</i>] before entering the two unit-delay elements <i>z</i><sup>&minus;1</sup>.</p>
      <p class="ind">Table I compiles exact analytical attenuation metrics across standard Butterworth and Chebyshev Type I orders (<i>N</i> = 2 through 8). For each prototype, the table reports the required number of second-order sections (SOS), passband ripple, exact stopband attenuation at 2&omega;<sub><i>c</i></sub>, 3&omega;<sub><i>c</i></sub>, and 4&omega;<sub><i>c</i></sub>, asymptotic roll-off rate, and continuous-time unit-step overshoot. Because Table I spans twelve configurations, Butterworth rows appear below while Chebyshev rows continue at the top of Page 4.</p>
    </div>
  </div>

  <!-- Vector Diagram Slot: Direct Form II Transposed Biquad drawn via PyMuPDF (source="vector") -->
  <div style="margin: 3pt 0 5pt;">
    <div class="vector-slot" id="p3-biquad-slot"></div>
    <figcaption><strong>Fig. 2.</strong> Signal-flow architecture of a single Direct Form II Transposed (DF-II-T) biquadratic second-order section implementing Eqs. (5) and Algorithm 1 lines 15–17 using two state delay registers <i>z</i><sup>&minus;1</sup>.</figcaption>
  </div>

  <div class="tbl-wrap">
    <div class="tbl-cap"><strong>TABLE I:</strong> Exact Analytical Attenuation, Complexity, and Step Overshoot of Low-Pass Filter Prototypes</div>
    <table class="ieee">
      {thead}
      <tbody>
        {p3_tbody}
      </tbody>
    </table>
    <div class="tbl-note">Table I continues on Page 4 with Chebyshev Type I prototypes (0.5 dB and 1.0 dB equiripple designs).</div>
  </div>
</section>

<!-- ==================== PAGE 4 ==================== -->
<section class="page" id="p4">
  <div class="running-header">
    <span>Digital Butterworth and Chebyshev Filter Design</span>
    <span>Page 4</span>
  </div>

  <div class="tbl-wrap" style="margin-top:0;">
    <div class="tbl-cap"><strong>TABLE I (continued):</strong> Exact Analytical Attenuation, Complexity, and Step Overshoot of Low-Pass Filter Prototypes</div>
    <table class="ieee">
      {thead}
      <tbody>
        {p4_tbody_c05}
        {p4_tbody_c10}
        <tr class="sum-row">
          <td colspan="4">Chebyshev I (1.0 dB) vs. Butterworth (<i>N</i> = 4)</td>
          <td class="num">+9.8 dB gain</td>
          <td class="num">+11.2 dB gain</td>
          <td class="num">+11.6 dB gain</td>
          <td class="num">Same 80 dB/dec</td>
          <td class="num">+11.5 pp overshoot</td>
        </tr>
      </tbody>
    </table>
    <div class="tbl-note"><sup>*</sup>Asymptotic slope equals 20<i>N</i> dB/decade for both prototypes; Chebyshev Type I adds a constant offset of 6(<i>N</i>&minus;1) + 20 log<sub>10</sub>(&epsilon;) dB above Butterworth at high frequencies.</div>
  </div>

  <figure class="wide" style="margin: 6pt 0 6pt;">
    <img src="{img_data_uri(fig3_path)}" alt="z-plane magnitude surface and mapped bilinear poles" style="width: 60%;">
    <figcaption><strong>Fig. 3.</strong> Magnitude surface |<i>H</i>(<i>z</i>)| in the complex <i>z</i>-plane for a bilinear-transformed 4th-order Butterworth low-pass filter (&omega;<sub><i>c</i></sub> = 0.35&pi; rad/sample). Native vector overlays indicate the unit circle |<i>z</i>| = 1, the four conjugate poles strictly inside the stability boundary, and the fourfold zero at Nyquist frequency <i>z</i> = &minus;1.</figcaption>
  </figure>

  <div class="two-col">
    <div>
      <h2 class="top">VII. Pole-Zero Stability &amp; Quantization</h2>
      <p>Fig. 3 visualizes the conformal mapping produced by Eq. (4) for a 4th-order Butterworth filter with digital cutoff &omega;<sub><i>c</i></sub> = 0.35&pi;. All four analog poles map onto a circular arc strictly inside the unit disk (|<i>z<sub>k</sub></i>| &lt; 1), while the four zeros at <i>s</i> = &infin; map identically to the Nyquist point <i>z</i> = &minus;1, forcing exact zero transmission at <i>f</i> = <i>f<sub>s</sub></i>/2.</p>
      <p class="ind">When coefficients are quantized to <i>B</i>-bit two's-complement fixed-point integers, each denominator parameter shifts by at most &Delta;<i>a<sub>i</sub></i> = &plusmn;2<sup>&minus;(<i>B</i>&minus;1)</sup>. For a second-order denominator 1 + <i>a</i><sub>1</sub><i>z</i><sup>&minus;1</sup> + <i>a</i><sub>2</sub><i>z</i><sup>&minus;2</sup>, Jury's stability triangle requires:</p>
      <div class="eq-row">
        <div class="eq-main">
          |<i>a</i><sub>2</sub>| &lt; 1 &nbsp;&nbsp; and &nbsp;&nbsp; |<i>a</i><sub>1</sub>| &lt; 1 + <i>a</i><sub>2</sub>
        </div>
        <span class="eq-num">(6)</span>
      </div>
    </div>
    <div>
      <h2 class="top">VIII. Dynamic Range &amp; Scaling</h2>
      <p>Even when quantized poles stay safely within Eq. (6), intermediate accumulator overflow can trigger severe nonlinear oscillations known as overflow limit cycles [5]. Preventing overflow in fixed-point SOS implementations requires scaling the inter-stage gain <i>g<sub>m</sub></i> using either the conservative <i>L</i><sub>1</sub> impulse-response norm or the <i>L</i><sub>2</sub> energy norm:</p>
      <div class="eq-row">
        <div class="eq-main">
          ||<i>h<sub>m</sub></i>||<sub>2</sub> = &#x221A;(<span class="frac"><span class="n">1</span><span class="d">2&pi;</span></span> &int;<sub>&minus;&pi;</sub><sup>&pi;</sup> |<i>F<sub>m</sub></i>(<i>e</i><sup><i>j</i>&omega;</sup>)|<sup>2</sup> <i>d</i>&omega;)
        </div>
        <span class="eq-num">(7)</span>
      </div>
      <p>Under wide-sense stationary white-noise excitation, <i>L</i><sub>2</sub> scaling equalizes root-mean-square signal power across internal nodes while preserving maximum signal-to-quantization-noise ratio (SQNR).<sup>3</sup> For narrowband filters (&omega;<sub><i>c</i></sub> &lt; 0.02&pi;), 24-bit or 32-bit coefficient storage (such as Q1.30 format) is recommended to keep pole-radius error negligible.</p>
    </div>
  </div>

  <div class="footnotes">
    <p><sup>3</sup> In double-precision IEEE-754 floating-point (53-bit significand), coefficient quantization error is below 10<sup>&minus;15</sup> and scaling is rarely needed except for extreme filter orders (<i>N</i> &gt; 16).</p>
  </div>
</section>

<!-- ==================== PAGE 5 ==================== -->
<section class="page" id="p5">
  <div class="running-header">
    <span>Technical Tutorial Series &bull; Discrete-Time Signal Processing</span>
    <span>Page 5</span>
  </div>

  <h2 class="top">IX. Nomenclature &amp; Key Symbols</h2>
  <div class="two-col">
    <div>
      <table class="sym-tbl">
        <thead><tr><th style="width:26%;">Symbol</th><th>Definition &amp; Unit</th></tr></thead>
        <tbody>
          <tr><td><i>f<sub>s</sub></i>, <i>T</i></td><td>Sampling frequency (Hz) and period <i>T</i> = 1/<i>f<sub>s</sub></i> (s)</td></tr>
          <tr><td>&Omega;<sub><i>c</i></sub>, &omega;<sub><i>c</i></sub></td><td>Analog cutoff (rad/s) and digital cutoff (rad/sample)</td></tr>
          <tr><td><i>N</i>, <i>M</i></td><td>Filter order and number of SOS stages <i>M</i> = &lceil;<i>N</i>/2&rceil;</td></tr>
          <tr><td><i>R<sub>p</sub></i>, &epsilon;</td><td>Chebyshev passband ripple (dB) and ripple factor</td></tr>
        </tbody>
      </table>
    </div>
    <div>
      <table class="sym-tbl">
        <thead><tr><th style="width:26%;">Symbol</th><th>Definition &amp; Unit</th></tr></thead>
        <tbody>
          <tr><td><i>T<sub>N</sub></i>(<i>x</i>)</td><td>Chebyshev polynomial of the first kind of order <i>N</i></td></tr>
          <tr><td>&tau;<sub><i>g</i></sub>(&omega;)</td><td>Group delay &minus;<i>d</i>&phi;(&omega;)/<i>d</i>&omega; (samples or s)</td></tr>
          <tr><td><i>b<sub>i,m</sub></i>, <i>a<sub>i,m</sub></i></td><td>Numerator and denominator coefficients of stage <i>m</i></td></tr>
          <tr><td><i>w</i><sub>1,<i>m</i></sub>, <i>w</i><sub>2,<i>m</i></sub></td><td>Internal state registers of DF-II-T stage <i>m</i></td></tr>
        </tbody>
      </table>
    </div>
  </div>

  <h2>X. Practical Design Checklist</h2>
  <div class="two-col">
    <div>
      <p><strong>1. Prototype Selection:</strong> Choose Butterworth whenever monotonic passband amplitude and minimal phase distortion take precedence over transition width. Select Chebyshev Type I when stopband attenuation close to &omega;<sub><i>c</i></sub> dominates and a known passband ripple (typically 0.1–1.0 dB) is acceptable within the measurement error budget.</p>
      <p class="ind"><strong>2. Pre-Warping Verification:</strong> Always apply Eq. (4) before pole transformation, especially when <i>f<sub>c</sub></i> exceeds 0.15<i>f<sub>s</sub></i>; omitting pre-warping shifts the realized digital &minus;3 dB point significantly below the specified target frequency.</p>
    </div>
    <div>
      <p><strong>3. Realization Topology:</strong> Factor every filter of order <i>N</i> &ge; 4 into cascaded second-order sections rather than expanded transfer-function polynomials. Pair each pole with its nearest zeros (all at <i>z</i> = &minus;1 for low-pass bilinear designs) and sort stages from lowest to highest <i>Q</i>-factor.</p>
      <p class="ind"><strong>4. Numerical Verification:</strong> Inspect quantized poles against Jury's criterion in Eq. (6), simulate worst-case step and swept-sine excitations in target fixed-point precision, and verify that zero-input limit cycles remain below the noise floor of the analog-to-digital converter.</p>
    </div>
  </div>

  <h2 style="margin-top:8pt;">References</h2>
  <div class="two-col">
    <div>
      <ol class="refs">
        <li><strong>C. E. Shannon</strong>, &ldquo;Communication in the presence of noise,&rdquo; <em>Proc. IRE</em>, vol. <strong>37</strong>, no. 1, pp. 10&ndash;21, Jan. 1949. <a href="https://doi.org/10.1109/JRPROC.1949.232969">https://doi.org/10.1109/JRPROC.1949.232969</a></li>
        <li><strong>A. V. Oppenheim</strong> and R. W. Schafer, <em>Discrete-Time Signal Processing</em>, 3rd ed. Upper Saddle River, NJ, USA: Prentice Hall, 2010. ISBN: 978-0-13-198842-2.</li>
        <li><strong>S. Butterworth</strong>, &ldquo;On the theory of filter amplifiers,&rdquo; <em>Experimental Wireless and the Wireless Engineer</em>, vol. <strong>7</strong>, pp. 536&ndash;541, Oct. 1930.</li>
      </ol>
    </div>
    <div>
      <ol class="refs" start="4">
        <li><strong>L. R. Rabiner</strong> and B. Gold, <em>Theory and Application of Digital Signal Processing</em>. Englewood Cliffs, NJ, USA: Prentice-Hall, 1975. ISBN: 978-0-13-914101-0.</li>
        <li><strong>J. G. Proakis</strong> and D. G. Manolakis, <em>Digital Signal Processing: Principles, Algorithms, and Applications</em>, 4th ed. Upper Saddle River, NJ, USA: Pearson, 2007.</li>
        <li><strong>T. W. Parks</strong> and C. S. Burrus, <em>Digital Filter Design</em>. New York, NY, USA: Wiley-Interscience, 1987. ISBN: 978-0-471-82896-9.</li>
      </ol>
    </div>
  </div>
</section>

</body>
</html>
"""


def _overlay_vectors(doc: pymupdf.Document) -> None:
    # 1) Page 3: Vector Direct Form II Transposed Biquad diagram (source="vector", <= 25 drawings)
    p3 = doc[2]
    hits = p3.search_for("Fig. 2.")
    if not hits:
        raise RuntimeError("Missing 'Fig. 2.' anchor on Page 3")
    cap_y0 = hits[0].y0

    p3.insert_font(fontname="fb", fontfile=FONT_ARIAL_BOLD)
    p3.insert_font(fontname="fr", fontfile=FONT_ARIAL_REG)

    left_x = 58.0
    right_x = p3.rect.width - 58.0
    y_bot = cap_y0 - 10.0
    y_top = y_bot - 78.0

    # Clean 4-block DF-II-T architectural flow (kept <= 25 drawings for Group A!)
    shape = p3.new_shape()
    boxes = [
        ("Input Stage", "u[n] · b0, b1, b2", (0.93, 0.97, 1.0), (0.01, 0.41, 0.63)),
        ("Summer & Delay 1", "w1[n]  (z^-1)", (0.94, 0.99, 0.96), (0.04, 0.47, 0.35)),
        ("Summer & Delay 2", "w2[n]  (z^-1)", (0.99, 0.97, 0.92), (0.71, 0.33, 0.04)),
        ("Output & Feedback", "v[n] · (-a1, -a2)", (0.99, 0.94, 0.95), (0.72, 0.14, 0.18)),
    ]
    n = len(boxes)
    gap = 28.0
    bw = (right_x - left_x - gap * (n - 1)) / n
    bh = 40.0
    by0 = y_top + 6.0
    by1 = by0 + bh

    c_left: list[tuple[float, float]] = []
    c_right: list[tuple[float, float]] = []
    for i, (_t, _s, fill, stroke) in enumerate(boxes):
        x0 = left_x + i * (bw + gap)
        x1 = x0 + bw
        shape.draw_rect(pymupdf.Rect(x0, by0, x1, by1))
        shape.finish(color=stroke, fill=fill, width=1.1)
        c_left.append((x0, (by0 + by1) / 2.0))
        c_right.append((x1, (by0 + by1) / 2.0))

    ink = (0.18, 0.24, 0.33)
    for i in range(n - 1):
        draw_arrow(shape, pymupdf.Point(c_right[i][0] + 1.5, c_right[i][1]), pymupdf.Point(c_left[i + 1][0] - 1.5, c_left[i + 1][1]), ink, width=1.0)

    # Bottom feedback path from Output & Feedback back to Summer & Delay 1
    fb_y = by1 + 18.0
    out_cx = (c_left[3][0] + c_right[3][0]) / 2.0
    d1_cx = (c_left[1][0] + c_right[1][0]) / 2.0
    d2_cx = (c_left[2][0] + c_right[2][0]) / 2.0
    shape.draw_polyline([
        pymupdf.Point(out_cx, by1),
        pymupdf.Point(out_cx, fb_y),
        pymupdf.Point(d1_cx, fb_y),
    ])
    shape.finish(color=(0.72, 0.14, 0.18), width=0.95)
    draw_arrow(shape, pymupdf.Point(d1_cx, fb_y), pymupdf.Point(d1_cx, by1 + 1.5), (0.72, 0.14, 0.18), width=0.95)
    draw_arrow(shape, pymupdf.Point(d2_cx, fb_y), pymupdf.Point(d2_cx, by1 + 1.5), (0.72, 0.14, 0.18), width=0.95)
    shape.commit()

    for i, (title, sub, _fill, stroke) in enumerate(boxes):
        x0 = left_x + i * (bw + gap)
        x1 = x0 + bw
        p3.insert_textbox(pymupdf.Rect(x0 + 2, by0 + 7, x1 - 2, by0 + 21), title, fontname="fb", fontsize=7.8, color=stroke, align=pymupdf.TEXT_ALIGN_CENTER)
        p3.insert_textbox(pymupdf.Rect(x0 + 2, by0 + 21, x1 - 2, by1 - 3), sub, fontname="fr", fontsize=6.9, color=ink, align=pymupdf.TEXT_ALIGN_CENTER)

    p3.insert_textbox(
        pymupdf.Rect(d1_cx + 15, fb_y + 2, out_cx - 15, fb_y + 13),
        "Recursive Feedback Path (-a1, -a2)",
        fontname="fr",
        fontsize=6.8,
        color=(0.65, 0.12, 0.16),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )

    # 2) Page 4: Native PDF vector unit circle + callouts over Fig. 3 raster (-> source="hybrid")
    p4 = doc[3]
    imgs = p4.get_images(full=True)
    if not imgs:
        raise RuntimeError("Missing Fig. 3 raster image on Page 4")
    bb = p4.get_image_rects(imgs[0][0])[0]
    p4.insert_font(fontname="fb4", fontfile=FONT_ARIAL_BOLD)

    # Exact analytical mapping from z-plane [-1.35, 1.35] onto ax_rect=(0.16, 0.17, 0.70*2.55/4.0, 0.70)
    ax_x0, ax_y0, ax_w, ax_h = 0.16, 0.17, 0.70 * (2.55 / 4.0), 0.70

    def _z2pt(re: float, im: float) -> pymupdf.Point:
        fx = ax_x0 + ((re + 1.35) / 2.70) * ax_w
        fy = 1.0 - (ax_y0 + ((im + 1.35) / 2.70) * ax_h)
        return pymupdf.Point(bb.x0 + fx * bb.width, bb.y0 + fy * bb.height)

    # Exact bilinear upper-right pole coordinates for arrow target
    om_c = 2.0 * math.tan(0.35 * math.pi / 2.0)
    z_poles = (2.0 + om_c * _butterworth_poles(4)) / (2.0 - om_c * _butterworth_poles(4))
    top_pole = max(z_poles, key=lambda zp: zp.imag)

    p_ul = _z2pt(-1.0, 1.0)
    p_lr = _z2pt(1.0, -1.0)
    shape4 = p4.new_shape()
    shape4.draw_oval(pymupdf.Rect(p_ul.x, p_ul.y, p_lr.x, p_lr.y))
    shape4.finish(color=(0.06, 0.14, 0.28), width=1.15, dashes="[3 2] 0")

    # Callout 1: Stable Poles (|z| < 1) tucked cleanly in upper-left quadrant of z-plane
    c1_tl = _z2pt(-1.26, 1.27)
    c1_br = _z2pt(0.08, 0.94)
    c1_box = pymupdf.Rect(c1_tl.x, c1_tl.y, c1_br.x, c1_br.y)
    shape4.draw_rect(c1_box)
    shape4.finish(color=(0.06, 0.14, 0.28), fill=(1.0, 1.0, 1.0), fill_opacity=1.0, width=0.8)
    pole_pt = _z2pt(top_pole.real - 0.06, top_pole.imag + 0.05)
    draw_arrow(
        shape4,
        pymupdf.Point(c1_box.x1, (c1_box.y0 + c1_box.y1) / 2.0),
        pole_pt,
        (0.06, 0.14, 0.28),
        width=0.9,
    )

    # Callout 2: Unit Circle |z| = 1 tucked cleanly in lower-left quadrant of z-plane
    c2_tl = _z2pt(-1.26, -0.94)
    c2_br = _z2pt(0.02, -1.27)
    c2_box = pymupdf.Rect(c2_tl.x, c2_tl.y, c2_br.x, c2_br.y)
    shape4.draw_rect(c2_box)
    shape4.finish(color=(0.68, 0.14, 0.18), fill=(1.0, 0.96, 0.96), fill_opacity=1.0, width=0.8)
    uc_pt = _z2pt(0.50, -math.sqrt(1.0 - 0.50**2))
    draw_arrow(
        shape4,
        pymupdf.Point(c2_box.x1, (c2_box.y0 + c2_box.y1) / 2.0),
        uc_pt,
        (0.68, 0.14, 0.18),
        width=0.9,
    )
    shape4.commit()

    p4.insert_textbox(
        pymupdf.Rect(c1_box.x0 + 1, c1_box.y0 + 3.2, c1_box.x1 - 1, c1_box.y1 - 1),
        "Stable Poles (|z| < 1)",
        fontname="fb4",
        fontsize=6.4,
        color=(0.06, 0.14, 0.28),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    p4.insert_textbox(
        pymupdf.Rect(c2_box.x0 + 1, c2_box.y0 + 3.2, c2_box.x1 - 1, c2_box.y1 - 1),
        "Unit Circle |z| = 1",
        fontname="fb4",
        fontsize=6.4,
        color=(0.68, 0.14, 0.18),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )


def build() -> Path:
    return build_pdf_with_overlays(OUT_PDF, expected_pages=5, build_html_fn=build_html, overlay_fn=_overlay_vectors)


if __name__ == "__main__":
    build()
