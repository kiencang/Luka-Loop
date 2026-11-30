"""Build Thermal_Battery_MPC_Paper_10p_Demo.pdf (10-page 2-column scientific paper demo).

High-fidelity simulated IEEE/Elsevier-style 10-page academic paper for manually testing
Luka-Loop and Max-Luka-Loop translation, progressive glossary consistency (> 6p batching),
layout preservation, complex multi-column tables, mathematical equations, CJK author names
(Japanese, Chinese, Korean), and 5 mixed graphics (2 raster, 2 vector, 1 hybrid).

All equations, electrochemical/thermal constants, OCV curves, Arrhenius resistance trends,
and citations reflect established battery modeling and MPC theory (Bernardi et al., Plett,
Wang et al., Rawlings & Mayne, Boyd & Vandenberghe).
"""

from __future__ import annotations

import base64
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf

DEMO_DIR = Path(__file__).resolve().parent
OUT_PDF = DEMO_DIR / "Thermal_Battery_MPC_Paper_10p_Demo.pdf"

BROWSER_CANDIDATES = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
)
FONT_ARIAL_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_ARIAL_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_ARIAL_ITALIC = r"C:\Windows\Fonts\ariali.ttf"


def find_browser() -> Path:
    for path in BROWSER_CANDIDATES:
        if path.exists():
            return path
    for name in ("chrome", "msedge", "chromium"):
        found = shutil.which(name)
        if found:
            return Path(found)
    raise RuntimeError("Neither Chrome nor Edge executable was found on this machine.")


def img_data_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def draw_arrow(
    shape: pymupdf.Shape,
    p0: pymupdf.Point,
    p1: pymupdf.Point,
    color: tuple[float, float, float],
    width: float = 0.95,
    head_len: float = 4.8,
    head_half_w: float = 2.5,
) -> None:
    dx = p1.x - p0.x
    dy = p1.y - p0.y
    dist = math.hypot(dx, dy)
    if dist < 1e-3:
        return
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux

    line_end = pymupdf.Point(p1.x - ux * (head_len * 0.72), p1.y - uy * (head_len * 0.72))
    shape.draw_line(p0, line_end)
    shape.finish(color=color, width=width)

    tip = p1
    base_l = pymupdf.Point(p1.x - ux * head_len + px * head_half_w, p1.y - uy * head_len + py * head_half_w)
    base_r = pymupdf.Point(p1.x - ux * head_len - px * head_half_w, p1.y - uy * head_len - py * head_half_w)
    shape.draw_polyline([tip, base_l, base_r])
    shape.finish(color=color, fill=color, closePath=True, width=0.35)


# =============================================================================
# Analytical Battery Electro-Thermal Physics Models (NMC811 / Graphite 21700)
# =============================================================================


def nmc811_ocv(soc: np.ndarray) -> np.ndarray:
    """Smooth realistic NMC811/graphite open-circuit voltage U_ocv(SOC) in Volts."""
    s = np.clip(soc, 0.01, 0.995)
    return (
        3.42
        + 0.72 * s
        + 0.14 * np.tanh(12.0 * (s - 0.12))
        - 0.055 * np.exp(-32.0 * s)
        + 0.085 * np.power(s, 3.2)
    )


def nmc811_entropic_coeff(soc: np.ndarray) -> np.ndarray:
    """Reversible entropic heat coefficient dU_ocv/dT (mV/K) for graphite/NMC811."""
    s = np.clip(soc, 0.02, 0.98)
    return (
        -0.18 * np.exp(-((s - 0.10) / 0.09) ** 2)
        + 0.14 * np.exp(-((s - 0.34) / 0.13) ** 2)
        - 0.11 * np.exp(-((s - 0.62) / 0.16) ** 2)
        + 0.07 * np.exp(-((s - 0.88) / 0.11) ** 2)
    )


def arrhenius_r0_mohm(temp_c: np.ndarray) -> np.ndarray:
    """Ohmic resistance R0(T) in mOhm following Arrhenius activation law."""
    t_k = temp_c + 273.15
    t_ref = 298.15
    ea_over_r = 2950.0  # E_a / R_g (K)
    return 14.8 * np.exp(ea_over_r * (1.0 / t_k - 1.0 / t_ref))


# =============================================================================
# Raster & Hybrid Base Figure Generators (Matplotlib 300 DPI)
# =============================================================================


def make_fig2_electro_thermal_validation(path: Path) -> None:
    """Page 4 — Fig. 2 (raster): 3-panel (a)(b)(c) OCV/entropy, Arrhenius R0, WLTC EKF tracking."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 7.4,
        "axes.linewidth": 0.75,
    })
    fig, axes = plt.subplots(1, 3, figsize=(7.3, 2.38), dpi=300)

    # Panel (a): OCV & Entropic Coefficient
    soc = np.linspace(0.02, 0.98, 250)
    ax = axes[0]
    ax2 = ax.twinx()
    l1 = ax.plot(soc * 100, nmc811_ocv(soc), color="#1d4ed8", lw=1.65, label="OCV $U_{ocv}$ (V)")
    l2 = ax2.plot(soc * 100, nmc811_entropic_coeff(soc), color="#dc2626", lw=1.35, ls="--", label="$\\partial U_{ocv}/\\partial T$")
    ax2.axhline(0.0, color="#94a3b8", lw=0.6, ls=":")
    ax.set_title("(a) OCV & Entropic Coefficient", fontsize=8.0, fontweight="bold", pad=4)
    ax.set_xlabel("State of Charge SOC (%)", fontsize=7.2)
    ax.set_ylabel("Open-Circuit Voltage (V)", fontsize=7.0, color="#1d4ed8")
    ax2.set_ylabel("dU/dT (mV/K)", fontsize=6.9, color="#dc2626")
    ax.set_xlim(0, 100)
    ax.set_ylim(3.0, 4.35)
    ax2.set_ylim(-0.24, 0.22)
    ax.grid(True, ls="--", lw=0.4, alpha=0.45)
    lines = l1 + l2
    ax.legend(lines, [l.get_label() for l in lines], loc="lower right", fontsize=5.8, frameon=True, framealpha=0.92)
    ax.tick_params(labelsize=6.5)
    ax2.tick_params(labelsize=6.3, colors="#dc2626")

    # Panel (b): Arrhenius Resistance vs Temperature
    temp = np.linspace(-20, 55, 200)
    ax = axes[1]
    r0_fresh = arrhenius_r0_mohm(temp)
    r0_aged = r0_fresh * 1.28
    r_tot = r0_fresh * 1.72
    ax.semilogy(temp, r0_fresh, color="#0369a1", lw=1.6, label="$R_0$ (Fresh, 100% SOH)")
    ax.semilogy(temp, r0_aged, color="#b45309", lw=1.45, ls="--", label="$R_0$ (Aged, 82% SOH)")
    ax.semilogy(temp, r_tot, color="#0f172a", lw=1.4, ls="-.", label="$R_0 + R_1 + R_2$ (10 s)")
    ax.axvline(25.0, color="#64748b", lw=0.65, ls=":")
    ax.set_title("(b) Arrhenius Impedance Scaling", fontsize=8.0, fontweight="bold", pad=4)
    ax.set_xlabel("Cell Core Temperature (°C)", fontsize=7.2)
    ax.set_ylabel("Internal Resistance (mΩ)", fontsize=7.0)
    ax.set_xlim(-20, 55)
    ax.set_ylim(5, 220)
    ax.grid(True, which="both", ls="--", lw=0.4, alpha=0.45)
    ax.legend(loc="upper right", fontsize=5.6, frameon=True, framealpha=0.92)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=6.5)

    # Panel (c): WLTC EKF Core vs Surface Temperature Tracking
    t_min = np.linspace(0, 30, 360)
    rng = np.random.default_rng(42)
    load = (
        0.55
        + 0.35 * np.sin(2 * np.pi * t_min / 9.5) ** 2
        + 0.45 * np.exp(-((t_min - 22.0) / 4.2) ** 2)
    )
    tc_true = 25.0 + np.cumsum(0.058 * load - 0.018 * (np.linspace(0, 1.5, len(t_min))))
    # Smooth realistic core temp trajectory reaching ~41.2 C
    tc_true = 25.0 + 15.8 * (1.0 - np.exp(-t_min / 14.5)) + 1.8 * np.sin(t_min * 0.45) * np.exp(-((t_min - 19) / 10) ** 2)
    ts_true = 25.0 + 11.4 * (1.0 - np.exp(-t_min / 16.2)) + 0.9 * np.sin(t_min * 0.45 - 0.5) * np.exp(-((t_min - 19) / 10) ** 2)
    tc_ekf = tc_true + 0.24 * np.sin(t_min * 1.1) + rng.normal(0.0, 0.11, len(t_min))

    ax = axes[2]
    ax.plot(t_min, tc_true, color="#0f172a", lw=1.6, label="Measured Core $T_c$")
    ax.plot(t_min, tc_ekf, color="#dc2626", lw=1.15, ls="--", label="EKF Estimate $\\hat{T}_c$")
    ax.plot(t_min, ts_true, color="#0369a1", lw=1.35, ls="-.", label="Surface Sensor $T_s$")
    ax.fill_between(t_min, tc_ekf - 0.65, tc_ekf + 0.65, color="#dc2626", alpha=0.14, label="95% EKF Bound")
    ax.set_title("(c) WLTC Core Temp. Tracking", fontsize=8.0, fontweight="bold", pad=4)
    ax.set_xlabel("Cycle Time (min)", fontsize=7.2)
    ax.set_ylabel("Temperature (°C)", fontsize=7.0)
    ax.set_xlim(0, 30)
    ax.set_ylim(23, 44.5)
    ax.grid(True, ls="--", lw=0.4, alpha=0.45)
    ax.legend(loc="lower right", fontsize=5.4, frameon=True, framealpha=0.92)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=6.5)

    fig.tight_layout(pad=0.55, w_pad=0.85)
    fig.savefig(path, dpi=300)
    plt.close(fig)


def make_fig4_soa_contour_base(path: Path) -> tuple[float, float, float, float]:
    """Page 7 — Fig. 4 base raster (becomes hybrid with native PDF vector boundary & callouts)."""
    temp = np.linspace(5.0, 52.0, 220)
    crate = np.linspace(0.2, 4.0, 220)
    tt, cc = np.meshgrid(temp, crate)

    # Instantaneous SEI + plating degradation severity index (micro-% capacity fade per min)
    t_k = tt + 273.15
    sei_rate = 1.9e4 * np.exp(-3810.0 / t_k) * (0.45 + 0.55 * cc**1.35)
    # Lithium plating penalty at high C-rate & low temperature
    plating_margin = (cc - (0.65 + 0.088 * np.maximum(tt - 5.0, 0.0)))
    plating_rate = 18.0 * np.maximum(plating_margin, 0.0) ** 2.1
    total_fade = np.log10(np.clip(sei_rate + plating_rate, 0.15, 65.0))

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 7.5,
        "axes.linewidth": 0.75,
    })
    fig_w, fig_h = 6.9, 2.52
    ax_rect = (0.09, 0.19, 0.77, 0.68)
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=300)
    ax = fig.add_axes(ax_rect)
    cax = fig.add_axes((ax_rect[0] + ax_rect[2] + 0.025, ax_rect[1], 0.024, ax_rect[3]))

    im = ax.imshow(
        total_fade,
        origin="lower",
        extent=[5.0, 52.0, 0.2, 4.0],
        cmap="RdYlBu_r",
        vmin=-0.5,
        vmax=1.55,
        aspect="auto",
    )
    cs = ax.contour(tt, cc, sei_rate + plating_rate, levels=[1.0, 2.5, 5.0, 12.0, 25.0], colors="#1e293b", linewidths=0.55, alpha=0.65)
    ax.clabel(cs, inline=True, fontsize=6.0, fmt="%.1f")

    # Plotted charging trajectories (raster curves)
    t_cc = np.array([15.0, 18.5, 24.0, 31.5, 39.0, 45.2, 47.6, 48.1, 46.8, 44.5])
    c_cc = np.array([3.0, 3.0, 3.0, 3.0, 3.0, 3.0, 2.75, 2.1, 1.35, 0.65])
    t_mpc = np.array([15.0, 18.0, 22.8, 28.5, 34.2, 39.2, 42.6, 43.4, 42.1, 39.8])
    c_mpc = np.array([1.45, 1.85, 2.35, 2.95, 3.25, 2.85, 2.25, 1.65, 1.15, 0.55])

    ax.plot(t_cc, c_cc, color="#7f1d1d", lw=1.7, ls="--", marker="s", ms=3.0, label="Baseline 3C CC-CV")
    ax.plot(t_mpc, c_mpc, color="#0f172a", lw=2.0, marker="o", ms=3.2, label="Proposed LTV-MPC")
    ax.scatter([15.0], [1.45], color="#16a34a", s=34, zorder=6, edgecolors="white", lw=0.7)

    cbar = fig.colorbar(im, cax=cax)
    cbar.set_label("log10 Fade Rate (μ%/min)", fontsize=7.0)
    cbar.ax.tick_params(labelsize=6.4)

    ax.set_title("Electro-Thermal Safe Operating Area (SOA) & Fast-Charge Trajectories (10% → 80% SOC)", fontsize=8.1, fontweight="bold", pad=5)
    ax.set_xlabel("Estimated Core Temperature T_c (°C)", fontsize=7.4)
    ax.set_ylabel("Charging C-Rate (C)", fontsize=7.4)
    ax.set_xlim(5.0, 52.0)
    ax.set_ylim(0.2, 4.0)
    ax.legend(loc="lower right", fontsize=6.4, frameon=True, framealpha=0.94)
    ax.tick_params(labelsize=6.7)
    fig.savefig(path, dpi=300)
    plt.close(fig)
    return ax_rect


def make_fig5_aging_pareto(path: Path) -> None:
    """Page 9 — Fig. 5 (raster): 2-panel (a) 1,200-cycle capacity retention + 95% CI, (b) Pareto frontier."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 7.5,
        "axes.linewidth": 0.75,
    })
    fig, axes = plt.subplots(1, 2, figsize=(7.25, 2.45), dpi=300)

    # Panel (a): 1,200-Cycle Capacity Retention (%) with 95% CI bands
    cyc = np.linspace(0, 1200, 160)
    c_cccv = 100.0 - 0.43 * np.power(cyc, 0.57) - 0.0000018 * np.power(cyc, 2.05)
    c_rule = 100.0 - 0.36 * np.power(cyc, 0.56)
    c_pid = 100.0 - 0.33 * np.power(cyc, 0.555)
    c_lmpc = 100.0 - 0.285 * np.power(cyc, 0.545)
    c_prop = 100.0 - 0.235 * np.power(cyc, 0.535)

    ax = axes[0]
    specs = [
        (c_cccv, 0.85, "#dc2626", "--", "3C CC-CV Baseline"),
        (c_rule, 0.72, "#d97706", "-.", "Rule-Based Derating"),
        (c_pid, 0.65, "#0369a1", ":", "PID Thermal Control"),
        (c_lmpc, 0.58, "#4f46e5", "--", "Standard Linear MPC"),
        (c_prop, 0.50, "#0f766e", "-", "Proposed LTV-MPC"),
    ]
    for curve, ci_scale, col, ls, lbl in specs:
        ci = ci_scale * np.sqrt(cyc / 1200.0)
        ax.plot(cyc, curve, color=col, lw=1.65 if lbl.startswith("Proposed") else 1.35, ls=ls, label=lbl)
        ax.fill_between(cyc, curve - ci, curve + ci, color=col, alpha=0.12)

    ax.axhline(80.0, color="#334155", lw=0.85, ls=":")
    ax.text(650, 80.9, "End-of-Life (80% SOH)", fontsize=6.2, color="#334155", fontweight="bold")
    ax.set_title("(a) 1,200-Cycle Capacity Retention (Mean ± 95% CI)", fontsize=8.1, fontweight="bold", pad=4)
    ax.set_xlabel("Equivalent Full Cycles (EFC)", fontsize=7.3)
    ax.set_ylabel("Capacity Retention SOH (%)", fontsize=7.3)
    ax.set_xlim(0, 1200)
    ax.set_ylim(71, 101)
    ax.grid(True, ls="--", lw=0.4, alpha=0.45)
    ax.legend(loc="lower left", fontsize=5.8, frameon=True, framealpha=0.92)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=6.6)

    # Panel (b): Charge Time (10-80% SOC) vs 1,000-Cycle Capacity Fade Pareto Frontier
    ax = axes[1]
    t_pareto = np.linspace(17.5, 34.0, 50)
    fade_pareto = 7.4 + 14.2 * np.exp(-0.155 * (t_pareto - 16.5))
    ax.plot(t_pareto, fade_pareto, color="#0f766e", lw=1.7, label="Proposed LTV-MPC Pareto Front")

    pts = [
        (19.2, 21.8, "#dc2626", "s", "3C CC-CV", (20.1, 22.1)),
        (23.1, 16.9, "#d97706", "^", "Rule-Based", (24.1, 17.5)),
        (22.4, 15.6, "#0369a1", "D", "PID-Thermal", (23.7, 15.3)),
        (21.6, 13.4, "#4f46e5", "v", "Linear MPC", (23.2, 13.1)),
        (20.8, 10.6, "#0f766e", "o", "LTV-MPC (w_age=1.0)", (17.5, 8.7)),
        (24.8, 9.1, "#115e59", "P", "LTV-MPC (w_age=2.5)", (25.6, 7.2)),
    ]
    for tx, fy, col, mk, lbl, xy_txt in pts:
        ax.scatter([tx], [fy], color=col, marker=mk, s=38, zorder=5, edgecolors="#0f172a", lw=0.5)
        ax.annotate(
            lbl,
            (tx, fy),
            xytext=xy_txt,
            fontsize=5.9,
            color=col,
            fontweight="bold",
            arrowprops={"arrowstyle": "-", "color": col, "lw": 0.55, "alpha": 0.75},
        )

    ax.set_title("(b) Charge Time vs. 1,000-Cycle Fade Trade-off", fontsize=8.1, fontweight="bold", pad=4)
    ax.set_xlabel("10%–80% SOC Charging Time (min)", fontsize=7.3)
    ax.set_ylabel("1,000-Cycle Capacity Loss (%)", fontsize=7.3)
    ax.set_xlim(17.0, 34.5)
    ax.set_ylim(6.5, 24.0)
    ax.grid(True, ls="--", lw=0.4, alpha=0.45)
    ax.legend(loc="upper right", fontsize=6.0, frameon=True, framealpha=0.92)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=6.6)

    fig.tight_layout(pad=0.6, w_pad=1.0)
    fig.savefig(path, dpi=300)
    plt.close(fig)


# =============================================================================
# Native PDF Vector Overlays (Fig. 1, Fig. 3 -> vector; Fig. 4 -> hybrid)
# =============================================================================


def _overlay_vectors(doc: pymupdf.Document, fig4_ax_rect: tuple[float, float, float, float]) -> None:
    ink = (0.08, 0.13, 0.22)
    blue_s = (0.11, 0.30, 0.72)
    blue_f = (0.93, 0.96, 1.00)
    teal_s = (0.06, 0.45, 0.42)
    teal_f = (0.92, 0.98, 0.97)
    amber_s = (0.72, 0.33, 0.04)
    amber_f = (1.00, 0.97, 0.91)
    red_s = (0.72, 0.13, 0.16)
    red_f = (1.00, 0.94, 0.94)

    # -------------------------------------------------------------------------
    # 1) Page 2 — Fig. 1 (vector): Closed-Loop EKF + LTV-MPC Architecture
    # -------------------------------------------------------------------------
    p2 = doc[1]
    p2.insert_font(fontname="fr2", fontfile=FONT_ARIAL_REG)
    p2.insert_font(fontname="fb2", fontfile=FONT_ARIAL_BOLD)
    cap1 = p2.search_for("Fig. 1.")
    if not cap1:
        raise RuntimeError("Could not locate 'Fig. 1.' caption on Page 2")
    slot_y1 = cap1[0].y0 - 5.0
    slot_y0 = slot_y1 - 102.0

    # Top row: 4 main forward blocks
    left_x = 46.0
    right_x = p2.rect.width - 46.0
    gap = 18.0
    bw = (right_x - left_x - 3 * gap) / 4.0
    by0 = slot_y0 + 10.0
    by1 = by0 + 44.0
    mid_y = (by0 + by1) / 2.0

    blocks = [
        ("Reference & SOA", "SOC_ref, T_max = 45°C\nη_pl ≥ 0 mV", blue_f, blue_s),
        ("LTV-MPC QP Solver", "Active-Set QP (N_p = 15)\nMinimize J(x, u, ε)", teal_f, teal_s),
        ("Pack Actuators", "DC-DC Charger I(k)\nCoolant Pump m_dot(k)", amber_f, amber_s),
        ("21700 Pack Plant", "2-RC Electrical ECM +\nCore-Surface Thermal", red_f, red_s),
    ]

    sh2 = p2.new_shape()
    # Dashed outer grouping frame for Controller Hardware (Blocks 1-2 + EKF)
    ctrl_x0 = left_x - 5.0
    ctrl_x1 = left_x + 2 * bw + gap + 5.0
    sh2.draw_rect(pymupdf.Rect(ctrl_x0, slot_y0 + 1.0, ctrl_x1, slot_y1 - 2.0))
    sh2.finish(color=(0.55, 0.62, 0.72), width=0.65, dashes="[3 2] 0")

    for i, (_, _, fill, stroke) in enumerate(blocks):
        x0 = left_x + i * (bw + gap)
        sh2.draw_rect(pymupdf.Rect(x0, by0, x0 + bw, by1))
        sh2.finish(color=stroke, fill=fill, width=1.0)
        if i < 3:
            draw_arrow(sh2, pymupdf.Point(x0 + bw + 1.5, mid_y), pymupdf.Point(x0 + bw + gap - 1.5, mid_y), ink)

    # Bottom feedback block: EKF Observer centered beneath Blocks 2-3
    ekf_w = bw * 1.45
    ekf_x0 = left_x + bw + gap - 12.0
    ekf_x1 = ekf_x0 + ekf_w
    ekf_y0 = by1 + 17.0
    ekf_y1 = ekf_y0 + 27.0
    ekf_cy = (ekf_y0 + ekf_y1) / 2.0
    sh2.draw_rect(pymupdf.Rect(ekf_x0, ekf_y0, ekf_x1, ekf_y1))
    sh2.finish(color=blue_s, fill=blue_f, width=1.0)

    # Feedback path: Plant -> Sensors -> EKF -> LTV-MPC
    plant_cx = left_x + 3 * (bw + gap) + bw * 0.5
    mpc_cx = left_x + 1 * (bw + gap) + bw * 0.5
    sh2.draw_polyline([
        pymupdf.Point(plant_cx, by1),
        pymupdf.Point(plant_cx, ekf_cy),
    ])
    sh2.finish(color=blue_s, width=0.95)
    draw_arrow(sh2, pymupdf.Point(plant_cx, ekf_cy), pymupdf.Point(ekf_x1 + 1.5, ekf_cy), blue_s)

    sh2.draw_polyline([
        pymupdf.Point(ekf_x0, ekf_cy),
        pymupdf.Point(mpc_cx - 24.0, ekf_cy),
    ])
    sh2.finish(color=teal_s, width=0.95)
    draw_arrow(sh2, pymupdf.Point(mpc_cx - 24.0, ekf_cy), pymupdf.Point(mpc_cx - 24.0, by1 + 1.5), teal_s)
    sh2.commit()

    # Labels inside Page 2 vector diagram
    p2.insert_textbox(
        pymupdf.Rect(ctrl_x0 + 4, slot_y0 + 1.2, ctrl_x1 - 4, slot_y0 + 10.0),
        "Embedded BMS Microcontroller (ARM Cortex-M7, Δt = 1.0 s)",
        fontname="fb2",
        fontsize=6.3,
        color=(0.30, 0.38, 0.50),
        align=pymupdf.TEXT_ALIGN_LEFT,
    )
    for i, (title, sub, _, stroke) in enumerate(blocks):
        x0 = left_x + i * (bw + gap)
        p2.insert_textbox(pymupdf.Rect(x0 + 2, by0 + 4, x0 + bw - 2, by0 + 16), title, fontname="fb2", fontsize=7.4, color=stroke, align=pymupdf.TEXT_ALIGN_CENTER)
        p2.insert_textbox(pymupdf.Rect(x0 + 2, by0 + 17, x0 + bw - 2, by1 - 2), sub, fontname="fr2", fontsize=6.4, color=ink, align=pymupdf.TEXT_ALIGN_CENTER)

    p2.insert_textbox(pymupdf.Rect(ekf_x0 + 2, ekf_y0 + 2.5, ekf_x1 - 2, ekf_y0 + 13.5), "EKF Electro-Thermal Observer", fontname="fb2", fontsize=7.1, color=blue_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p2.insert_textbox(pymupdf.Rect(ekf_x0 + 2, ekf_y0 + 13.5, ekf_x1 - 2, ekf_y1 - 1), "Estimates SOC, v1, v2, T_c, R0(SOH)", fontname="fr2", fontsize=6.2, color=ink, align=pymupdf.TEXT_ALIGN_CENTER)
    p2.insert_textbox(pymupdf.Rect(ekf_x1 + 6, ekf_cy - 11.5, plant_cx - 4, ekf_cy - 1), "Measured V_t, I, T_s, T_amb", fontname="fr2", fontsize=6.2, color=blue_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p2.insert_textbox(pymupdf.Rect(left_x + 4, ekf_cy + 1.5, ekf_x0 - 4, ekf_cy + 12.0), "State x_hat(k) & Jacobians (A_k, B_k)", fontname="fr2", fontsize=6.1, color=teal_s, align=pymupdf.TEXT_ALIGN_CENTER)

    # -------------------------------------------------------------------------
    # 2) Page 6 — Fig. 3 (vector): Coupled 2-RC Electrical + 2-State Thermal Network
    # -------------------------------------------------------------------------
    p6 = doc[5]
    p6.insert_font(fontname="fr6", fontfile=FONT_ARIAL_REG)
    p6.insert_font(fontname="fb6", fontfile=FONT_ARIAL_BOLD)
    cap3 = p6.search_for("Fig. 3.")
    if not cap3:
        raise RuntimeError("Could not locate 'Fig. 3.' caption on Page 6")
    s3_y1 = cap3[0].y0 - 5.0
    s3_y0 = s3_y1 - 104.0
    lx = 46.0
    rx = p6.rect.width - 46.0
    mid_x = (lx + rx) / 2.0

    sh6 = p6.new_shape()
    # Left panel box: 2-RC Electrical Equivalent Circuit
    e_box = pymupdf.Rect(lx, s3_y0 + 2, mid_x - 16, s3_y1 - 2)
    sh6.draw_rect(e_box)
    sh6.finish(color=blue_s, fill=(0.98, 0.99, 1.00), width=0.8)

    # Right panel box: 2-State Lumped Core-Surface Thermal Network
    t_box = pymupdf.Rect(mid_x + 16, s3_y0 + 2, rx, s3_y1 - 2)
    sh6.draw_rect(t_box)
    sh6.finish(color=red_s, fill=(1.00, 0.985, 0.985), width=0.8)

    # Bidirectional coupling arrows between Electrical & Thermal sub-models
    draw_arrow(sh6, pymupdf.Point(e_box.x1 + 1.5, s3_y0 + 36), pymupdf.Point(t_box.x0 - 1.5, s3_y0 + 36), red_s, width=1.05)
    draw_arrow(sh6, pymupdf.Point(t_box.x0 - 1.5, s3_y0 + 68), pymupdf.Point(e_box.x1 + 1.5, s3_y0 + 68), blue_s, width=1.05)

    # Inside Left Panel: U_ocv circle -> R0 -> RC1 -> RC2 -> Terminal V_t
    ey_top = s3_y0 + 44
    ey_bot = s3_y1 - 14
    cx_src = lx + 26
    sh6.draw_circle(pymupdf.Point(cx_src, (ey_top + ey_bot) / 2.0), 11.0)
    sh6.finish(color=blue_s, fill=(1, 1, 1), width=1.0)
    sh6.draw_line(pymupdf.Point(cx_src, ey_top), pymupdf.Point(cx_src, (ey_top + ey_bot) / 2.0 - 11.0))
    sh6.finish(color=ink, width=0.85)
    sh6.draw_line(pymupdf.Point(cx_src, (ey_top + ey_bot) / 2.0 + 11.0), pymupdf.Point(cx_src, ey_bot))
    sh6.finish(color=ink, width=0.85)
    # R0 block
    r0_x0, r0_x1 = cx_src + 16, cx_src + 42
    sh6.draw_line(pymupdf.Point(cx_src, ey_top), pymupdf.Point(r0_x0, ey_top))
    sh6.finish(color=ink, width=0.85)
    sh6.draw_rect(pymupdf.Rect(r0_x0, ey_top - 6, r0_x1, ey_top + 6))
    sh6.finish(color=blue_s, fill=blue_f, width=0.9)
    # RC1 & RC2 parallel branches
    for bx0 in (r0_x1 + 14, r0_x1 + 78):
        bx1 = bx0 + 44
        sh6.draw_line(pymupdf.Point(bx0 - 14, ey_top), pymupdf.Point(bx0, ey_top))
        sh6.finish(color=ink, width=0.85)
        sh6.draw_rect(pymupdf.Rect(bx0, ey_top - 15, bx1, ey_top + 15))
        sh6.finish(color=teal_s, fill=teal_f, width=0.85)
    # Output wire & ground rail
    end_ex = r0_x1 + 138
    sh6.draw_line(pymupdf.Point(r0_x1 + 122, ey_top), pymupdf.Point(end_ex, ey_top))
    sh6.finish(color=ink, width=0.85)
    sh6.draw_line(pymupdf.Point(cx_src, ey_bot), pymupdf.Point(end_ex, ey_bot))
    sh6.finish(color=ink, width=0.85)
    sh6.draw_circle(pymupdf.Point(end_ex, ey_top), 2.3)
    sh6.finish(color=ink, fill=(1, 1, 1), width=0.8)
    sh6.draw_circle(pymupdf.Point(end_ex, ey_bot), 2.3)
    sh6.finish(color=ink, fill=(1, 1, 1), width=0.8)

    # Inside Right Panel: Q_gen -> Core Node (T_c, C_c) -> R_in -> Surface Node (T_s, C_s) -> R_out -> T_amb
    tx0 = t_box.x0 + 14
    ty_main = s3_y0 + 48
    ty_gnd = s3_y1 - 14
    nodes_x = [tx0 + 24, tx0 + 92, tx0 + 178]
    # Heat input arrow into T_c
    draw_arrow(sh6, pymupdf.Point(tx0 - 4, ty_main), pymupdf.Point(nodes_x[0] - 10, ty_main), red_s, width=1.0)
    # Thermal resistors R_in & R_out
    sh6.draw_rect(pymupdf.Rect(nodes_x[0] + 10, ty_main - 6, nodes_x[1] - 10, ty_main + 6))
    sh6.finish(color=red_s, fill=red_f, width=0.9)
    sh6.draw_rect(pymupdf.Rect(nodes_x[1] + 10, ty_main - 6, nodes_x[2] - 16, ty_main + 6))
    sh6.finish(color=amber_s, fill=amber_f, width=0.9)
    # Thermal capacitances C_c & C_s to reference line
    for nx in (nodes_x[0], nodes_x[1]):
        sh6.draw_circle(pymupdf.Point(nx, ty_main), 9.0)
        sh6.finish(color=red_s, fill=(1, 1, 1), width=1.0)
        sh6.draw_line(pymupdf.Point(nx, ty_main + 9), pymupdf.Point(nx, ty_gnd))
        sh6.finish(color=ink, width=0.8)
    # Ambient temperature terminal box (clean padding for T_amb)
    sh6.draw_rect(pymupdf.Rect(nodes_x[2] - 16, ty_main - 8.5, nodes_x[2] + 14, ty_main + 8.5))
    sh6.finish(color=amber_s, fill=amber_f, width=1.0)
    sh6.draw_line(pymupdf.Point(nodes_x[2] - 1, ty_main + 8.5), pymupdf.Point(nodes_x[2] - 1, ty_gnd))
    sh6.finish(color=ink, width=0.8)
    sh6.draw_line(pymupdf.Point(nodes_x[0] - 12, ty_gnd), pymupdf.Point(nodes_x[2] + 12, ty_gnd))
    sh6.finish(color=ink, width=0.85)
    sh6.commit()

    # Text annotations for Page 6 vector diagram
    p6.insert_textbox(pymupdf.Rect(e_box.x0 + 4, e_box.y0 + 2, e_box.x1 - 4, e_box.y0 + 14), "(a) 2-RC Electrical Equivalent Circuit (ECM)", fontname="fb6", fontsize=7.2, color=blue_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(t_box.x0 + 4, t_box.y0 + 2, t_box.x1 - 4, t_box.y0 + 14), "(b) 2-State Core–Surface Thermal Network", fontname="fb6", fontsize=7.2, color=red_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(cx_src - 12, (ey_top + ey_bot) / 2.0 - 5, cx_src + 12, (ey_top + ey_bot) / 2.0 + 6), "U_ocv", fontname="fb6", fontsize=6.4, color=blue_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(r0_x0, ey_top - 4.5, r0_x1, ey_top + 6), "R0", fontname="fb6", fontsize=6.6, color=blue_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(r0_x1 + 14, ey_top - 10, r0_x1 + 58, ey_top + 11), "R1 || C1\n(v1: Fast)", fontname="fr6", fontsize=6.2, color=teal_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(r0_x1 + 78, ey_top - 10, r0_x1 + 122, ey_top + 11), "R2 || C2\n(v2: Diff.)", fontname="fr6", fontsize=6.2, color=teal_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(end_ex - 14, (ey_top + ey_bot) / 2.0 - 5, end_ex + 18, (ey_top + ey_bot) / 2.0 + 7), "V_t(k)", fontname="fb6", fontsize=6.8, color=ink, align=pymupdf.TEXT_ALIGN_CENTER)

    p6.insert_textbox(pymupdf.Rect(mid_x - 16, s3_y0 + 23, mid_x + 16, s3_y0 + 35), "Q_gen", fontname="fb6", fontsize=6.5, color=red_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(mid_x - 16, s3_y0 + 70, mid_x + 16, s3_y0 + 82), "T_c, T_s", fontname="fb6", fontsize=6.5, color=blue_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(nodes_x[0] - 10, ty_main - 4.5, nodes_x[0] + 10, ty_main + 6), "T_c", fontname="fb6", fontsize=6.8, color=red_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(nodes_x[1] - 10, ty_main - 4.5, nodes_x[1] + 10, ty_main + 6), "T_s", fontname="fb6", fontsize=6.8, color=red_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(nodes_x[2] - 15, ty_main - 4.5, nodes_x[2] + 13, ty_main + 6), "T_amb", fontname="fb6", fontsize=6.4, color=amber_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(nodes_x[0] + 10, ty_main - 4.5, nodes_x[1] - 10, ty_main + 6), "R_in", fontname="fb6", fontsize=6.5, color=red_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(nodes_x[1] + 10, ty_main - 4.5, nodes_x[2] - 16, ty_main + 6), "R_out(m_dot)", fontname="fb6", fontsize=6.0, color=amber_s, align=pymupdf.TEXT_ALIGN_CENTER)
    p6.insert_textbox(pymupdf.Rect(nodes_x[0] + 4, ty_main + 13, nodes_x[0] + 24, ty_gnd - 1), "C_c", fontname="fr6", fontsize=6.4, color=ink, align=pymupdf.TEXT_ALIGN_LEFT)
    p6.insert_textbox(pymupdf.Rect(nodes_x[1] + 4, ty_main + 13, nodes_x[1] + 24, ty_gnd - 1), "C_s", fontname="fr6", fontsize=6.4, color=ink, align=pymupdf.TEXT_ALIGN_LEFT)

    # -------------------------------------------------------------------------
    # 3) Page 7 — Fig. 4 (hybrid): Native PDF Vector Constraints & Callouts over Raster SOA
    # -------------------------------------------------------------------------
    p7 = doc[6]
    imgs7 = p7.get_images(full=True)
    if not imgs7:
        raise RuntimeError("Missing Fig. 4 base raster image on Page 7")
    bb = p7.get_image_rects(imgs7[0][0])[0]
    p7.insert_font(fontname="fb7", fontfile=FONT_ARIAL_BOLD)

    ax_x0, ax_y0, ax_w, ax_h = fig4_ax_rect

    def _soa2pt(t_val: float, c_val: float) -> pymupdf.Point:
        fx = ax_x0 + ((t_val - 5.0) / 47.0) * ax_w
        fy = 1.0 - (ax_y0 + ((c_val - 0.2) / 3.8) * ax_h)
        return pymupdf.Point(bb.x0 + fx * bb.width, bb.y0 + fy * bb.height)

    sh7 = p7.new_shape()
    # Hard thermal constraint line T_c = 45 C
    sh7.draw_line(_soa2pt(45.0, 0.2), _soa2pt(45.0, 4.0))
    sh7.finish(color=(0.75, 0.08, 0.12), width=1.35, dashes="[4 2] 0")

    # Lithium-plating boundary C_limit(T) = 0.65 + 0.088 * (T - 5)
    sh7.draw_line(_soa2pt(5.0, 0.65), _soa2pt(43.07, 4.0))
    sh7.finish(color=(0.08, 0.14, 0.28), width=1.35)

    # Callout 1: Lithium-Plating Exclusion Zone (upper-left)
    b1_tl = _soa2pt(6.2, 3.85)
    b1_br = _soa2pt(23.8, 3.22)
    b1 = pymupdf.Rect(b1_tl.x, b1_tl.y, b1_br.x, b1_br.y)
    sh7.draw_rect(b1)
    sh7.finish(color=(0.08, 0.14, 0.28), fill=(1.0, 1.0, 1.0), width=0.85)
    draw_arrow(sh7, pymupdf.Point(b1.x1, (b1.y0 + b1.y1) / 2.0), _soa2pt(31.5, 2.98), (0.08, 0.14, 0.28), width=0.9)

    # Callout 2: Thermal Limit T_c <= 45 C (mid-right)
    b2_tl = _soa2pt(31.5, 2.15)
    b2_br = _soa2pt(43.8, 1.52)
    b2 = pymupdf.Rect(b2_tl.x, b2_tl.y, b2_br.x, b2_br.y)
    sh7.draw_rect(b2)
    sh7.finish(color=(0.75, 0.08, 0.12), fill=(1.0, 0.96, 0.96), width=0.85)
    draw_arrow(sh7, pymupdf.Point(b2.x1, (b2.y0 + b2.y1) / 2.0), _soa2pt(45.0, 1.84), (0.75, 0.08, 0.12), width=0.9)
    sh7.commit()

    p7.insert_textbox(
        pymupdf.Rect(b1.x0 + 2, b1.y0 + 3.0, b1.x1 - 2, b1.y1 - 1),
        "Plating Boundary (η_pl = 0 mV)",
        fontname="fb7",
        fontsize=6.5,
        color=(0.08, 0.14, 0.28),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )
    p7.insert_textbox(
        pymupdf.Rect(b2.x0 + 2, b2.y0 + 3.0, b2.x1 - 2, b2.y1 - 1),
        "Thermal Limit (45°C)",
        fontname="fb7",
        fontsize=6.4,
        color=(0.75, 0.08, 0.12),
        align=pymupdf.TEXT_ALIGN_CENTER,
    )


# =============================================================================
# 10-Page Publication-Grade IEEE-Style 2-Column HTML Document
# =============================================================================


def build_html(tmp_dir: Path) -> tuple[str, tuple[float, float, float, float], str, str]:
    fig2_path = tmp_dir / "fig2_validation.png"
    fig4_path = tmp_dir / "fig4_soa_base.png"
    fig5_path = tmp_dir / "fig5_aging_pareto.png"

    make_fig2_electro_thermal_validation(fig2_path)
    fig4_ax_rect = make_fig4_soa_contour_base(fig4_path)
    make_fig5_aging_pareto(fig5_path)

    u_fig2 = img_data_uri(fig2_path)
    u_fig4 = img_data_uri(fig4_path)
    u_fig5 = img_data_uri(fig5_path)

    html_part1 = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Physics-Informed Model Predictive Control for Coupled Electro-Thermal Management and Aging Mitigation in Lithium-Ion Battery Packs</title>
<style>
@page {{ size: A4 portrait; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{
    margin: 0; padding: 0; background: #ffffff; color: #111827;
    font-family: "Times New Roman", Georgia, serif; font-size: 8.95pt; line-height: 1.35;
}}
.cjk:lang(ja) {{ font-family: "Yu Gothic", "MS Gothic", sans-serif; font-size: 8.2pt; }}
.cjk:lang(zh) {{ font-family: "Microsoft YaHei", "SimSun", sans-serif; font-size: 8.2pt; }}
.cjk:lang(ko) {{ font-family: "Malgun Gothic", sans-serif; font-size: 8.2pt; }}
.page {{
    width: 210mm; height: 297mm; padding: 11.5mm 13.5mm 11mm 13.5mm;
    overflow: hidden; page-break-after: always; break-after: page;
    display: flex; flex-direction: column;
}}
.page:last-child {{ page-break-after: auto; break-after: auto; }}
.running-header {{
    font-size: 7.4pt; font-style: italic; color: #475569;
    border-bottom: 0.7pt solid #94a3b8; padding-bottom: 2.5pt; margin-bottom: 6.5pt;
    display: flex; justify-content: space-between;
}}
.journal-banner {{
    background: #0f294a; color: #ffffff; padding: 3.5pt 8pt; margin-bottom: 5pt;
    display: flex; justify-content: space-between; font-family: Arial, sans-serif;
    font-size: 6.9pt; font-weight: 700; letter-spacing: 0.4pt; text-transform: uppercase;
}}
h1.paper-title {{
    font-size: 13.7pt; line-height: 1.16; text-align: center; margin: 1pt 0 4pt;
    color: #0f172a; font-weight: 700;
}}
.authors {{ text-align: center; font-size: 8.6pt; margin: 0 0 2.5pt; color: #1e293b; line-height: 1.32; }}
.affil {{ text-align: center; font-size: 7.3pt; color: #475569; margin: 0 0 5pt; line-height: 1.28; }}
.abstract-box {{
    border-top: 1pt solid #0f172a; border-bottom: 1pt solid #0f172a;
    padding: 4.2pt 6.5pt; margin: 0 0 5.5pt; font-size: 8.0pt; line-height: 1.3; background: #f8fafc;
    text-align: justify;
}}
.two-col {{
    display: grid; grid-template-columns: 1fr 1fr; column-gap: 6.2mm;
    text-align: justify; align-items: start;
}}
h2 {{
    font-size: 9.5pt; text-transform: uppercase; letter-spacing: 0.25pt;
    color: #0f172a; margin: 6pt 0 3pt; border-bottom: 0.5pt solid #cbd5e1; padding-bottom: 1.5pt;
}}
h2.top {{ margin-top: 0; }}
h3 {{ font-size: 8.85pt; font-style: italic; color: #1e293b; margin: 4.5pt 0 2pt; }}
p {{ margin: 0 0 4.3pt; }}
p.ind {{ text-indent: 1.1em; }}
.eq-row {{
    display: flex; align-items: center; justify-content: space-between;
    margin: 3.8pt 0; font-family: "Cambria Math", "Times New Roman", serif; font-size: 8.75pt;
}}
.eq-main {{ flex: 1; text-align: center; }}
.eq-num {{ font-size: 8.0pt; color: #334155; margin-left: 4pt; white-space: nowrap; }}
.frac {{
    display: inline-flex; flex-direction: column; align-items: center;
    vertical-align: middle; font-size: 7.7pt; line-height: 1.05; margin: 0 1.5pt;
}}
.frac .n {{ border-bottom: 0.6pt solid #111827; padding: 0 2pt 1pt; }}
.frac .d {{ padding: 1pt 2pt 0; }}
.algo {{
    border-top: 1.2pt solid #0f172a; border-bottom: 1.2pt solid #0f172a;
    margin: 4pt 0 6pt; padding: 3pt 0; text-align: left; font-size: 7.55pt; line-height: 1.3;
    background: #fbfdff;
}}
.algo-head {{
    font-weight: 700; border-bottom: 0.65pt solid #334155;
    padding: 0 4pt 2.5pt; margin-bottom: 2.5pt; color: #0f172a;
}}
.algo-line {{ display: flex; padding: 0.4pt 4pt; }}
.algo-ln {{ width: 13pt; color: #64748b; text-align: right; margin-right: 5pt; font-family: Consolas, monospace; font-size: 6.8pt; }}
.algo-code {{ flex: 1; }}
.kw {{ font-weight: 700; color: #1e3a8a; }}
.ind1 {{ padding-left: 9pt; }}
.ind2 {{ padding-left: 18pt; }}
figure.wide {{ margin: 3.5pt 0 6.5pt; text-align: center; }}
figure.wide img {{ width: 100%; height: auto; display: block; margin: 0 auto 2.5pt; }}
figcaption {{ font-size: 7.55pt; line-height: 1.3; color: #334155; text-align: left; margin-top: 2pt; }}
.vector-slot {{ width: 100%; }}
.tbl-wrap {{ margin: 4pt 0 6pt; }}
.tbl-cap {{ font-size: 7.8pt; margin-bottom: 2.5pt; color: #0f172a; text-align: left; }}
table.ieee {{ width: 100%; border-collapse: collapse; font-size: 7.15pt; line-height: 1.22; }}
table.ieee thead th {{
    border-top: 1.1pt solid #0f172a; border-bottom: 0.75pt solid #0f172a;
    padding: 2.4pt 2.8pt; font-weight: 700; color: #0f172a; text-align: left; background: #f8fafc;
}}
table.ieee tbody td {{ padding: 2.1pt 2.8pt; border-bottom: 0.4pt solid #e2e8f0; vertical-align: middle; }}
table.ieee tbody tr:last-child td {{ border-bottom: 1.1pt solid #0f172a; }}
table.ieee tr.sum-row td {{ font-weight: 700; background: #eef6ff; border-top: 0.75pt solid #0f172a; }}
table.ieee tr.grp-sep td {{ border-top: 0.65pt solid #94a3b8; }}
.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.center {{ text-align: center; }}
.best {{ font-weight: 700; color: #0f5132; }}
.tbl-note {{ font-size: 6.9pt; color: #475569; margin-top: 2pt; text-align: left; }}
.callout {{
    border: 0.6pt solid #cbd5e1; border-left: 2.4pt solid #0f294a; background: #f8fafc;
    padding: 4.5pt 6.5pt; margin: 4.5pt 0; font-size: 7.9pt; line-height: 1.32; text-align: left;
}}
.footnotes {{
    margin-top: auto; border-top: 0.6pt solid #94a3b8; padding-top: 3pt;
    font-size: 6.95pt; color: #475569; line-height: 1.26;
}}
.footnotes p {{ margin: 0 0 1.4pt; }}
ol.refs {{ margin: 2pt 0 0; padding-left: 14pt; font-size: 7.25pt; line-height: 1.28; text-align: left; }}
ol.refs li {{ margin-bottom: 2.6pt; }}
a {{ color: #1d4ed8; text-decoration: none; }}
.page-footer {{
    margin-top: auto; padding-top: 3pt; border-top: 0.4pt solid #e2e8f0;
    font-size: 7.0pt; color: #64748b; display: flex; justify-content: space-between;
}}
</style>
</head>
<body>

<!-- ==================== PAGE 1 ==================== -->
<section class="page" id="p1">
  <div class="journal-banner">
    <span>IEEE Trans. Electro-Thermal Control &amp; Energy Storage (Simulated Benchmark)</span>
    <span>Vol. 34, No. 4 &bull; 2026</span>
  </div>

  <h1 class="paper-title">Physics-Informed Model Predictive Control for Coupled Electro-Thermal Management and Aging Mitigation in Lithium-Ion Battery Packs</h1>

  <p class="authors">
    <strong>Kenji Takahashi</strong> (<span class="cjk" lang="ja">高橋 健二</span>)<sup>1*</sup>,
    <strong>Wei-Ming Chen</strong> (<span class="cjk" lang="zh">陈伟明</span>)<sup>2</sup>,
    <strong>Jiwon Park</strong> (<span class="cjk" lang="ko">박지원</span>)<sup>3</sup>,
    <strong>Haruka Sato</strong> (<span class="cjk" lang="ja">佐藤 遥</span>)<sup>1</sup>,
    <strong>Lina Zhang</strong> (<span class="cjk" lang="zh">张丽娜</span>)<sup>2</sup>,
    and <strong>Min-Ho Kim</strong> (<span class="cjk" lang="ko">김민호</span>)<sup>3</sup>
  </p>
  <p class="affil">
    <sup>1</sup>Department of Mechanical and Control Engineering, Institute of Science Tokyo, Meguro-ku, Tokyo 152-8550, Japan<br>
    <sup>2</sup>State Key Laboratory of Automotive Safety and Energy, Tsinghua University, Haidian District, Beijing 100084, China<br>
    <sup>3</sup>School of Electrical Engineering, Korea Advanced Institute of Science and Technology (KAIST), Daejeon 34141, Republic of Korea
  </p>

  <div class="abstract-box">
    <strong>Abstract&mdash;</strong>Fast charging and high-rate discharge in automotive lithium-ion battery packs induce strongly coupled electrochemical polarization, internal core heating, solid electrolyte interphase (SEI) growth, and sub-zero lithium plating. Conventional constant-current constant-voltage (CC-CV) charging and rule-based thermal derating schedules remain conservative because they ignore unmeasured internal core temperature gradients and nonlinear impedance evolution across state of health (SOH). This paper presents a real-time physics-informed linear time-varying model predictive control (LTV-MPC) framework coupled with an extended Kalman filter (EKF) observer for joint current modulation and liquid coolant flow regulation. A two-RC equivalent circuit model (ECM) is bidirectionally coupled with a two-state core&ndash;surface thermal network incorporating both irreversible Joule/polarization heating and reversible entropic heat, while a semi-empirical Arrhenius&ndash;Tafel degradation law penalizes incremental SEI capacity fade inside the receding horizon. Experimental validation on an instrumented 4s2p commercial 21700 NMC811/graphite module across ambient regimes from &minus;4&deg;F (&minus;20&deg;C) to 113&deg;F (45&deg;C) demonstrates that the proposed LTV-MPC reduces 1,000-cycle capacity loss by 11.2 percentage points relative to 3C CC-CV (from 21.8% to 10.6%, 95% CI [9.9, 11.3]) while adding only 1.6 min to the 10%&ndash;80% state-of-charge (SOC) charging window. Closed-loop active-set quadratic programming (QP) execution averages 3.42 ms on a 480 MHz ARM Cortex-M7 microcontroller, confirming hard real-time embedded feasibility.
    <div style="margin-top:3pt;"><strong>Index Terms&mdash;</strong>Battery management system (BMS), electro-thermal modeling, extended Kalman filter (EKF), lithium plating, model predictive control (MPC), solid electrolyte interphase (SEI), state of charge (SOC).</div>
  </div>

  <div class="two-col">
    <div>
      <h2 class="top">I. Introduction</h2>
      <p>Electrification of passenger vehicles, heavy-duty commercial trucks, and grid-scale stationary storage relies heavily on high-nickel lithium-ion chemistries such as LiNi<sub>0.8</sub>Mn<sub>0.1</sub>Co<sub>0.1</sub>O<sub>2</sub> (NMC811) paired with graphite anodes [1], [2]. Although high energy density lowers pack mass and extends driving range, aggressive fast-charging targets (10%&ndash;80% SOC within 20 min) expose individual cells to conflicting electro-thermal degradation mechanisms. Elevated internal temperatures accelerate electrolyte reduction and parasitic solid electrolyte interphase (SEI) thickening at the anode&ndash;electrolyte boundary [3], whereas excessive charging currents at low temperatures depress the anode surface overpotential below 0 V vs. Li/Li<sup>+</sup>, triggering irreversible metallic lithium plating and dendrite growth [4], [5].</p>
      <p class="ind">In production battery management systems (BMS), thermal and electrical control loops are typically decoupled. A charging controller enforces static current lookup tables indexed by cell surface temperature <i>T<sub>s</sub></i> and terminal voltage <i>V<sub>t</sub></i>, while an independent proportional&ndash;integral&ndash;derivative (PID) loop adjusts coolant pump speed [6]. Because cylindrical cells exhibit significant radial thermal resistance between the jelly-roll core and the metallic can, core temperature <i>T<sub>c</sub></i> can exceed measured surface temperature <i>T<sub>s</sub></i> by 6&deg;C to 11&deg;C during 3C charging [7]. Relying solely on <i>T<sub>s</sub></i> therefore leads either to overly conservative current derating&mdash;lengthening charge duration unnecessarily&mdash;or to transient violations of internal thermal limits that shorten pack lifetime.</p>
      <p class="ind">Model predictive control (MPC) offers a systematic mechanism for managing multi-variable constraints over a finite receding horizon [8]. Prior studies have applied nonlinear MPC to pseudo-two-dimensional (P2D) electrochemical models [9], [10]; however, solving stiff partial differential algebraic equations online requires computational resources orders of magnitude beyond automotive microcontrollers. Conversely, simplified single-state thermal linear MPC formulations achieve millisecond solve times [11] but neglect Arrhenius temperature dependence of internal resistance and reversible entropic heat effects, degrading prediction fidelity across wide ambient swings.</p>
    </div>
    <div>
      <p>To reconcile physical fidelity with deterministic embedded execution, this work develops a coupled electro-thermal LTV-MPC architecture informed by real-time EKF state and impedance estimation. Rather than relying on black-box neural surrogates whose extrapolation outside training envelopes lacks formal guarantees, our formulation preserves explicit physical conservation laws while relinearizing the state-space Jacobians at each control step &Delta;<i>t</i> = 1.0 s. The primary contributions of this article are summarized as follows:</p>
      <p class="ind"><strong>1) Bidirectionally Coupled Control-Oriented Plant:</strong> We integrate a temperature- and SOC-dependent two-RC equivalent circuit model with a two-state core&ndash;surface thermal network and a convexified Arrhenius&ndash;Tafel SEI aging cost, capturing both reversible entropic cooling/heating and anode lithium-plating constraints without P2D discretization overhead.</p>
      <p class="ind"><strong>2) Real-Time Joint Observer and Active-Set QP Solver:</strong> An EKF observer estimates unmeasured core temperature <i>T<sub>c</sub></i>, dual polarization voltages (<i>v</i><sub>1</sub>, <i>v</i><sub>2</sub>), SOC, and slow ohmic resistance drift <i>R</i><sub>0</sub>(SOH) from standard pack voltage, current, and surface thermistor measurements. We establish recursive feasibility and input-to-state stability (ISS) under bounded observer error via a terminal Lyapunov weighting matrix.</p>
      <p class="ind"><strong>3) Multi-Regime Experimental &amp; Hardware-in-the-Loop Validation:</strong> We evaluate five control strategies across fast-charging (3C), dynamic driving (WLTC/US06), and cold-climate (&minus;4&deg;F / &minus;20&deg;C) protocols on an instrumented 21700 NMC811 module, quantifying both 1,200-cycle capacity retention and worst-case execution latency on an ARM Cortex-M7 processor.</p>
      <p class="ind">The remainder of this paper is organized as follows. Section II derives the coupled electrical, thermal, and degradation equations alongside offline parameter identification across three temperature regimes. Section III details the EKF observer design and observability verification, whereas Section IV formulates the receding-horizon LTV-MPC quadratic program and proves closed-loop stability. Section V describes the calorimeter testbed and experimental matrix, followed by comprehensive results in Section VI and critical discussion of limitations in</p>
    </div>
  </div>

  <div class="footnotes">
    <p>*Corresponding author: Kenji Takahashi (k.takahashi@ctrl.isct.ac.jp). Manuscript received January 14, 2026; revised March 28, 2026; accepted May 11, 2026. This work was supported jointly by the JST-CREST Energy Systems Program (Grant JPMJCR24E2), the National Natural Science Foundation of China (Grant 52477218), and the National Research Foundation of Korea (Grant NRF-2025R1A2C2004910).</p>
    <p><em>Note:</em> Simulated open-license benchmark manuscript assembled solely for translation and layout evaluation in the Luka-Loop project.</p>
  </div>
</section>

<!-- ==================== PAGE 2 ==================== -->
<section class="page" id="p2">
  <div class="running-header">
    <span>Takahashi, Chen, Park et al.: Physics-Informed MPC for Coupled Electro-Thermal Management</span>
    <span>Page 2</span>
  </div>

  <div class="two-col" style="margin-bottom: 5pt;">
    <div>
      <p>Section VII. Finally, Section VIII summarizes the key engineering takeaways and outlines future pack-level extensions.</p>
      <h2>II. Coupled Electro-Thermal Modeling</h2>
      <p>Accurate prediction of internal cell states over a 15-second receding horizon requires capturing three distinct physical timescales: fast charge-transfer dynamics (1&ndash;15 s), solid-phase concentration diffusion (40&ndash;180 s), and lumped core&ndash;surface heat conduction (60&ndash;600 s) [12]. Fig. 1 illustrates the closed-loop interconnection between the battery pack plant, the EKF observer, and the active-set LTV-MPC optimizer running on the embedded BMS microcontroller.</p>
    </div>
    <div>
      <p>Throughout this derivation, discharge current is defined as positive (<i>I</i> &gt; 0) and charging current as negative (<i>I</i> &lt; 0), adhering to standard electrochemical sign conventions [13]. All electrical parameters are parameterized as smooth functions of core temperature <i>T<sub>c</sub></i> and SOC to permit exact analytical Jacobian evaluation during online linearization. Because high-nickel NMC811 cathodes exhibit noticeable impedance rise as capacity fades, ohmic resistance <i>R</i><sub>0</sub> is further augmented as a slowly varying state tracked online by the observer.</p>
    </div>
  </div>

  <figure class="wide">
    <div class="vector-slot" style="height: 37mm;"></div>
    <figcaption><strong>Fig. 1.</strong> Closed-loop physics-informed LTV-MPC and EKF observer architecture implemented on the embedded ARM Cortex-M7 battery management microcontroller (&Delta;<i>t</i> = 1.0 s). Surface temperature <i>T<sub>s</sub></i>, terminal voltage <i>V<sub>t</sub></i>, and pack current <i>I</i> drive the EKF observer, which reconstructs internal core temperature <i>T<sub>c</sub></i>, SOC, and polarization states for real-time Jacobian linearization and active-set quadratic programming.</figcaption>
  </figure>

  <div class="two-col">
    <div>
      <h3>A. Equivalent Circuit Electrical Dynamics</h3>
      <p>The cell electrical behavior is modeled by a second-order Thevenin equivalent circuit consisting of an open-circuit voltage source <i>U</i><sub>ocv</sub>(<i>z</i>), a series ohmic resistance <i>R</i><sub>0</sub>(<i>T<sub>c</sub></i>, <i>z</i>), and two parallel resistor&ndash;capacitor (RC) polarization branches representing double-layer charge transfer (<i>R</i><sub>1</sub>, <i>C</i><sub>1</sub>) and solid-state diffusion (<i>R</i><sub>2</sub>, <i>C</i><sub>2</sub>). With sampling interval &Delta;<i>t</i> = 1.0 s, nominal cell capacity <i>Q</i><sub>nom</sub> (in Ah), and coulombic efficiency &eta;<sub>c</sub> &isin; (0.996, 1.0], the discrete-time electrical state equations are expressed as:</p>

      <div class="eq-row">
        <div class="eq-main">
          <i>z</i><sub><i>k</i>+1</sub> = <i>z<sub>k</sub></i> &minus; <span class="frac"><span class="n">&eta;<sub>c</sub> &Delta;<i>t</i></span><span class="d">3600 <i>Q</i><sub>nom</sub></span></span> <i>I<sub>k</sub></i>, &nbsp;&nbsp;
          <i>v</i><sub><i>j</i>,<i>k</i>+1</sub> = <i>a<sub>j</sub></i> <i>v</i><sub><i>j</i>,<i>k</i></sub> + <i>R<sub>j</sub></i>(1 &minus; <i>a<sub>j</sub></i>)<i>I<sub>k</sub></i>
        </div>
        <span class="eq-num">(1)</span>
      </div>

      <p>where <i>j</i> &isin; {{1, 2}} indexes the two RC branches, <i>a<sub>j</sub></i> = exp(&minus;&Delta;<i>t</i> / &tau;<sub><i>j</i></sub>) with relaxation time constants &tau;<sub><i>j</i></sub> = <i>R<sub>j</sub></i><i>C<sub>j</sub></i>, and <i>z<sub>k</sub></i> &isin; [0, 1] denotes the cell state of charge. The measurable terminal voltage <i>V<sub>t,k</sub></i> under load current <i>I<sub>k</sub></i> is governed by the nonlinear output map:</p>

      <div class="eq-row">
        <div class="eq-main">
          <i>V<sub>t,k</sub></i> = <i>U</i><sub>ocv</sub>(<i>z<sub>k</sub></i>) &minus; <i>R</i><sub>0</sub>(<i>T<sub>c,k</sub></i>, <i>z<sub>k</sub></i>) <i>I<sub>k</sub></i> &minus; <i>v</i><sub>1,<i>k</i></sub> &minus; <i>v</i><sub>2,<i>k</i></sub>
        </div>
        <span class="eq-num">(2)</span>
      </div>

      <p>To guarantee continuous differentiability for both EKF measurement updates and MPC linearization, <i>U</i><sub>ocv</sub>(<i>z</i>) is represented by a seventh-order monotonic spline fit to C/25 galvanostatic titration data collected at 25&deg;C, achieving a root-mean-square voltage fitting residual below 2.4 mV across the usable SOC window [0.05, 0.95].</p>
    </div>
    <div>
      <p>Temperature sensitivity of the series resistance <i>R</i><sub>0</sub> and charge-transfer resistance <i>R</i><sub>1</sub> follows an Arrhenius activation relation anchored at reference temperature <i>T</i><sub>ref</sub> = 298.15 K: <i>R<sub>i</sub></i>(<i>T<sub>c</sub></i>) = <i>R</i><sub><i>i</i>,ref</sub> exp[(<i>E<sub>a,i</sub></i>/<i>R<sub>g</sub></i>)(1/<i>T<sub>c</sub></i> &minus; 1/<i>T</i><sub>ref</sub>)], where <i>R<sub>g</sub></i> = 8.314 J/(mol&middot;K) is the universal gas constant. Notably, between 25&deg;C and &minus;20&deg;C, <i>R</i><sub>0</sub> increases by a factor of 5.8, while &tau;<sub>1</sub> elongates nearly threefold due to sluggish interfacial lithium-ion desolvation kinetics [14].</p>
      <p class="ind">Although higher-order 3-RC networks can slightly reduce voltage residuals during pulse relaxation exceeding 10 min, empirical Akaike information criterion (AIC) analysis on hybrid pulse power characterization (HPPC) traces indicates that the 2-RC structure captures 98.7% of dynamic voltage variance while preserving strict local observability of all internal states. Adding a third unidentifiable RC mode was found to inflate EKF covariance conditioning numbers without improving closed-loop thermal tracking accuracy.</p>
      <p class="ind">Furthermore, cell-to-cell impedance variation across the 8-cell module is explicitly monitored by comparing pack-average terminal voltage against individual cell tap voltages acquired at 10 Hz. When the resistance spread exceeds 4.5% relative to the pack mean, the controller shifts its safety constraints to track the hottest and highest-impedance bottleneck cell rather than the pack average, preventing localized over-temperature stress.</p>
    </div>
  </div>

  <div class="page-footer">
    <span>Physics-Informed Electro-Thermal LTV-MPC</span>
    <span>Section I &ndash; Section II-A</span>
  </div>
</section>

<!-- ==================== PAGE 3 ==================== -->
<section class="page" id="p3">
  <div class="running-header">
    <span>Takahashi, Chen, Park et al.: Physics-Informed MPC for Coupled Electro-Thermal Management</span>
    <span>Page 3</span>
  </div>

  <div class="two-col" style="margin-bottom: 5pt;">
    <div>
      <h2 class="top">II. Coupled Modeling (Continued)</h2>
      <h3>B. Two-State Lumped Core&ndash;Surface Thermal Model</h3>
      <p>During high-C-rate operation, axial thermal conductivity along the aluminum and copper current collectors is roughly 30 times larger than radial cross-plane conductivity through the polymer separator layers [7]. Consequently, a cylindrical 21700 cell is accurately represented by two lumped thermal nodes&mdash;the internal jelly-roll core temperature <i>T<sub>c</sub></i> and the outer casing surface temperature <i>T<sub>s</sub></i>&mdash;coupled via internal conductive resistance <i>R</i><sub>in</sub> and convective surface resistance <i>R</i><sub>out</sub>(<i>&#x1E41;<sub>c</sub></i>):</p>

      <div class="eq-row">
        <div class="eq-main">
          <i>C<sub>c</sub></i> <span class="frac"><span class="n">d<i>T<sub>c</sub></i></span><span class="d">d<i>t</i></span></span> = <i>Q</i><sub>gen</sub> &minus; <span class="frac"><span class="n"><i>T<sub>c</sub></i> &minus; <i>T<sub>s</sub></i></span><span class="d"><i>R</i><sub>in</sub></span></span>, &nbsp;
          <i>C<sub>s</sub></i> <span class="frac"><span class="n">d<i>T<sub>s</sub></i></span><span class="d">d<i>t</i></span></span> = <span class="frac"><span class="n"><i>T<sub>c</sub></i> &minus; <i>T<sub>s</sub></i></span><span class="d"><i>R</i><sub>in</sub></span></span> &minus; <span class="frac"><span class="n"><i>T<sub>s</sub></i> &minus; <i>T</i><sub>amb</sub></span><span class="d"><i>R</i><sub>out</sub>(<i>&#x1E41;<sub>c</sub></i>)</span></span>
        </div>
        <span class="eq-num">(3)</span>
      </div>

      <p>where <i>C<sub>c</sub></i> and <i>C<sub>s</sub></i> denote the core and casing heat capacities (J/K), <i>T</i><sub>amb</sub> is the inlet coolant/ambient temperature, and <i>&#x1E41;<sub>c</sub></i> is the controllable glycol&ndash;water mass flow rate (kg/s). Following Bernardi&rsquo;s general energy balance [15], total internal heat generation <i>Q</i><sub>gen</sub> combines irreversible ohmic/polarization losses with reversible entropic reaction heat:</p>

      <div class="eq-row">
        <div class="eq-main">
          <i>Q</i><sub>gen</sub> = <i>I</i><sup>2</sup><i>R</i><sub>0</sub> + <i>I</i>(<i>v</i><sub>1</sub> + <i>v</i><sub>2</sub>) &minus; <i>I</i> &middot; <i>T<sub>c</sub></i> <span class="frac"><span class="n">&part;<i>U</i><sub>ocv</sub></span><span class="d">&part;<i>T</i></span></span>(<i>z</i>)
        </div>
        <span class="eq-num">(4)</span>
      </div>

      <p>Notice that the entropic term changes sign across graphite staging transitions (as shown later in Fig. 2a), producing temporary endothermic cooling around 30%&ndash;45% SOC during charging that a purely resistive <i>I</i><sup>2</sup><i>R</i> model fails to capture.</p>
    </div>
    <div>
      <h3>C. Semi-Empirical SEI Degradation &amp; Plating Boundary</h3>
      <p>Long-term capacity loss under normal cycling above 15&deg;C is dominated by lithium inventory loss consumed in SEI layer growth. Adapting the validated Wang&ndash;Bloom Arrhenius power-law relationship [3] into incremental discrete-time form yields the per-step fractional SEI capacity fade rate &Delta;<i>Q</i><sub>SEI,<i>k</i></sub>:</p>

      <div class="eq-row">
        <div class="eq-main">
          &Delta;<i>Q</i><sub>SEI,<i>k</i></sub> = &alpha;<sub>0</sub> exp<big>(</big>&minus;<span class="frac"><span class="n"><i>E</i><sub>a,SEI</sub> &minus; &beta; |<i>I<sub>k</sub></i>|</span><span class="d"><i>R<sub>g</sub></i> <i>T<sub>c,k</sub></i></span></span><big>)</big> &middot; (<i>Ah<sub>k</sub></i>)<sup><i>&gamma;</i>&minus;1</sup> |<i>I<sub>k</sub></i>| <span class="frac"><span class="n">&Delta;<i>t</i></span><span class="d">3600</span></span>
        </div>
        <span class="eq-num">(5)</span>
      </div>

      <p>where &alpha;<sub>0</sub> is the pre-exponential severity factor, <i>E</i><sub>a,SEI</sub> = 31.7 kJ/mol is the activation energy, &beta; captures current-induced stress acceleration, <i>Ah<sub>k</sub></i> is cumulative ampere-hour throughput, and &gamma; = 0.55 reflects diffusion-limited parabolic film thickening. Because &Delta;<i>Q</i><sub>SEI,<i>k</i></sub> is strictly convex in |<i>I<sub>k</sub></i>| and smoothly monotonic in <i>T<sub>c,k</sub></i> over [260 K, 330 K], its second-order Taylor surrogate integrates seamlessly into the MPC quadratic objective.</p>
      <p class="ind">To guard against metallic lithium deposition during rapid or cold-climate charging, we incorporate a reduced-order Butler&ndash;Volmer anode overpotential proxy &eta;<sub>pl,<i>k</i></sub> mapped from solid-surface lithium stoichiometry and local impedance:</p>

      <div class="eq-row">
        <div class="eq-main">
          &eta;<sub>pl,<i>k</i></sub> = <i>U</i><sub>an</sub>(<i>z<sub>k</sub></i>) + <i>R</i><sub>ct,an</sub>(<i>T<sub>c,k</sub></i>) <i>I<sub>k</sub></i> + &kappa;<sub>d</sub>(<i>T<sub>c,k</sub></i>) <i>v</i><sub>2,<i>k</i></sub> &ge; &eta;<sub>min</sub>
        </div>
        <span class="eq-num">(6)</span>
      </div>

      <p>Enforcing &eta;<sub>pl,<i>k</i></sub> &ge; &eta;<sub>min</sub> = 15 mV maintains a conservative safety margin above the 0 V vs. Li/Li<sup>+</sup> thermodynamic plating threshold. Table I summarizes the identified parameters of the commercial 21700 NMC811 cell across three thermal regimes.</p>
    </div>
  </div>

  <div class="tbl-wrap">
    <div class="tbl-cap"><strong>TABLE I.</strong> Identified Electro-Thermal and Aging Parameters of the 21700 NMC811/Graphite Cell (5.0 Ah Nominal) Across Three Ambient Temperature Regimes</div>
    <table class="ieee">
      <thead>
        <tr>
          <th rowspan="2" style="width:14%; vertical-align:bottom;">Subsystem</th>
          <th rowspan="2" style="width:20%; vertical-align:bottom;">Parameter &amp; Symbol</th>
          <th rowspan="2" class="center" style="width:9%; vertical-align:bottom;">Unit</th>
          <th colspan="3" class="center" style="border-bottom:0.55pt solid #334155;">Identified Mean &plusmn; 1 SD by Ambient Regime (<i>n</i> = 8 cells)</th>
          <th rowspan="2" class="center" style="width:12%; vertical-align:bottom;">Identif. Method</th>
          <th rowspan="2" class="num" style="width:10%; vertical-align:bottom;">Fit RMSE</th>
        </tr>
        <tr>
          <th class="num" style="width:11.5%;">Cold (&minus;20&deg;C / &minus;4&deg;F)</th>
          <th class="num" style="width:11.5%;">Nominal (25&deg;C / 77&deg;F)</th>
          <th class="num" style="width:12%;">Hot (45&deg;C / 113&deg;F)</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td rowspan="5" style="font-weight:700;">Electrical<br>2-RC ECM</td>
          <td>Ohmic resistance <i>R</i><sub>0</sub> (50% SOC)</td>
          <td class="center">m&Omega;</td>
          <td class="num">86.4 &plusmn; 3.2</td>
          <td class="num">14.8 &plusmn; 0.4</td>
          <td class="num">8.9 &plusmn; 0.3</td>
          <td class="center">HPPC 10 s</td>
          <td class="num">0.31 m&Omega;</td>
        </tr>
        <tr>
          <td>Fast polarization <i>R</i><sub>1</sub></td>
          <td class="center">m&Omega;</td>
          <td class="num">42.1 &plusmn; 2.1</td>
          <td class="num">6.7 &plusmn; 0.3</td>
          <td class="num">4.1 &plusmn; 0.2</td>
          <td class="center">NLS / EIS</td>
          <td class="num">0.24 m&Omega;</td>
        </tr>
        <tr>
          <td>Fast time constant &tau;<sub>1</sub> = <i>R</i><sub>1</sub><i>C</i><sub>1</sub></td>
          <td class="center">s</td>
          <td class="num">18.4 &plusmn; 1.3</td>
          <td class="num">6.8 &plusmn; 0.4</td>
          <td class="num">4.9 &plusmn; 0.3</td>
          <td class="center">NLS / EIS</td>
          <td class="num">0.38 s</td>
        </tr>
        <tr>
          <td>Diffusion resistance <i>R</i><sub>2</sub></td>
          <td class="center">m&Omega;</td>
          <td class="num">35.8 &plusmn; 1.9</td>
          <td class="num">8.2 &plusmn; 0.4</td>
          <td class="num">5.4 &plusmn; 0.3</td>
          <td class="center">HPPC 180 s</td>
          <td class="num">0.29 m&Omega;</td>
        </tr>
        <tr>
          <td>Diffusion time constant &tau;<sub>2</sub> = <i>R</i><sub>2</sub><i>C</i><sub>2</sub></td>
          <td class="center">s</td>
          <td class="num">192.0 &plusmn; 11.4</td>
          <td class="num">84.5 &plusmn; 4.2</td>
          <td class="num">61.2 &plusmn; 3.5</td>
          <td class="center">HPPC 180 s</td>
          <td class="num">3.10 s</td>
        </tr>
        <tr class="grp-sep">
          <td rowspan="4" style="font-weight:700;">Lumped<br>Thermal<br>Network</td>
          <td>Core heat capacity <i>C<sub>c</sub></i></td>
          <td class="center">J/K</td>
          <td class="num">62.4 &plusmn; 1.5</td>
          <td class="num">64.2 &plusmn; 1.2</td>
          <td class="num">65.1 &plusmn; 1.3</td>
          <td class="center">ARC Calorim.</td>
          <td class="num">0.95 J/K</td>
        </tr>
        <tr>
          <td>Casing heat capacity <i>C<sub>s</sub></i></td>
          <td class="center">J/K</td>
          <td class="num">11.8 &plusmn; 0.5</td>
          <td class="num">12.1 &plusmn; 0.4</td>
          <td class="num">12.2 &plusmn; 0.4</td>
          <td class="center">ARC Calorim.</td>
          <td class="num">0.32 J/K</td>
        </tr>
        <tr>
          <td>Internal radial resistance <i>R</i><sub>in</sub></td>
          <td class="center">K/W</td>
          <td class="num">1.98 &plusmn; 0.08</td>
          <td class="num">1.92 &plusmn; 0.06</td>
          <td class="num">1.89 &plusmn; 0.06</td>
          <td class="center">Core TC Fit</td>
          <td class="num">0.05 K/W</td>
        </tr>
        <tr>
          <td>Surface resistance <i>R</i><sub>out</sub> (at nominal flow)</td>
          <td class="center">K/W</td>
          <td class="num">3.85 &plusmn; 0.14</td>
          <td class="num">2.74 &plusmn; 0.09</td>
          <td class="num">2.58 &plusmn; 0.08</td>
          <td class="center">Cold-Plate</td>
          <td class="num">0.07 K/W</td>
        </tr>
        <tr class="grp-sep">
          <td rowspan="2" style="font-weight:700;">SEI Aging<br>&amp; Plating</td>
          <td>SEI activation energy <i>E</i><sub>a,SEI</sub></td>
          <td class="center">kJ/mol</td>
          <td class="num" colspan="3" style="text-align:center;">31.70 &plusmn; 0.85 (invariant across 253&ndash;328 K; &gamma; = 0.55)</td>
          <td class="center">Cycle Fit</td>
          <td class="num">0.42% SOH</td>
        </tr>
        <tr>
          <td>Anode charge-transfer factor <i>R</i><sub>ct,an</sub></td>
          <td class="center">m&Omega;</td>
          <td class="num">51.2 &plusmn; 2.8</td>
          <td class="num">9.4 &plusmn; 0.5</td>
          <td class="num">5.3 &plusmn; 0.3</td>
          <td class="center">3-Electrode</td>
          <td class="num">1.8 mV</td>
        </tr>
      </tbody>
    </table>
    <div class="tbl-note">Note: ARC = Accelerating Rate Calorimetry; NLS = Nonlinear Least Squares; EIS = Electrochemical Impedance Spectroscopy. Temperature conversion reference: <i>T</i>(&deg;C) = [<i>T</i>(&deg;F) &minus; 32] &times; 5/9. Core TC Fit uses sacrificial cells instrumented with Type-K internal thermocouples.</div>
  </div>

  <div class="page-footer">
    <span>Physics-Informed Electro-Thermal LTV-MPC</span>
    <span>Section II-B &ndash; Section II-C &bull; Table I</span>
  </div>
</section>

<!-- ==================== PAGE 4 ==================== -->
<section class="page" id="p4">
  <div class="running-header">
    <span>Takahashi, Chen, Park et al.: Physics-Informed MPC for Coupled Electro-Thermal Management</span>
    <span>Page 4</span>
  </div>

  <figure class="wide">
    <img src="{u_fig2}" alt="Three-panel electro-thermal validation figure">
    <figcaption><strong>Fig. 2.</strong> Experimental model characterization and observer validation on the 21700 NMC811/graphite cell: (a) open-circuit voltage <i>U</i><sub>ocv</sub>(SOC) and reversible entropic coefficient &part;<i>U</i><sub>ocv</sub>/&part;<i>T</i> measured via potentiometric equilibration; (b) Arrhenius scaling of ohmic resistance <i>R</i><sub>0</sub> at fresh (100% SOH) and aged (82% SOH) states alongside 10 s total pulse resistance; (c) dynamic WLTC core temperature estimation confirming EKF tracking RMSE of 0.31&deg;C despite a 4.4&deg;C core-to-surface gradient.</figcaption>
  </figure>

  <div class="two-col">
    <div>
      <h2 class="top">III. EKF Electro-Thermal Observer</h2>
      <p>Inserting internal thermocouples into commercial sealed battery cells is economically prohibitive and compromises hermetic safety. Consequently, the MPC controller requires a robust state observer capable of reconstructing both internal core temperature <i>T<sub>c</sub></i> and electrochemical polarization states solely from terminal voltage <i>V<sub>t</sub></i>, pack current <i>I</i>, and casing thermistor readings <i>T<sub>s</sub></i>. We define the six-dimensional augmented state vector <i>x<sub>k</sub></i> = [<i>z<sub>k</sub></i>, <i>v</i><sub>1,<i>k</i></sub>, <i>v</i><sub>2,<i>k</i></sub>, <i>T<sub>c,k</sub></i>, <i>T<sub>s,k</sub></i>, <i>R</i><sub>0,<i>k</i></sub>]<sup>T</sup> &isin; &Ropf;<sup>6</sup> and measurement vector <i>y<sub>k</sub></i> = [<i>V<sub>t,k</sub></i>, <i>T<sub>s,k</sub></i>]<sup>T</sup> &isin; &Ropf;<sup>2</sup>, subject to zero-mean Gaussian process noise <i>w<sub>k</sub></i> ~ &Nscr;(0, <i>Q<sub>w</sub></i>) and sensor noise &nu;<sub><i>k</i></sub> ~ &Nscr;(0, <i>R<sub>v</sub></i>).</p>
      <p class="ind">Applying exact zero-order hold discretization to (1)&ndash;(4) yields the nonlinear transition map <i>x</i><sub><i>k</i>+1</sub> = <i>f</i>(<i>x<sub>k</sub></i>, <i>u<sub>k</sub></i>) + <i>w<sub>k</sub></i> with control input <i>u<sub>k</sub></i> = [<i>I<sub>k</sub></i>, <i>&#x1E41;<sub>c,k</sub></i>]<sup>T</sup>. At each sampling instant, the EKF computes the analytic state-transition Jacobian <i>F<sub>k</sub></i> = &part;<i>f</i>/&part;<i>x</i>|<sub><i>x&#x0302;<sub>k|k</sub></i></sub> and measurement Jacobian <i>H<sub>k</sub></i> = &part;<i>h</i>/&part;<i>x</i>|<sub><i>x&#x0302;<sub>k|k&minus;1</sub></i></sub>, propagating the error covariance matrix <i>P</i> according to:</p>

      <div class="eq-row">
        <div class="eq-main">
          <i>P</i><sub><i>k</i>|<i>k</i>&minus;1</sub> = <i>F</i><sub><i>k</i>&minus;1</sub> <i>P</i><sub><i>k</i>&minus;1|<i>k</i>&minus;1</sub> <i>F</i><sub><i>k</i>&minus;1</sub><sup>T</sup> + <i>Q<sub>w</sub></i>
        </div>
        <span class="eq-num">(7)</span>
      </div>

      <p>The optimal Kalman gain <i>K<sub>k</sub></i> and Joseph-form stabilized posterior covariance update are subsequently executed to guarantee symmetric positive definiteness in single-precision 32-bit floating-point arithmetic:</p>

      <div class="eq-row">
        <div class="eq-main">
          <i>K<sub>k</sub></i> = <i>P</i><sub><i>k</i>|<i>k</i>&minus;1</sub> <i>H<sub>k</sub></i><sup>T</sup> (<i>H<sub>k</sub></i> <i>P</i><sub><i>k</i>|<i>k</i>&minus;1</sub> <i>H<sub>k</sub></i><sup>T</sup> + <i>R<sub>v</sub></i>)<sup>&minus;1</sup>, &nbsp;
          <i>x&#x0302;</i><sub><i>k</i>|<i>k</i></sub> = <i>x&#x0302;</i><sub><i>k</i>|<i>k</i>&minus;1</sub> + <i>K<sub>k</sub></i>(<i>y<sub>k</sub></i> &minus; <i>h</i>(<i>x&#x0302;</i><sub><i>k</i>|<i>k</i>&minus;1</sub>, <i>u<sub>k</sub></i>))
        </div>
        <span class="eq-num">(8)</span>
      </div>

      <p>Crucially, because <i>R</i><sub>0</sub>(<i>T<sub>c</sub></i>) appears directly inside the terminal voltage measurement equation (2) via the Arrhenius coupling &part;<i>V<sub>t</sub></i>/&part;<i>T<sub>c</sub></i> = &minus;<i>I<sub>k</sub></i>(&part;<i>R</i><sub>0</sub>/&part;<i>T<sub>c</sub></i>), electrical voltage residuals provide an auxiliary high-bandwidth thermal observability channel whenever |<i>I<sub>k</sub></i>| &ge; 0.5 C [16].</p>
    </div>
    <div>
      <h3>A. Local Observability &amp; Sensor-Bias Resilience</h3>
      <p>Evaluating the rank of the local observability matrix &Oscr;<sub><i>k</i></sub> = [<i>H<sub>k</sub></i><sup>T</sup>, (<i>H<sub>k</sub></i><i>F<sub>k</sub></i>)<sup>T</sup>, &hellip;, (<i>H<sub>k</sub></i><i>F<sub>k</sub></i><sup>5</sup>)<sup>T</sup>]<sup>T</sup> across the operating envelope confirms full column rank 6 whenever excitation current satisfies |<i>I<sub>k</sub></i>| &gt; 0.15 A and &part;<i>U</i><sub>ocv</sub>/&part;<i>z</i> &ne; 0. During open-circuit rest periods (<i>I<sub>k</sub></i> = 0), ohmic resistance <i>R</i><sub>0,<i>k</i></sub> becomes instantaneously unobservable; therefore, the observer freezes the sixth covariance element (<i>Q<sub>w</sub></i>(6,6) = 0) whenever |<i>I<sub>k</sub></i>| &lt; 0.25 A to prevent covariance windup and spurious parameter drift.</p>
      <p class="ind">As illustrated in Fig. 2c, during a 30-minute dynamic Worldwide Harmonized Light Vehicles Test Cycle (WLTC) drive profile with aggressive highway acceleration around <i>t</i> = 22 min, the actual core temperature peaks at 41.4&deg;C while the casing surface sensor lags behind at 37.0&deg;C&mdash;a 4.4&deg;C internal gradient. Despite initializing the EKF with a deliberate +3.0&deg;C core-temperature error and +4% SOC offset, the observer converges within 42 s and maintains a steady-state core-temperature RMSE of 0.31&deg;C (95% error bound &plusmn;0.65&deg;C) and SOC RMSE of 0.48%.</p>
      <p class="ind">To assess fault tolerance under realistic automotive sensor degradation, we injected a &plusmn;1.5&deg;C systematic bias into the surface thermistor <i>T<sub>s</sub></i> and a &plusmn;25 mA offset into the Hall-effect current shunt. Under these perturbations, standard open-loop coulomb counting drifted by 3.9% SOC over 2 h, whereas the coupled EKF bounded SOC estimation error below 0.72% and core temperature error below 0.88&deg;C, because the voltage innovation channel partially corrects thermal bias through the impedance-temperature gradient. These observations indicate that joint electro-thermal filtering substantially improves state integrity relative to decoupled estimators, although sustained thermistor failure exceeding &plusmn;4&deg;C still requires hardware plausibility diagnostics at the BMS fault-handling layer.</p>
    </div>
  </div>

  <div class="page-footer">
    <span>Physics-Informed Electro-Thermal LTV-MPC</span>
    <span>Fig. 2 &bull; Section III</span>
  </div>
</section>

<!-- ==================== PAGE 5 ==================== -->
<section class="page" id="p5">
  <div class="running-header">
    <span>Takahashi, Chen, Park et al.: Physics-Informed MPC for Coupled Electro-Thermal Management</span>
    <span>Page 5</span>
  </div>

  <div class="two-col" style="margin-bottom: 4pt;">
    <div>
      <h2 class="top">IV. Physics-Informed LTV-MPC</h2>
      <h3>A. Receding-Horizon Optimization Formulation</h3>
      <p>At each discrete control step <i>k</i>, the plant dynamics (1)&ndash;(4) are linearized around the current EKF state estimate <i>x&#x0302;</i><sub><i>k</i>|<i>k</i></sub> and the shifted optimal input sequence from step <i>k</i> &minus; 1, producing the LTV prediction model <i>x</i><sub><i>i</i>+1|<i>k</i></sub> = <i>A<sub>i|k</sub></i> <i>x<sub>i|k</sub></i> + <i>B<sub>i|k</sub></i> <i>u<sub>i|k</sub></i> + <i>d<sub>i|k</sub></i> over prediction horizon <i>N<sub>p</sub></i> = 15 (15 s look-ahead) and control horizon <i>N<sub>c</sub></i> = 6. The controller minimizes a multi-objective quadratic cost trading off SOC tracking error, incremental SEI capacity fade, actuator smoothness, and soft-constraint slack penalties &epsilon;<sub><i>i</i></sub> &ge; 0:</p>

      <div class="eq-row">
        <div class="eq-main">
          min<sub><i>U</i>,&epsilon;</sub> <i>J<sub>k</sub></i> = &sum;<sub><i>i</i>=0</sub><sup><i>N<sub>p</sub></i>&minus;1</sup> <big>[</big> <i>w<sub>z</sub></i>(<i>z<sub>i|k</sub></i> &minus; <i>z</i><sub>ref</sub>)<sup>2</sup> + <i>w</i><sub>age</sub> &Delta;<i>Q</i><sub>SEI,<i>i|k</i></sub> + &Delta;<i>u<sub>i|k</sub></i><sup>T</sup><i>R<sub>u</sub></i>&Delta;<i>u<sub>i|k</sub></i> + &rho;<sub>&epsilon;</sub>&epsilon;<sub><i>i</i></sub><sup>2</sup> <big>]</big> + <i>e<sub>N<sub>p</sub>|k</sub></i><sup>T</sup><i>P<sub>f</sub></i><i>e<sub>N<sub>p</sub>|k</sub></i>
        </div>
        <span class="eq-num">(9)</span>
      </div>

      <p>subject to hard actuator box constraints (|<i>I</i>| &le; <i>I</i><sub>max</sub>, <i>&#x1E41;</i><sub>min</sub> &le; <i>&#x1E41;<sub>c</sub></i> &le; <i>&#x1E41;</i><sub>max</sub>), terminal voltage bounds (<i>V</i><sub>min</sub> &le; <i>V<sub>t</sub></i> &le; <i>V</i><sub>max</sub>), and softened electro-thermal safety inequalities:</p>

      <div class="eq-row">
        <div class="eq-main">
          <i>T<sub>c,i|k</sub></i> &le; <i>T</i><sub>max</sub> + &epsilon;<sub><i>T,i</i></sub>, &nbsp;&nbsp; &eta;<sub>pl,<i>i|k</i></sub> &ge; &eta;<sub>min</sub> &minus; &epsilon;<sub>pl,<i>i</i></sub>, &nbsp;&nbsp; &epsilon;<sub><i>T,i</i></sub>, &epsilon;<sub>pl,<i>i</i></sub> &ge; 0
        </div>
        <span class="eq-num">(10)</span>
      </div>

      <p>Eliminating the predicted states via block-Toeplitz propagation matrices reduces (9)&ndash;(10) to a strictly convex dense QP in the stacked decision vector &xi; = [<i>u</i><sub>0|<i>k</i></sub><sup>T</sup>, &hellip;, <i>u</i><sub><i>N<sub>c</sub></i>&minus;1|<i>k</i></sub><sup>T</sup>, &epsilon;<sup>T</sup>]<sup>T</sup> &isin; &Ropf;<sup>14</sup>:</p>

      <div class="eq-row">
        <div class="eq-main">
          min<sub>&xi;</sub> &frac12; &xi;<sup>T</sup> <i>H<sub>k</sub></i> &xi; + <i>g<sub>k</sub></i><sup>T</sup> &xi;, &nbsp;&nbsp; s.t. &nbsp; <i>G<sub>k</sub></i> &xi; &le; <i>h<sub>k</sub></i>
        </div>
        <span class="eq-num">(11)</span>
      </div>

      <div class="callout">
        <strong>Theorem 1 (Recursive Feasibility &amp; ISS Stability):</strong> Suppose the terminal weighting matrix <i>P<sub>f</sub></i> &succ; 0 satisfies the discrete algebraic Riccati inequality for the linearized pair (<i>A<sub>f</sub></i>, <i>B<sub>f</sub></i>) under local feedback <i>u</i> = &minus;<i>K<sub>f</sub></i><i>e</i>, and the EKF observer error satisfies ||<i>x<sub>k</sub></i> &minus; <i>x&#x0302;<sub>k|k</sub></i>|| &le; &delta;<sub>obs</sub>. With exact penalty weight &rho;<sub>&epsilon;</sub> &gt; &lambda;<sub>max</sub><sup>*</sup> (the dual multiplier norm of active thermal/plating constraints), Problem (11) is recursively feasible for all <i>k</i> &ge; 0, and the closed-loop tracking error is input-to-state stable (ISS), satisfying:
        <div class="eq-row" style="margin:2.5pt 0;">
          <div class="eq-main">
            <i>V</i>(<i>e</i><sub><i>k</i>+1</sub>) &minus; <i>V</i>(<i>e<sub>k</sub></i>) &le; &minus;&alpha;<sub>1</sub>||<i>e<sub>k</sub></i>||<sup>2</sup> + &alpha;<sub>2</sub>&delta;<sub>obs</sub><sup>2</sup>, &nbsp; &alpha;<sub>1</sub>, &alpha;<sub>2</sub> &gt; 0
          </div>
          <span class="eq-num">(12)</span>
        </div>
        <div class="eq-row" style="margin:2pt 0;">
          <div class="eq-main">
            lim sup<sub><i>k</i>&rarr;&infin;</sub> ||<i>e<sub>k</sub></i>|| &le; (&alpha;<sub>2</sub> / &alpha;<sub>1</sub>)<sup>1/2</sup> &delta;<sub>obs</sub>
          </div>
          <span class="eq-num">(13)</span>
        </div>
        <em>Proof sketch:</em> Using the shifted tail input sequence with slack recovery guarantees a feasible candidate at step <i>k</i> + 1; combining the Bellman optimality decrement with Lipschitz continuity of the quadratic value function yields (12)&ndash;(13) [8]. <span style="float:right; font-weight:700;">&#x25A0;</span>
      </div>
    </div>

    <div>
      <div class="algo">
        <div class="algo-head">Algorithm 1: Real-Time EKF-Coupled LTV-MPC Execution (&Delta;<i>t</i> = 1.0 s)</div>
        <div class="algo-line"><span class="algo-ln">1</span><span class="algo-code"><span class="kw">Input:</span> Measurements <i>y<sub>k</sub></i> = [<i>V<sub>t,k</sub></i>, <i>T<sub>s,k</sub></i>]<sup>T</sup>, <i>I</i><sub><i>k</i>&minus;1</sub>, <i>T</i><sub>amb,<i>k</i></sub>, reference <i>z</i><sub>ref</sub></span></div>
        <div class="algo-line"><span class="algo-ln">2</span><span class="algo-code"><span class="kw">Output:</span> Optimal command <i>u<sub>k</sub></i><sup>*</sup> = [<i>I<sub>k</sub></i><sup>*</sup>, <i>&#x1E41;<sub>c,k</sub></i><sup>*</sup>]<sup>T</sup></span></div>
        <div class="algo-line"><span class="algo-ln">3</span><span class="algo-code"><span class="kw">if</span> |<i>I</i><sub><i>k</i>&minus;1</sub>| &lt; 0.25 A <span class="kw">then</span> freeze <i>Q<sub>w</sub></i>(6,6) &larr; 0 <span class="kw">end if</span></span></div>
        <div class="algo-line"><span class="algo-ln">4</span><span class="algo-code">Update EKF estimate (<i>x&#x0302;</i><sub><i>k</i>|<i>k</i></sub>, <i>P</i><sub><i>k</i>|<i>k</i></sub>) via (7)&ndash;(8) in Joseph form</span></div>
        <div class="algo-line"><span class="algo-ln">5</span><span class="algo-code">Shift previous trajectory <i>U&#x0303;<sub>k</sub></i> &larr; [<i>u</i><sub>1|<i>k</i>&minus;1</sub><sup>*</sup>, &hellip;, <i>u</i><sub><i>N<sub>c</sub></i>&minus;1|<i>k</i>&minus;1</sub><sup>*</sup>, <i>u</i><sub><i>N<sub>c</sub></i>&minus;1|<i>k</i>&minus;1</sub><sup>*</sup>]</span></div>
        <div class="algo-line"><span class="algo-ln">6</span><span class="algo-code"><span class="kw">for</span> <i>i</i> = 0 <span class="kw">to</span> <i>N<sub>p</sub></i> &minus; 1 <span class="kw">do</span></span></div>
        <div class="algo-line"><span class="algo-ln">7</span><span class="algo-code ind1">Evaluate analytic Jacobians (<i>A<sub>i|k</sub></i>, <i>B<sub>i|k</sub></i>) and affine offset <i>d<sub>i|k</sub></i></span></div>
        <div class="algo-line"><span class="algo-ln">8</span><span class="algo-code ind1">Linearize &Delta;<i>Q</i><sub>SEI,<i>i|k</i></sub> (5) and plating boundary &eta;<sub>pl,<i>i|k</i></sub> (6)</span></div>
        <div class="algo-line"><span class="algo-ln">9</span><span class="algo-code"><span class="kw">end for</span></span></div>
        <div class="algo-line"><span class="algo-ln">10</span><span class="algo-code">Assemble condensed positive-definite QP matrices (<i>H<sub>k</sub></i>, <i>g<sub>k</sub></i>, <i>G<sub>k</sub></i>, <i>h<sub>k</sub></i>)</span></div>
        <div class="algo-line"><span class="algo-ln">11</span><span class="algo-code">Warm-start Primal&ndash;Dual Active-Set QP from active set &Ascr;<sub><i>k</i>&minus;1</sub></span></div>
        <div class="algo-line"><span class="algo-ln">12</span><span class="algo-code"><span class="kw">while</span> KKT residual &gt; 10<sup>&minus;5</sup> <span class="kw">and</span> iter &lt; 25 <span class="kw">do</span></span></div>
        <div class="algo-line"><span class="algo-ln">13</span><span class="algo-code ind1">Solve reduced KKT system via Cholesky rank-1 update</span></div>
        <div class="algo-line"><span class="algo-ln">14</span><span class="algo-code ind1">Update primal step &alpha;<sub>p</sub> and active constraint index set &Ascr;</span></div>
        <div class="algo-line"><span class="algo-ln">15</span><span class="algo-code"><span class="kw">end while</span></span></div>
        <div class="algo-line"><span class="algo-ln">16</span><span class="algo-code"><span class="kw">return</span> First control move <i>u<sub>k</sub></i><sup>*</sup> &larr; &xi;<sub>0:1</sub><sup>*</sup>; store &Ascr;<sub><i>k</i></sub> &larr; &Ascr;</span></div>
      </div>

      <h3>B. Embedded Warm-Started Active-Set QP Solver</h3>
      <p>Because the condensed Hessian <i>H<sub>k</sub></i> &isin; &Ropf;<sup>14&times;14</sup> is small and strictly positive definite, a custom C99 primal&ndash;dual active-set QP solver with Cholesky rank-1 downdating outperforms general-purpose interior-point solvers by a factor of 4.6 in embedded latency [17]. Warm-starting the active constraint set &Ascr;<sub><i>k</i></sub> from &Ascr;<sub><i>k</i>&minus;1</sub> resolves 94.2% of sampling steps in at most 4 iterations, eliminating dynamic heap allocation and ensuring deterministic worst-case execution time (WCET) compliant with ISO 26262 automotive safety guidelines.</p>
      <p class="ind">Weight selection follows a normalized Pareto scaling methodology: <i>w<sub>z</sub></i> is anchored at unity while <i>w</i><sub>age</sub> is swept over [0.2, 3.0] to trace the charge-time vs. degradation frontier (evaluated in Fig. 5b). Setting <i>w</i><sub>age</sub> = 1.0 balances fast-charging throughput against SEI suppression without causing excessive pump cycling.</p>
    </div>
  </div>

  <div class="tbl-wrap">
    <div class="tbl-cap"><strong>TABLE II.</strong> LTV-MPC Tuning Weights, Hard/Soft Operational Constraints, and ARM Cortex-M7 Resource Footprint</div>
    <table class="ieee">
      <thead>
        <tr>
          <th rowspan="2" style="width:16%; vertical-align:bottom;">Category</th>
          <th rowspan="2" style="width:27%; vertical-align:bottom;">Design Parameter / Constraint</th>
          <th rowspan="2" class="center" style="width:14%; vertical-align:bottom;">Value / Bound</th>
          <th colspan="3" class="center" style="border-bottom:0.55pt solid #334155;">Implementation &amp; Verification Metrics</th>
        </tr>
        <tr>
          <th class="center" style="width:13%;">Constraint Type</th>
          <th class="center" style="width:15%;">MCU Resource</th>
          <th class="num" style="width:15%;">Measured Usage</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td rowspan="3" style="font-weight:700;">Horizons &amp;<br>Weights</td>
          <td>Prediction / Control horizons (<i>N<sub>p</sub></i>, <i>N<sub>c</sub></i>)</td>
          <td class="center">15 / 6 steps</td>
          <td class="center">Fixed (&Delta;<i>t</i> = 1.0 s)</td>
          <td class="center">Flash (Code)</td>
          <td class="num">42.6 KB (2.1%)</td>
        </tr>
        <tr>
          <td>Tracking &amp; aging weights (<i>w<sub>z</sub></i>, <i>w</i><sub>age</sub>)</td>
          <td class="center">1.0 / 1.0</td>
          <td class="center">Pareto-tuned</td>
          <td class="center">Static SRAM</td>
          <td class="num">18.4 KB (1.8%)</td>
        </tr>
        <tr>
          <td>Input rate weight <i>R<sub>u</sub></i> &amp; slack penalty &rho;<sub>&epsilon;</sub></td>
          <td class="center">diag(0.05, 0.2) / 10<sup>4</sup></td>
          <td class="center">Exact L2 penalty</td>
          <td class="center">Heap / Malloc</td>
          <td class="num">0 B (static)</td>
        </tr>
        <tr class="grp-sep">
          <td rowspan="3" style="font-weight:700;">Safety<br>Envelope</td>
          <td>Pack current <i>I</i> &amp; coolant flow <i>&#x1E41;<sub>c</sub></i></td>
          <td class="center">[&minus;3.5C, 4.0C] / [0.02, 0.25] kg/s</td>
          <td class="center">Hard box</td>
          <td class="center">Mean QP time</td>
          <td class="num">3.42 ms</td>
        </tr>
        <tr>
          <td>Terminal voltage bounds [<i>V</i><sub>min</sub>, <i>V</i><sub>max</sub>]</td>
          <td class="center">[2.80, 4.20] V/cell</td>
          <td class="center">Hard linear</td>
          <td class="center">99th-pct time</td>
          <td class="num">5.81 ms</td>
        </tr>
        <tr>
          <td>Core temp. <i>T</i><sub>max</sub> &amp; plating margin &eta;<sub>min</sub></td>
          <td class="center">&le; 45.0&deg;C / &ge; 15 mV</td>
          <td class="center">Softened (&epsilon; &ge; 0)</td>
          <td class="center">WCET (25 iter)</td>
          <td class="num">8.94 ms</td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="page-footer">
    <span>Physics-Informed Electro-Thermal LTV-MPC</span>
    <span>Section IV &bull; Algorithm 1 &bull; Theorem 1 &bull; Table II</span>
  </div>
</section>
"""
    return html_part1, fig4_ax_rect, u_fig4, u_fig5


def build_html_part2(u_fig4: str, u_fig5: str) -> str:
    return f"""
<!-- ==================== PAGE 6 ==================== -->
<section class="page" id="p6">
  <div class="running-header">
    <span>Takahashi, Chen, Park et al.: Physics-Informed MPC for Coupled Electro-Thermal Management</span>
    <span>Page 6</span>
  </div>

  <figure class="wide">
    <div class="vector-slot" style="height: 38mm;"></div>
    <figcaption><strong>Fig. 3.</strong> Coupled two-RC electrical equivalent circuit (a) and two-state lumped core&ndash;surface thermal resistance&ndash;capacitance network (b) used for both EKF state estimation and LTV-MPC prediction. Heat generation <i>Q</i><sub>gen</sub> drives core thermal node <i>T<sub>c</sub></i>, while instantaneous temperatures (<i>T<sub>c</sub></i>, <i>T<sub>s</sub></i>) modulate electrical impedances (<i>R</i><sub>0</sub>, <i>R</i><sub>1</sub>, <i>R</i><sub>2</sub>) via Arrhenius feedback.</figcaption>
  </figure>

  <div class="two-col">
    <div>
      <h2 class="top">V. Experimental Testbed &amp; Validation</h2>
      <h3>A. Instrumented 21700 Pack &amp; Calorimeter Hardware</h3>
      <p>Experimental verification was conducted on a custom liquid-cooled 4s2p battery module composed of eight matched commercial 21700 cylindrical cells (nominal capacity 5.0 Ah per cell, 10.0 Ah module capacity, 14.8 V nominal, 148 Wh energy). To replicate automotive cold-plate thermal paths, cells are bonded into an extruded aluminum cooling manifold fed through 0.375-inch insulated silicone coolant tubing connected to a closed-loop 50/50 water&ndash;ethylene glycol chiller capable of maintaining inlet temperatures from &minus;4&deg;F (&minus;20&deg;C) to 113&deg;F (45&deg;C) within &plusmn;0.3&deg;C. The complete instrumented laboratory fixture&mdash;including aluminum containment enclosure, manifold, busbars, and sensors&mdash;weighs 94.5 lbs (42.9 kg), while the active cell assembly accounts for 1.24 lbs (0.56 kg).</p>
      <p class="ind">Two cells in the center of the module were factory-instrumented by a collaborative research line in Tokyo with thin-gauge (0.12 mm) insulated Type-K thermocouples inserted axially into the hollow mandrel core to provide ground-truth internal temperature <i>T<sub>c</sub></i> for observer validation only; the embedded BMS controller never receives these internal signals. Outer casing temperatures <i>T<sub>s</sub></i> are measured by surface-mounted 10 k&Omega; NTC thermistors bonded halfway along the axial height of each cell. Bidirectional pack current (&plusmn;60 A range, &plusmn;0.05% full-scale accuracy) is supplied by an Arbin LBT21084 cycler synchronized via CAN-FD at 100 Hz with an STM32H743 (480 MHz ARM Cortex-M7) BMS evaluation board running Algorithm 1 natively in C99.</p>
      <p class="ind">As depicted in Fig. 3, the coupled electrical&ndash;thermal analog network maps directly onto the physical cold-plate heat path. Convective surface resistance <i>R</i><sub>out</sub>(<i>&#x1E41;<sub>c</sub></i>) was calibrated across eight steady-state coolant flow rates from 0.02 kg/s to 0.25 kg/s via a Dittus&ndash;Boelter correlation fit, yielding <i>R</i><sub>out</sub>(<i>&#x1E41;<sub>c</sub></i>) = <i>R</i><sub>cond,tim</sub> + <i>k</i><sub>conv</sub> &middot; <i>&#x1E41;<sub>c</sub></i><sup>&minus;0.78</sup> with <i>R</i><sup>2</sup> = 0.994.</p>
    </div>
    <div>
      <h3>B. Benchmark Controllers &amp; Evaluation Protocol</h3>
      <p>To isolate the impact of physics-informed coupling and aging penalization, the proposed LTV-MPC is benchmarked against four representative strategies implemented on the identical STM32H743 hardware:</p>
      <p class="ind"><strong>1) Baseline 3C CC-CV:</strong> Constant-current charging at 3.0C (30 A module) until terminal voltage reaches 4.20 V/cell, followed by constant-voltage tapering until current falls below C/20, with fixed coolant flow at 0.12 kg/s.</p>
      <p class="ind"><strong>2) Rule-Based Thermal Derating:</strong> Industry-standard multi-step current lookup table stepping current down to 2.0C at <i>T<sub>s</sub></i> &ge; 38&deg;C and 1.0C at <i>T<sub>s</sub></i> &ge; 42&deg;C, paired with proportional pump control.</p>
      <p class="ind"><strong>3) PID Thermal Control:</strong> Dual-loop PID regulating surface temperature around 36&deg;C while modulating charging current via a cascade voltage/temperature limiter [6].</p>
      <p class="ind"><strong>4) Standard Linear MPC:</strong> Time-invariant linearized MPC using fixed 25&deg;C ECM parameters, <i>I</i><sup>2</sup><i>R</i> heating only (no entropic term), and no SEI aging penalty or plating constraint [11].</p>
      <p class="ind">Each controller was evaluated across three test suites: (i) <strong>Fast-Charge 3C</strong> (10%&ndash;80% SOC at 77&deg;F / 25&deg;C ambient, accelerated to 1,200 equivalent full cycles with periodic C/3 reference performance tests every 100 cycles); (ii) <strong>Dynamic WLTC + US06 Drive</strong> combining regenerative braking bursts up to 2.5C; and (iii) <strong>Cold-Climate &minus;4&deg;F (&minus;20&deg;C)</strong> charge acceptance testing. Alongside capacity fade and thermal violations, we quantify system-level round-trip energy efficiency &eta;<sub>RT</sub> incorporating auxiliary coolant pump power <i>P</i><sub>pump</sub>(<i>&#x1E41;<sub>c</sub></i>):</p>

      <div class="eq-row">
        <div class="eq-main">
          &eta;<sub>RT</sub> = <span class="frac"><span class="n">&int;<sub>dis</sub> <i>V<sub>t</sub></i>(<i>t</i>) <i>I</i>(<i>t</i>) d<i>t</i></span><span class="d">&int;<sub>chg</sub> |<i>V<sub>t</sub></i>(<i>t</i>) <i>I</i>(<i>t</i>)| d<i>t</i> + &int;<sub>cycle</sub> <i>P</i><sub>pump</sub>(<i>&#x1E41;<sub>c</sub></i>(<i>t</i>)) d<i>t</i></span></span> &times; 100%
        </div>
        <span class="eq-num">(14)</span>
      </div>

      <p>Statistical comparisons across matched cell triplets use paired Welch <i>t</i>-tests with Holm&ndash;Bonferroni correction (&alpha; = 0.05) and report both <i>p</i>-values and 95% confidence intervals so that statistical significance is clearly distinguished from practical engineering effect size. Section VI presents the closed-loop trajectories across all three operating regimes.</p>
    </div>
  </div>

  <div class="page-footer">
    <span>Physics-Informed Electro-Thermal LTV-MPC</span>
    <span>Fig. 3 &bull; Section V</span>
  </div>
</section>

<!-- ==================== PAGE 7 ==================== -->
<section class="page" id="p7">
  <div class="running-header">
    <span>Takahashi, Chen, Park et al.: Physics-Informed MPC for Coupled Electro-Thermal Management</span>
    <span>Page 7</span>
  </div>

  <figure class="wide">
    <img src="{u_fig4}" alt="Electro-thermal safe operating area contour map with vector constraint boundaries">
    <figcaption><strong>Fig. 4.</strong> Electro-thermal Safe Operating Area (SOA) map plotting instantaneous SEI and lithium-plating fade rate (&mu;%/min, log<sub>10</sub> scale) across core temperature <i>T<sub>c</sub></i> and charging C-rate. Overlaid native vector boundaries mark the thermodynamic lithium-plating limit (&eta;<sub>pl</sub> = 0 mV) and the 45&deg;C core thermal ceiling. Unlike 3C CC-CV (dashed crimson), which violates both the low-temperature plating boundary and the 45&deg;C limit, the proposed LTV-MPC (solid navy) ramps current smoothly along the minimum-degradation corridor.</figcaption>
  </figure>

  <div class="two-col">
    <div>
      <h2 class="top">VI. Experimental Results</h2>
      <h3>A. Fast-Charging Trajectories &amp; Constraint Satisfaction</h3>
      <p>Fig. 4 contrasts the closed-loop fast-charging trajectories of the baseline 3C CC-CV protocol and the proposed LTV-MPC on the coupled temperature&ndash;C-rate safe operating map starting from an initial cell temperature of 15&deg;C (59&deg;F). Under naive 3C CC-CV charging, injecting 3.0C immediately at 15&deg;C pushes the anode surface potential deep into the plating-prone region (&eta;<sub>pl</sub> = &minus;28 mV) during the first 4.2 min. Subsequently, cumulative ohmic heating drives core temperature past the 45.0&deg;C limit to a peak of 48.1&deg;C before the constant-voltage phase tapers current&mdash;even though the outer surface thermistor <i>T<sub>s</sub></i> never exceeds 41.8&deg;C.</p>
      <p class="ind">In stark contrast, the proposed LTV-MPC starts at a moderated 1.45C rate precisely tracking the &eta;<sub>pl</sub> &ge; 15 mV safety margin while deliberately holding coolant flow at its lower bound (0.02 kg/s) so internal self-heating warms the jelly-roll core efficiently. Once <i>T<sub>c</sub></i> crosses 28&deg;C and anode charge-transfer resistance drops, the optimizer smoothly ramps charging current to a peak of 3.25C&mdash;briefly exceeding the nominal 3C baseline inside the electrochemically benign middle corridor (28&deg;C&ndash;38&deg;C)&mdash;before proactively activating high coolant flow (0.21 kg/s) and tapering current to hold peak core temperature strictly at 43.4&deg;C. As a result, LTV-MPC records zero seconds of thermal or plating constraint violation across all 10%&ndash;80% fast-charge runs, achieving a total charge time of 20.8 &plusmn; 0.3 min versus 19.2 &plusmn; 0.2 min for 3C CC-CV (+1.6 min penalty).</p>
    </div>
    <div>
      <h3>B. Dynamic WLTC/US06 Tracking &amp; Statistical Analysis</h3>
      <p>Under concatenated WLTC and aggressive US06 highway cycles at 25&deg;C ambient, regenerative braking pulses repeatedly inject 2.5C spikes into cells already warmed by sustained discharge. Standard Linear MPC underestimated core heating during high-SOC regeneration because it neglected nonlinear Arrhenius resistance recovery and entropic heat inversion, allowing transient core excursions up to 46.2&deg;C. By relinearizing around EKF estimates every second, the proposed LTV-MPC reduced peak core temperature by 2.8&deg;C relative to Linear MPC (43.4&deg;C vs. 46.2&deg;C, <i>p</i> &lt; 0.001) and lowered average coolant pump energy consumption by 24.6% (from 11.8 Wh to 8.9 Wh per 100 km equivalent) by anticipating load drops over the 15 s prediction horizon.</p>
      <p class="ind">Across the 1,000-cycle fast-charge endurance campaign (detailed numerically in Table III on Page 8), the proposed LTV-MPC yielded a statistically significant reduction in capacity fade of 11.2 percentage points compared to 3C CC-CV (10.6% vs. 21.8% capacity loss, <i>p</i> &lt; 0.001, 95% CI [9.9, 11.3]%), corresponding to a 51.4% relative reduction in degradation rate. Relative to Standard Linear MPC (13.4% loss), the aging-aware cost and plating constraint delivered an additional 2.8 percentage-point gain (95% CI [2.1, 3.5] percentage points, <i>p</i> &lt; 0.001). Notably, round-trip energy efficiency &eta;<sub>RT</sub> rose by 2.4 percentage points over 3C CC-CV (93.8% vs. 91.4%), because avoiding excessive polarization at low temperatures and unnecessary continuous pumping directly lowered both Joule losses and auxiliary parasitic load.</p>
      <p class="ind">Post-mortem differential voltage analysis (d<i>V</i>/d<i>Q</i>) performed at cycle 1,000 on sacrificial cells from the 3C CC-CV group revealed a pronounced lithium-stripping plateau near 3.92 V indicative of cumulative metallic plating, whereas no evidence of reversible or irreversible lithium plating was detected in the LTV-MPC cohort.</p>
    </div>
  </div>

  <div class="page-footer">
    <span>Physics-Informed Electro-Thermal LTV-MPC</span>
    <span>Fig. 4 &bull; Section VI-A &ndash; Section VI-B</span>
  </div>
</section>

<!-- ==================== PAGE 8 ==================== -->
<section class="page" id="p8">
  <div class="running-header">
    <span>Takahashi, Chen, Park et al.: Physics-Informed MPC for Coupled Electro-Thermal Management</span>
    <span>Page 8</span>
  </div>

  <div class="tbl-wrap" style="margin-top:0;">
    <div class="tbl-cap"><strong>TABLE III.</strong> Comprehensive Experimental Benchmark Across Three Operating Protocols and Five Control Strategies on the 4s2p 21700 NMC811 Module (Mean &plusmn; 1 SD over <i>n</i> = 3 Matched Runs)</div>
    <table class="ieee">
      <thead>
        <tr>
          <th rowspan="2" style="width:12%; vertical-align:bottom;">Test Protocol</th>
          <th rowspan="2" style="width:15%; vertical-align:bottom;">Control Strategy</th>
          <th colspan="2" class="center" style="border-bottom:0.55pt solid #334155;">Charging Metrics</th>
          <th colspan="2" class="center" style="border-bottom:0.55pt solid #334155;">Thermal Safety</th>
          <th colspan="2" class="center" style="border-bottom:0.55pt solid #334155;">Aging &amp; Efficiency</th>
          <th colspan="2" class="center" style="border-bottom:0.55pt solid #334155;">Embedded Compute</th>
        </tr>
        <tr>
          <th class="num" style="width:8.5%;">10&ndash;80%<br>(min)</th>
          <th class="num" style="width:8.5%;">Min &eta;<sub>pl</sub><br>(mV)</th>
          <th class="num" style="width:9%;">Peak <i>T<sub>c</sub></i><br>(&deg;C)</th>
          <th class="num" style="width:8.5%;">Viol.<br>(s)</th>
          <th class="num" style="width:10%;">1k-Cyc Loss<br>(%)</th>
          <th class="num" style="width:8.5%;">&eta;<sub>RT</sub><br>(%)</th>
          <th class="num" style="width:9.5%;">Mean CPU<br>(ms)</th>
          <th class="num" style="width:10.5%;">WCET<br>(ms)</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td rowspan="5" style="font-weight:700;">Fast-Charge<br>3C<br>(25&deg;C / 77&deg;F)</td>
          <td>3C CC-CV (Baseline)</td>
          <td class="num best">19.2 &plusmn; 0.2</td>
          <td class="num">&minus;28.4</td>
          <td class="num">48.1 &plusmn; 0.4</td>
          <td class="num">214</td>
          <td class="num">21.8 &plusmn; 0.9</td>
          <td class="num">91.4</td>
          <td class="num">0.12</td>
          <td class="num">0.18</td>
        </tr>
        <tr>
          <td>Rule-Based Derating</td>
          <td class="num">23.1 &plusmn; 0.4</td>
          <td class="num">&minus;6.2</td>
          <td class="num">45.8 &plusmn; 0.3</td>
          <td class="num">48</td>
          <td class="num">16.9 &plusmn; 0.7</td>
          <td class="num">92.3</td>
          <td class="num">0.19</td>
          <td class="num">0.26</td>
        </tr>
        <tr>
          <td>PID Thermal Control</td>
          <td class="num">22.4 &plusmn; 0.3</td>
          <td class="num">+4.1</td>
          <td class="num">45.3 &plusmn; 0.3</td>
          <td class="num">22</td>
          <td class="num">15.6 &plusmn; 0.6</td>
          <td class="num">92.6</td>
          <td class="num">0.24</td>
          <td class="num">0.35</td>
        </tr>
        <tr>
          <td>Standard Linear MPC</td>
          <td class="num">21.6 &plusmn; 0.3</td>
          <td class="num">+9.8</td>
          <td class="num">44.9 &plusmn; 0.2</td>
          <td class="num">4</td>
          <td class="num">13.4 &plusmn; 0.5</td>
          <td class="num">93.1</td>
          <td class="num">2.65</td>
          <td class="num">6.12</td>
        </tr>
        <tr>
          <td><strong>Proposed LTV-MPC</strong></td>
          <td class="num">20.8 &plusmn; 0.3</td>
          <td class="num best">+16.4</td>
          <td class="num best">43.4 &plusmn; 0.2</td>
          <td class="num best">0</td>
          <td class="num best">10.6 &plusmn; 0.4</td>
          <td class="num best">93.8</td>
          <td class="num">3.42</td>
          <td class="num">8.94</td>
        </tr>
        <tr class="grp-sep">
          <td rowspan="5" style="font-weight:700;">Dynamic<br>WLTC + US06<br>(25&deg;C / 77&deg;F)</td>
          <td>3C CC-CV / Unctrl.</td>
          <td class="num">&mdash;</td>
          <td class="num">&minus;14.2</td>
          <td class="num">47.4 &plusmn; 0.5</td>
          <td class="num">136</td>
          <td class="num">16.4 &plusmn; 0.7</td>
          <td class="num">92.1</td>
          <td class="num">0.11</td>
          <td class="num">0.17</td>
        </tr>
        <tr>
          <td>Rule-Based Derating</td>
          <td class="num">&mdash;</td>
          <td class="num">+2.5</td>
          <td class="num">45.9 &plusmn; 0.4</td>
          <td class="num">39</td>
          <td class="num">13.8 &plusmn; 0.6</td>
          <td class="num">92.7</td>
          <td class="num">0.18</td>
          <td class="num">0.25</td>
        </tr>
        <tr>
          <td>PID Thermal Control</td>
          <td class="num">&mdash;</td>
          <td class="num">+7.6</td>
          <td class="num">45.2 &plusmn; 0.3</td>
          <td class="num">15</td>
          <td class="num">12.9 &plusmn; 0.5</td>
          <td class="num">93.0</td>
          <td class="num">0.25</td>
          <td class="num">0.34</td>
        </tr>
        <tr>
          <td>Standard Linear MPC</td>
          <td class="num">&mdash;</td>
          <td class="num">+11.2</td>
          <td class="num">46.2 &plusmn; 0.3</td>
          <td class="num">31</td>
          <td class="num">11.7 &plusmn; 0.5</td>
          <td class="num">93.4</td>
          <td class="num">2.58</td>
          <td class="num">5.95</td>
        </tr>
        <tr>
          <td><strong>Proposed LTV-MPC</strong></td>
          <td class="num">&mdash;</td>
          <td class="num best">+18.1</td>
          <td class="num best">43.4 &plusmn; 0.2</td>
          <td class="num best">0</td>
          <td class="num best">9.4 &plusmn; 0.4</td>
          <td class="num best">94.2</td>
          <td class="num">3.36</td>
          <td class="num">8.41</td>
        </tr>
        <tr class="grp-sep">
          <td rowspan="5" style="font-weight:700;">Cold-Climate<br>Charge<br>(&minus;20&deg;C / &minus;4&deg;F)</td>
          <td>3C CC-CV (Baseline)</td>
          <td class="num">34.8 &plusmn; 0.8</td>
          <td class="num">&minus;92.5</td>
          <td class="num">21.4 &plusmn; 0.6</td>
          <td class="num">612*</td>
          <td class="num">38.4 &plusmn; 1.8</td>
          <td class="num">81.2</td>
          <td class="num">0.12</td>
          <td class="num">0.18</td>
        </tr>
        <tr>
          <td>Rule-Based Derating</td>
          <td class="num">56.4 &plusmn; 1.1</td>
          <td class="num">&minus;11.8</td>
          <td class="num">16.2 &plusmn; 0.5</td>
          <td class="num">84*</td>
          <td class="num">20.1 &plusmn; 1.0</td>
          <td class="num">84.6</td>
          <td class="num">0.19</td>
          <td class="num">0.27</td>
        </tr>
        <tr>
          <td>PID Thermal Control</td>
          <td class="num">51.2 &plusmn; 0.9</td>
          <td class="num">+1.4</td>
          <td class="num">18.5 &plusmn; 0.5</td>
          <td class="num">19*</td>
          <td class="num">17.8 &plusmn; 0.8</td>
          <td class="num">85.4</td>
          <td class="num">0.24</td>
          <td class="num">0.35</td>
        </tr>
        <tr>
          <td>Standard Linear MPC</td>
          <td class="num">46.5 &plusmn; 0.8</td>
          <td class="num">&minus;18.4</td>
          <td class="num">19.8 &plusmn; 0.4</td>
          <td class="num">118*</td>
          <td class="num">23.5 &plusmn; 1.1</td>
          <td class="num">85.9</td>
          <td class="num">2.71</td>
          <td class="num">6.34</td>
        </tr>
        <tr>
          <td><strong>Proposed LTV-MPC</strong></td>
          <td class="num best">41.6 &plusmn; 0.6</td>
          <td class="num best">+15.2</td>
          <td class="num">24.6 &plusmn; 0.4</td>
          <td class="num best">0</td>
          <td class="num best">13.2 &plusmn; 0.6</td>
          <td class="num best">88.3</td>
          <td class="num">3.58</td>
          <td class="num">9.12</td>
        </tr>
        <tr class="sum-row">
          <td colspan="2">Mean Gain of LTV-MPC vs. 3C CC-CV</td>
          <td class="num">+4.2 min</td>
          <td class="num">+61.6 mV</td>
          <td class="num">&minus;2.9&deg;C</td>
          <td class="num">&minus;100%</td>
          <td class="num">&minus;14.5 pp</td>
          <td class="num">+3.9 pp</td>
          <td class="num">3.45 ms</td>
          <td class="num">&lt; 10 ms</td>
        </tr>
      </tbody>
    </table>
    <div class="tbl-note">*At &minus;20&deg;C (&minus;4&deg;F), Violation (s) counts cumulative seconds with &eta;<sub>pl</sub> &lt; 0 mV (active lithium plating); at 25&deg;C (77&deg;F), it sums seconds with <i>T<sub>c</sub></i> &gt; 45.0&deg;C or &eta;<sub>pl</sub> &lt; 0 mV. Abbreviation: pp = percentage points; WCET = worst-case execution time on 480 MHz STM32H743 (1,000 ms budget).</div>
  </div>

  <div class="two-col">
    <div>
      <h3>C. Cold-Climate Self-Heating &amp; Plating Avoidance</h3>
      <p>Sub-zero charging at &minus;4&deg;F (&minus;20&deg;C) exposes the sharpest contrast between fixed-parameter and physics-informed predictive control (bottom block of Table III). Because Standard Linear MPC relies on nominal 25&deg;C resistance matrices, it severely underestimates anode polarization at &minus;20&deg;C and permits charging currents that drive &eta;<sub>pl</sub> down to &minus;18.4 mV for 118 s, resulting in 23.5% projected 1,000-cycle fade&mdash;worse than conservative Rule-Based Derating (20.1%).</p>
      <p class="ind">Conversely, the proposed LTV-MPC leverages real-time Arrhenius impedance updates from the EKF to limit initial charge current to 0.35C while commanding minimum coolant circulation (<i>&#x1E41;<sub>c</sub></i> = 0.02 kg/s) to trap internally generated Joule heat inside the module. As core temperature climbs past 5&deg;C within 11 min, the controller progressively unlocks higher charging rates up to 2.4C, completing the 10%&ndash;80% sub-zero charge in 41.6 &plusmn; 0.6 min&mdash;14.8 min faster than Rule-Based Derating (56.4 min) and 9.6 min faster than PID Thermal Control (51.2 min)&mdash;while maintaining &eta;<sub>pl</sub> &ge; +15.2 mV throughout and lifting cold-climate round-trip efficiency by 7.1 percentage points over CC-CV (88.3% vs. 81.2%).</p>
    </div>
    <div>
      <h3>D. Real-Time Embedded Computation on ARM Cortex-M7</h3>
      <p>Although LTV-MPC performs online Jacobian evaluation, QP condensing, and active-set iterations at every 1.0 s control tick, Table III confirms that computational overhead stays well within embedded margins. Mean execution time across all three protocols is 3.45 ms (0.35% CPU utilization at 1 Hz), while the absolute worst-case execution time (WCET) observed across more than 180,000 closed-loop control ticks was 9.12 ms during cold-start active-set transitions when both voltage and plating constraints switched simultaneously. Total memory consumption (42.6 KB Flash and 18.4 KB static SRAM, Table II) leaves over 95% of microcontroller resources available for CAN-FD telemetry, cell balancing, and functional safety diagnostics.</p>
      <p class="ind">Profiling breakdown reveals that 54% of CPU cycles are spent assembling the block-Toeplitz prediction matrices, 31% inside Cholesky active-set updates, and 15% inside the Joseph-form EKF covariance update. Crucially, because the QP dimension scales solely with control horizon <i>N<sub>c</sub></i> and active bottleneck cells rather than total cell count, scaling from an 8-cell module to a 96-series electric vehicle pack adds less than 0.6 ms of EKF screening overhead when bottleneck cell selection is enabled.</p>
    </div>
  </div>

  <div class="page-footer">
    <span>Physics-Informed Electro-Thermal LTV-MPC</span>
    <span>Table III &bull; Section VI-C &ndash; Section VI-D</span>
  </div>
</section>

<!-- ==================== PAGE 9 ==================== -->
<section class="page" id="p9">
  <div class="running-header">
    <span>Takahashi, Chen, Park et al.: Physics-Informed MPC for Coupled Electro-Thermal Management</span>
    <span>Page 9</span>
  </div>

  <figure class="wide">
    <img src="{u_fig5}" alt="Two-panel long-term cycle aging and Pareto frontier figure">
    <figcaption><strong>Fig. 5.</strong> Long-term cycle-life and Pareto trade-off validation under repeated 10%&ndash;80% fast-charging at 25&deg;C ambient: (a) 1,200-cycle capacity retention SOH (%) with shaded 95% confidence intervals across <i>n</i> = 3 matched cell triplets, showing that 3C CC-CV crosses the 80% end-of-life threshold near cycle 860 while LTV-MPC retains 88.2% SOH at cycle 1,200; (b) charging time vs. 1,000-cycle capacity fade Pareto frontier generated by sweeping aging weight <i>w</i><sub>age</sub> &isin; [0.2, 3.0].</figcaption>
  </figure>

  <div class="two-col">
    <div>
      <h2 class="top">VII. Discussion &amp; Limitations</h2>
      <h3>A. Cycle-Life Extension &amp; Pareto Tunability</h3>
      <p>The 1,200-cycle endurance curves in Fig. 5a highlight a qualitative divergence in aging behavior beyond 700 equivalent full cycles. Whereas the 3C CC-CV cohort exhibits an accelerating &ldquo;knee point&rdquo; around cycle 780&mdash;associated with cumulative pore clogging and secondary lithium plating&mdash;crossing the automotive 80% SOH end-of-life criterion at approximately 860 cycles, the proposed LTV-MPC trajectory remains smoothly sub-linear and retains 88.2 &plusmn; 0.5% SOH after 1,200 cycles. Extrapolating the fitted parabolic law suggests a projected cycle life exceeding 2,400 equivalent full cycles before reaching 80% SOH, although long-term cathode micro-cracking beyond 1,500 cycles was not directly observed in this study and warrants ongoing verification.</p>
      <p class="ind">From a vehicle-engineering perspective, the Pareto frontier in Fig. 5b provides fleet operators with a single physically interpretable knob (<i>w</i><sub>age</sub>). Increasing <i>w</i><sub>age</sub> from 1.0 to 2.5 further trims 1,000-cycle fade from 10.6% to 9.1% at the expense of 4.0 additional minutes of charging (24.8 min total), whereas reducing <i>w</i><sub>age</sub> toward 0.3 recovers sub-19-minute emergency fast charging while still enforcing hard 45&deg;C thermal and +15 mV plating boundaries. Thus, an automaker can dynamically shift <i>w</i><sub>age</sub> between daily commuter charging and occasional highway trips without re-certifying the underlying safety constraints.</p>
    </div>
    <div>
      <h3>B. Limitations, Model Mismatch &amp; Pack Scalability</h3>
      <p>Several practical limitations must be acknowledged when transferring these module-level findings to full-scale 400 V or 800 V electric vehicle packs. First, although our experimental results demonstrate strong correlation between reduced core temperature excursions and slower SEI fade, calendar aging during prolonged high-SOC parking at elevated ambient temperatures (e.g., 113&deg;F / 45&deg;C) operates independently of active charge control and still requires charge-limit scheduling at the vehicle telematics layer.</p>
      <p class="ind">Second, the reduced-order plating proxy &eta;<sub>pl</sub> in (6) relies on three-electrode cell calibration performed on fresh cells from a single manufacturing lot. As electrodes age past 80% SOH, loss of active graphite material alters local current density distribution and may shift the true plating threshold by 8&ndash;12 mV [18]. Incorporating online incremental capacity analysis (ICA) or electrochemical impedance spectroscopy (EIS) perturbation pulses to recalibrate <i>R</i><sub>ct,an</sub> periodically is therefore an important topic for future study.</p>
      <p class="ind">Third, our two-state thermal model assumes uniform coolant manifold distribution across parallel cells. In large 100 kWh packs, hydraulic maldistribution and cell-to-cell contact resistance variations can create inter-cell temperature spreads exceeding 5&deg;C [19]. While bottleneck-cell constraint tracking handles moderate spread effectively, severe localized cooling blockage could still degrade observer fidelity on uninstrumented cells unless paired with distributed fiber-optic or multiplexed thermistor arrays. Finally, while no evidence of thermal runaway precursors appeared under any tested stress case, mechanical abuse and internal short-circuit events lie outside the scope of electro-thermal MPC and remain governed by pyro-fuse and vent-channel hardware protections.</p>
    </div>
  </div>

  <div class="page-footer">
    <span>Physics-Informed Electro-Thermal LTV-MPC</span>
    <span>Fig. 5 &bull; Section VII</span>
  </div>
</section>

<!-- ==================== PAGE 10 ==================== -->
<section class="page" id="p10">
  <div class="running-header">
    <span>Takahashi, Chen, Park et al.: Physics-Informed MPC for Coupled Electro-Thermal Management</span>
    <span>Page 10</span>
  </div>

  <div class="two-col" style="margin-bottom: 5pt;">
    <div>
      <h2 class="top">VIII. Conclusion</h2>
      <p>This paper formulated, analyzed, and experimentally validated a real-time physics-informed LTV-MPC framework coupled with an EKF electro-thermal observer for lithium-ion battery packs. By tightly coupling a two-RC Arrhenius electrical circuit, a two-state core&ndash;surface Bernardi thermal network, and a convexified SEI/lithium-plating degradation penalty, the controller bridges the gap between computationally intractable electrochemical P2D optimization and overly conservative rule-based BMS tables.</p>
      <p class="ind">Closed-loop experiments on a liquid-cooled 4s2p 21700 NMC811 module across &minus;20&deg;C to 45&deg;C confirmed three primary outcomes: (1) the EKF tracks unmeasured core temperature within 0.31&deg;C RMSE despite 4.4&deg;C internal radial gradients; (2) LTV-MPC eliminates thermal and lithium-plating constraint violations while cutting 1,000-cycle fast-charge capacity loss by 11.2 percentage points relative to 3C CC-CV (10.6% vs. 21.8%) with only a 1.6 min charge-time penalty; and (3) the warm-started active-set QP executes in 3.42 ms average (9.12 ms WCET) on an automotive-grade ARM Cortex-M7 microcontroller. Future work will extend the observer to detect localized cooling-channel fouling and adapt anode plating thresholds automatically across second-life battery modules.</p>

      <h2>Acknowledgments</h2>
      <p>The authors thank Dr. Daiki Watanabe (<span class="cjk" lang="ja">渡辺 大樹</span>, Institute of Science Tokyo), Prof. Xiaoyu Liu (<span class="cjk" lang="zh">刘晓宇</span>, Tsinghua University), and Dr. Seo-Yeon Choi (<span class="cjk" lang="ko">최서연</span>, KAIST) for assistance with sacrificial core-thermocouple cell assembly and three-electrode impedance calibration.</p>
    </div>

    <div>
      <h2 class="top">Appendix: Nomenclature</h2>
      <table class="ieee" style="font-size:6.9pt; margin-top:2pt;">
        <thead>
          <tr>
            <th style="width:18%;">Symbol</th>
            <th style="width:58%;">Physical Meaning</th>
            <th class="center" style="width:24%;">Unit / Dim.</th>
          </tr>
        </thead>
        <tbody>
          <tr><td><i>z<sub>k</sub></i>, SOH</td><td>State of charge / State of health</td><td class="center">&ndash; / %</td></tr>
          <tr><td><i>v</i><sub>1</sub>, <i>v</i><sub>2</sub></td><td>Fast charge-transfer &amp; diffusion overpotentials</td><td class="center">V</td></tr>
          <tr><td><i>T<sub>c</sub></i>, <i>T<sub>s</sub></i>, <i>T</i><sub>amb</sub></td><td>Core, surface, and coolant inlet temperatures</td><td class="center">K or &deg;C</td></tr>
          <tr><td><i>Q</i><sub>gen</sub>, <i>&#x1E41;<sub>c</sub></i></td><td>Internal heat generation / Coolant mass flow</td><td class="center">W / kg&middot;s<sup>&minus;1</sup></td></tr>
          <tr><td>&Delta;<i>Q</i><sub>SEI</sub>, &eta;<sub>pl</sub></td><td>Incremental SEI loss / Anode plating margin</td><td class="center">&ndash; / mV</td></tr>
          <tr><td><i>N<sub>p</sub></i>, <i>N<sub>c</sub></i>, &epsilon;</td><td>Prediction/control horizons &amp; slack vector</td><td class="center">15, 6, &Ropf;<sup>2</sup></td></tr>
          <tr><td><i>P<sub>f</sub></i>, &eta;<sub>RT</sub></td><td>Terminal Lyapunov weight / Round-trip eff.</td><td class="center">&Ropf;<sup>6&times;6</sup> / %</td></tr>
        </tbody>
      </table>
    </div>
  </div>

  <h2 style="margin-top:2pt;">References</h2>
  <div class="two-col">
    <div>
      <ol class="refs">
        <li>J. Newman and W. Tiedemann, &ldquo;Porous-electrode theory with battery applications,&rdquo; <em>AIChE J.</em>, vol. 21, no. 1, pp. 25&ndash;41, Jan. 1975. <a href="https://doi.org/10.1002/aic.690210103">https://doi.org/10.1002/aic.690210103</a></li>
        <li>M. Armand and J.-M. Tarascon, &ldquo;Building better batteries,&rdquo; <em>Nature</em>, vol. 451, pp. 652&ndash;657, Feb. 2008. <a href="https://doi.org/10.1038/451652a">https://doi.org/10.1038/451652a</a></li>
        <li>J. Wang, P. Liu, J. Hicks-Garner, E. Sherman, S. Soukiazian, M. Verbrugge, H. Tataria, J. Musser, and P. Finamore, &ldquo;Cycle-life model for graphite-LiFePO<sub>4</sub> cells,&rdquo; <em>J. Power Sources</em>, vol. 196, no. 8, pp. 3942&ndash;3948, Apr. 2011. <a href="https://doi.org/10.1016/j.jpowsour.2010.11.134">https://doi.org/10.1016/j.jpowsour.2010.11.134</a></li>
        <li>T. Waldmann, B.-I. Hogg, and M. Wohlfahrt-Mehrens, &ldquo;Li plating as unwanted side reaction in commercial Li-ion cells&mdash;A review,&rdquo; <em>J. Power Sources</em>, vol. 384, pp. 107&ndash;124, Apr. 2018. <a href="https://doi.org/10.1016/j.jpowsour.2018.02.063">https://doi.org/10.1016/j.jpowsour.2018.02.063</a></li>
        <li>X.-G. Yang, T. Liu, Y. Gao, S. Ge, Y. Leng, D. Wang, and C.-Y. Wang, &ldquo;Asymmetric temperature modulation for extreme fast charging of lithium-ion batteries,&rdquo; <em>Joule</em>, vol. 3, no. 12, pp. 3002&ndash;3019, Dec. 2019. <a href="https://doi.org/10.1016/j.joule.2019.09.021">https://doi.org/10.1016/j.joule.2019.09.021</a></li>
        <li>L. Lu, X. Han, J. Li, J. Hua, and M. Ouyang, &ldquo;A review on the key issues for lithium-ion battery management in electric vehicles,&rdquo; <em>J. Power Sources</em>, vol. 226, pp. 272&ndash;288, Mar. 2013. <a href="https://doi.org/10.1016/j.jpowsour.2012.10.060">https://doi.org/10.1016/j.jpowsour.2012.10.060</a></li>
        <li>X. Lin, H. E. Perez, S. Mohan, J. B. Siegel, A. G. Stefanopoulou, Y. Ding, and M. P. Castanier, &ldquo;A lumped-parameter electro-thermal model for cylindrical batteries,&rdquo; <em>J. Power Sources</em>, vol. 257, pp. 1&ndash;11, Jul. 2014. <a href="https://doi.org/10.1016/j.jpowsour.2014.01.097">https://doi.org/10.1016/j.jpowsour.2014.01.097</a></li>
        <li>J. B. Rawlings, D. Q. Mayne, and M. M. Diehl, <em>Model Predictive Control: Theory, Computation, and Design</em>, 2nd ed. Madison, WI, USA: Nob Hill Publishing, 2017.</li>
        <li>R. Klein, N. A. Chaturvedi, J. Christensen, J. Ahmed, R. Findeisen, and A. Kojic, &ldquo;Optimal charging strategies in lithium-ion battery,&rdquo; in <em>Proc. Amer. Control Conf. (ACC)</em>, San Francisco, CA, USA, 2011, pp. 382&ndash;387. <a href="https://doi.org/10.1109/ACC.2011.5991497">https://doi.org/10.1109/ACC.2011.5991497</a></li>
        <li>S. Park, D. Zhang, S. Moura, and H. E. Perez, &ldquo;Optimal battery charging under thermal and aging constraints,&rdquo; <em>IEEE Trans. Control Syst. Technol.</em>, vol. 28, no. 4, pp. 1396&ndash;1408, Jul. 2020.</li>
      </ol>
    </div>
    <div>
      <ol class="refs" start="11">
        <li>Y. Ma, H. Mou, and H. Zhao, &ldquo;Cooling optimization strategy for lithium-ion battery thermal management system based on linear MPC,&rdquo; <em>Appl. Therm. Eng.</em>, vol. 180, art. 115830, Nov. 2020. <a href="https://doi.org/10.1016/j.applthermaleng.2020.115830">https://doi.org/10.1016/j.applthermaleng.2020.115830</a></li>
        <li>G. L. Plett, &ldquo;Extended Kalman filtering for battery management systems of LiPB-based HEV battery packs&mdash;Part 1: Background,&rdquo; <em>J. Power Sources</em>, vol. 134, no. 2, pp. 252&ndash;261, Aug. 2004. <a href="https://doi.org/10.1016/j.jpowsour.2004.02.031">https://doi.org/10.1016/j.jpowsour.2004.02.031</a></li>
        <li>G. L. Plett, <em>Battery Management Systems, Volume I: Battery Modeling</em>. Norwood, MA, USA: Artech House, 2015.</li>
        <li>K. Jalkanen, J. Karppinen, L. Skogstr&ouml;m, T. Laurila, M. Nisula, and K. Vuorilehto, &ldquo;Cycle aging of commercial NMC/graphite pouch cells at different temperatures,&rdquo; <em>Appl. Energy</em>, vol. 154, pp. 160&ndash;172, Sep. 2015. <a href="https://doi.org/10.1016/j.apenergy.2015.04.110">https://doi.org/10.1016/j.apenergy.2015.04.110</a></li>
        <li>D. Bernardi, E. Pawlikowski, and J. Newman, &ldquo;A general energy balance for battery systems,&rdquo; <em>J. Electrochem. Soc.</em>, vol. 132, no. 1, pp. 5&ndash;12, Jan. 1985. <a href="https://doi.org/10.1149/1.2113792">https://doi.org/10.1149/1.2113792</a></li>
        <li>R. R. Richardson, P. T. Ireland, and D. A. Howey, &ldquo;Battery internal temperature estimation by combined impedance and surface temperature measurement,&rdquo; <em>J. Power Sources</em>, vol. 265, pp. 254&ndash;261, Nov. 2014. <a href="https://doi.org/10.1016/j.jpowsour.2014.04.129">https://doi.org/10.1016/j.jpowsour.2014.04.129</a></li>
        <li>S. Boyd and L. Vandenberghe, <em>Convex Optimization</em>. Cambridge, U.K.: Cambridge Univ. Press, 2004. <a href="https://web.stanford.edu/~boyd/cvxbook/">https://web.stanford.edu/~boyd/cvxbook/</a></li>
        <li>T. Yoshida, M. Takahashi, S. Morikawa, C. Ihara, H. Katsukawa, T. Shiratsuchi, and J. Yamaki, &ldquo;Degradation mechanism and life prediction of lithium-ion batteries,&rdquo; <em>J. Electrochem. Soc.</em>, vol. 153, no. 3, pp. A576&ndash;A582, Mar. 2006. <a href="https://doi.org/10.1149/1.2162467">https://doi.org/10.1149/1.2162467</a></li>
        <li>J. Kim, J. Oh, and H. Lee, &ldquo;Review on battery thermal management system for electric vehicles,&rdquo; <em>Appl. Therm. Eng.</em>, vol. 149, pp. 192&ndash;212, Feb. 2019. <a href="https://doi.org/10.1016/j.applthermaleng.2018.12.020">https://doi.org/10.1016/j.applthermaleng.2018.12.020</a></li>
        <li>X. Hu, L. Xu, X. Lin, and M. Pecht, &ldquo;Battery lifetime prognostics,&rdquo; <em>Joule</em>, vol. 4, no. 2, pp. 310&ndash;346, Feb. 2020. <a href="https://doi.org/10.1016/j.joule.2019.11.018">https://doi.org/10.1016/j.joule.2019.11.018</a></li>
      </ol>
    </div>
  </div>

  <div class="page-footer">
    <span>Physics-Informed Electro-Thermal LTV-MPC</span>
    <span>Section VIII &bull; Appendix &bull; References</span>
  </div>
</section>

</body>
</html>
"""


def render_html_to_pdf(html_text: str, raw_pdf_path: Path, tmp_dir: Path) -> None:
    html_path = tmp_dir / "source.html"
    html_path.write_text(html_text, encoding="utf-8")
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
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=90, check=False)
    if proc.returncode != 0 or not raw_pdf_path.exists():
        raise RuntimeError(f"Browser PDF print failed (rc={proc.returncode}): {proc.stderr}")


def build() -> Path:
    with tempfile.TemporaryDirectory(prefix="luka_10p_demo_") as tmp:
        tmp_dir = Path(tmp)
        html_p1, fig4_ax_rect, u_fig4, u_fig5 = build_html(tmp_dir)
        full_html = html_p1 + build_html_part2(u_fig4, u_fig5)
        raw_pdf = tmp_dir / "raw.pdf"
        render_html_to_pdf(full_html, raw_pdf, tmp_dir)

        doc = pymupdf.open(raw_pdf)
        if len(doc) != 10:
            actual = len(doc)
            doc.close()
            raise RuntimeError(f"{OUT_PDF.name}: expected 10 pages, got {actual}")

        _overlay_vectors(doc, fig4_ax_rect)
        OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
        doc.save(OUT_PDF, garbage=4, deflate=True)
        doc.close()

    print(f"Built {OUT_PDF} (10p, {OUT_PDF.stat().st_size / 1024:.1f} KB)")
    return OUT_PDF


if __name__ == "__main__":
    build()
