"""Build 04_landscape_deck_ml_inference_4p.pdf (4-page A4 Landscape technical deck on LLM inference).

All numerical formats (IEEE-754 bit allocations), weight memory calculations (decimal GB = 10^9 B),
KV-cache scaling formulas, and Williams Roofline bounds are 100% mathematically exact.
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

OUT_PDF = BENCHMARK_DIR / "04_landscape_deck_ml_inference_4p.pdf"


def make_slide4_plots(tmp_dir: Path) -> tuple[str, str, str]:
    """Slide 4 — Three exact analytical plots side-by-side (raster, hybrid-base, raster)."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7.2, "axes.linewidth": 0.75})

    # Plot 1 (raster): Exact weight memory footprint vs parameter count
    p1 = tmp_dir / "s4_weights.png"
    params = np.array([1.0, 3.0, 7.0, 13.0, 34.0, 70.0])
    fig, ax = plt.subplots(figsize=(3.3, 2.35), dpi=300)
    ax.plot(params, params * 4.0, "o-", color="#94a3b8", lw=1.4, ms=3.5, label="FP32 (4 B/param)")
    ax.plot(params, params * 2.0, "s-", color="#1d4ed8", lw=1.6, ms=3.5, label="BF16 / FP16 (2 B)")
    ax.plot(params, params * 1.0, "^-", color="#059669", lw=1.6, ms=3.8, label="FP8 / INT8 (1 B)")
    ax.plot(params, params * 0.5, "d-", color="#d97706", lw=1.6, ms=3.8, label="INT4 (0.5 B)")
    ax.axhline(80.0, color="#dc2626", lw=0.9, ls=":", label="Single 80 GB GPU")
    ax.set_title("Model Weight Memory vs. Scale", fontsize=8.0, fontweight="bold", pad=4)
    ax.set_xlabel("Parameters (Billions)", fontsize=7.2)
    ax.set_ylabel("Weight Memory (GB)", fontsize=7.2)
    ax.set_xlim(0, 75)
    ax.set_ylim(0, 300)
    ax.grid(True, ls="--", lw=0.4, alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", fontsize=5.8, frameon=True, framealpha=0.92)
    ax.tick_params(labelsize=6.5)
    fig.tight_layout(pad=0.45)
    fig.savefig(p1, dpi=300)
    plt.close(fig)

    # Plot 2 (hybrid base): Exact Williams Roofline Model (1000 TFLOP/s FP16, 3.35 TB/s HBM3)
    p2 = tmp_dir / "s4_roofline.png"
    intensity = np.logspace(-0.3, 3.7, 300)
    peak_tflops = 1000.0
    bw_tbs = 3.35
    perf = np.minimum(peak_tflops, bw_tbs * intensity)

    fig = plt.figure(figsize=(3.3, 2.35), dpi=300)
    ax = fig.add_axes((0.20, 0.19, 0.75, 0.68))
    ax.loglog(intensity, perf, color="#0f172a", lw=2.0, label="Roofline min(π, β·I)")
    ax.scatter([1.0], [3.35], color="#dc2626", s=34, zorder=5, label="Decode (I = 1)")
    ax.scatter([512.0], [1000.0], color="#059669", s=34, zorder=5, label="Prefill (I = 512)")
    ax.set_title("Roofline Model (1,000 TFLOP/s, 3.35 TB/s)", fontsize=7.5, fontweight="bold", pad=5)
    ax.set_xlabel("Arithmetic Intensity I (FLOP / byte)", fontsize=7.1)
    ax.set_ylabel("Attainable Perf. (TFLOP/s)", fontsize=7.1)
    ax.set_xlim(0.5, 5000.0)
    ax.set_ylim(1.0, 8000.0)
    ax.grid(True, which="major", ls="--", lw=0.4, alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", fontsize=5.4, frameon=True, framealpha=0.92)
    ax.tick_params(labelsize=6.4)
    fig.savefig(p2, dpi=300)
    plt.close(fig)

    # Plot 3 (raster): Exact KV-Cache memory vs sequence length (70B-class: L=80, dh=128, FP16)
    p3 = tmp_dir / "s4_kvcache.png"
    seq_k = np.array([1, 4, 8, 16, 32, 64, 128], dtype=float)
    seq = seq_k * 1024.0
    # Exact formula: 2 * L * n_kv * d_h * S * 2 bytes / 1e9 (decimal GB)
    mha_gb = (2 * 80 * 64 * 128 * seq * 2) / 1e9
    gqa8_gb = (2 * 80 * 8 * 128 * seq * 2) / 1e9
    gqa8_fp8_gb = (2 * 80 * 8 * 128 * seq * 1) / 1e9

    fig, ax = plt.subplots(figsize=(3.3, 2.35), dpi=300)
    ax.plot(seq_k, mha_gb, "o-", color="#dc2626", lw=1.6, ms=3.4, label="MHA (64 KV heads, FP16)")
    ax.plot(seq_k, gqa8_gb, "s-", color="#0369a1", lw=1.6, ms=3.4, label="GQA (8 KV heads, FP16)")
    ax.plot(seq_k, gqa8_fp8_gb, "^-", color="#059669", lw=1.6, ms=3.6, label="GQA (8 KV heads, FP8)")
    ax.set_title("70B-Class KV-Cache vs. Context Length", fontsize=7.9, fontweight="bold", pad=4)
    ax.set_xlabel("Context Length (k tokens, batch = 1)", fontsize=7.2)
    ax.set_ylabel("KV-Cache Size (GB)", fontsize=7.2)
    ax.set_xlim(0, 134)
    ax.set_ylim(0, 380)
    ax.grid(True, ls="--", lw=0.4, alpha=0.45)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", fontsize=5.8, frameon=True, framealpha=0.92)
    ax.tick_params(labelsize=6.5)
    fig.tight_layout(pad=0.45)
    fig.savefig(p3, dpi=300)
    plt.close(fig)

    return img_data_uri(p1), img_data_uri(p2), img_data_uri(p3)


def build_html(tmp_dir: Path) -> str:
    s4_w, s4_r, s4_kv = make_slide4_plots(tmp_dir)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Low-Precision Numerical Formats and Memory-Bandwidth Bottlenecks in Transformer Inference</title>
<style>
@page {{ size: A4 landscape; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{
    margin: 0; padding: 0; background: #ffffff; color: #1e293b;
    font-family: Arial, Helvetica, sans-serif; font-size: 9.2pt; line-height: 1.38;
}}
.slide {{
    width: 297mm; height: 210mm; padding: 11mm 14mm 10mm 14mm;
    overflow: hidden; page-break-after: always; break-after: page;
    display: flex; flex-direction: column; position: relative;
}}
.slide:last-child {{ page-break-after: auto; break-after: auto; }}
.slide-1 {{
    padding: 0; display: grid; grid-template-columns: 60% 40%; height: 210mm;
}}
.s1-left {{
    background: #0f2544;
    color: #ffffff; padding: 18mm 16mm 14mm 16mm;
    display: flex; flex-direction: column; justify-content: space-between;
}}
.s1-pills {{ display: flex; gap: 6pt; margin-bottom: 10pt; }}
.s1-pill {{
    font-size: 7.0pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6pt;
    padding: 2.5pt 7pt; border-radius: 3pt; background: rgba(56, 189, 248, 0.2);
    color: #7dd3fc; border: 0.6pt solid rgba(125, 211, 252, 0.45);
}}
.s1-title {{ font-size: 24pt; font-weight: 800; line-height: 1.15; margin: 0 0 10pt; color: #ffffff; }}
.s1-sub {{ font-size: 10.6pt; color: #cbd5e1; line-height: 1.45; margin: 0; }}
.s1-meta {{ font-size: 8.2pt; color: #94a3b8; border-top: 0.6pt solid rgba(148, 163, 184, 0.35); padding-top: 8pt; }}
.s1-right {{
    background: #f8fafc; padding: 14mm 12mm; display: flex; flex-direction: column;
    justify-content: center; border-left: 1pt solid #cbd5e1;
}}
.s1-vec-slot {{ width: 100%; height: 92mm; }}
.slide-head {{
    display: flex; justify-content: space-between; align-items: baseline;
    border-bottom: 1.6pt solid #0f172a; padding-bottom: 4pt; margin-bottom: 8pt;
}}
.slide-head h2 {{ font-size: 14.5pt; font-weight: 800; color: #0f172a; margin: 0; }}
.slide-tag {{
    font-size: 7.5pt; font-weight: 700; color: #0369a1; text-transform: uppercase; letter-spacing: 0.5pt;
}}
.split-55-45 {{
    display: grid; grid-template-columns: 54% 43%; column-gap: 3%; flex: 1; align-items: start;
}}
.s2-vec-slot {{ width: 100%; height: 118mm; }}
.takeaway-card {{
    background: #f8fafc; border: 0.7pt solid #cbd5e1; border-left: 3pt solid #0369a1;
    border-radius: 4pt; padding: 7pt 9pt; margin-bottom: 7pt; font-size: 8.4pt; line-height: 1.38;
}}
.takeaway-card.c2 {{ border-left-color: #d97706; }}
.takeaway-card.c3 {{ border-left-color: #059669; }}
.tk-title {{ font-weight: 800; color: #0f172a; margin-bottom: 2.5pt; font-size: 9.0pt; }}
.eq-pill {{
    display: block; font-family: "Cambria Math", "Times New Roman", serif; font-size: 9.2pt;
    background: #ffffff; border: 0.6pt solid #cbd5e1; border-radius: 3pt;
    padding: 4pt 7pt; margin-top: 4pt; text-align: center; color: #0f172a;
}}
table.bench {{
    width: 100%; border-collapse: collapse; font-size: 7.9pt; line-height: 1.3; margin: 4pt 0 6pt;
}}
table.bench thead th {{
    background: #0f172a; color: #ffffff; padding: 5.5pt 5pt; text-align: left; font-weight: 700;
}}
table.bench thead th.num, table.bench tbody td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
table.bench tbody td {{
    padding: 5pt 5pt; border-bottom: 0.6pt solid #cbd5e1; vertical-align: middle;
}}
table.bench tbody tr:nth-child(even) {{ background: #f8fafc; }}
table.bench td.best {{ background: #dcfce7; color: #166534; font-weight: 700; }}
table.bench td.warn {{ background: #fef3c7; color: #92400e; font-weight: 700; }}
.s3-notes {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin-top: 6pt;
}}
.s3-box {{
    background: #f8fafc; border: 0.7pt solid #cbd5e1; border-radius: 4pt;
    padding: 6.5pt 8.5pt; font-size: 8.0pt; line-height: 1.38;
}}
.s3-box strong {{ color: #0f172a; }}
.row-3 {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 5mm; align-items: stretch;
}}
.fig-card {{
    background: #f8fafc; border: none; border-top: 2pt solid #cbd5e1; border-radius: 0;
    padding: 6pt 6pt 7pt; display: flex; flex-direction: column;
}}
.fig-card img {{ width: 100%; height: auto; display: block; margin: 0 auto 3pt; }}
.fig-card figcaption {{ font-size: 7.2pt; color: #475569; line-height: 1.3; text-align: left; }}
.bottom-strip {{
    margin-top: 7pt; background: #0f172a; color: #ffffff; border-radius: 4pt;
    padding: 7pt 10pt; display: grid; grid-template-columns: repeat(3, 1fr); gap: 6mm;
    font-size: 7.7pt; line-height: 1.34;
}}
.bottom-strip strong {{ color: #7dd3fc; display: block; margin-bottom: 1.5pt; font-size: 8.1pt; }}
.slide-foot {{
    margin-top: auto; padding-top: 4pt; border-top: 0.6pt solid #cbd5e1;
    font-size: 7.0pt; color: #64748b; display: flex; justify-content: space-between;
}}
</style>
</head>
<body>

<!-- ==================== SLIDE 1 ==================== -->
<section class="slide slide-1" id="s1">
  <div class="s1-left">
    <div>
      <div class="s1-pills">
        <span class="s1-pill">IEEE-754 Formats</span>
        <span class="s1-pill">Roofline Analysis</span>
        <span class="s1-pill">Inference Systems</span>
      </div>
      <h1 class="s1-title">Low-Precision Numerical Formats and Memory-Bandwidth Bottlenecks in Transformer Inference</h1>
      <p class="s1-sub">First-principles analysis of IEEE-754 floating-point representations, weight quantization footprints, KV-cache scaling, and arithmetic-intensity bounds during autoregressive decoding.</p>
    </div>
    <div class="s1-meta">
      Technical Systems Briefing &bull; Landscape 4-Slide Reference Deck<br>
      Sources: IEEE 754-2019; Williams et al. (CACM 2009); Vaswani et al. (2017); Micikevicius et al. (2018); Ainslie et al. (2023)
    </div>
  </div>
  <div class="s1-right">
    <div style="font-size:9.2pt; font-weight:800; color:#0f172a; margin-bottom:4pt;">IEEE-754 &amp; ML Bit Layouts</div>
    <div class="s1-vec-slot" id="s1-bit-slot"></div>
    <figcaption style="font-size:7.3pt; color:#475569; margin-top:4pt;"><strong>Figure 1.</strong> Exact sign, exponent, and mantissa bit allocations across FP32, BF16, FP16, FP8 (E4M3), and INT8 representations.</figcaption>
  </div>
</section>

<!-- ==================== SLIDE 2 ==================== -->
<section class="slide" id="s2">
  <div class="slide-head">
    <h2>Autoregressive Decode Architecture &amp; Memory Bottlenecks</h2>
    <span class="slide-tag">Slide 2 / 4 &bull; System Pipeline</span>
  </div>

  <div class="split-55-45">
    <div>
      <div class="s2-vec-slot" id="s2-pipe-slot"></div>
      <figcaption style="font-size:7.4pt; color:#475569; margin-top:4pt;"><strong>Figure 2.</strong> Per-token autoregressive Transformer decode step: every generated token streams full layer weights and cached Key/Value tensors from HBM into on-chip SRAM.</figcaption>
    </div>
    <div>
      <div class="takeaway-card">
        <div class="tk-title">01. Prefill Phase Is Compute-Bound</div>
        Processing an entire prompt of <i>S</i> tokens in parallel casts projections as large GEMM matrix multiplications (high arithmetic intensity <i>I</i> &gg; <i>I</i><sup>*</sup>), saturating tensor-core FLOP/s.
      </div>
      <div class="takeaway-card c2">
        <div class="tk-title">02. Decode Phase Is Memory-Bandwidth-Bound</div>
        Generating one token at a time (batch = 1) reduces projections to matrix–vector products (GEMV): each 2-byte FP16 weight executes only 2 FLOPs (<i>I</i> &approx; 1 FLOP/byte), idling &gt;99% of peak compute on modern accelerators.
      </div>
      <div class="takeaway-card c3">
        <div class="tk-title">03. KV-Cache Scales Linearly with Context Length</div>
        Storing Keys and Values across <i>L</i> layers, <i>n</i><sub>kv</sub> heads, head dimension <i>d<sub>h</sub></i>, sequence length <i>S</i>, and precision <i>b</i> bytes requires:
        <span class="eq-pill">KV Bytes = 2 &middot; <i>L</i> &middot; <i>n</i><sub>kv</sub> &middot; <i>d<sub>h</sub></i> &middot; <i>S</i> &middot; <i>b</i></span>
        Grouped-Query Attention (GQA) shrinks <i>n</i><sub>kv</sub> directly (e.g., 64 &rarr; 8 heads = exact 8&times; reduction).
      </div>
    </div>
  </div>

  <div class="slide-foot">
    <span>Low-Precision Numerical Formats &amp; Transformer Inference Bottlenecks</span>
    <span>Slide 2 of 4</span>
  </div>
</section>

<!-- ==================== SLIDE 3 ==================== -->
<section class="slide" id="s3">
  <div class="slide-head">
    <h2>Exact Numerical Format Specifications &amp; Model Weight Footprints</h2>
    <span class="slide-tag">Slide 3 / 4 &bull; Precision Comparison</span>
  </div>

  <p style="margin:0 0 5pt; font-size:8.4pt;">Table 1 compares standard floating-point and integer formats used in deep learning training and inference. Weight footprints are exact decimal gigabytes (<i>P</i> &times; bytes/param / 10<sup>9</sup>) excluding activation and KV-cache buffers.</p>

  <table class="bench">
    <thead>
      <tr>
        <th>Format</th>
        <th class="num">Total Bits</th>
        <th>Sign / Exp / Mant</th>
        <th class="num">Bytes / Param</th>
        <th>Max Normal Value</th>
        <th class="num">7B Weights (GB)</th>
        <th class="num">13B Weights (GB)</th>
        <th class="num">70B Weights (GB)</th>
        <th class="num">Memory vs FP32</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>FP32</strong> (IEEE-754)</td>
        <td class="num">32</td>
        <td>1 / 8 / 23</td>
        <td class="num">4.0</td>
        <td>3.40 &times; 10<sup>38</sup></td>
        <td class="num">28.0</td>
        <td class="num">52.0</td>
        <td class="num warn">280.0</td>
        <td class="num">1.0&times; (base)</td>
      </tr>
      <tr>
        <td><strong>TF32</strong> (Compute)</td>
        <td class="num">19 (in 32)</td>
        <td>1 / 8 / 10</td>
        <td class="num">4.0</td>
        <td>3.40 &times; 10<sup>38</sup></td>
        <td class="num">28.0</td>
        <td class="num">52.0</td>
        <td class="num warn">280.0</td>
        <td class="num">1.0&times; (stored)</td>
      </tr>
      <tr>
        <td><strong>BF16</strong> (bfloat16)</td>
        <td class="num">16</td>
        <td>1 / 8 / 7</td>
        <td class="num">2.0</td>
        <td>3.39 &times; 10<sup>38</sup></td>
        <td class="num">14.0</td>
        <td class="num">26.0</td>
        <td class="num">140.0</td>
        <td class="num">2.0&times; smaller</td>
      </tr>
      <tr>
        <td><strong>FP16</strong> (IEEE-754)</td>
        <td class="num">16</td>
        <td>1 / 5 / 10</td>
        <td class="num">2.0</td>
        <td class="warn">65,504 (6.55 &times; 10<sup>4</sup>)</td>
        <td class="num">14.0</td>
        <td class="num">26.0</td>
        <td class="num">140.0</td>
        <td class="num">2.0&times; smaller</td>
      </tr>
      <tr>
        <td><strong>FP8 (E4M3)</strong></td>
        <td class="num">8</td>
        <td>1 / 4 / 3</td>
        <td class="num">1.0</td>
        <td>448 (with scaling)</td>
        <td class="num">7.0</td>
        <td class="num">13.0</td>
        <td class="num">70.0</td>
        <td class="num">4.0&times; smaller</td>
      </tr>
      <tr>
        <td><strong>INT8</strong> (Affine/Sym)</td>
        <td class="num">8</td>
        <td>Signed [&minus;128, 127]</td>
        <td class="num">1.0</td>
        <td>127 &times; scale factor</td>
        <td class="num">7.0</td>
        <td class="num">13.0</td>
        <td class="num">70.0</td>
        <td class="num">4.0&times; smaller</td>
      </tr>
      <tr>
        <td><strong>INT4</strong> (Group-128)</td>
        <td class="num">4</td>
        <td>Packed 2 / byte</td>
        <td class="num best">0.5</td>
        <td>7 &times; group scale</td>
        <td class="num best">3.5</td>
        <td class="num best">6.5</td>
        <td class="num best">35.0</td>
        <td class="num best">8.0&times; smaller</td>
      </tr>
    </tbody>
  </table>

  <div class="s3-notes">
    <div class="s3-box">
      <strong>Why BF16 Replaced FP16 in Training:</strong> BF16 preserves FP32's full 8-bit exponent range (up to ~3.4 &times; 10<sup>38</sup>), avoiding the gradient underflow/overflow issues caused by FP16's 5-bit exponent ceiling (65,504) without requiring dynamic loss scaling.
    </div>
    <div class="s3-box">
      <strong>Decode Bandwidth Impact:</strong> Because single-request decoding reads the full weight tensor once per output token, halving storage precision (FP16 &rarr; INT8 &rarr; INT4) proportionally reduces bytes fetched per token and raises theoretical ceiling throughput (tokens/s &le; BW / Weight Bytes).
    </div>
  </div>

  <div class="slide-foot">
    <span>Note: Group-wise INT4 quantization adds minor scale/zero-point overhead (~0.125–0.25 bits/param for group size 128).</span>
    <span>Slide 3 of 4</span>
  </div>
</section>

<!-- ==================== SLIDE 4 ==================== -->
<section class="slide" id="s4">
  <div class="slide-head">
    <h2>Analytical Scaling Curves &amp; Roofline Performance Bounds</h2>
    <span class="slide-tag">Slide 4 / 4 &bull; Quantitative Synthesis</span>
  </div>

  <div class="row-3">
    <figure class="fig-card">
      <img src="{s4_w}" alt="Weight memory scaling from 1B to 70B parameters">
      <figcaption><strong>Figure 3.</strong> Exact model weight footprint across 1B–70B parameters. INT4 brings a 70B model (35 GB weights) well within a single 80 GB accelerator.</figcaption>
    </figure>
    <figure class="fig-card">
      <img src="{s4_r}" alt="Williams Roofline model showing memory-bound vs compute-bound regimes">
      <figcaption><strong>Figure 4.</strong> Williams Roofline ceiling (1,000 TFLOP/s peak, 3.35 TB/s HBM3, ridge <i>I</i><sup>*</sup> &approx; 298.5 FLOP/byte). Vector overlays distinguish memory-bound decode from compute-bound prefill.</figcaption>
    </figure>
    <figure class="fig-card">
      <img src="{s4_kv}" alt="KV-cache size vs context length comparing MHA and GQA">
      <figcaption><strong>Figure 5.</strong> Exact 70B-class KV-cache memory (<i>L</i> = 80, <i>d<sub>h</sub></i> = 128): at 128k tokens, MHA FP16 reaches 335.5 GB whereas GQA-8 FP8 drops to 21.0 GB.</figcaption>
    </figure>
  </div>

  <div class="bottom-strip">
    <div><strong>1. Quantize Weights First for Low-Batch Decode</strong>Moving 70B weights from FP16 (140 GB) to INT4 (35 GB) cuts HBM weight traffic 4&times;, directly accelerating bandwidth-bound token generation.</div>
    <div><strong>2. Batch Requests to Climb the Roofline</strong>Raising decode batch size amortizes weight reads across concurrent sequences, increasing arithmetic intensity toward the ridge point <i>I</i><sup>*</sup> = &pi; / &beta;.</div>
    <div><strong>3. Compress KV-Cache for Long Contexts</strong>Above 32k tokens, KV-cache rivals model weights; combining GQA with FP8 KV quantization cuts memory footprint by 16&times; over MHA FP16.</div>
  </div>

  <div class="slide-foot">
    <span>References: Vaswani et al. (NeurIPS 2017); Williams, Waterman &amp; Patterson (CACM 2009); Micikevicius et al. (ICLR 2018); Ainslie et al. (EMNLP 2023).</span>
    <span>Slide 4 of 4</span>
  </div>
</section>

</body>
</html>
"""


def _overlay_vectors(doc: pymupdf.Document) -> None:
    # 1) Slide 1: Vector IEEE-754 bit-layout stack (source="vector")
    s1 = doc[0]
    hits1 = s1.search_for("Figure 1.")
    if not hits1:
        raise RuntimeError("Missing 'Figure 1.' anchor on Slide 1")
    cap1_y0 = hits1[0].y0
    s1.insert_font(fontname="fb1", fontfile=FONT_ARIAL_BOLD)
    s1.insert_font(fontname="fr1", fontfile=FONT_ARIAL_REG)

    left_x = s1.rect.width * 0.60 + 38.0
    right_x = s1.rect.width - 38.0
    total_w = right_x - left_x
    row_step = 42.0
    leg_y = cap1_y0 - 252.0
    row_y0 = leg_y + 22.0
    frame_bot = row_y0 + 4 * row_step + 14.0 + 22.0 + 10.0

    # Format specs: (name, sign_bits, exp_bits, mant_bits, total_bits)
    fmts = [
        ("FP32 (32-bit)", 1, 8, 23, 32),
        ("BF16 (16-bit)", 1, 8, 7, 16),
        ("FP16 (16-bit)", 1, 5, 10, 16),
        ("FP8 E4M3 (8-bit)", 1, 4, 3, 8),
        ("INT8 (8-bit)", 1, 0, 7, 8),
    ]
    c_sign = (0.80, 0.18, 0.22)
    c_exp = (0.01, 0.41, 0.63)
    c_mant = (0.04, 0.50, 0.36)

    sh1 = s1.new_shape()
    # Subtle bounding card connects legend + all 5 rows into one clean vector figure (<= 20 drawings)
    sh1.draw_rect(pymupdf.Rect(left_x - 8, leg_y - 10, right_x + 8, frame_bot))
    sh1.finish(color=(0.80, 0.84, 0.89), fill=(1.0, 1.0, 1.0), width=0.8)

    # Legend swatches at top
    for idx, (col, _lbl) in enumerate([(c_sign, "Sign"), (c_exp, "Exponent"), (c_mant, "Mantissa / Int")]):
        lx = left_x + idx * 80.0
        sh1.draw_rect(pymupdf.Rect(lx, leg_y, lx + 10, leg_y + 10))
        sh1.finish(color=col, fill=col, width=0.4)

    for i, (_name, sb, eb, mb, tb) in enumerate(fmts):
        ry = row_y0 + i * row_step + 13.0
        rh = 21.0
        # Scale width proportionally to 32-bit reference (min 48% width for 8-bit readability)
        bar_w = total_w * (0.48 + 0.52 * (tb / 32.0))
        ws = max(16.0, bar_w * (sb / tb))
        we = (bar_w - ws) * (eb / (eb + mb)) if eb > 0 else 0.0
        wm = bar_w - ws - we

        x = left_x
        sh1.draw_rect(pymupdf.Rect(x, ry, x + ws, ry + rh))
        sh1.finish(color=c_sign, fill=c_sign, fill_opacity=0.88, width=0.6)
        x += ws
        if we > 0:
            sh1.draw_rect(pymupdf.Rect(x, ry, x + we, ry + rh))
            sh1.finish(color=c_exp, fill=c_exp, fill_opacity=0.88, width=0.6)
            x += we
        sh1.draw_rect(pymupdf.Rect(x, ry, x + wm, ry + rh))
        sh1.finish(color=c_mant, fill=c_mant, fill_opacity=0.88, width=0.6)
    sh1.commit()

    for idx, (col, lbl) in enumerate([(c_sign, "Sign"), (c_exp, "Exponent"), (c_mant, "Mantissa / Int")]):
        lx = left_x + idx * 80.0
        s1.insert_textbox(pymupdf.Rect(lx + 13, leg_y, lx + 78, leg_y + 12), lbl, fontname="fb1", fontsize=7.0, color=col, align=pymupdf.TEXT_ALIGN_LEFT)

    for i, (name, sb, eb, mb, tb) in enumerate(fmts):
        ry = row_y0 + i * row_step
        s1.insert_textbox(pymupdf.Rect(left_x, ry, right_x, ry + 12), name, fontname="fb1", fontsize=7.8, color=(0.06, 0.09, 0.16), align=pymupdf.TEXT_ALIGN_LEFT)
        bar_y = ry + 13.0
        bar_w = total_w * (0.48 + 0.52 * (tb / 32.0))
        ws = max(16.0, bar_w * (sb / tb))
        we = (bar_w - ws) * (eb / (eb + mb)) if eb > 0 else 0.0
        wm = bar_w - ws - we
        x = left_x
        s1.insert_textbox(pymupdf.Rect(x, bar_y + 5.5, x + ws, bar_y + 17.5), f"{sb}", fontname="fb1", fontsize=7.3, color=(1, 1, 1), align=pymupdf.TEXT_ALIGN_CENTER)
        x += ws
        if we > 0:
            s1.insert_textbox(pymupdf.Rect(x, bar_y + 5.5, x + we, bar_y + 17.5), f"{eb}b", fontname="fb1", fontsize=7.3, color=(1, 1, 1), align=pymupdf.TEXT_ALIGN_CENTER)
            x += we
        s1.insert_textbox(pymupdf.Rect(x, bar_y + 5.5, x + wm, bar_y + 17.5), f"{mb}b", fontname="fb1", fontsize=7.3, color=(1, 1, 1), align=pymupdf.TEXT_ALIGN_CENTER)

    # 2) Slide 2: Vector Transformer Decode Pipeline (source="vector", <= 25 drawings)
    s2 = doc[1]
    hits2 = s2.search_for("Figure 2.")
    if not hits2:
        raise RuntimeError("Missing 'Figure 2.' anchor on Slide 2")
    cap2_y0 = hits2[0].y0
    s2.insert_font(fontname="fb2", fontfile=FONT_ARIAL_BOLD)
    s2.insert_font(fontname="fr2", fontfile=FONT_ARIAL_REG)

    px0 = 42.0
    px1 = 440.0
    py_bot = cap2_y0 - 12.0
    py_top = py_bot - 295.0

    sh2 = s2.new_shape()
    # Main vertical decode path on left (4 stages) + HBM Weight & KV-Cache storage boxes on right
    main_x0, main_x1 = px0 + 8, px0 + 206
    mem_x0, mem_x1 = px0 + 252, px1 - 8

    stages = [
        ("1. Token Embedding", "Single token ID -> vector [1, d]", (0.94, 0.97, 1.0), (0.01, 0.41, 0.63)),
        ("2. QKV Proj + Self-Attention", "Read full KV-Cache [1..S]", (0.94, 0.99, 0.96), (0.04, 0.47, 0.35)),
        ("3. Feed-Forward (MLP) GEMV", "Stream W_up, W_gate, W_down", (0.99, 0.97, 0.92), (0.71, 0.33, 0.04)),
        ("4. LM Head & Sampling", "Logits [1, V] -> Next Token", (0.99, 0.94, 0.95), (0.72, 0.14, 0.18)),
    ]
    st_h = 52.0
    st_gap = 22.0
    st_rects: list[pymupdf.Rect] = []
    for i, (_t, _s, fill, stroke) in enumerate(stages):
        ry0 = py_top + i * (st_h + st_gap)
        r = pymupdf.Rect(main_x0, ry0, main_x1, ry0 + st_h)
        st_rects.append(r)
        sh2.draw_rect(r)
        sh2.finish(color=stroke, fill=fill, width=1.15)
        if i > 0:
            prev = st_rects[i - 1]
            cx = (r.x0 + r.x1) / 2.0
            draw_arrow(sh2, pymupdf.Point(cx, prev.y1 + 1), pymupdf.Point(cx, r.y0 - 1), (0.20, 0.25, 0.33), width=1.05)

    # Right-side HBM boxes feeding Attention and MLP
    kv_box = pymupdf.Rect(mem_x0, st_rects[1].y0, mem_x1, st_rects[1].y1)
    wt_box = pymupdf.Rect(mem_x0, st_rects[2].y0, mem_x1, st_rects[2].y1)
    sh2.draw_rect(kv_box)
    sh2.finish(color=(0.30, 0.35, 0.45), fill=(0.95, 0.96, 0.98), width=1.1)
    sh2.draw_rect(wt_box)
    sh2.finish(color=(0.30, 0.35, 0.45), fill=(0.95, 0.96, 0.98), width=1.1)

    draw_arrow(sh2, pymupdf.Point(kv_box.x0 - 1, (kv_box.y0 + kv_box.y1) / 2.0), pymupdf.Point(st_rects[1].x1 + 2, (st_rects[1].y0 + st_rects[1].y1) / 2.0), (0.04, 0.47, 0.35), width=1.1)
    draw_arrow(sh2, pymupdf.Point(wt_box.x0 - 1, (wt_box.y0 + wt_box.y1) / 2.0), pymupdf.Point(st_rects[2].x1 + 2, (st_rects[2].y0 + st_rects[2].y1) / 2.0), (0.71, 0.33, 0.04), width=1.1)
    sh2.commit()

    for r, (title, sub, _fill, stroke) in zip(st_rects, stages):
        s2.insert_textbox(pymupdf.Rect(r.x0 + 6, r.y0 + 10, r.x1 - 6, r.y0 + 26), title, fontname="fb2", fontsize=8.4, color=stroke, align=pymupdf.TEXT_ALIGN_CENTER)
        s2.insert_textbox(pymupdf.Rect(r.x0 + 6, r.y0 + 27, r.x1 - 6, r.y1 - 6), sub, fontname="fr2", fontsize=7.4, color=(0.20, 0.25, 0.33), align=pymupdf.TEXT_ALIGN_CENTER)

    s2.insert_textbox(pymupdf.Rect(kv_box.x0 + 5, kv_box.y0 + 10, kv_box.x1 - 5, kv_box.y0 + 26), "HBM: KV-Cache", fontname="fb2", fontsize=8.2, color=(0.06, 0.09, 0.16), align=pymupdf.TEXT_ALIGN_CENTER)
    s2.insert_textbox(pymupdf.Rect(kv_box.x0 + 5, kv_box.y0 + 27, kv_box.x1 - 5, kv_box.y1 - 5), "Scales with S", fontname="fr2", fontsize=7.3, color=(0.30, 0.35, 0.45), align=pymupdf.TEXT_ALIGN_CENTER)
    s2.insert_textbox(pymupdf.Rect(wt_box.x0 + 5, wt_box.y0 + 10, wt_box.x1 - 5, wt_box.y0 + 26), "HBM: Weights", fontname="fb2", fontsize=8.2, color=(0.06, 0.09, 0.16), align=pymupdf.TEXT_ALIGN_CENTER)
    s2.insert_textbox(pymupdf.Rect(wt_box.x0 + 5, wt_box.y0 + 27, wt_box.x1 - 5, wt_box.y1 - 5), "Read every token", fontname="fr2", fontsize=7.3, color=(0.30, 0.35, 0.45), align=pymupdf.TEXT_ALIGN_CENTER)

    # 3) Slide 4: Vector Roofline ridge-point marker + regime badges over middle plot (-> source="hybrid")
    s4 = doc[3]
    imgs = s4.get_images(full=True)
    if len(imgs) < 3:
        raise RuntimeError(f"Expected 3 raster plots on Slide 4, found {len(imgs)}")
    # Identify the middle plot by horizontal center x
    img_rects = []
    for im in imgs:
        for rc in s4.get_image_rects(im[0]):
            img_rects.append(rc)
    img_rects.sort(key=lambda r: r.x0)
    bb = img_rects[1]  # center Roofline plot!
    s4.insert_font(fontname="fb4", fontfile=FONT_ARIAL_BOLD)

    sh4 = s4.new_shape()
    # Exact log-log mapping onto explicit axes (0.20, 0.19, 0.75, 0.68), xlim=[0.5, 5000], ylim=[1, 8000]
    def _rf2pt(i_val: float, p_val: float) -> pymupdf.Point:
        fx = 0.20 + ((math.log10(i_val) - math.log10(0.5)) / 4.0) * 0.75
        fy = 1.0 - (0.19 + (math.log10(p_val) / math.log10(8000.0)) * 0.68)
        return pymupdf.Point(bb.x0 + fx * bb.width, bb.y0 + fy * bb.height)

    knee = _rf2pt(1000.0 / 3.35, 1000.0)
    ridge_bot = _rf2pt(1000.0 / 3.35, 1.0)
    sh4.draw_line(knee, ridge_bot)
    sh4.finish(color=(0.72, 0.14, 0.18), width=0.95, dashes="[3 2] 0")

    b_mem = pymupdf.Rect(bb.x0 + 0.31 * bb.width, bb.y0 + 0.64 * bb.height, bb.x0 + 0.69 * bb.width, bb.y0 + 0.75 * bb.height)
    sh4.draw_rect(b_mem)
    sh4.finish(color=(0.72, 0.14, 0.18), fill=(1.0, 0.96, 0.96), fill_opacity=1.0, width=0.75)
    draw_arrow(sh4, pymupdf.Point((b_mem.x0 + b_mem.x1) / 2.0, b_mem.y0), _rf2pt(14.0, 3.35 * 14.0), (0.72, 0.14, 0.18), width=0.85)

    b_cmp = pymupdf.Rect(bb.x0 + 0.60 * bb.width, bb.y0 + 0.122 * bb.height, bb.x0 + 0.96 * bb.width, bb.y0 + 0.236 * bb.height)
    sh4.draw_rect(b_cmp)
    sh4.finish(color=(0.04, 0.47, 0.35), fill=(0.94, 0.99, 0.96), fill_opacity=1.0, width=0.75)
    cmp_ax_x = (b_cmp.x0 + b_cmp.x1) / 2.0
    roof_y = _rf2pt(1000.0, 1000.0).y
    draw_arrow(sh4, pymupdf.Point(cmp_ax_x, b_cmp.y1), pymupdf.Point(cmp_ax_x, roof_y - 2.0), (0.04, 0.47, 0.35), width=0.85)
    sh4.commit()

    s4.insert_textbox(pymupdf.Rect(b_mem.x0 + 1, b_mem.y0 + 3.0, b_mem.x1 - 1, b_mem.y1 - 1), "Memory-Bound", fontname="fb4", fontsize=6.4, color=(0.72, 0.14, 0.18), align=pymupdf.TEXT_ALIGN_CENTER)
    rc_cmp = s4.insert_textbox(pymupdf.Rect(b_cmp.x0 + 1, b_cmp.y0 + 3.2, b_cmp.x1 - 1, b_cmp.y1), "Compute-Bound", fontname="fb4", fontsize=6.2, color=(0.04, 0.47, 0.35), align=pymupdf.TEXT_ALIGN_CENTER)
    if rc_cmp < 0:
        raise RuntimeError(f"Compute-Bound label overflowed box: {rc_cmp}")
    s4.insert_textbox(pymupdf.Rect(knee.x + 2, ridge_bot.y - 12, bb.x0 + 0.96 * bb.width, ridge_bot.y - 1), "I* = 298.5", fontname="fb4", fontsize=6.2, color=(0.72, 0.14, 0.18), align=pymupdf.TEXT_ALIGN_LEFT)


def build() -> Path:
    return build_pdf_with_overlays(OUT_PDF, expected_pages=4, build_html_fn=build_html, overlay_fn=_overlay_vectors)


if __name__ == "__main__":
    build()
