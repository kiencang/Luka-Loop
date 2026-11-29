"""Shared rendering utilities for the demo/layout_benchmark PDF suite."""

from __future__ import annotations

import base64
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable

import pymupdf

BENCHMARK_DIR = Path(__file__).resolve().parent.parent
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
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
    if proc.returncode != 0 or not raw_pdf_path.exists():
        raise RuntimeError(f"Browser PDF print failed (rc={proc.returncode}): {proc.stderr}")


def build_pdf_with_overlays(
    out_pdf: Path,
    expected_pages: int,
    build_html_fn: Callable[[Path], str],
    overlay_fn: Callable[[pymupdf.Document], None] | None = None,
) -> Path:
    with tempfile.TemporaryDirectory(prefix="luka_layout_bench_") as tmp:
        tmp_dir = Path(tmp)
        html_text = build_html_fn(tmp_dir)
        raw_pdf = tmp_dir / "raw.pdf"
        render_html_to_pdf(html_text, raw_pdf, tmp_dir)

        doc = pymupdf.open(raw_pdf)
        if len(doc) != expected_pages:
            actual = len(doc)
            doc.close()
            raise RuntimeError(f"{out_pdf.name}: expected {expected_pages} pages, got {actual}")

        if overlay_fn is not None:
            overlay_fn(doc)

        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        doc.save(out_pdf, garbage=4, deflate=True)
        doc.close()

    print(f"Built {out_pdf.name} ({expected_pages}p, {out_pdf.stat().st_size / 1024:.1f} KB)")
    return out_pdf


def draw_arrow(
    shape: pymupdf.Shape,
    p0: pymupdf.Point,
    p1: pymupdf.Point,
    color: tuple[float, float, float],
    width: float = 1.0,
    head_len: float = 5.0,
    head_half_w: float = 2.7,
) -> None:
    """Draw a clean straight vector arrow from p0 to p1 with filled triangular arrowhead."""
    dx = p1.x - p0.x
    dy = p1.y - p0.y
    dist = (dx * dx + dy * dy) ** 0.5
    if dist < 1e-3:
        return
    ux, uy = dx / dist, dy / dist
    px, py = -uy, ux

    line_end = pymupdf.Point(p1.x - ux * (head_len * 0.7), p1.y - uy * (head_len * 0.7))
    shape.draw_line(p0, line_end)
    shape.finish(color=color, width=width)

    tip = p1
    base_l = pymupdf.Point(p1.x - ux * head_len + px * head_half_w, p1.y - uy * head_len + py * head_half_w)
    base_r = pymupdf.Point(p1.x - ux * head_len - px * head_half_w, p1.y - uy * head_len - py * head_half_w)
    shape.draw_polyline([tip, base_l, base_r])
    shape.finish(color=color, fill=color, closePath=True, width=0.4)
