"""Build 03_policy_report_energy_storage_4p.pdf (4-page grid energy storage policy/technical brief).

All technology ranges (round-trip efficiency, response time, duration, lifetime) follow established
peer-reviewed engineering literature (Dunn et al. Science 2011; Luo et al. Applied Energy 2015; NREL).
"""

from __future__ import annotations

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

OUT_PDF = BENCHMARK_DIR / "03_policy_report_energy_storage_4p.pdf"


def make_fig2_operating_envelope(path: Path) -> None:
    """Page 2 — Log-log power vs. discharge duration envelope (base raster for Group B hybrid figure)."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.6, "axes.linewidth": 0.75})
    fig, ax = plt.subplots(figsize=(6.4, 2.35), dpi=300)

    # Standard published operating envelopes (Power MW, Duration hours, label_xy)
    envelopes = [
        ("Flywheels / Supercaps", (0.1, 20), (0.003, 0.25), (1.4, 0.027), "#64748b", "#e2e8f0"),
        ("Li-Ion (LFP / NMC)", (0.5, 500), (0.25, 6.0), (16.0, 1.25), "#0369a1", "#bae6fd"),
        ("Redox Flow (VRFB)", (0.5, 100), (3.0, 14.0), (6.5, 6.8), "#047857", "#a7f3d0"),
        ("CAES", (50, 1000), (4.0, 30.0), (105.0, 6.2), "#b45309", "#fde68a"),
        ("Pumped Hydro (PHS)", (100, 3000), (5.0, 48.0), (760.0, 21.0), "#1d4ed8", "#bfdbfe"),
        ("Hydrogen (P2G2P)", (10, 2000), (24.0, 1000.0), (190.0, 175.0), "#7c3aed", "#ddd6fe"),
    ]

    for name, (p0, p1), (d0, d1), (tx, ty), ec, fc in envelopes:
        rect = plt.Rectangle((p0, d0), p1 - p0, d1 - d0, fc=fc, ec=ec, lw=1.2, alpha=0.72)
        ax.add_patch(rect)
        ax.text(tx, ty, name, ha="center", va="center", fontsize=6.7, fontweight="bold", color="#0f172a")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.05, 5000)
    ax.set_ylim(0.002, 1600)
    ax.set_xlabel("Rated Power Capacity (MW, log scale)", fontsize=7.6)
    ax.set_ylabel("Discharge Duration (hours, log scale)", fontsize=7.6)
    ax.set_title("Operating Power–Duration Envelopes of Grid Energy Storage Technologies", fontsize=8.5, fontweight="bold", pad=4)
    ax.grid(True, which="major", ls="--", lw=0.45, alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=6.9)
    fig.tight_layout(pad=0.5)
    fig.savefig(path, dpi=300)
    plt.close(fig)


def make_fig3_loss_decomposition(path: Path) -> None:
    """Page 4 — Analytical round-trip energy loss comparison for 100 MWh delivered electricity (Group B raster)."""
    techs = ["Li-Ion LFP\n(AC ~86%)", "Pumped Hydro\n(AC ~78%)", "Redox Flow\n(AC ~70%)", "Adiabatic CAES\n(AC ~65%)", "Hydrogen P2G2P\n(AC ~38%)"]
    eff = np.array([0.86, 0.78, 0.70, 0.65, 0.38])
    # Exact input energy required to deliver 100 MWh: E_in = 100 / eff
    delivered = np.full_like(eff, 100.0)
    losses = (100.0 / eff) - 100.0

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.5, "axes.linewidth": 0.75})
    fig, ax = plt.subplots(figsize=(6.4, 2.15), dpi=300)
    x = np.arange(len(techs))
    w = 0.52
    ax.bar(x, delivered, width=w, color="#0369a1", label="Delivered AC Output (100 MWh)")
    ax.bar(x, losses, width=w, bottom=delivered, color="#f59e0b", alpha=0.85, label="Conversion & Balance-of-Plant Loss (MWh)")

    for xi, tot in zip(x, delivered + losses):
        ax.text(xi, tot + 5.0, f"{tot:.0f} MWh\ninput", ha="center", va="bottom", fontsize=6.6, fontweight="bold", color="#0f172a")

    ax.set_xticks(x)
    ax.set_xticklabels(techs, fontsize=7.0)
    ax.set_ylabel("Charging Energy Required (MWh)", fontsize=7.5)
    ax.set_title("Charging Electricity Required to Deliver 100 MWh AC Output (E_in = 100 / η_RT)", fontsize=8.3, fontweight="bold", pad=4)
    ax.set_ylim(0, 315)
    ax.grid(True, axis="y", ls="--", lw=0.45, alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", fontsize=6.6, frameon=True, framealpha=0.92)
    ax.tick_params(labelsize=6.9)
    fig.tight_layout(pad=0.5)
    fig.savefig(path, dpi=300)
    plt.close(fig)


def build_html(tmp_dir: Path) -> str:
    fig2_path = tmp_dir / "fig2_envelope.png"
    fig3_path = tmp_dir / "fig3_losses.png"
    make_fig2_operating_envelope(fig2_path)
    make_fig3_loss_decomposition(fig3_path)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Grid-Scale Electrical Energy Storage: Technical Characteristics and Integration Trade-Offs</title>
<style>
@page {{ size: A4 portrait; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{
    margin: 0; padding: 0; background: #ffffff; color: #1e293b;
    font-family: Arial, Helvetica, sans-serif; font-size: 8.9pt; line-height: 1.4;
}}
.page {{
    width: 210mm; height: 297mm; padding: 11mm 13mm 11mm 13mm;
    overflow: hidden; page-break-after: always; break-after: page;
    display: flex; flex-direction: column;
}}
.page:last-child {{ page-break-after: auto; break-after: auto; }}
.hero-banner {{
    background: #102a4c;
    color: #ffffff; border-radius: 5pt; padding: 11pt 13pt; margin-bottom: 9pt;
}}
.pill-row {{ display: flex; gap: 5pt; margin-bottom: 5pt; }}
.pill {{
    font-size: 6.4pt; font-weight: 700; letter-spacing: 0.5pt; text-transform: uppercase;
    padding: 2pt 6pt; border-radius: 2.5pt; background: rgba(56, 189, 248, 0.22);
    color: #bae6fd; border: 0.6pt solid rgba(125, 211, 252, 0.5);
}}
.hero-title {{ font-size: 16.2pt; font-weight: 800; line-height: 1.18; margin: 0 0 4pt; color: #ffffff; }}
.hero-sub {{ font-size: 8.6pt; color: #cbd5e1; margin: 0; line-height: 1.35; }}
.kpi-grid {{
    display: grid; grid-template-columns: repeat(4, 1fr); gap: 5mm; margin-bottom: 9pt;
}}
.kpi-card {{
    background: #f8fafc; border: none; border-top: 2.6pt solid #0369a1;
    border-radius: 0; padding: 6.5pt 7.5pt; display: flex; flex-direction: column; justify-content: space-between;
}}
.kpi-card.c2 {{ border-top-color: #047857; }}
.kpi-card.c3 {{ border-top-color: #b45309; }}
.kpi-card.c4 {{ border-top-color: #4f46e5; }}
.kpi-val {{ font-size: 15.5pt; font-weight: 800; color: #0f172a; line-height: 1.1; margin-bottom: 2.5pt; }}
.kpi-lbl {{ font-size: 7.4pt; font-weight: 700; color: #334155; margin-bottom: 1.5pt; }}
.kpi-sub {{ font-size: 6.8pt; color: #64748b; line-height: 1.25; }}
.running-top {{
    font-size: 7.3pt; color: #64748b; border-bottom: 0.7pt solid #cbd5e1;
    padding-bottom: 3pt; margin-bottom: 8pt; display: flex; justify-content: space-between;
}}
h2 {{
    font-size: 10.8pt; color: #0f172a; margin: 7pt 0 3.5pt; font-weight: 700;
    border-left: 3pt solid #0369a1; padding-left: 5pt;
}}
h2.top {{ margin-top: 0; }}
p {{ margin: 0 0 5pt; }}
.two-col {{ display: grid; grid-template-columns: 1fr 1fr; column-gap: 6mm; align-items: start; }}
.asym-col {{ display: grid; grid-template-columns: 60% 36%; column-gap: 4%; align-items: start; }}
.pull-quote {{
    border-top: 1.6pt solid #0369a1; border-bottom: 1.6pt solid #0369a1;
    padding: 7pt 8pt; margin: 7pt 0; font-family: Georgia, "Times New Roman", serif;
    font-size: 10.6pt; font-style: italic; line-height: 1.35; color: #0c4a6e; background: #f0f9ff;
}}
.spotlight {{
    background: #0f172a; color: #e2e8f0; border-radius: 4pt; padding: 8pt 9pt;
    font-size: 7.9pt; line-height: 1.38;
}}
.spotlight-tag {{
    font-size: 6.6pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5pt;
    color: #38bdf8; margin-bottom: 3pt;
}}
.spotlight h3 {{ color: #ffffff; font-size: 9.2pt; margin: 0 0 4pt; }}
.spotlight p {{ color: #cbd5e1; margin: 0 0 4pt; }}
.cards-3 {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 4.5mm; margin: 5pt 0 8pt;
}}
.scen-card {{
    background: #ffffff; border: 0.7pt solid #cbd5e1; border-top: 3pt solid #0369a1;
    border-radius: 3.5pt; padding: 6.5pt 7.5pt; font-size: 7.8pt; line-height: 1.35;
}}
.scen-card.s2 {{ border-top-color: #047857; }}
.scen-card.s3 {{ border-top-color: #7c3aed; }}
.scen-card h3 {{ font-size: 8.8pt; color: #0f172a; margin: 0 0 2.5pt; }}
.scen-sub {{ font-size: 7.1pt; font-weight: 700; color: #475569; margin-bottom: 4pt; }}
.scen-card ul {{ margin: 0; padding-left: 12pt; }}
.scen-card li {{ margin-bottom: 2pt; }}
table.matrix {{
    width: 100%; border-collapse: collapse; font-size: 7.6pt; line-height: 1.28; margin: 4pt 0 6pt;
}}
table.matrix th {{
    background: #1e293b; color: #ffffff; padding: 4pt 4.5pt; text-align: left; font-weight: 700;
}}
table.matrix td {{
    padding: 3.8pt 4.5pt; border-bottom: 0.6pt solid #cbd5e1; vertical-align: middle;
}}
table.matrix tbody tr:nth-child(even) {{ background: #f8fafc; }}
.st-badge {{
    display: inline-block; font-size: 6.6pt; font-weight: 700; padding: 1.5pt 5pt;
    border-radius: 8pt; text-transform: uppercase;
}}
.st-high {{ background: #dcfce7; color: #166534; border: 0.5pt solid #86efac; }}
.st-med {{ background: #fef3c7; color: #92400e; border: 0.5pt solid #fcd34d; }}
.st-low {{ background: #fee2e2; color: #991b1b; border: 0.5pt solid #fca5a5; }}
.pillar-grid {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 4.5mm; margin: 4pt 0 7pt;
}}
.pillar {{
    display: flex; gap: 6pt; align-items: flex-start; background: #f8fafc;
    border: 0.6pt solid #cbd5e1; border-radius: 3.5pt; padding: 6pt 7pt; font-size: 7.9pt; line-height: 1.35;
}}
.pillar-num {{
    flex: 0 0 auto; width: 17pt; height: 17pt; border-radius: 50%; background: #0369a1;
    color: #ffffff; font-weight: 800; font-size: 8.0pt; display: flex; align-items: center; justify-content: center;
}}
.pillar strong {{ display: block; color: #0f172a; margin-bottom: 1.5pt; font-size: 8.3pt; }}
figure.wide {{ margin: 4pt 0 5pt; text-align: center; }}
figure.wide img {{ width: 96%; height: auto; display: block; margin: 0 auto 2.5pt; }}
figcaption {{ font-size: 7.4pt; color: #475569; text-align: left; line-height: 1.3; }}
.vec-bar-slot {{ width: 100%; height: 42mm; }}
.page-footer {{
    margin-top: auto; border-top: 0.7pt solid #cbd5e1; padding-top: 3.5pt;
    font-size: 7.0pt; color: #64748b; display: flex; justify-content: space-between;
}}
ul.refs {{ margin: 3pt 0 0; padding-left: 14pt; font-size: 7.4pt; line-height: 1.32; color: #334155; }}
ul.refs li {{ margin-bottom: 2.5pt; }}
a {{ color: #0369a1; text-decoration: none; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<section class="page" id="p1">
  <div class="hero-banner">
    <div class="pill-row">
      <span class="pill">Technical Policy Brief</span>
      <span class="pill">Grid Infrastructure</span>
      <span class="pill">Reference Synthesis</span>
    </div>
    <h1 class="hero-title">Grid-Scale Electrical Energy Storage: Technical Characteristics, Efficiency, and Integration Trade-Offs</h1>
    <p class="hero-sub">Comparative engineering assessment of pumped hydro, lithium-ion (LFP), vanadium redox flow, compressed air, and electrolytic hydrogen storage across power-grid timescales.</p>
  </div>

  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-val">70–85%</div>
      <div class="kpi-lbl">Pumped Hydro Efficiency</div>
      <div class="kpi-sub">AC round-trip range; &gt;90% of legacy global grid storage power</div>
    </div>
    <div class="kpi-card c2">
      <div class="kpi-val">85–95%</div>
      <div class="kpi-lbl">Li-Ion LFP DC Efficiency</div>
      <div class="kpi-sub">Sub-second response; ~80–88% AC including inverter losses</div>
    </div>
    <div class="kpi-card c3">
      <div class="kpi-val">4–12 h</div>
      <div class="kpi-lbl">Redox Flow Duration</div>
      <div class="kpi-sub">Power (stack) decoupled from energy (electrolyte tanks)</div>
    </div>
    <div class="kpi-card c4">
      <div class="kpi-val">30–60 yr</div>
      <div class="kpi-lbl">Civil Asset Lifetime</div>
      <div class="kpi-sub">Typical structural service life of pumped-hydro reservoirs</div>
    </div>
  </div>

  <h2 class="top">Executive Technical Overview</h2>
  <div class="two-col">
    <div>
      <p>Power systems with high penetrations of variable solar photovoltaics and wind generation face simultaneous balancing requirements across distinct timescales: sub-second frequency stabilization, 4-to-12-hour diurnal load shifting, and multi-day weather-driven energy deficits. No single storage technology optimizes every physical metric simultaneously.</p>
      <p>Electrochemical batteries such as lithium iron phosphate (LFP) excel in rapid response, modular siting, and high round-trip efficiency, making them well suited to frequency regulation and evening solar peak shifting. Conversely, mechanical and chemical pathways—pumped hydro storage (PHS), compressed air energy storage (CAES), and electrolytic hydrogen—trade conversion efficiency or siting flexibility for lower marginal energy-capacity cost at multi-day durations.</p>
    </div>
    <div>
      <p>Effective system planning therefore evaluates storage candidates along five coupled engineering axes: <strong>AC round-trip efficiency</strong>, <strong>discharge duration</strong>, <strong>response latency</strong>, <strong>cycle and calendar durability</strong>, and <strong>geographic siting constraints</strong>. Ignoring conversion losses, for example, understates the upstream generation capacity required to charge low-efficiency multi-day storage assets.</p>
      <p>Figure 1 compares typical AC round-trip efficiency midpoints and operating ranges across the five major utility-scale storage classes documented in peer-reviewed engineering assessments [1], [2].</p>
    </div>
  </div>

  <!-- Vector Horizontal Range/Bar Comparison (Group A vector <= 25 drawings via PyMuPDF) -->
  <div style="margin: 5pt 0 4pt;">
    <div class="vec-bar-slot" id="p1-eff-bars"></div>
    <figcaption><strong>Figure 1.</strong> Typical AC round-trip efficiency ranges (%) of utility-scale electricity storage pathways, illustrating the thermodynamic efficiency hierarchy from electrochemical batteries to power-to-hydrogen-to-power systems.</figcaption>
  </div>

  <div class="page-footer">
    <span>Grid-Scale Electrical Energy Storage &mdash; Technical Reference Brief</span>
    <span>Page 1 of 4</span>
  </div>
</section>

<!-- ==================== PAGE 2 ==================== -->
<section class="page" id="p2">
  <div class="running-top">
    <span>Grid-Scale Electrical Energy Storage &bull; Technical Reference Brief</span>
    <span>Section 2: Operating Envelopes</span>
  </div>

  <h2 class="top">Matching Technology Envelopes to Grid Services</h2>
  <div class="asym-col">
    <div>
      <p>Grid services partition naturally by required discharge duration at rated power (the energy-to-power ratio <i>E</i>/<i>P</i>, measured in hours). Short-duration frequency containment reserves deliver full rated power for seconds to minutes, whereas evening net-load ramps in solar-rich grids typically require 4 to 8 hours of sustained discharge.</p>
      <div class="pull-quote">
        &ldquo;In power-system storage economics, power capacity (MW) governs converter and stack sizing, while energy capacity (MWh) governs reservoir, cavern, or electrode mass—decoupling the two changes cost scaling fundamentally.&rdquo;
      </div>
      <p>In closed-cell lithium-ion batteries, energy and power scale tightly together because active cathode/anode material is packaged inside the same cells that carry current. Extending a 2-hour LFP plant to 12 hours therefore multiplies battery cell count nearly sixfold, even when inverter power stays unchanged. By contrast, flow batteries and pumped hydro expand duration by enlarging electrolyte tanks or reservoir volume at lower incremental cost per MWh.</p>
    </div>
    <div class="spotlight">
      <div class="spotlight-tag">Technical Spotlight</div>
      <h3>Decoupled Scaling in Vanadium Redox Flow Batteries</h3>
      <p>In a vanadium redox flow battery (VRFB), aqueous vanadium ions in four oxidation states (V<sup>2+</sup>/V<sup>3+</sup> and V<sup>4+</sup>/V<sup>5+</sup>) circulate across an ion-exchange membrane stack.</p>
      <p><strong>Key advantage:</strong> Using vanadium on both sides eliminates irreversible cross-contamination capacity fade, enabling &gt;10,000 deep cycles and non-flammable aqueous operation—at the expense of lower volumetric energy density (~20–35 Wh/L) and pumping parasitic losses.</p>
    </div>
  </div>

  <figure class="wide" style="margin-top: 7pt;">
    <img src="{img_data_uri(fig2_path)}" alt="Log-log operating envelopes of grid storage technologies">
    <figcaption><strong>Figure 2.</strong> Log-log operating envelopes relating rated power capacity (MW) and discharge duration (hours) across major storage classes. Vector overlays delineate three primary grid-service regimes: frequency regulation (&lt; 1 h), diurnal peak shifting (4–12 h), and multi-day seasonal balancing (&gt; 24 h).</figcaption>
  </figure>

  <div class="page-footer">
    <span>Grid-Scale Electrical Energy Storage &mdash; Technical Reference Brief</span>
    <span>Page 2 of 4</span>
  </div>
</section>

<!-- ==================== PAGE 3 ==================== -->
<section class="page" id="p3">
  <div class="running-top">
    <span>Grid-Scale Electrical Energy Storage &bull; Technical Reference Brief</span>
    <span>Section 3: Scenario Comparison &amp; Evaluation Matrix</span>
  </div>

  <h2 class="top">Three Representative Grid Integration Regimes</h2>
  <div class="cards-3">
    <div class="scen-card">
      <h3>1. Short-Duration Stability</h3>
      <div class="scen-sub">Timescale: Seconds to 1 Hour</div>
      <ul>
        <li><strong>Primary duties:</strong> Primary frequency response, synthetic inertia, voltage support.</li>
        <li><strong>Leading candidates:</strong> Li-ion LFP/NMC, flywheels, supercapacitors.</li>
        <li><strong>Critical metric:</strong> Sub-second inverter ramp rate and high cycle endurance under shallow cycling.</li>
      </ul>
    </div>
    <div class="scen-card s2">
      <h3>2. Diurnal Solar/Wind Shift</h3>
      <div class="scen-sub">Timescale: 4 to 12 Hours</div>
      <ul>
        <li><strong>Primary duties:</strong> Midday solar curtailment absorption, evening peak shaving, congestion relief.</li>
        <li><strong>Leading candidates:</strong> Li-ion LFP (4 h), VRFB (4–12 h), Pumped Hydro.</li>
        <li><strong>Critical metric:</strong> High AC round-trip efficiency (&ge; 70%) to limit daily charging losses.</li>
      </ul>
    </div>
    <div class="scen-card s3">
      <h3>3. Multi-Day Resilience</h3>
      <div class="scen-sub">Timescale: 24 Hours to Weeks</div>
      <ul>
        <li><strong>Primary duties:</strong> Multi-day low-wind/cloud cover backup, seasonal balancing.</li>
        <li><strong>Leading candidates:</strong> Large-reservoir PHS, cavern CAES, underground H<sub>2</sub> + turbines.</li>
        <li><strong>Critical metric:</strong> Ultra-low capital cost per kWh stored and negligible self-discharge.</li>
      </ul>
    </div>
  </div>

  <h2>Comparative Engineering Evaluation Matrix</h2>
  <p>Table 1 synthesizes established performance tiers across the five principal utility-scale technologies. Status badges classify relative engineering suitability for general grid deployment.</p>

  <table class="matrix">
    <thead>
      <tr>
        <th style="width:20%;">Technology</th>
        <th style="width:14%;">AC Efficiency</th>
        <th style="width:14%;">Response Time</th>
        <th style="width:15%;">Siting Flexibility</th>
        <th style="width:15%;">Cycle Durability</th>
        <th style="width:12%;">Self-Discharge</th>
        <th style="width:10%;">Maturity</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Pumped Hydro (PHS)</strong></td>
        <td>70–85%</td>
        <td>Seconds–Minutes</td>
        <td><span class="st-badge st-low">Low</span></td>
        <td><span class="st-badge st-high">High</span></td>
        <td>Very low (evap.)</td>
        <td><span class="st-badge st-high">High</span></td>
      </tr>
      <tr>
        <td><strong>Lithium-Ion (LFP)</strong></td>
        <td>80–88%</td>
        <td>Milliseconds</td>
        <td><span class="st-badge st-high">High</span></td>
        <td><span class="st-badge st-med">Medium</span></td>
        <td>~1–3% / month</td>
        <td><span class="st-badge st-high">High</span></td>
      </tr>
      <tr>
        <td><strong>Vanadium Flow (VRFB)</strong></td>
        <td>65–75%</td>
        <td>Milliseconds–Sec</td>
        <td><span class="st-badge st-high">High</span></td>
        <td><span class="st-badge st-high">High</span></td>
        <td>Low (when idle)</td>
        <td><span class="st-badge st-med">Medium</span></td>
      </tr>
      <tr>
        <td><strong>Compressed Air (CAES)</strong></td>
        <td>42–70%<sup>*</sup></td>
        <td>Minutes</td>
        <td><span class="st-badge st-low">Low</span></td>
        <td><span class="st-badge st-high">High</span></td>
        <td>Very low</td>
        <td><span class="st-badge st-med">Medium</span></td>
      </tr>
      <tr>
        <td><strong>Hydrogen (P2G2P)</strong></td>
        <td>30–45%</td>
        <td>Seconds–Minutes</td>
        <td><span class="st-badge st-med">Medium</span></td>
        <td><span class="st-badge st-med">Medium</span></td>
        <td>Negligible (salt)</td>
        <td><span class="st-badge st-low">Low</span></td>
      </tr>
    </tbody>
  </table>
  <p style="font-size: 7.2pt; color: #64748b; margin-top: 0;"><sup>*</sup>Diabatic CAES (using natural gas reheat during expansion) achieves ~42–55% electric-equivalent efficiency; adiabatic CAES capturing compression heat targets ~60–70%.</p>

  <div class="page-footer">
    <span>Grid-Scale Electrical Energy Storage &mdash; Technical Reference Brief</span>
    <span>Page 3 of 4</span>
  </div>
</section>

<!-- ==================== PAGE 4 ==================== -->
<section class="page" id="p4">
  <div class="running-top">
    <span>Grid-Scale Electrical Energy Storage &bull; Technical Reference Brief</span>
    <span>Section 4: System Planning &amp; References</span>
  </div>

  <h2 class="top">Four Engineering Pillars for Storage Portfolio Design</h2>
  <div class="pillar-grid">
    <div class="pillar">
      <div class="pillar-num">01</div>
      <div><strong>Pair Complementary Durations</strong>Combine high-efficiency short-duration LFP batteries for daily cycling with lower-cost long-duration assets rather than oversizing a single battery chemistry for rare multi-day events.</div>
    </div>
    <div class="pillar">
      <div class="pillar-num">02</div>
      <div><strong>Account for Charging Energy Overhead</strong>Low round-trip efficiency directly inflates required upstream generation: delivering 100 MWh from a 38%-efficient hydrogen loop requires ~263 MWh of charging electricity (Figure 3).</div>
    </div>
    <div class="pillar">
      <div class="pillar-num">03</div>
      <div><strong>Design for Thermal &amp; Fire Safety</strong>Select LFP chemistry or aqueous flow electrolytes for dense urban substations; enforce cell-level thermal management and NFPA 855 spacing standards.</div>
    </div>
    <div class="pillar">
      <div class="pillar-num">04</div>
      <div><strong>Align Grid-Forming Inverter Controls</strong>Modern power-electronic converters must provide grid-forming voltage/frequency synthesis as synchronous thermal generators retire.</div>
    </div>
  </div>

  <figure class="wide">
    <img src="{img_data_uri(fig3_path)}" alt="Charging electricity required to deliver 100 MWh AC output">
    <figcaption><strong>Figure 3.</strong> Exact charging electricity <i>E</i><sub>in</sub> = 100 / &eta;<sub>RT</sub> required to deliver 100 MWh of AC electricity to the grid across representative efficiency midpoints, showing how conversion losses dominate when &eta;<sub>RT</sub> falls below 50%.</figcaption>
  </figure>

  <h2 style="margin-top: 5pt;">Reference Sources</h2>
  <ul class="refs">
    <li><strong>B. Dunn, H. Kamath, and J.-M. Tarascon</strong>, &ldquo;Electrical energy storage for the grid: A battery of choices,&rdquo; <em>Science</em>, vol. <strong>334</strong>, no. 6058, pp. 928&ndash;935, Nov. 2011. <a href="https://doi.org/10.1126/science.1212741">https://doi.org/10.1126/science.1212741</a></li>
    <li><strong>X. Luo, J. Wang, M. Dooner, and J. Clarke</strong>, &ldquo;Overview of current development in electrical energy storage technologies and the application potential in power system operation,&rdquo; <em>Applied Energy</em>, vol. <strong>137</strong>, pp. 511&ndash;536, Jan. 2015. <a href="https://doi.org/10.1016/j.apenergy.2014.09.081">https://doi.org/10.1016/j.apenergy.2014.09.081</a></li>
    <li><strong>National Renewable Energy Laboratory (NREL)</strong>, <em>Storage Futures Study: Key Learnings for the Coming Decades</em>, Technical Report NREL/TP-7A40-81779, 2022. <a href="https://www.nrel.gov/analysis/storage-futures.html">https://www.nrel.gov/analysis/storage-futures.html</a></li>
  </ul>

  <div class="page-footer">
    <span>Grid-Scale Electrical Energy Storage &mdash; Technical Reference Brief</span>
    <span>Page 4 of 4</span>
  </div>
</section>

</body>
</html>
"""


def _overlay_vectors(doc: pymupdf.Document) -> None:
    # 1) Page 1: Clean horizontal range-bar vector chart (Group A, <= 20 drawings)
    p1 = doc[0]
    hits = p1.search_for("Figure 1.")
    if not hits:
        raise RuntimeError("Missing 'Figure 1.' anchor on Page 1")
    cap_y0 = hits[0].y0

    p1.insert_font(fontname="fb1", fontfile=FONT_ARIAL_BOLD)
    p1.insert_font(fontname="fr1", fontfile=FONT_ARIAL_REG)

    y_bot = cap_y0 - 8.0
    y_top = y_bot - 102.0
    lbl_x0 = 42.0
    bar_x0 = 152.0
    bar_x1 = p1.rect.width - 68.0
    bar_w = bar_x1 - bar_x0

    items = [
        ("Li-Ion (LFP, AC)", 80, 88, (0.01, 0.41, 0.63)),
        ("Pumped Hydro (PHS)", 70, 85, (0.11, 0.31, 0.85)),
        ("Vanadium Flow (VRFB)", 65, 75, (0.02, 0.47, 0.34)),
        ("Compressed Air (CAES)", 42, 70, (0.71, 0.33, 0.04)),
        ("Hydrogen (P2G2P)", 30, 45, (0.49, 0.23, 0.93)),
    ]

    sh = p1.new_shape()
    # Baseline axis & 0 / 50 / 100% grid ticks
    sh.draw_line(pymupdf.Point(bar_x0, y_top), pymupdf.Point(bar_x0, y_bot - 10))
    sh.finish(color=(0.39, 0.45, 0.55), width=0.8)
    for pct in (25, 50, 75, 100):
        gx = bar_x0 + (pct / 100.0) * bar_w
        sh.draw_line(pymupdf.Point(gx, y_top), pymupdf.Point(gx, y_bot - 10))
        sh.finish(color=(0.85, 0.88, 0.92), width=0.5, dashes="[2 2] 0")

    row_h = (y_bot - 14 - y_top) / len(items)
    for i, (_name, lo, hi, col) in enumerate(items):
        ry = y_top + i * row_h + 3.0
        bh = row_h - 6.0
        # Full track background up to midpoint + darker span highlight for [lo, hi]
        x_lo = bar_x0 + (lo / 100.0) * bar_w
        x_hi = bar_x0 + (hi / 100.0) * bar_w
        sh.draw_rect(pymupdf.Rect(bar_x0, ry, x_lo, ry + bh))
        sh.finish(color=col, fill=col, fill_opacity=0.22, width=0.4)
        sh.draw_rect(pymupdf.Rect(x_lo, ry, x_hi, ry + bh))
        sh.finish(color=col, fill=col, fill_opacity=0.88, width=0.8)
    sh.commit()

    for i, (name, lo, hi, col) in enumerate(items):
        ry = y_top + i * row_h + 3.0
        bh = row_h - 6.0
        p1.insert_textbox(pymupdf.Rect(lbl_x0, ry + 1.5, bar_x0 - 6, ry + bh + 2), name, fontname="fb1", fontsize=7.4, color=(0.12, 0.16, 0.23), align=pymupdf.TEXT_ALIGN_RIGHT)
        x_hi = bar_x0 + (hi / 100.0) * bar_w
        p1.insert_textbox(pymupdf.Rect(x_hi + 5, ry + 1.5, p1.rect.width - 36, ry + bh + 2), f"{lo}–{hi}%", fontname="fb1", fontsize=7.3, color=col, align=pymupdf.TEXT_ALIGN_LEFT)

    for pct in (0, 25, 50, 75, 100):
        gx = bar_x0 + (pct / 100.0) * bar_w
        p1.insert_textbox(pymupdf.Rect(gx - 15, y_bot - 9, gx + 15, y_bot + 1), f"{pct}%", fontname="fr1", fontsize=6.6, color=(0.39, 0.45, 0.55), align=pymupdf.TEXT_ALIGN_CENTER)

    # 2) Page 2: Vector regime divider lines & badges over Fig. 2 raster (-> source="hybrid")
    p2 = doc[1]
    imgs = p2.get_images(full=True)
    if not imgs:
        raise RuntimeError("Missing Fig. 2 raster on Page 2")
    bb = p2.get_image_rects(imgs[0][0])[0]
    p2.insert_font(fontname="fb2", fontfile=FONT_ARIAL_BOLD)

    sh2 = p2.new_shape()
    # Two horizontal dashed vector regime dividers (1 h and 24 h) across the plot area
    y_1h = bb.y0 + 0.53 * bb.height
    y_24h = bb.y0 + 0.29 * bb.height
    sh2.draw_line(pymupdf.Point(bb.x0 + 0.12 * bb.width, y_1h), pymupdf.Point(bb.x0 + 0.96 * bb.width, y_1h))
    sh2.finish(color=(0.06, 0.14, 0.28), width=0.95, dashes="[3 2] 0")
    sh2.draw_line(pymupdf.Point(bb.x0 + 0.12 * bb.width, y_24h), pymupdf.Point(bb.x0 + 0.96 * bb.width, y_24h))
    sh2.finish(color=(0.49, 0.23, 0.93), width=0.95, dashes="[3 2] 0")

    b_top = pymupdf.Rect(bb.x0 + 0.14 * bb.width, bb.y0 + 0.16 * bb.height, bb.x0 + 0.37 * bb.width, bb.y0 + 0.26 * bb.height)
    sh2.draw_rect(b_top)
    sh2.finish(color=(0.49, 0.23, 0.93), fill=(0.96, 0.95, 1.0), fill_opacity=1.0, width=0.8)
    draw_arrow(sh2, pymupdf.Point(b_top.x1, (b_top.y0 + b_top.y1) / 2.0), pymupdf.Point(bb.x0 + 0.45 * bb.width, (b_top.y0 + b_top.y1) / 2.0), (0.49, 0.23, 0.93), width=0.9)

    b_bot = pymupdf.Rect(bb.x0 + 0.67 * bb.width, bb.y0 + 0.62 * bb.height, bb.x0 + 0.94 * bb.width, bb.y0 + 0.72 * bb.height)
    sh2.draw_rect(b_bot)
    sh2.finish(color=(0.01, 0.41, 0.63), fill=(0.94, 0.98, 1.0), fill_opacity=1.0, width=0.8)
    draw_arrow(sh2, pymupdf.Point(b_bot.x0, (b_bot.y0 + b_bot.y1) / 2.0), pymupdf.Point(bb.x0 + 0.56 * bb.width, (b_bot.y0 + b_bot.y1) / 2.0), (0.01, 0.41, 0.63), width=0.9)
    sh2.commit()

    p2.insert_textbox(pymupdf.Rect(b_top.x0 + 1, b_top.y0 + 3.0, b_top.x1 - 1, b_top.y1 - 1), "Multi-Day (> 24 h)", fontname="fb2", fontsize=6.8, color=(0.49, 0.23, 0.93), align=pymupdf.TEXT_ALIGN_CENTER)
    p2.insert_textbox(pymupdf.Rect(b_bot.x0 + 1, b_bot.y0 + 3.0, b_bot.x1 - 1, b_bot.y1 - 1), "Fast Regulation (< 1 h)", fontname="fb2", fontsize=6.8, color=(0.01, 0.41, 0.63), align=pymupdf.TEXT_ALIGN_CENTER)


def build() -> Path:
    return build_pdf_with_overlays(OUT_PDF, expected_pages=4, build_html_fn=build_html, overlay_fn=_overlay_vectors)


if __name__ == "__main__":
    build()
