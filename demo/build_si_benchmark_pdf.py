"""Build the synthetic 3-page SI benchmark PDF (`demo/SI_Benchmark_Paper_Demo.pdf`).

This script generates an AI-authored fictional academic paper designed solely for
manual evaluation of Luka-Loop translation and layout System Instructions (SIs).
Run directly with Python 3.12+ (requires matplotlib, numpy, pymupdf, and Chrome/Edge):

    python demo/build_si_benchmark_pdf.py
"""

from __future__ import annotations

import base64
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf

DEMO_DIR = Path(__file__).resolve().parent
OUT_PDF = DEMO_DIR / "SI_Benchmark_Paper_Demo.pdf"
BROWSER_CANDIDATES = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
)


def find_browser() -> Path:
    for path in BROWSER_CANDIDATES:
        if path.exists():
            return path
    for name in ("chrome", "msedge", "chromium"):
        found = shutil.which(name)
        if found:
            return Path(found)
    raise RuntimeError("Neither Chrome nor Edge executable was found on this machine.")


def make_fig1_png(path: Path) -> None:
    """Page 1 — Group B raster scientific dual-curve + 95% CI plot (with full caption in PDF)."""
    rng = np.random.default_rng(42)
    t = np.linspace(0, 120, 80)
    uncal = 12.0 + 0.14 * t + 1.8 * np.sin(t / 14.0) + rng.normal(0, 0.35, size=t.size)
    cal = 11.8 + 0.015 * t + 0.45 * np.sin(t / 18.0) + rng.normal(0, 0.18, size=t.size)
    uncal_ci = 1.45 + 0.012 * t
    cal_ci = 0.65 + 0.003 * t

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.5,
        "axes.linewidth": 0.8,
    })
    fig, ax = plt.subplots(figsize=(6.4, 2.35), dpi=300)
    ax.fill_between(
        t, uncal - uncal_ci, uncal + uncal_ci, color="#d97706", alpha=0.18, label="95% CI (Uncalibrated)"
    )
    ax.plot(t, uncal, color="#b45309", lw=1.7, ls="--", label="Uncalibrated Drift")
    ax.fill_between(t, cal - cal_ci, cal + cal_ci, color="#0369a1", alpha=0.20, label="95% CI (Calibrated)")
    ax.plot(t, cal, color="#0369a1", lw=1.9, label="Calibrated Sensor")
    ax.axhline(20.0, color="#dc2626", lw=1.1, ls=":", label="Operating Threshold")

    ax.annotate(
        "Ambient Temp Step (+15°C)",
        xy=(60, 20.8),
        xytext=(64, 31.2),
        fontsize=7.8,
        color="#334155",
        arrowprops={"arrowstyle": "->", "color": "#475569", "lw": 0.9},
    )

    ax.set_title("Thermal Drift vs. Acoustic Attenuation", fontsize=9.5, fontweight="bold", pad=6, color="#0f172a")
    ax.set_xlabel("Time (s)", fontsize=8.5)
    ax.set_ylabel("Pressure (kPa)", fontsize=8.5)
    ax.set_xlim(0, 120)
    ax.set_ylim(8, 36)
    ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", fontsize=7.0, frameon=True, framealpha=0.92, ncol=2)
    fig.tight_layout(pad=0.6)
    fig.savefig(path, dpi=300)
    plt.close(fig)


def make_fig3_png(path: Path) -> None:
    """Page 3 — Base raster heatmap (vector callouts are overlaid in PDF to form a Group B hybrid figure)."""
    temps = np.linspace(18, 42, 48)
    flows = np.linspace(0.5, 5.0, 36)
    temp_grid, flow_grid = np.meshgrid(temps, flows)
    err = (
        0.18
        + 0.0024 * (temp_grid - 25.5) ** 2
        + 0.11 * (flow_grid - 2.4) ** 2
        + 0.014 * (temp_grid - 25.5) * (flow_grid - 2.4)
        + 0.06 * np.sin(temp_grid / 3.5) * np.cos(flow_grid * 1.3)
    )
    err = np.clip(err, 0.05, 1.45)

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.4,
        "axes.linewidth": 0.8,
    })
    fig, ax = plt.subplots(figsize=(5.3, 2.25), dpi=300)
    im = ax.imshow(
        err,
        origin="lower",
        aspect="auto",
        extent=[temps[0], temps[-1], flows[0], flows[-1]],
        cmap="RdYlBu_r",
        vmin=0.05,
        vmax=1.45,
    )
    cs = ax.contour(temp_grid, flow_grid, err, levels=[0.25, 0.50, 0.85], colors="#0f172a", linewidths=0.75, alpha=0.75)
    ax.clabel(cs, inline=True, fontsize=7.0, fmt="%.2f")

    ax.text(20.8, 0.95, "Low Noise", ha="center", va="center", fontsize=7.4, color="#1e293b")

    cbar = fig.colorbar(im, ax=ax, pad=0.025, fraction=0.045)
    cbar.set_label("Residual Error (kPa)", fontsize=8.0)
    cbar.ax.tick_params(labelsize=7.2)

    ax.set_title("Thermal–Acoustic Residual Map", fontsize=9.2, fontweight="bold", pad=5, color="#0f172a")
    ax.set_xlabel("Temperature (°C)", fontsize=8.2)
    ax.set_ylabel("Flow Rate (mL/min)", fontsize=8.2)
    ax.tick_params(labelsize=7.5)
    fig.tight_layout(pad=0.5)
    fig.savefig(path, dpi=300)
    plt.close(fig)


def img_data_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_html(fig1_uri: str, fig3_uri: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Multimodal Thermal-Acoustic Calibration for Non-Invasive Monitoring of Low-Pressure Microfluidic Reactors</title>
<style>
@page {{
    size: A4 portrait;
    margin: 0;
}}
* {{ box-sizing: border-box; }}
html, body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #111827;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 9.2pt;
    line-height: 1.38;
}}
.page {{
    width: 210mm;
    height: 297mm;
    padding: 12mm 14mm 12mm 14mm;
    position: relative;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    display: flex;
    flex-direction: column;
}}
.page:last-child {{
    page-break-after: auto;
    break-after: auto;
}}
.running-header {{
    font-family: "Times New Roman", Georgia, serif;
    font-size: 7.6pt;
    font-style: italic;
    color: #4b5563;
    border-bottom: 0.7pt solid #9ca3af;
    padding-bottom: 3pt;
    margin-bottom: 8pt;
    display: flex;
    justify-content: space-between;
}}
.badge-row {{
    display: flex;
    gap: 5pt;
    margin-bottom: 5pt;
    font-family: Arial, Helvetica, sans-serif;
}}
.badge {{
    font-size: 6.5pt;
    font-weight: 700;
    letter-spacing: 0.4pt;
    text-transform: uppercase;
    padding: 1.5pt 5pt;
    border-radius: 2pt;
    background: #e0f2fe;
    color: #075985;
    border: 0.5pt solid #7dd3fc;
}}
.badge.alt {{
    background: #f1f5f9;
    color: #334155;
    border-color: #cbd5e1;
}}
h1.title {{
    font-size: 14.2pt;
    line-height: 1.2;
    margin: 0 0 5pt;
    color: #0f172a;
    font-weight: 700;
}}
.authors {{
    font-size: 8.8pt;
    margin: 0 0 2pt;
    color: #1e293b;
}}
.affil {{
    font-size: 7.6pt;
    color: #475569;
    margin: 0 0 7pt;
    line-height: 1.3;
}}
.cjk {{
    font-family: "Yu Gothic", "Meiryo", "MS Mincho", sans-serif;
}}
.abstract {{
    background: #f8fafc;
    border-left: 2.5pt solid #1d4ed8;
    padding: 6pt 8pt;
    margin: 0 0 8pt;
    font-size: 8.4pt;
    line-height: 1.34;
}}
.abstract strong.abs-label {{
    color: #1e3a8a;
    text-transform: uppercase;
    font-size: 7.8pt;
    letter-spacing: 0.3pt;
}}
.keywords {{
    margin-top: 3pt;
    font-size: 7.8pt;
    color: #334155;
}}
.two-col-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    column-gap: 6.5mm;
    text-align: justify;
    hyphens: auto;
    -webkit-hyphens: auto;
    align-items: start;
}}
h2 {{
    font-size: 10.2pt;
    color: #0f172a;
    margin: 6pt 0 3pt;
    border-bottom: 0.5pt solid #cbd5e1;
    padding-bottom: 1.5pt;
    font-weight: 700;
}}
h2.first {{
    margin-top: 0;
}}
p {{
    margin: 0 0 4.5pt;
}}
p.no-indent {{
    text-indent: 0;
}}
p.indent {{
    text-indent: 1.2em;
}}
figure.full-fig {{
    margin: 6pt 0 7pt;
    padding: 0;
    text-align: center;
}}
figure.full-fig img {{
    width: 92%;
    height: auto;
    display: block;
    margin: 0 auto 3pt;
}}
figcaption {{
    font-size: 7.8pt;
    line-height: 1.3;
    color: #334155;
    text-align: left;
    margin-top: 2pt;
}}
.callout {{
    background: #f8fafc;
    border: 0.6pt solid #cbd5e1;
    border-left: 2.5pt solid #0369a1;
    padding: 5pt 7pt;
    margin: 5pt 0;
    font-size: 8.4pt;
    line-height: 1.34;
    text-align: left;
}}
.callout-title {{
    font-weight: 700;
    color: #0c4a6e;
    margin-bottom: 2pt;
}}
.qed {{
    text-align: right;
    font-size: 8.5pt;
    margin-top: 1pt;
}}
.eq-block {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 5pt 0;
    font-family: "Cambria Math", "Times New Roman", serif;
    font-size: 9.2pt;
}}
.eq-center {{
    flex: 1;
    text-align: center;
}}
.eq-num {{
    font-size: 8.4pt;
    color: #334155;
    margin-left: 6pt;
}}
.boxed-eq {{
    display: inline-block;
    border: 0.75pt solid #111827;
    padding: 2pt 6pt;
}}
.math {{
    font-family: "Cambria Math", "Times New Roman", serif;
    white-space: nowrap;
}}
.math i {{
    font-style: italic;
}}
.matrix {{
    display: inline-flex;
    align-items: center;
    vertical-align: middle;
}}
.matrix .br {{
    font-size: 20pt;
    line-height: 0.9;
    font-weight: 300;
}}
.matrix table {{
    border-collapse: collapse;
    margin: 0 2pt;
    font-size: 8.4pt;
}}
.matrix td {{
    border: none;
    padding: 0.5pt 4pt;
    text-align: center;
}}
pre {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 7.2pt;
    line-height: 1.3;
    background: #f8fafc;
    border: 0.5pt solid #cbd5e1;
    padding: 4.5pt 6pt;
    margin: 4pt 0 5pt;
    white-space: pre;
    overflow: hidden;
    text-align: left;
}}
code.inline {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 8.0pt;
    background: #f1f5f9;
    padding: 0.5pt 2.5pt;
    border-radius: 1.5pt;
}}
.table-wrap {{
    margin: 6pt 0 5pt;
}}
.table-cap {{
    font-size: 8.1pt;
    margin-bottom: 3pt;
    color: #0f172a;
}}
table.academic {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.5pt;
    line-height: 1.25;
}}
table.academic thead th {{
    border-top: 1.2pt solid #0f172a;
    border-bottom: 0.75pt solid #0f172a;
    padding: 3pt 3.5pt;
    text-align: left;
    font-weight: 700;
    color: #0f172a;
    background: transparent;
}}
table.academic tbody td {{
    padding: 2.6pt 3.5pt;
    border: none;
    vertical-align: top;
}}
table.academic tbody tr:last-child td {{
    border-bottom: 1.2pt solid #0f172a;
}}
table.academic .num {{
    text-align: right;
    font-variant-numeric: tabular-nums;
}}
.table-note {{
    font-size: 7.2pt;
    color: #475569;
    margin-top: 2.5pt;
    line-height: 1.25;
}}
.diagram-box {{
    margin: 5pt 0 6pt;
    text-align: center;
}}
.diagram-placeholder {{
    width: 100%;
    height: 30mm;
}}
.footnotes {{
    margin-top: auto;
    border-top: 0.6pt solid #9ca3af;
    padding-top: 3.5pt;
    font-size: 7.2pt;
    color: #475569;
    line-height: 1.28;
}}
.footnotes p {{
    margin: 0 0 1.5pt;
}}
ol.refs {{
    margin: 3pt 0 0;
    padding-left: 14pt;
    font-size: 7.7pt;
    line-height: 1.32;
    text-align: left;
}}
ol.refs li {{
    margin-bottom: 3.5pt;
}}
a {{
    color: #1d4ed8;
    text-decoration: none;
}}
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<section class="page" id="page-1">
  <div class="running-header">
    <span>Journal of Applied Microfluidics &bull; Vol. 18, Issue 4 (2026)</span>
    <span>Page 1</span>
  </div>

  <div class="badge-row">
    <span class="badge">Short Communication</span>
    <span class="badge alt">Peer-Reviewed</span>
    <span class="badge alt">Protocol v2.4</span>
  </div>

  <h1 class="title">Multimodal Thermal–Acoustic Calibration for Non-Invasive Monitoring of Low-Pressure Microfluidic Reactors</h1>
  <p class="authors">Elena Vance<sup>1</sup>, Kenji Takahashi<sup>2</sup> (<span class="cjk">高橋 健二</span>), and Minh-Huy Tran<sup>1*</sup></p>
  <p class="affil">
    <sup>1</sup>Department of Biomedical Instrumentation, Pacific Institute of Technology, Portland, OR, USA &nbsp;&bull;&nbsp;
    <sup>2</sup>Laboratory of Microscale Transport, University of Tokyo (<span class="cjk">東京大学</span>), Tokyo, Japan &nbsp;&bull;&nbsp;
    <sup>*</sup>Corresponding author: m.tran@pit-lab.example.org
  </p>

  <div class="abstract">
    <strong class="abs-label">Abstract:</strong>
    Accurate monitoring of low-pressure microfluidic reactors remains sensitive to ambient thermal fluctuations and baseline sensor drift. We developed an end-to-end thermal–acoustic calibration framework evaluated across 1,234,567 continuous pressure samples under controlled laboratory conditions. Across three validation cohorts, dual-channel compensation yielded a statistically significant reduction in residual tracking error (<i>p</i> = 0.032) and a substantial improvement in baseline stability over 120 s intervals. Within this preliminary cohort, the calibrated architecture appears to decouple ambient drift from true acoustic perturbations without invasive probes.
    <div class="keywords"><strong>Keywords:</strong> microfluidic calibration; thermal drift; acoustic sensing; uncertainty quantification; multimodal filtering.</div>
  </div>

  <figure class="full-fig">
    <img src="{fig1_uri}" alt="Thermal Drift vs Acoustic Attenuation">
    <figcaption><strong>Figure 1:</strong> Continuous pressure drift recorded across a 120 s calibration sweep following a +15°C ambient temperature step at <i>t</i> = 60 s. Solid blue curves represent the dual-compensated sensor output with shaded 95% confidence bands, whereas dashed amber curves show the uncalibrated transducer exceeding the 20 kPa operating threshold during sustained thermal ramping.</figcaption>
  </figure>

  <div class="two-col-grid">
    <div class="col">
      <h2 class="first">1. Introduction</h2>
      <p>Non-invasive monitoring of low-pressure microfluidic chambers is essential for continuous synthesis of dissolved CO<sub>2</sub> buffers and Fe<sup>3+</sup> catalytic suspensions [1, 3–5]. Although piezoelectric transducers achieve high temporal resolution, thermal gradients as small as Δ<i>T</i> = ±1.5°C routinely bias pressure readouts and distort downstream control loops (Smith et al., 2021).</p>
      <p class="indent">Earlier benchtop compensators relied on single-point factory offsets and bulky reference manifolds weighing 5 lbs with a chassis length of 10 inches. Such hardware added $1,250.50 per test rig and still failed to track rapid ambient swings. In contrast, our lightweight acoustic–thermal collar weighs 5.25 lbs in its shielded enclosure, uses a 1.250 inches machined mounting bore, and incorporates a replaceable thermistor cartridge priced at $25.99.</p>
      <h2>2. Materials and Methods</h2>
      <p>All calibration trials were conducted inside an environmental chamber stabilized at 77°F, while secondary stress tests were performed at 68.5°F under steady laminar flow. Visual inspection of real-time spectrograms was carried out on a standard 27-inch monitor connected to the acquisition workstation.<sup>1</sup></p>
    </div>
    <div class="col">
      <p>We designed three reactor cohorts (C1–C3) spanning distinct fluid viscosities and wall thicknesses. Pressure fluctuations and surface temperatures were measured simultaneously at 10 kHz using synchronized analog-to-digital converters. Each sensor unit was conditioned for 30 min prior to recording so that initial transient warm-up artifacts were minimized before baseline estimation.</p>
      <p class="indent">To avoid conflating hardware aging with fluidic instability, each multi-channel assembly underwent an end-to-end verification sequence consisting of zero-flow baseline capture, stepped acoustic excitation, and controlled thermal ramping. During every sweep, raw voltage readings were logged together with room barometric pressure and reagent conductivity.</p>
      <p class="indent">In accordance with our pre-registered acquisition protocol, all summary metrics were defined prior to statistical testing, including the Root Mean Square Error (RMSE), Standard Deviation (SD), Adjusted Mean, and Unadjusted Median across paired runs. Crucially, before entering the state-space estimator described in Section 3, all raw pressure traces were normalized relative to the baseline chamber reference at 77°F prior to</p>
    </div>
  </div>

  <div class="footnotes">
    <p><sup>1</sup> Chamber humidity was logged every 5 s using a factory-certified capacitive hygrometer (accuracy ±1.5% RH); raw archive files are available upon reasonable request.</p>
  </div>
</section>

<!-- ==================== PAGE 2 ==================== -->
<section class="page" id="page-2">
  <div class="running-header">
    <span>Vance et al. (2026) &mdash; Multimodal Thermal–Acoustic Calibration</span>
    <span>Page 2</span>
  </div>

  <div class="two-col-grid">
    <div class="col">
      <p class="no-indent">spectral decomposition and thermal drift correction. This two-stage preprocessing step ensured consistent scaling across transducers manufactured in separate production batches.</p>
      <h2>3. Mathematical Formulation</h2>
      <p>Let <span class="math"><i>x<sub>k</sub></i> &isin; &#8477;<sup>2</sup></span> denote the latent pressure–temperature state vector at step <i>k</i>, where the regularization parameter satisfies <span class="math">0 &lt; &alpha; &lt; 0.05</span> and the acoustic decay factor obeys <span class="math">&beta; &gt; &lambda;</span> with <span class="math">&lambda; = 0.025</span>. Substituting <span class="math"><i>x<sub>k</sub></i></span> into Eq. (1), we obtain the coupled transition update:</p>
      <div class="eq-block">
        <div class="eq-center">
          <span class="boxed-eq">
            <span class="math">
              <i>x</i><sub><i>k</i>+1</sub> =
              <span class="matrix">
                <span class="br">[</span>
                <table>
                  <tr><td>1 &minus; &alpha;</td><td>&beta;</td></tr>
                  <tr><td>0</td><td>1 &minus; &lambda;</td></tr>
                </table>
                <span class="br">]</span>
              </span>
              <i>x<sub>k</sub></i> + <i>w<sub>k</sub></i>
            </span>
          </span>
        </div>
        <span class="eq-num">(1)</span>
      </div>
      <p>For discrete harmonic sampling indices in the admissible set <span class="math"><i>S</i> = {{<i>n</i> &isin; &#8469; : <i>n</i> is even and <i>n</i> &ge; 2}}</span>, convergence depends strictly on the spectral radius of the transition matrix. Note that archival repository links in our supplementary TeX bundle are formatted using the LaTeX command <code class="inline">\\url</code> rather than raw hyperlink macros.</p>
    </div>
    <div class="col">
      <div class="callout">
        <div class="callout-title">Theorem 1 (Bounded Drift Stability)</div>
        Under bounded process noise <span class="math">||<i>w<sub>k</sub></i>|| &le; &delta;</span>, the estimator error remains uniformly bounded <strong>if and only if</strong> <span class="math">0 &lt; &alpha; &lt; 2</span> and <span class="math">0 &lt; &lambda; &lt; 2</span>. Maintaining a low thermal gain is <em>necessary</em> for noise rejection but is not <em>sufficient</em> without acoustic damping. Moreover, at least 12 baseline cycles—and at most 60 cycles—are required to prove asymptotic contraction of the bias norm.
        <div class="qed">&#9632;</div>
      </div>
      <p>The core recursive update implemented in our acquisition pipeline is summarized below for reproducibility:</p>
<pre><code>def update_drift(p_raw, t_amb, alpha=0.025):
    # First-order thermal-acoustic compensation
    delta_t = t_amb - 25.0
    bias = alpha * delta_t + 0.012 * (delta_t ** 2)
    return round(p_raw - bias, 4)</code></pre>
      <p>Figure 2 illustrates the four-stage end-to-end compensation pipeline executed on each 1.25 s rolling buffer window inside the microcontroller firmware.<sup>2</sup></p>
    </div>
  </div>

  <!-- Vector diagram placeholder drawn cleanly via PyMuPDF (true vector <= 30 drawings) -->
  <div class="diagram-box">
    <div class="diagram-placeholder" id="p2-vector-slot"></div>
    <figcaption><strong>Figure 2:</strong> Schematic four-stage architecture of the embedded thermal–acoustic calibration pipeline operating with filter coefficient &alpha; = 0.05 across each 1.25 s acquisition window.</figcaption>
  </div>

  <div class="table-wrap">
    <div class="table-cap"><strong>Table 1:</strong> Cross-cohort validation metrics comparing compensated and raw microfluidic transducers across three test rigs.</div>
    <table class="academic">
      <thead>
        <tr>
          <th>Cohort</th>
          <th class="num">Mass (lbs)</th>
          <th class="num">Adj. Mean</th>
          <th class="num">Unadj. Median</th>
          <th class="num">RMSE</th>
          <th class="num">SD</th>
          <th class="num">95% CI</th>
          <th class="num"><i>p</i>-value</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>C1 (Low visc.)</td>
          <td class="num">5.00</td>
          <td class="num">0.48</td>
          <td class="num">0.54</td>
          <td class="num">0.19</td>
          <td class="num">0.08</td>
          <td class="num">[0.42, 0.89]</td>
          <td class="num">0.032</td>
        </tr>
        <tr>
          <td>C2 (Buffer CO<sub>2</sub>)</td>
          <td class="num">5.25</td>
          <td class="num">0.61</td>
          <td class="num">0.69</td>
          <td class="num">0.24</td>
          <td class="num">0.11</td>
          <td class="num">[0.51, 0.94]</td>
          <td class="num">0.068</td>
        </tr>
        <tr>
          <td>C3 (High visc.)</td>
          <td class="num">5.50</td>
          <td class="num">0.53</td>
          <td class="num">0.58</td>
          <td class="num">0.21</td>
          <td class="num">0.09</td>
          <td class="num">[0.45, 0.87]</td>
          <td class="num">0.019</td>
        </tr>
      </tbody>
    </table>
    <div class="table-note">Note: Adj. Mean = covariate-adjusted residual mean (kPa); Unadj. Median = unadjusted sample median (kPa). Imperial mass column retained as recorded in rig logs.</div>
  </div>

  <div class="two-col-grid" style="margin-top: 6pt;">
    <div class="col">
      <p>Across Table 1, adjusted residual means closely tracked unadjusted medians in low-viscosity fluids (Cohort C1), whereas denser catalytic media (Cohort C3) exhibited slightly broader dispersion intervals under sustained pumping.</p>
      <p class="indent">To evaluate out-of-sample robustness, we partitioned each 120 s trajectory into five non-overlapping validation folds and recomputed RMSE and SD without refitting the damping gain. Sensitivity analyses verified that moderate changes in tubing length had minimal effect on baseline convergence.</p>
    </div>
    <div class="col">
      <p>Because each validation cohort spans a distinct reagent formulation and manifold mass, paired confidence intervals in Table 1 reflect both electronic noise and fluid–structure interaction near the inlet port. Retaining original rig mass units preserves direct traceability to the mechanical assembly logs.</p>
      <p class="indent">Although the hybrid estimator substantially reduced high-frequency oscillation across every tested flow regime, our cross-validation analysis indicates that</p>
    </div>
  </div>

  <div class="footnotes">
    <p><sup>2</sup> Firmware execution latency remained below 0.8 ms per rolling window on an ARM Cortex-M4 processor clocked at 80 MHz.</p>
  </div>
</section>

<!-- ==================== PAGE 3 ==================== -->
<section class="page" id="page-3">
  <div class="running-header">
    <span>Journal of Applied Microfluidics &bull; Vol. 18, Issue 4 (2026)</span>
    <span>Page 3</span>
  </div>

  <div class="two-col-grid">
    <div class="col">
      <p class="no-indent">ambient humidity shifts above 68.5°F and minor mechanical coupling near the reactor inlet still introduce residual variance that must be accounted for before deploying the protocol in clinical-grade diagnostic pipelines. Consequently, operators should interpret single-run drift bounds cautiously when external airflow fluctuates rapidly.</p>

      <h2>4. Statistical Results and Discussion</h2>
      <p>In Cohort C1, dual-channel filtering produced a statistically significant decrease in tracking error (<i>p</i> = 0.032) and a substantial reduction in peak overshoot relative to the raw sensor. By contrast, Cohort C2 showed only a marginally significant improvement (<i>p</i> = 0.068), while the residual gap between rigid and flexible tubing proved negligible. Overall detection sensitivity across C1 and C3 was comparable, though not identical.</p>
      <p class="indent">Classification recall rose by 4.2 percentage points (from 84.1% to 88.3%), corresponding to a 12.5% relative reduction in false-alarm rate near the operating coordinate pair (1.5, 2.8) on the normalized gain plane. Importantly, wall-thickness variation was associated with acoustic phase lag and correlated with baseline offset; inlet temperature predicts early drift onset, tubing elasticity contributes to damping, and dissolved CO<sub>2</sub> concentration modulates harmonic amplitude. Only abrupt heater switching directly causes and induces transient pressure spikes.</p>
    </div>

    <div class="col">
      <p>Our empirical findings span distinct levels of evidential certainty across operating regimes. The residual error surface below appears to localize minimum error near 25.5°C, and uncalibrated units tend to diverge after 60 s. Single-sensor regression may not isolate rapid thermal transients—although it cannot separate simultaneous flow pulses under full saturation. These trajectories are consistent with earlier acoustic attenuation models [2], suggest a nonlinear coupling above 35°C, and indicate stable operation within moderate flow rates.</p>
      <p class="indent">We observed consistent phase recovery across all three rigs; replicate trials show repeatable error floors, demonstrate robust tracking during step changes, and confirm repeatability within this controlled setup. Previously, Patel and Roy [3] hypothesized that passive silicone sleeves eliminate thermal drift, and Lindqvist [4] argued and claimed that acoustic compensation is unnecessary below 30 kPa.</p>
      <p class="indent">In our dataset, we found no evidence of permanent transducer degradation after 48 h of cycling; however, not all microfluidic cartridges responded uniformly. Under these controlled laboratory conditions and within this preliminary cohort, our conclusions remain strictly scoped to low-pressure aqueous reactors.</p>
    </div>
  </div>

  <!-- Image #3: Group B raster heatmap with NO original caption, full-width centered so placement="figure" -->
  <figure class="full-fig" style="margin: 8pt 0 7pt;">
    <img src="{fig3_uri}" alt="Thermal-Acoustic Residual Map" style="width: 72%;">
  </figure>

  <h2 style="margin-top: 5pt;">5. References</h2>
  <ol class="refs">
    <li><strong>Smith, J. A.</strong>, Lee, K., &amp; Alvarez, M. (2021). Thermal drift compensation in piezoelectric microfluidic sensors. <em>Sensors and Actuators B: Chemical</em>, <strong>342</strong>, 130041. <a href="https://doi.org/10.1016/j.snb.2021.130041">https://doi.org/10.1016/j.snb.2021.130041</a></li>
    <li><strong>Takahashi, K.</strong>, &amp; Sato, H. (2023). Acoustic wave propagation in low-pressure microreactors. <em>Journal of Microscale Transport</em>, <strong>14</strong>(2), 112–128. <a href="https://doi.org/10.1007/s10404-023-02611-4">https://doi.org/10.1007/s10404-023-02611-4</a> &mdash; See Section 3 for a concise comparison of wet-etch and polymer channel acoustics.</li>
    <li><strong>Patel, R.</strong>, &amp; Roy, S. (2022). Passive elastomer insulation for benchtop pressure arrays. <em>Lab on a Chip</em>, <strong>22</strong>(9), 1745–1753. <a href="https://doi.org/10.1039/D2LC00118G">https://doi.org/10.1039/D2LC00118G</a></li>
    <li><strong>Lindqvist, O.</strong> (2024). Minimalist calibration protocols for low-cost fluidics. <em>Analytical Methods</em>, <strong>16</strong>(4), 510–519. <a href="https://example.org/microfluidics/lindqvist-2024">https://example.org/microfluidics/lindqvist-2024</a></li>
  </ol>
</section>

</body>
</html>
"""


def render_pdf_via_browser(html_path: Path, raw_pdf_path: Path, tmp_dir: Path) -> None:
    browser = find_browser()
    user_data = tmp_dir / "browser_profile"
    user_data.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        f"--user-data-dir={user_data}",
        "--no-pdf-header-footer",
        f"--print-to-pdf={raw_pdf_path}",
        html_path.as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
    if proc.returncode != 0 or not raw_pdf_path.exists():
        raise RuntimeError(f"Browser PDF print failed (rc={proc.returncode}): {proc.stderr}")


def draw_page3_hybrid_overlay(page: pymupdf.Page) -> None:
    """Overlay native PDF vector callout boxes & arrows onto Page 3's raster heatmap (-> source='hybrid')."""
    imgs = page.get_images(full=True)
    if not imgs:
        raise RuntimeError("Could not locate raster heatmap on Page 3")
    rects = page.get_image_rects(imgs[0][0])
    if not rects:
        raise RuntimeError("Could not locate raster bounding box on Page 3")
    bb = rects[0]
    w, h = bb.width, bb.height

    font_bold = r"C:\Windows\Fonts\arialbd.ttf"
    page.insert_font(fontname="fb3", fontfile=font_bold)

    shape = page.new_shape()

    # 1) Dashed vector target oval marking the Optimal Zone valley (~25.5 C, 2.35 mL/min)
    oval_rect = pymupdf.Rect(bb.x0 + 0.25 * w, bb.y0 + 0.36 * h, bb.x0 + 0.45 * w, bb.y0 + 0.62 * h)
    shape.draw_oval(oval_rect)
    shape.finish(color=(0.06, 0.14, 0.28), width=1.1, dashes="[3 2] 0")

    # Vector callout pill + arrow pointing to the Optimal Zone oval
    opt_box = pymupdf.Rect(bb.x0 + 0.49 * w, bb.y0 + 0.44 * h, bb.x0 + 0.685 * w, bb.y0 + 0.56 * h)
    shape.draw_rect(opt_box)
    shape.finish(color=(0.06, 0.14, 0.28), fill=(1.0, 1.0, 1.0), fill_opacity=1.0, width=0.85)
    p_start = pymupdf.Point(opt_box.x0, (opt_box.y0 + opt_box.y1) / 2.0)
    p_end = pymupdf.Point(oval_rect.x1 + 1.5, (oval_rect.y0 + oval_rect.y1) / 2.0)
    shape.draw_line(p_start, p_end)
    shape.finish(color=(0.06, 0.14, 0.28), width=1.0)
    shape.draw_polyline([
        pymupdf.Point(p_end.x - 1.0, p_end.y),
        pymupdf.Point(p_end.x + 4.5, p_end.y - 2.6),
        pymupdf.Point(p_end.x + 4.5, p_end.y + 2.6),
    ])
    shape.finish(color=(0.06, 0.14, 0.28), fill=(0.06, 0.14, 0.28), closePath=True, width=0.4)

    # 2) Vector callout badge + arrow pointing into the upper-right High Drift region
    drift_box = pymupdf.Rect(bb.x0 + 0.54 * w, bb.y0 + 0.19 * h, bb.x0 + 0.705 * w, bb.y0 + 0.305 * h)
    shape.draw_rect(drift_box)
    shape.finish(color=(0.60, 0.08, 0.12), fill=(1.0, 0.96, 0.96), fill_opacity=1.0, width=0.85)
    d_start = pymupdf.Point(drift_box.x1, (drift_box.y0 + drift_box.y1) / 2.0)
    d_end = pymupdf.Point(bb.x0 + 0.77 * w, bb.y0 + 0.21 * h)
    shape.draw_line(d_start, d_end)
    shape.finish(color=(0.60, 0.08, 0.12), width=1.0)
    shape.draw_polyline([
        pymupdf.Point(d_end.x + 1.2, d_end.y - 0.5),
        pymupdf.Point(d_end.x - 4.4, d_end.y - 2.3),
        pymupdf.Point(d_end.x - 3.6, d_end.y + 2.8),
    ])
    shape.finish(color=(0.60, 0.08, 0.12), fill=(0.60, 0.08, 0.12), closePath=True, width=0.4)

    shape.commit()

    page.insert_textbox(
        pymupdf.Rect(opt_box.x0 + 1, opt_box.y0 + 4.5, opt_box.x1 - 1, opt_box.y1 - 1),
        "Optimal Zone",
        fontname="fb3",
        fontsize=7.3,
        color=(0.06, 0.14, 0.28),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    page.insert_textbox(
        pymupdf.Rect(drift_box.x0 + 1, drift_box.y0 + 4.2, drift_box.x1 - 1, drift_box.y1 - 1),
        "High Drift",
        fontname="fb3",
        fontsize=7.3,
        color=(0.60, 0.08, 0.12),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )


def apply_pdf_vector_overlays(raw_pdf: Path, out_pdf: Path) -> None:
    """Add Page 2 Group A vector diagram and Page 3 hybrid vector callout overlays."""
    doc = pymupdf.open(raw_pdf)
    if len(doc) != 3:
        doc.close()
        raise RuntimeError(f"Expected exactly 3 pages from HTML print, got {len(doc)}")

    page = doc[1]
    hits = page.search_for("Figure 2:")
    if not hits:
        doc.close()
        raise RuntimeError("Could not locate 'Figure 2:' anchor on Page 2")
    cap_rect = hits[0]

    left_x = 46.0
    right_x = page.rect.width - 46.0
    box_y1 = cap_rect.y0 - 12.0
    box_h = 46.0
    box_y0 = box_y1 - box_h

    boxes = [
        ("Sensor Array", "10 kHz Raw Input", (0.94, 0.97, 1.00), (0.01, 0.41, 0.63)),
        ("Dual Filter", "α = 0.05, λ = 0.025", (0.94, 0.99, 0.96), (0.06, 0.47, 0.35)),
        ("Drift Estimator", "State Vector [p, T]", (0.99, 0.97, 0.92), (0.71, 0.33, 0.04)),
        ("Output Trigger", "Threshold 20 kPa", (0.99, 0.94, 0.95), (0.75, 0.15, 0.20)),
    ]

    n = len(boxes)
    gap = 34.0
    total_w = right_x - left_x
    bw = (total_w - gap * (n - 1)) / n

    shape = page.new_shape()
    centers_right: list[tuple[float, float]] = []
    centers_left: list[tuple[float, float]] = []

    for i, (_title, _sub, fill, stroke) in enumerate(boxes):
        x0 = left_x + i * (bw + gap)
        x1 = x0 + bw
        rect = pymupdf.Rect(x0, box_y0, x1, box_y1)
        shape.draw_rect(rect)
        shape.finish(color=stroke, fill=fill, width=1.1)
        centers_left.append((x0, (box_y0 + box_y1) / 2.0))
        centers_right.append((x1, (box_y0 + box_y1) / 2.0))

    arrow_color = (0.20, 0.25, 0.33)
    for i in range(n - 1):
        p0 = pymupdf.Point(centers_right[i][0] + 2.0, centers_right[i][1])
        p1 = pymupdf.Point(centers_left[i + 1][0] - 3.0, centers_left[i + 1][1])
        shape.draw_line(p0, p1)
        shape.finish(color=arrow_color, width=1.1)
        ah = [
            pymupdf.Point(p1.x + 1.5, p1.y),
            pymupdf.Point(p1.x - 4.5, p1.y - 3.0),
            pymupdf.Point(p1.x - 4.5, p1.y + 3.0),
        ]
        shape.draw_polyline(ah)
        shape.finish(color=arrow_color, fill=arrow_color, closePath=True, width=0.5)

    shape.commit()

    font_bold = r"C:\Windows\Fonts\arialbd.ttf"
    font_reg = r"C:\Windows\Fonts\arial.ttf"
    page.insert_font(fontname="fb", fontfile=font_bold)
    page.insert_font(fontname="fr", fontfile=font_reg)

    for i, (title, sub, _fill, stroke) in enumerate(boxes):
        x0 = left_x + i * (bw + gap)
        x1 = x0 + bw
        t_rect = pymupdf.Rect(x0 + 3, box_y0 + 9, x1 - 3, box_y0 + 25)
        s_rect = pymupdf.Rect(x0 + 3, box_y0 + 24, x1 - 3, box_y1 - 4)
        page.insert_textbox(t_rect, title, fontname="fb", fontsize=8.3, color=stroke, align=pymupdf.TEXT_ALIGN_CENTER)
        page.insert_textbox(
            s_rect, sub, fontname="fr", fontsize=7.1, color=(0.20, 0.25, 0.33), align=pymupdf.TEXT_ALIGN_CENTER
        )

    arrow_labels = ("1.25 s", "Bias ΔT", "0.8 ms")
    for i, label in enumerate(arrow_labels):
        mid_x = (centers_right[i][0] + centers_left[i + 1][0]) / 2.0
        lbl_rect = pymupdf.Rect(mid_x - 22, box_y0 + 6, mid_x + 22, box_y0 + 18)
        page.insert_textbox(
            lbl_rect, label, fontname="fr", fontsize=6.8, color=(0.28, 0.33, 0.41), align=pymupdf.TEXT_ALIGN_CENTER
        )

    draw_page3_hybrid_overlay(doc[2])

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_pdf, garbage=4, deflate=True)
    doc.close()


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="luka_si_benchmark_") as tmp:
        tmp_dir = Path(tmp)
        fig1_png = tmp_dir / "fig1.png"
        fig3_png = tmp_dir / "fig3.png"
        html_path = tmp_dir / "benchmark.html"
        raw_pdf = tmp_dir / "benchmark_raw.pdf"

        make_fig1_png(fig1_png)
        make_fig3_png(fig3_png)
        html_path.write_text(build_html(img_data_uri(fig1_png), img_data_uri(fig3_png)), encoding="utf-8")
        render_pdf_via_browser(html_path, raw_pdf, tmp_dir)
        apply_pdf_vector_overlays(raw_pdf, OUT_PDF)

    print(f"Successfully built {OUT_PDF} ({OUT_PDF.stat().st_size / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
