"""Smart standard-PDF book splitter (InspectBook, ResolveSplit, SplitBook).

Designed exclusively for text-layer (born-digital / OCR'd) PDF books placed inside `input/`
and writes split chapter PDFs to `book-split/<book_stem>/` using PyMuPDF (zero extra deps).

Three-tier strategy:
  - Tier 0: Valid embedded PDF bookmarks (`doc.get_toc()`) — 0 extra tokens, exact PDF pages.
  - Tier 1: Auto-locate printed Table of Contents pages (clean text only, generous hard caps),
            then resolve AI-parsed TOC entries via multi-signal alignment:
            global/piecewise header-footer page-number offset + prominent top-of-page fuzzy
            title matching + monotonic dynamic programming (DP) sequence alignment.
  - Tier 2: Fallback when page numbering is non-continuous (e.g. `2-1`) or TOC is missing
            (prominent heading detection or user-confirmed chunk plan).

Safety & invariants:
  - Confines input PDFs strictly inside `<repo>/input/` and outputs strictly inside
    `<repo>/book-split/` (with isolated temp-CWD support for tests, matching `path_guards.py`).
  - Rejects scanned/image-only PDFs early before burning tokens.
  - Auto-subdivides chapters exceeding `max_chapter_pages` (default 100) into balanced
    `<= max_chapter_pages` sub-parts using level-2 subsections or prominent headings.
  - Guarantees 100% page conservation (every page 1..N appears in exactly one output PDF,
    keeping Front Matter and Back Matter as separate files).
"""

from __future__ import annotations

import difflib
import json
import math
import os
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

from image_ops import _parse_page_list, ensure_pymupdf
from output_paths import clean_dir_after_outputs
from path_guards import (
    _is_within_system_temp,
    _norm_abs_str,
    _validate_non_fs_prefix,
    assert_local_no_unc_path,
    assert_safe_output_path,
    get_repo_root,
    is_reparse_point,
    sanitize_output_filename,
    validate_clean_dir,
)

# Generous hard caps for high reliability while keeping token usage tightly bounded
MAX_SPLIT_PAGES = 3000  # safety ceiling for book splitting (0 disables in Python dev calls)
DEFAULT_MAX_CHAPTER_PAGES = 100
SCAN_SAMPLE_COUNT = 20
MIN_TEXT_CHARS_PER_PAGE = 30
MIN_TEXT_PAGE_RATIO = 0.25

TOC_SCAN_WINDOW = 60  # scan first 60 pages internally (0 tokens) to locate printed TOC
MAX_TOC_PAGES_OUT = 25  # max TOC text pages emitted to stdout
MAX_TOC_BYTES_OUT = 48 * 1024  # 48 KB hard cap for printed TOC text
MAX_PROBE_PAGES = 25  # max pages per explicit -ProbePages request
MAX_BOOKMARK_ITEMS = 400
MAX_BOOKMARK_BYTES = 32 * 1024

MAX_SNIPPET_ENTRIES = 12  # max uncertain entries with candidate snippets
MAX_SNIPPET_CANDIDATES = 5  # candidate pages per uncertain entry
MAX_SNIPPET_CHARS = 700  # max chars per candidate page snippet
MAX_SNIPPET_TOTAL_BYTES = 24 * 1024

MAX_PLAN_STDOUT_ITEMS = 120  # compact stdout plan preview only above 120 parts (when -PlanOut saves full JSON)
MAX_PLAN_STDOUT_BYTES = 40 * 1024  # 40 KB soft ceiling for stdout suggested_plan / resolved_entries preview
MAX_SPLIT_STDOUT_FILES = 150  # print every split filename up to 150 files; summarize head+tail beyond that
MAX_SUBDIR_COLLISIONS = 9999  # hard cap for auto-numbered book-split/<stem>_N collision loop

_TOC_HEADING_RE = re.compile(
    r"(?:^|\b)(?:table\s+of\s+contents|brief\s+contents|detailed\s+contents|contents|mục\s+lục|muc\s+luc)(?:\b|$)",
    re.IGNORECASE,
)
_NON_TOC_LIST_RE = re.compile(
    r"(?:^|\b)(?:list\s+of\s+(?:figures(?:\s+and\s+tables)?|tables(?:\s+and\s+figures)?|"
    r"illustrations|abbreviations|symbols|acronyms|boxes|maps|plates|charts)|"
    r"danh\s+mục\s+(?:hình|bảng|từ\s+viết\s+tắt))(?:\b|$)",
    re.IGNORECASE,
)
_TOC_PAGE_TOKEN_RE = re.compile(
    r"^(?:\d{1,4}|[ivxlcdm]{1,6}|\d{1,2}-\d{1,3}|[A-Z]-\d{1,3})$",
    re.IGNORECASE,
)
_TOC_LINE_TRAILING_PAGE_RE = re.compile(
    r"^(?P<head>.{3,}?)(?:\.{2,}|·{2,}|\s{2,}|\s)(?P<page>\d{1,4}|[ivxlcdm]{1,6}|\d{1,2}-\d{1,3})\s*$",
    re.IGNORECASE,
)
_WEAK_TOC_HEAD_END_RE = re.compile(r"[=+\-,({\[<>]$")
_TOC_DOTTED_RE = re.compile(r"(?:\.{3,}|·{3,})")
_LONG_DOT_LEADER_RE = re.compile(r"\s*(?:(?:\.\s*){4,}|(?:·\s*){4,}|…{2,})\s*")
_PART_LABEL_RE = re.compile(r"^(?:part|phần|phan|book|section)\s+(?:[ivxlcdm]+|\d+)\b", re.IGNORECASE)
_BARE_ROMAN_PART_RE = re.compile(
    r"^(?P<rom>(?:X{1,3}(?:IX|IV|V?I{0,3})?|IX|IV|VI{0,3}|I{1,3}))(?:[.:]|\s+[-–—])?\s+[A-ZÀ-Ỹ]"
)
_EXPLICIT_CHAPTER_OR_PART_RE = re.compile(
    r"^(?:chapter|ch\.|chương|chuong|part|phần|phan|unit|module)\s+(?:\d+|[ivxlcdm]+)\b",
    re.IGNORECASE,
)
_BODY_START_STOP_RE = re.compile(
    r"^(?:chapter|ch\.|chương|chuong|part|phần|phan|unit|module)\s+(?:\d+|[ivxlcdm]+)\b|"
    r"^\d+(?:\.|:)?\s+[A-ZÀ-Ỹ]|^introduction\s*$",
    re.IGNORECASE,
)
_CHAPTER_HEADING_RE = re.compile(
    r"^(?:chapter|ch\.|chương|chuong|part|phần|phan|unit|module|lesson|bài|bai)\s+"
    r"(?:\d+|[ivxlcdm]+)(?:\b|[:.\-\s])|"
    r"^(?:appendix|phụ\s+lục|phu\s+luc)(?:\s+[a-z0-9]+)?(?:\b|[:.\-\s])|"
    r"^(?:preface|foreword|introduction|epilogue|references|bibliography|index|glossary|"
    r"lời\s+nói\s+đầu|lời\s+mở\s+đầu|tài\s+liệu\s+tham\s+khảo|chỉ\s+mục)\s*$",
    re.IGNORECASE,
)
_BACK_MATTER_RE = re.compile(
    r"^(?:appendix|appendices|references|bibliography|index|symbol\s+index|glossary|epilogue|afterword|notes|"
    r"further\s+reading|solutions|answers|answer\s+key|colophon|photo\s+credits|versioning\s+history|"
    r"phụ\s+lục|tài\s+liệu\s+tham\s+khảo|chỉ\s+mục|thuật\s+ngữ)\b",
    re.IGNORECASE,
)
_FRONT_MATTER_RE = re.compile(
    r"^(?:cover|title\s+page|half\s+title|copyright|license|dedications?|contributors?|"
    r"contents|table\s+of\s+contents|brief\s+contents|"
    r"list\s+of\s+(?:figures|tables|contributors|abbreviations|acronyms|symbols|boxes|maps|plates|charts)|"
    r"preface|foreword|acknowledg(?:e)?ments?|about\s+(?:the|this)\s+(?:author|book)|"
    r"how\s+to\s+use|summary\s+of\s+notation|notation|"
    r"bìa|mục\s+lục|lời\s+nói\s+đầu|lời\s+tựa|lời\s+cảm\s+ơn)\b",
    re.IGNORECASE,
)
_STANDALONE_PAGE_NUM_RE = re.compile(
    r"^(?:page\s+|trang\s+|p\.?\s*)?[—–\-\|•·\[\(]*\s*(\d{1,4})\s*[—–\-\|•·\]\)]*$",
    re.IGNORECASE,
)
_EDGE_PAGE_NUM_RE = re.compile(
    r"(?:^|\s{2,}|\|\s*|[—–]\s*)(\d{1,4})\s*$|^\s*(\d{1,4})(?:\s{2,}|\s*\||\s*[—–])"
)
_NON_ALNUM_RE = re.compile(r"[^\w\s]+", re.UNICODE)
_CTRL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]+")
_WHITESPACE_RE = re.compile(r"\s+")
_STOPWORDS = frozenset(
    {
        "the", "and", "for", "with", "from", "into", "that", "this", "of", "in", "on", "to", "a", "an",
        "by", "at", "as", "or", "is", "are", "be", "via", "using",
        "và", "của", "các", "những", "trong", "về", "cho", "với", "từ", "đến", "một",
    }
)


# ------------------------------------------------------------------------------
# Path confinement: strictly input/ (read) and book-split/ (write)
# ------------------------------------------------------------------------------


def _get_allowed_subdir_roots(subdir: str, repo_root: Path | None = None) -> list[str]:
    """Return canonical `<repo>/<subdir>` roots (plus `<CWD>/<subdir>` when CWD is inside system temp)."""
    roots: list[str] = []
    seen: set[str] = set()
    r_root = _norm_abs_str(repo_root if repo_root is not None else get_repo_root())
    if r_root:
        cand = _norm_abs_str(os.path.join(r_root, subdir))
        seen.add(cand.lower())
        roots.append(cand)

    cwd = _norm_abs_str(Path.cwd())
    if cwd and _is_within_system_temp(cwd):
        cwd_cand = _norm_abs_str(os.path.join(cwd, subdir))
        if cwd_cand.lower() not in seen:
            seen.add(cwd_cand.lower())
            roots.append(cwd_cand)
    return roots


def resolve_confined_input_pdf(
    raw_pdf_path: str | Path,
    *,
    repo_root: Path | None = None,
) -> Path:
    """Resolve a PDF strictly inside `<repo>/input/` (blocking traversal, UNC, ADS, symlinks, non-PDF)."""
    raw = str(raw_pdf_path or "").strip()
    if not raw:
        raise ValueError("-PdfPath is required.")
    _validate_non_fs_prefix(raw, "-PdfPath")
    assert_local_no_unc_path(raw, "-PdfPath")

    allowed_roots = _get_allowed_subdir_roots("input", repo_root=repo_root)
    abs_pdf = _norm_abs_str(raw)
    matched_root = None
    for root in allowed_roots:
        if abs_pdf.lower().startswith(root.lower() + os.sep):
            matched_root = root
            break
    if not matched_root:
        raise ValueError(
            f"Refusing -PdfPath outside 'input\\' directory (only PDFs inside 'input\\' may be split): {raw}"
        )

    if os.path.lexists(matched_root) and is_reparse_point(matched_root):
        raise ValueError(f"Blocked reparse point (symlink/junction) at input root: {matched_root}")

    rel = abs_pdf[len(matched_root) :].lstrip("\\/")
    probe = matched_root
    for seg in re.split(r"[\\/]+", rel):
        if not seg:
            continue
        probe = os.path.join(probe, seg)
        if not os.path.lexists(probe):
            raise FileNotFoundError(f"Input PDF file not found inside input\\: {raw}")
        if is_reparse_point(probe):
            raise ValueError(f"Blocked reparse point (symlink/junction) in -PdfPath: {probe}")

    p = Path(abs_pdf)
    if not p.is_file():
        raise FileNotFoundError(f"Input PDF file not found: {raw}")
    if p.suffix.lower() != ".pdf":
        raise ValueError(f"Refusing non-PDF input file for -PdfPath: {raw}")
    return p


def resolve_confined_book_split_root(
    raw_out_dir: str | Path,
    *,
    repo_root: Path | None = None,
    create: bool = False,
) -> Path:
    """Resolve output root strictly inside `<repo>/book-split/` (blocking escape and symlinks)."""
    raw = str(raw_out_dir or "book-split").strip() or "book-split"
    _validate_non_fs_prefix(raw, "-OutDir")
    assert_local_no_unc_path(raw, "-OutDir")
    out_full = assert_safe_output_path(raw, label="-OutDir", is_directory=True)
    assert out_full is not None

    allowed_roots = _get_allowed_subdir_roots("book-split", repo_root=repo_root)
    norm_out = _norm_abs_str(out_full)
    matched = False
    for root in allowed_roots:
        r_low = root.lower()
        o_low = norm_out.lower()
        if o_low == r_low or o_low.startswith(r_low + os.sep):
            matched = True
            break
    if not matched:
        raise ValueError(
            f"Refusing -OutDir outside 'book-split\\' directory (split books must be written inside 'book-split\\'): {raw}"
        )
    if create:
        out_full.mkdir(parents=True, exist_ok=True)
    return out_full


def resolve_confined_spec_json(
    raw_spec_path: str | Path,
    *,
    repo_root: Path | None = None,
) -> Path:
    """Resolve `-SpecJson` safely inside workspace (`work\\` or repo root / temp CWD), blocking traversal/symlinks."""
    raw = str(raw_spec_path or "").strip()
    if not raw:
        raise ValueError("-SpecJson is required.")
    _validate_non_fs_prefix(raw, "-SpecJson")
    assert_local_no_unc_path(raw, "-SpecJson")
    abs_spec = _norm_abs_str(raw)

    allowed_roots: list[str] = []
    r_root = _norm_abs_str(repo_root if repo_root is not None else get_repo_root())
    if r_root:
        allowed_roots.append(r_root)
    cwd = _norm_abs_str(Path.cwd())
    if cwd and _is_within_system_temp(cwd) and cwd.lower() not in [a.lower() for a in allowed_roots]:
        allowed_roots.append(cwd)

    matched_root = None
    for root in allowed_roots:
        if abs_spec.lower().startswith(root.lower() + os.sep):
            matched_root = root
            break
    if not matched_root:
        raise ValueError(f"Refusing -SpecJson outside workspace: {raw}")

    rel = abs_spec[len(matched_root) :].lstrip("\\/")
    probe = matched_root
    for seg in re.split(r"[\\/]+", rel):
        if not seg:
            continue
        probe = os.path.join(probe, seg)
        if not os.path.lexists(probe):
            raise FileNotFoundError(f"Spec JSON file not found: {raw}")
        if is_reparse_point(probe):
            raise ValueError(f"Blocked reparse point (symlink/junction) in -SpecJson: {probe}")
    p = Path(abs_spec)
    if not p.is_file():
        raise FileNotFoundError(f"Spec JSON file not found: {raw}")
    return p


def resolve_confined_work_plan_out(
    raw_plan_out: str | Path,
    *,
    repo_root: Path | None = None,
) -> Path:
    """Resolve `-PlanOut` strictly inside `<repo>/work/` as a `.json` file (blocking traversal/symlinks)."""
    raw = str(raw_plan_out or "").strip()
    if not raw:
        raise ValueError("-PlanOut path cannot be empty.")
    _validate_non_fs_prefix(raw, "-PlanOut")
    assert_local_no_unc_path(raw, "-PlanOut")
    out_full = assert_safe_output_path(raw, label="-PlanOut", is_directory=False)
    assert out_full is not None

    allowed_roots = _get_allowed_subdir_roots("work", repo_root=repo_root)
    norm_out = _norm_abs_str(out_full)
    matched = any(norm_out.lower().startswith(root.lower() + os.sep) for root in allowed_roots)
    if not matched:
        raise ValueError(
            f"Refusing -PlanOut outside 'work\\' directory (split plans must be written inside 'work\\'): {raw}"
        )
    if out_full.suffix.lower() != ".json":
        raise ValueError(f"Refusing non-JSON -PlanOut file (must end with '.json'): {raw}")
    return out_full


def _write_plan_out_json(plan_path: Path, suggested_plan: list[dict[str, Any]]) -> None:
    """Write `{\"parts\": suggested_plan}` cleanly as UTF-8 LF inside `work\\`."""
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps({"parts": suggested_plan}, ensure_ascii=False, indent=2) + "\n"
    with plan_path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    print(f"Wrote split plan -> {plan_path} ({len(suggested_plan)} parts)")


def _compact_items_for_stdout(
    items: list[dict[str, Any]],
    *,
    max_items: int = MAX_PLAN_STDOUT_ITEMS,
    max_bytes: int = MAX_PLAN_STDOUT_BYTES,
    head_keep: int = 25,
    tail_keep: int = 25,
) -> tuple[list[dict[str, Any]], bool]:
    """Return full list within limits; otherwise emit head + tail + uncertain/subdivided entries under max_bytes."""
    if not items:
        return [], False
    raw_bytes = len(json.dumps(items, ensure_ascii=False, indent=2).encode("utf-8"))
    if len(items) <= max_items and raw_bytes <= max_bytes:
        return items, False

    n = len(items)
    priority_indices: list[int] = []
    seen: set[int] = set()

    def _add(idx: int) -> None:
        if 0 <= idx < n and idx not in seen:
            seen.add(idx)
            priority_indices.append(idx)

    for i, it in enumerate(items):
        if it.get("confidence") in ("low", "medium"):
            _add(i)
    for i in range(min(head_keep, n)):
        _add(i)
    for i in range(max(0, n - tail_keep), n):
        _add(i)
    for i, it in enumerate(items):
        if it.get("auto_subdivided"):
            _add(i)

    chosen: list[int] = []
    used_bytes = 4
    for idx in priority_indices:
        item_bytes = len(json.dumps(items[idx], ensure_ascii=False, indent=2).encode("utf-8")) + 4
        if chosen and used_bytes + item_bytes > max_bytes:
            continue
        chosen.append(idx)
        used_bytes += item_bytes
    chosen.sort()
    return [items[i] for i in chosen], True


# ------------------------------------------------------------------------------
# Text normalization, scan detection, and page feature extraction
# ------------------------------------------------------------------------------


def _clean_bookmark_title(raw: Any) -> str:
    """Strip embedded control/NUL bytes and normalize whitespace in PDF outlines and text runs."""
    s = _CTRL_CHARS_RE.sub(" ", str(raw or ""))
    return _WHITESPACE_RE.sub(" ", s).strip()


def _normalize_text(text: str, *, strip_accents: bool = False) -> str:
    s = unicodedata.normalize("NFKC", text or "")
    s = s.replace("\u00ad", "")  # soft hyphen
    s = s.replace("đ", "d").replace("Đ", "D") if strip_accents else s
    if strip_accents:
        s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    s = _NON_ALNUM_RE.sub(" ", s.lower())
    return _WHITESPACE_RE.sub(" ", s).strip()


def _slugify_segment(text: str, max_len: int = 48) -> str:
    """Create a clean, portable ASCII-friendly filename slug from a chapter title."""
    s = unicodedata.normalize("NFKC", text or "").strip()
    s = s.replace("đ", "d").replace("Đ", "D")
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").lower()
    if len(s) > max_len:
        s = s[:max_len].rstrip("_")
    return s or "section"


def _detect_scanned_pdf(doc: Any) -> tuple[bool, dict[str, Any]]:
    """Sample pages across the book to detect scanned/image-only PDFs early."""
    total = len(doc)
    if total == 0:
        return True, {"sampled": 0, "text_pages": 0, "text_ratio": 0.0}

    if total <= SCAN_SAMPLE_COUNT:
        indices = list(range(total))
    else:
        lo = max(0, int(total * 0.05))
        hi = min(total - 1, max(lo + 1, int(total * 0.95)))
        step = (hi - lo) / float(SCAN_SAMPLE_COUNT - 1)
        indices = sorted({min(total - 1, int(round(lo + i * step))) for i in range(SCAN_SAMPLE_COUNT)})

    text_pages = 0
    for idx in indices:
        txt = (doc[idx].get_text("text") or "").strip()
        if len(txt) >= MIN_TEXT_CHARS_PER_PAGE:
            text_pages += 1

    ratio = text_pages / float(len(indices)) if indices else 0.0
    is_scanned = ratio < MIN_TEXT_PAGE_RATIO
    return is_scanned, {
        "sampled": len(indices),
        "text_pages": text_pages,
        "text_ratio": round(ratio, 3),
    }


def _extract_page_label_hints(doc: Any) -> dict[str, Any]:
    """Read native PDF PageLabels when present (e.g. Arabic '1' starting at PDF page 17)."""
    hints: dict[str, Any] = {"has_page_labels": False}
    try:
        raw_rules = doc.get_page_labels()
    except Exception:
        return hints
    if not raw_rules:
        return hints

    total = len(doc)
    arabic_first: tuple[int, int] | None = None
    has_non_arabic_prefix = False
    label_to_pdf: dict[str, int] = {}
    for p_idx in range(total):
        try:
            lbl = _clean_bookmark_title(doc[p_idx].get_label() or "")
        except Exception:
            continue
        if not lbl:
            continue
        low = lbl.lower()
        if low not in label_to_pdf:
            label_to_pdf[low] = p_idx + 1
        if arabic_first is None:
            if lbl.isdigit():
                arabic_first = (p_idx + 1, int(lbl))
            else:
                has_non_arabic_prefix = True

    if not label_to_pdf:
        return hints

    hints["has_page_labels"] = True
    hints["rules_count"] = len(raw_rules)
    hints["has_non_arabic_prefix"] = has_non_arabic_prefix
    if arabic_first is not None:
        pdf_p, printed_n = arabic_first
        hints["arabic_start_pdf_page"] = pdf_p
        hints["arabic_start_printed"] = printed_n
        hints["page_label_offset"] = pdf_p - printed_n
    return hints


def _extract_page_lines(page: Any) -> tuple[list[dict[str, Any]], float]:
    """Return structured text lines sorted top-to-bottom plus page height."""
    rect = page.rect
    page_h = max(1.0, float(rect.height))
    page_w = max(1.0, float(rect.width))
    raw = page.get_text("dict")
    lines_out: list[dict[str, Any]] = []
    for block in raw.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            spans = line.get("spans", [])
            if not spans:
                continue
            pieces: list[str] = []
            max_size = 0.0
            weighted_size = 0.0
            char_count = 0
            is_bold = False
            for sp in spans:
                t = sp.get("text", "")
                if not t:
                    continue
                pieces.append(t)
                stripped = t.strip()
                if stripped:
                    sz = float(sp.get("size", 0.0) or 0.0)
                    max_size = max(max_size, sz)
                    weighted_size += sz * len(stripped)
                    char_count += len(stripped)
                    flags = int(sp.get("flags", 0) or 0)
                    font_name = str(sp.get("font", "") or "").lower()
                    if (flags & 16) or ("bold" in font_name) or ("black" in font_name) or ("heavy" in font_name):
                        is_bold = True
            text = _WHITESPACE_RE.sub(" ", "".join(pieces)).strip()
            if not text or char_count == 0:
                continue
            bbox = line.get("bbox", (0.0, 0.0, 0.0, 0.0))
            y0 = float(bbox[1]) / page_h
            y1 = float(bbox[3]) / page_h
            x0 = float(bbox[0]) / page_w
            x1 = float(bbox[2]) / page_w
            lines_out.append(
                {
                    "text": text,
                    "size": weighted_size / float(char_count),
                    "max_size": max_size,
                    "bold": is_bold,
                    "chars": char_count,
                    "y0": y0,
                    "y1": y1,
                    "x0": x0,
                    "x1": x1,
                }
            )
    lines_out.sort(key=lambda it: (round(it["y0"], 4), round(it["x0"], 4)))
    return lines_out, page_h


def _estimate_body_font_size(doc: Any) -> float:
    """Estimate dominant body font size (rounded to 0.5 pt) from sampled pages."""
    total = len(doc)
    sample_n = min(total, 25)
    if sample_n == 0:
        return 10.0
    step = max(1, total // sample_n)
    hist: Counter[float] = Counter()
    for idx in range(0, total, step):
        lines, _ = _extract_page_lines(doc[idx])
        for ln in lines:
            if ln["chars"] >= 15 and 0.10 <= ln["y0"] <= 0.90:
                bucket = round(ln["size"] * 2.0) / 2.0
                if 6.0 <= bucket <= 24.0:
                    hist[bucket] += ln["chars"]
    if not hist:
        return 10.0
    return float(hist.most_common(1)[0][0])


def _extract_book_page_features(doc: Any) -> tuple[list[dict[str, Any]], float]:
    """Single-pass lightweight feature extraction for all pages in the book."""
    body_size = _estimate_body_font_size(doc)
    features: list[dict[str, Any]] = []
    for idx in range(len(doc)):
        lines, _ = _extract_page_lines(doc[idx])
        hf_nums: list[int] = []
        hf_labels: set[str] = set()
        max_font = 0.0
        for ln in lines:
            max_font = max(max_font, ln["max_size"])
            in_band = ln["y0"] <= 0.14 or ln["y1"] >= 0.86
            if in_band:
                txt = ln["text"].strip()
                m_standalone = _STANDALONE_PAGE_NUM_RE.match(txt)
                if m_standalone:
                    val = int(m_standalone.group(1))
                    if 1 <= val <= 9999:
                        hf_nums.append(val)
                else:
                    for m_edge in _EDGE_PAGE_NUM_RE.finditer(txt):
                        raw_n = m_edge.group(1) or m_edge.group(2)
                        if raw_n:
                            val = int(raw_n)
                            if 1 <= val <= 9999:
                                hf_nums.append(val)
                # Also capture chapter-page labels like "2-1", "A-3"
                for tok in re.findall(r"\b(?:[A-Z]|\d{1,2})-\d{1,3}\b", txt):
                    hf_labels.add(tok.lower())

        # Collect prominent lines in top 60% (excluding tiny running headers in top 9%).
        # Keep all larger-than-body headings (up to 16) and cap body-sized bold lines (up to 6)
        # so math/textbook pages full of "Theorem"/"Proof"/"Definition" markers stay compact and fast.
        large_prominent: list[dict[str, Any]] = []
        bold_prominent: list[dict[str, Any]] = []
        top_body: list[str] = []
        for ln in lines:
            if ln["y0"] > 0.60:
                continue
            is_running_head = ln["y0"] < 0.09 and ln["max_size"] <= body_size * 1.10
            if is_running_head:
                continue
            if ln["max_size"] >= body_size * 1.12:
                if len(large_prominent) < 16:
                    large_prominent.append(ln)
            elif ln["bold"] and len(ln["text"]) <= 100:
                if len(bold_prominent) < 6:
                    bold_prominent.append(ln)
            elif len(top_body) < 12:
                top_body.append(ln["text"])

        top_prominent = sorted(large_prominent + bold_prominent, key=lambda it: (round(it["y0"], 4), round(it["x0"], 4)))

        # Merge consecutive prominent lines (handles multi-line chapter titles and "Chapter 2\nTitle")
        def _make_heading_item(text_val: str, size_val: float, bold_val: bool, y0_val: float) -> dict[str, Any]:
            norm = _normalize_text(text_val)
            norm_ascii = _normalize_text(text_val, strip_accents=True)
            return {
                "text": text_val,
                "norm": norm,
                "norm_ascii": norm_ascii,
                "tokens_ascii": frozenset(norm_ascii.split()),
                "size": size_val,
                "bold": bold_val,
                "y0": y0_val,
            }

        merged_headings: list[dict[str, Any]] = [
            _make_heading_item(ln["text"], ln["max_size"], ln["bold"], ln["y0"]) for ln in top_prominent
        ]
        for i in range(len(top_prominent) - 1):
            a = top_prominent[i]
            b = top_prominent[i + 1]
            if (b["y0"] - a["y1"]) <= 0.09:
                comb = f"{a['text']} {b['text']}"
                merged_headings.append(
                    _make_heading_item(comb, max(a["max_size"], b["max_size"]), a["bold"] or b["bold"], a["y0"])
                )
            if i + 2 < len(top_prominent):
                c = top_prominent[i + 2]
                if (b["y0"] - a["y1"]) <= 0.09 and (c["y0"] - b["y1"]) <= 0.09:
                    comb3 = f"{a['text']} {b['text']} {c['text']}"
                    merged_headings.append(
                        _make_heading_item(
                            comb3,
                            max(a["max_size"], b["max_size"], c["max_size"]),
                            a["bold"] or b["bold"] or c["bold"],
                            a["y0"],
                        )
                    )

        # Build compact preview lines (top 12 + bottom 3) for candidate snippets
        head_lines = [ln["text"] for ln in lines[:12]]
        tail_lines = [ln["text"] for ln in lines[-3:]] if len(lines) > 12 else []

        features.append(
            {
                "pdf_page": idx + 1,
                "hf_nums": sorted(set(hf_nums)),
                "hf_labels": hf_labels,
                "headings": merged_headings,
                "top_body_norm": _normalize_text(" ".join(top_body)),
                "top_body_ascii": _normalize_text(" ".join(top_body), strip_accents=True),
                "max_font_pt": round(max_font, 1),
                "has_large_top_heading": any(h["size"] >= body_size * 1.25 and h["y0"] <= 0.45 for h in merged_headings),
                "head_lines": head_lines,
                "tail_lines": tail_lines,
            }
        )
    return features, body_size


# ------------------------------------------------------------------------------
# Tier 0: Embedded PDF Bookmarks validation & primary split-level choice
# ------------------------------------------------------------------------------


def _roman_to_int(tok: str) -> int | None:
    """Convert strict uppercase Roman numeral I..XXXIX to integer, else None."""
    if not tok:
        return None
    vals = {"I": 1, "V": 5, "X": 10}
    total = 0
    prev = 0
    for ch in reversed(tok):
        v = vals.get(ch)
        if v is None:
            return None
        if v < prev:
            total -= v
        else:
            total += v
            prev = v
    return total if 1 <= total <= 39 else None


def _parse_bare_roman_part(title: str) -> int | None:
    """Parse LaTeX-style bare uppercase Roman Part titles like `I Fundamentals`, `II. Methods`."""
    t = (title or "").strip()
    if not t or _PART_LABEL_RE.match(t):
        return None
    m = _BARE_ROMAN_PART_RE.match(t)
    if not m:
        return None
    return _roman_to_int(m.group("rom"))


def _entry_numeric_page(entry: dict[str, Any]) -> int | None:
    if "pdf_page" in entry and entry["pdf_page"] is not None:
        try:
            v = int(entry["pdf_page"])
            return v if v >= 1 else None
        except (TypeError, ValueError):
            return None
    return _parse_printed_page(entry.get("printed_page"))[0]


def _avg_entry_page_gap(entries: list[dict[str, Any]]) -> float | None:
    pages = [p for p in (_entry_numeric_page(e) for e in entries) if p is not None]
    gaps = [p2 - p1 for p1, p2 in zip(pages, pages[1:]) if p2 >= p1]
    if len(gaps) < 2:
        return None
    return sum(gaps) / float(len(gaps))


def _choose_primary_level(entries: list[dict[str, Any]], total_pages: int = 0) -> int:
    """Choose level 1 by default; promote to level 2 when level 1 only holds Part dividers."""
    _ = total_pages
    by_level: Counter[int] = Counter(int(e.get("level", 1)) for e in entries)
    if not by_level:
        return 1
    min_lvl = min(by_level)
    lvl1 = [e for e in entries if int(e.get("level", 1)) == min_lvl]
    lvl2 = [e for e in entries if int(e.get("level", 1)) == min_lvl + 1]
    if not lvl2:
        return min_lvl

    non_fb_lvl1 = [
        e
        for e in lvl1
        if not _FRONT_MATTER_RE.match((e.get("title") or "").strip())
        and not _BACK_MATTER_RE.match((e.get("title") or "").strip())
    ]

    # Case 1: Explicit Part / Section / Book wrappers (e.g. "Part I", "Phần 1"),
    # or unlabeled <=3 top-level wrappers whose level-2 children have chapter-sized spans (>= 8p avg)
    part_like = sum(1 for e in lvl1 if _PART_LABEL_RE.match((e.get("title") or "").strip()))
    if (
        len(non_fb_lvl1) <= 12
        and len(lvl1) <= 20
        and len(lvl2) >= max(4, part_like * 2)
        and part_like >= max(2, len(non_fb_lvl1) // 2)
    ):
        return min_lvl + 1
    if len(lvl1) <= 3 and len(lvl2) >= 6:
        avg_lvl2 = _avg_entry_page_gap(lvl2)
        if avg_lvl2 is not None and avg_lvl2 >= 8.0:
            return min_lvl + 1

    # Case 2: Strict 3-condition structural check for LaTeX-style bare Roman Parts ("I ...", "II ...")
    #   (a) >= 2 entries in lvl1 form an ordered Roman sequence starting at I (1 -> 2 -> ...)
    #   (b) compact top level (<= 8 non-front/back, <= 12 total) and >= 2x as many lvl2 chapters under them
    #   (c) average page span per lvl2 chapter under those Roman Parts >= 8.0 pages
    roman_vals: list[int] = []
    for e in lvl1:
        rv = _parse_bare_roman_part(str(e.get("title") or ""))
        if rv is not None:
            roman_vals.append(rv)
    expected_rom = 1
    for rv in roman_vals:
        if rv == expected_rom:
            expected_rom += 1
    roman_seq_len = expected_rom - 1

    if (
        roman_seq_len >= 2
        and len(non_fb_lvl1) <= 8
        and len(lvl1) <= 12
        and roman_seq_len >= max(2, len(non_fb_lvl1) // 2)
    ):
        roman_lvl2: list[dict[str, Any]] = []
        in_roman_part = False
        for e in entries:
            lvl = int(e.get("level", 1))
            if lvl == min_lvl:
                in_roman_part = _parse_bare_roman_part(str(e.get("title") or "")) is not None
            elif lvl == min_lvl + 1 and in_roman_part:
                roman_lvl2.append(e)
        if len(roman_lvl2) >= max(4, roman_seq_len * 2):
            avg_rom = _avg_entry_page_gap(roman_lvl2)
            if avg_rom is not None and avg_rom >= 8.0:
                return min_lvl + 1

    return min_lvl


def _extract_primary_and_subs(
    entries: list[dict[str, Any]],
    primary_lvl: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract primary chapter list and subsection list, preserving Part dividers and standalone lvl1 front/back."""
    if not entries:
        return [], []
    min_lvl = min(int(e.get("level", 1)) for e in entries)
    if primary_lvl <= min_lvl:
        primaries = [dict(e) for e in entries if int(e.get("level", 1)) == primary_lvl]
        subs = [dict(e) for e in entries if int(e.get("level", 1)) == primary_lvl + 1]
        return primaries, subs

    parent_lvl = primary_lvl - 1
    primaries: list[dict[str, Any]] = []
    subs: list[dict[str, Any]] = []

    parent_titles = [str(e.get("title") or "").strip() for e in entries if int(e.get("level", 1)) == parent_lvl]
    has_labeled_parts = any(
        _PART_LABEL_RE.match(t) or (_parse_bare_roman_part(t) is not None) for t in parent_titles
    )

    idx = 0
    n = len(entries)
    # Any primary-level entries before the first parent_lvl node
    while idx < n and int(entries[idx].get("level", 1)) != parent_lvl:
        lvl = int(entries[idx].get("level", 1))
        if lvl == primary_lvl:
            primaries.append(dict(entries[idx]))
        elif lvl == primary_lvl + 1:
            subs.append(dict(entries[idx]))
        idx += 1

    while idx < n:
        parent = entries[idx]
        idx += 1
        desc: list[dict[str, Any]] = []
        while idx < n and int(entries[idx].get("level", 1)) != parent_lvl:
            desc.append(entries[idx])
            idx += 1

        direct = [d for d in desc if int(d.get("level", 1)) == primary_lvl]
        grand = [d for d in desc if int(d.get("level", 1)) == primary_lvl + 1]
        p_title = str(parent.get("title") or "").strip()
        is_fb = bool(_FRONT_MATTER_RE.match(p_title) or _BACK_MATTER_RE.match(p_title))
        is_labeled_part = bool(_PART_LABEL_RE.match(p_title) or (_parse_bare_roman_part(p_title) is not None))

        if has_labeled_parts:
            # In mixed-level trees (e.g. Chapter 1 "Introduction" at L1 before "Part I"),
            # ONLY unwrap genuine Part wrappers; keep standalone L1 chapters intact and route their L2 children to subs.
            unwrap_parent = bool(direct and is_labeled_part and not is_fb)
        else:
            decimal_sub_cnt = sum(
                1 for d in direct if re.match(r"^\d+\.\d+\b", str(d.get("title") or "").strip())
            )
            looks_like_chapter = bool(
                _EXPLICIT_CHAPTER_OR_PART_RE.match(p_title)
                or re.match(r"^\d+(?:\.|:)?\s+", p_title)
                or re.match(r"^introduction\b", p_title, re.IGNORECASE)
            )
            unwrap_parent = bool(
                direct and not is_fb and not looks_like_chapter and decimal_sub_cnt < max(1, len(direct) // 2)
            )

        if unwrap_parent:
            # Parent is a Part wrapper: emit it as a Part divider so 0-2p dividers absorb cleanly
            # into the first chapter while >2p Part intros remain preserved.
            p_div = dict(parent)
            p_div["is_part_divider"] = True
            primaries.append(p_div)
            primaries.extend(dict(d) for d in direct)
            subs.extend(dict(g) for g in grand)
        else:
            # Standalone lvl1 section (Front Matter, Chapter 1 Introduction, Solutions, Appendix, Index)
            primaries.append(dict(parent))
            subs.extend(dict(d) for d in direct)

    return primaries, subs


def _validate_embedded_toc(raw_toc: list[list[Any]], total_pages: int) -> tuple[bool, list[dict[str, Any]], int]:
    """Validate `doc.get_toc()` and return `(is_valid, normalized_entries, recommended_split_level)`."""
    if not raw_toc or total_pages <= 0:
        return False, [], 1

    cleaned: list[dict[str, Any]] = []
    for item in raw_toc:
        if len(item) < 3:
            continue
        lvl = max(1, int(item[0]))
        title = _clean_bookmark_title(item[1])
        page = int(item[2])
        if not title or page < 1 or page > total_pages:
            continue
        cleaned.append({"level": lvl, "title": title, "pdf_page": page})

    if len(cleaned) < 2:
        return False, [], 1

    distinct_pages = {e["pdf_page"] for e in cleaned}
    if len(distinct_pages) < 2:
        return False, [], 1

    # Check monotonicity across primary-level candidates
    primary_lvl = _choose_primary_level(cleaned, total_pages=total_pages)
    primaries, _ = _extract_primary_and_subs(cleaned, primary_lvl)
    if len(primaries) < 2:
        primaries = cleaned
        primary_lvl = min(e["level"] for e in cleaned)

    non_decreasing = sum(
        1 for i in range(len(primaries) - 1) if primaries[i + 1]["pdf_page"] >= primaries[i]["pdf_page"]
    )
    if len(primaries) > 1 and (non_decreasing / float(len(primaries) - 1)) < 0.85:
        return False, [], 1

    max_p = max(e["pdf_page"] for e in primaries)
    if total_pages >= 20 and max_p < int(total_pages * 0.25):
        return False, [], 1

    # Keep only primary_lvl (plus wrapping Part level above and subsection level below)
    keep_levels = {primary_lvl, primary_lvl + 1}
    if primary_lvl > 1:
        keep_levels.add(primary_lvl - 1)
    filtered = [e for e in cleaned if e["level"] in keep_levels]
    return True, filtered, primary_lvl


# ------------------------------------------------------------------------------
# Tier 1: Printed Table of Contents detection (front 60 pages, 0 tokens)
# ------------------------------------------------------------------------------


def _group_frags_into_visual_rows(
    frags: list[dict[str, Any]],
    *,
    page_h: float,
    col_left: float,
    col_right: float,
) -> list[dict[str, Any]]:
    """Group text fragments within a single column `[col_left, col_right]` into horizontal rows by y-coordinate."""
    if not frags:
        return []
    col_w = max(1.0, col_right - col_left)
    ordered = sorted(frags, key=lambda f: (f["y_mid"], f["x0"]))
    row_groups: list[list[dict[str, Any]]] = []
    row_ymids: list[float] = []
    row_sizes: list[float] = []
    for f in ordered:
        if row_groups:
            tol = max(3.5, 0.42 * max(f["size"], row_sizes[-1]))
            if abs(f["y_mid"] - row_ymids[-1]) <= tol:
                row_groups[-1].append(f)
                n_grp = len(row_groups[-1])
                row_ymids[-1] = ((row_ymids[-1] * (n_grp - 1)) + f["y_mid"]) / float(n_grp)
                row_sizes[-1] = max(row_sizes[-1], f["size"])
                continue
        row_groups.append([f])
        row_ymids.append(f["y_mid"])
        row_sizes.append(f["size"])

    rows: list[dict[str, Any]] = []
    for grp in row_groups:
        grp.sort(key=lambda f: f["x0"])
        parts: list[str] = [grp[0]["text"]]
        for prev_f, cur_f in zip(grp, grp[1:]):
            gap = cur_f["x0"] - prev_f["x1"]
            parts.append("   " if gap >= 18.0 else " ")
            parts.append(cur_f["text"])
        row_text = "".join(parts).strip()
        y0_norm = min(f["y0"] for f in grp) / page_h
        y1_norm = max(f["y1"] for f in grp) / page_h
        max_sz = max(f["max_size"] for f in grp)
        has_dots = bool(_TOC_DOTTED_RE.search(row_text))

        trailing_page = ""
        is_right_aligned_page = False
        if len(grp) >= 2:
            last_f = grp[-1]
            prev_f = grp[-2]
            last_txt = last_f["text"].strip()
            gap_last = last_f["x0"] - prev_f["x1"]
            head_txt = " ".join(f["text"] for f in grp[:-1]).strip()
            rel_x0 = (last_f["x0"] - col_left) / col_w
            if (
                len(head_txt) >= 2
                and _TOC_PAGE_TOKEN_RE.match(last_txt)
                and (gap_last >= 14.0 or rel_x0 >= 0.65 or has_dots)
            ):
                trailing_page = last_txt
                is_right_aligned_page = True

        if not trailing_page:
            m = _TOC_LINE_TRAILING_PAGE_RE.match(row_text)
            if m:
                head_s = m.group("head").strip()
                pg_s = m.group("page").strip()
                if has_dots or (not _WEAK_TOC_HEAD_END_RE.search(head_s)):
                    trailing_page = pg_s
                    if has_dots or "   " in row_text:
                        is_right_aligned_page = True

        rows.append(
            {
                "text": row_text,
                "y0_norm": y0_norm,
                "y1_norm": y1_norm,
                "max_size": max_sz,
                "trailing_page": trailing_page,
                "is_right_aligned_page": is_right_aligned_page,
                "has_dots": has_dots,
            }
        )
    return rows


def _extract_visual_rows(page: Any) -> list[dict[str, Any]]:
    """Reconstruct visual horizontal rows by y-coordinate (handles 1-column AND 2-column printed TOC layouts)."""
    rect = page.rect
    page_h = max(1.0, float(rect.height))
    page_w = max(1.0, float(rect.width))
    raw = page.get_text("dict")
    frags: list[dict[str, Any]] = []
    for block in raw.get("blocks", []):
        if block.get("type") != 0:
            continue
        for line in block.get("lines", []):
            spans = line.get("spans", [])
            if not spans:
                continue
            pieces: list[str] = []
            weighted_size = 0.0
            max_size = 0.0
            char_count = 0
            for sp in spans:
                t = sp.get("text", "")
                if not t:
                    continue
                pieces.append(t)
                stripped = t.strip()
                if stripped:
                    sz = float(sp.get("size", 0.0) or 0.0)
                    max_size = max(max_size, sz)
                    weighted_size += sz * len(stripped)
                    char_count += len(stripped)
            text = _clean_bookmark_title("".join(pieces))
            if not text or char_count == 0:
                continue
            bbox = line.get("bbox", (0.0, 0.0, 0.0, 0.0))
            x0, y0, x1, y1 = float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3])
            frags.append(
                {
                    "text": text,
                    "x0": x0,
                    "y0": y0,
                    "x1": x1,
                    "y1": y1,
                    "y_mid": 0.5 * (y0 + y1),
                    "size": weighted_size / float(char_count),
                    "max_size": max_size,
                }
            )

    if not frags:
        return []

    # Check strictly for a 2-column TOC page (both left half and right half carry independent trailing-page rows
    # separated by a clean vertical gutter near the horizontal middle, with minimal cross-gutter fragments).
    header_frags = [f for f in frags if (f["y0"] / page_h) < 0.08]
    footer_frags = [f for f in frags if (f["y1"] / page_h) > 0.93]
    body_frags = [f for f in frags if 0.08 <= (f["y0"] / page_h) and (f["y1"] / page_h) <= 0.93]

    if len(body_frags) >= 12:
        best_split: tuple[int, float, list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]] | None = None
        for frac in (0.46, 0.48, 0.50, 0.52, 0.54):
            sx = page_w * frac
            left_f = [f for f in body_frags if f["x1"] <= sx + 4.0]
            right_f = [f for f in body_frags if f["x0"] >= sx - 4.0]
            span_f = [f for f in body_frags if f["x0"] < sx - 4.0 and f["x1"] > sx + 4.0]
            if len(left_f) < 6 or len(right_f) < 6:
                continue
            # Allow spanning top heading (e.g. "Table of Contents") plus at most 8% noise
            non_head_span = [f for f in span_f if (f["y0"] / page_h) > 0.18]
            if len(non_head_span) > max(2, int(len(body_frags) * 0.08)):
                continue
            left_rows = _group_frags_into_visual_rows(left_f, page_h=page_h, col_left=0.0, col_right=sx)
            right_rows = _group_frags_into_visual_rows(right_f, page_h=page_h, col_left=sx, col_right=page_w)
            l_toc = sum(1 for r in left_rows if r["trailing_page"])
            r_toc = sum(1 for r in right_rows if r["trailing_page"])
            if l_toc >= 4 and r_toc >= 4:
                score_2col = l_toc + r_toc - len(non_head_span) * 3
                if best_split is None or score_2col > best_split[0]:
                    best_split = (score_2col, sx, left_rows, right_rows, span_f)

        if best_split is not None:
            _, _, left_rows, right_rows, span_f = best_split
            top_span = [f for f in span_f if (f["y0"] / page_h) <= 0.18]
            other_span = [f for f in span_f if (f["y0"] / page_h) > 0.18]
            out_rows: list[dict[str, Any]] = []
            if header_frags or top_span:
                out_rows.extend(
                    _group_frags_into_visual_rows(header_frags + top_span, page_h=page_h, col_left=0.0, col_right=page_w)
                )
            out_rows.extend(left_rows)
            out_rows.extend(right_rows)
            if other_span:
                out_rows.extend(
                    _group_frags_into_visual_rows(other_span, page_h=page_h, col_left=0.0, col_right=page_w)
                )
            if footer_frags:
                out_rows.extend(
                    _group_frags_into_visual_rows(footer_frags, page_h=page_h, col_left=0.0, col_right=page_w)
                )
            return out_rows

    return _group_frags_into_visual_rows(frags, page_h=page_h, col_left=0.0, col_right=page_w)


def _score_toc_page_visual(page: Any) -> tuple[float, int, bool, list[int]]:
    """Score how strongly a PDF page looks like a printed Table of Contents using visual horizontal rows."""
    rows = _extract_visual_rows(page)
    if not rows:
        return 0.0, 0, False, []

    top_rows = [r for r in rows[:6] if r["y0_norm"] <= 0.28]
    has_heading = any(
        _TOC_HEADING_RE.search(r["text"]) and not _NON_TOC_LIST_RE.search(r["text"])
        for r in top_rows
    )

    # Penalize List of Figures / Tables ONLY when it is the page heading (top 2 rows, no trailing page,
    # and no Contents heading above it) — never penalize a Contents entry pointing to "List of figures ... xi".
    is_non_toc_list = False
    if not has_heading:
        top2 = [r for r in rows[:2] if r["y0_norm"] <= 0.22]
        for r in top2:
            if _NON_TOC_LIST_RE.search(r["text"]) and not r["trailing_page"]:
                is_non_toc_list = True
                break

    right_toc_lines = 0
    weak_toc_lines = 0
    dotted_lines = 0
    trailing_ints: list[int] = []
    long_prose_lines = 0

    for r in rows:
        pg_str = r["trailing_page"]
        if pg_str:
            if r["is_right_aligned_page"]:
                right_toc_lines += 1
            else:
                weak_toc_lines += 1
            if r["has_dots"]:
                dotted_lines += 1
            if pg_str.isdigit():
                trailing_ints.append(int(pg_str))
        elif len(r["text"]) >= 75 and not r["text"].endswith((".", ":")):
            long_prose_lines += 1

    toc_lines = right_toc_lines + weak_toc_lines
    inc_pairs = sum(1 for a, b in zip(trailing_ints, trailing_ints[1:]) if 0 <= b - a <= 250)
    score = 0.0
    if has_heading:
        score += 6.0
    score += min(right_toc_lines, 25) * 0.95
    score += min(weak_toc_lines, 25) * 0.45
    score += min(dotted_lines, 15) * 0.5
    if len(trailing_ints) >= 3:
        inc_ratio = inc_pairs / float(len(trailing_ints) - 1)
        if inc_ratio >= 0.55:
            score += 4.5
        elif len(trailing_ints) >= 5 and inc_ratio < 0.35:
            score -= 4.0
    if is_non_toc_list:
        score -= 10.0
    if long_prose_lines >= 6 and right_toc_lines < 3:
        score -= 6.0
    return score, toc_lines, has_heading, trailing_ints


def _score_toc_page(text: str) -> tuple[float, int, bool]:
    """Score plain text for how strongly it looks like a printed Table of Contents."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        return 0.0, 0, False

    has_heading = any(
        _TOC_HEADING_RE.search(ln) and not _NON_TOC_LIST_RE.search(ln)
        for ln in lines[:6]
    )
    is_non_toc_list = False
    if not has_heading:
        for ln in lines[:2]:
            if _NON_TOC_LIST_RE.search(ln) and not _TOC_LINE_TRAILING_PAGE_RE.match(ln):
                is_non_toc_list = True
                break

    toc_lines = 0
    dotted_lines = 0
    trailing_ints: list[int] = []
    long_prose_lines = 0

    for ln in lines:
        m = _TOC_LINE_TRAILING_PAGE_RE.match(ln)
        if m:
            head_s = m.group("head").strip()
            has_dots = bool(_TOC_DOTTED_RE.search(ln))
            if has_dots or (not _WEAK_TOC_HEAD_END_RE.search(head_s)):
                toc_lines += 1
                if has_dots:
                    dotted_lines += 1
                pg_str = m.group("page")
                if pg_str.isdigit():
                    trailing_ints.append(int(pg_str))
        elif len(ln) >= 75 and not ln.endswith((".", ":")):
            long_prose_lines += 1

    inc_pairs = sum(1 for i in range(len(trailing_ints) - 1) if 0 <= trailing_ints[i + 1] - trailing_ints[i] <= 250)
    score = 0.0
    if has_heading:
        score += 6.0
    score += min(toc_lines, 25) * 0.7
    score += min(dotted_lines, 15) * 0.5
    if len(trailing_ints) >= 3 and inc_pairs >= len(trailing_ints) // 2:
        score += 4.0
    if is_non_toc_list:
        score -= 8.0
    if long_prose_lines >= 8 and toc_lines < 4:
        score -= 5.0
    return score, toc_lines, has_heading


def _detect_printed_toc_pages(doc: Any) -> list[int]:
    """Scan up to TOC_SCAN_WINDOW front pages and return 1-based page numbers of the printed TOC."""
    limit = min(len(doc), TOC_SCAN_WINDOW)
    scores: list[tuple[int, float, int, bool, list[int]]] = []
    for idx in range(limit):
        sc, n_lines, has_head, t_ints = _score_toc_page_visual(doc[idx])
        scores.append((idx + 1, sc, n_lines, has_head, t_ints))

    # Find best contiguous run starting at a high-confidence TOC page (preferring heading match)
    strong = [s for s in scores if s[1] >= 5.5 or (s[3] and s[2] >= 2)]
    if not strong:
        return []

    best_run: list[int] = []
    best_total_score = -1.0
    by_page = {s[0]: s for s in scores}

    # Build contiguous runs allowing 1 blank/low bridge page between TOC pages
    visited: set[int] = set()
    for p, sc, n_lines, has_head, p_ints in strong:
        if p in visited:
            continue
        run = [p]
        run_score = sc + (4.0 if has_head else 0.0)
        last_max_int = max(p_ints) if p_ints else None
        cur = p + 1
        gaps = 0
        while cur <= limit and len(run) < MAX_TOC_PAGES_OUT:
            _, c_sc, c_lines, c_head, c_ints = by_page[cur]
            # Stop if we hit List of Figures / List of Tables
            if c_sc < 0:
                break
            continues_nums = bool(
                last_max_int is not None
                and c_ints
                and (last_max_int - 2) <= c_ints[0] <= (last_max_int + 250)
                and c_sc >= 1.8
            )
            if c_sc >= 3.5 or (c_lines >= 4 and c_sc >= 2.5) or continues_nums:
                if gaps == 1:
                    run.append(cur - 1)
                    gaps = 0
                run.append(cur)
                run_score += c_sc
                if c_ints:
                    last_max_int = max(c_ints)
            elif gaps == 0 and cur + 1 <= limit and by_page[cur + 1][1] >= 4.0:
                gaps = 1
            else:
                break
            cur += 1
        visited.update(run)
        if run_score > best_total_score:
            best_total_score = run_score
            best_run = run

    return best_run[:MAX_TOC_PAGES_OUT]


def _extract_bounded_pages_text(
    doc: Any,
    pages_1based: list[int],
    *,
    max_pages: int = MAX_TOC_PAGES_OUT,
    max_bytes: int = MAX_TOC_BYTES_OUT,
) -> tuple[list[dict[str, Any]], bool]:
    """Extract visually row-aligned page text bounded by both page count and UTF-8 byte budget."""
    out: list[dict[str, Any]] = []
    total_bytes = 0
    truncated = False
    for p in pages_1based[:max_pages]:
        if p < 1 or p > len(doc):
            continue
        rows = _extract_visual_rows(doc[p - 1])
        if rows:
            # Collapse long dotted leaders ("......." / ". . . .") to save ~40-50% TOC tokens cleanly
            text = "\n".join(_LONG_DOT_LEADER_RE.sub("   ", r["text"]).strip() for r in rows if r["text"])
        else:
            raw_txt = doc[p - 1].get_text("text") or ""
            cleaned_lines = [_LONG_DOT_LEADER_RE.sub("   ", _clean_bookmark_title(ln)).strip() for ln in raw_txt.splitlines()]
            text = "\n".join(ln for ln in cleaned_lines if ln)
        encoded = text.encode("utf-8")
        if total_bytes + len(encoded) > max_bytes:
            remain = max(0, max_bytes - total_bytes)
            if remain >= 200:
                text = encoded[:remain].decode("utf-8", errors="ignore").rstrip() + "\n... [truncated]"
                out.append({"pdf_page": p, "text": text})
            truncated = True
            break
        out.append({"pdf_page": p, "text": text})
        total_bytes += len(encoded)
    if len(pages_1based) > max_pages:
        truncated = True
    return out, truncated


def _detect_fallback_headings(features: list[dict[str, Any]], body_size: float, exclude_pages: set[int]) -> list[dict[str, Any]]:
    """Tier-2 heuristic: detect prominent chapter/section opening headings across the book."""
    found: list[dict[str, Any]] = []
    for feat in features:
        p = feat["pdf_page"]
        if p in exclude_pages:
            continue
        best: dict[str, Any] | None = None
        for h in feat["headings"]:
            if h["y0"] > 0.45 or h["size"] < body_size * 1.22:
                continue
            if _CHAPTER_HEADING_RE.match(h["text"]):
                if best is None or h["size"] > best["size"]:
                    best = h
        if best is not None:
            found.append(
                {
                    "pdf_page": p,
                    "title": best["text"][:140],
                    "font_pt": round(best["size"], 1),
                }
            )
            if len(found) >= 100:
                break
    return found


# ------------------------------------------------------------------------------
# Split Plan Builder (Front Matter, Auto-Subdivide >100p, Back Matter, 100% QA)
# ------------------------------------------------------------------------------


def _find_best_subsplit_page(
    start_p: int,
    end_p: int,
    target_p: int,
    subsections: list[dict[str, Any]],
    features: list[dict[str, Any]] | None,
    body_size: float,
) -> tuple[int, str, str]:
    """Choose the cleanest split start page near `target_p` inside `(start_p, end_p]`."""
    window = max(5, int((end_p - start_p + 1) * 0.22))
    lo = max(start_p + 1, target_p - window)
    hi = min(end_p, target_p + window)

    # Priority 1: Level-2 subsection boundary closest to target_p
    valid_subs = [s for s in subsections if lo <= int(s["pdf_page"]) <= hi]
    if valid_subs:
        chosen = min(valid_subs, key=lambda s: abs(int(s["pdf_page"]) - target_p))
        return int(chosen["pdf_page"]), "subsection", str(chosen.get("title", ""))

    # Priority 2: Prominent heading near top of page (from extracted page features)
    if features is not None:
        best_p: int | None = None
        best_score = -1.0
        best_title = ""
        for p in range(lo, hi + 1):
            feat = features[p - 1]
            top_h = [h for h in feat["headings"] if h["y0"] <= 0.30 and h["size"] >= body_size * 1.18]
            if not top_h:
                continue
            max_sz = max(h["size"] for h in top_h)
            dist_pen = abs(p - target_p) / float(max(1, window))
            sc = (max_sz / max(1.0, body_size)) - 0.35 * dist_pen
            if sc > best_score:
                best_score = sc
                best_p = p
                best_title = top_h[0]["text"][:80]
        if best_p is not None:
            return best_p, "heading", best_title

    # Priority 3: Balanced midpoint
    return max(start_p + 1, min(end_p, target_p)), "midpoint", ""


def _subdivide_long_chapter(
    base_num: str,
    title: str,
    start_p: int,
    end_p: int,
    max_chapter_pages: int,
    subsections: list[dict[str, Any]],
    features: list[dict[str, Any]] | None,
    body_size: float,
) -> list[dict[str, Any]]:
    """Split a chapter exceeding `max_chapter_pages` into `k = ceil(len / max)` balanced parts."""
    count = end_p - start_p + 1
    if max_chapter_pages <= 0 or count <= max_chapter_pages:
        return [
            {
                "prefix": base_num,
                "title": title,
                "start_page": start_p,
                "end_page": end_p,
                "pages": count,
                "auto_subdivided": False,
            }
        ]

    k = int(math.ceil(count / float(max_chapter_pages)))
    cut_starts: list[int] = [start_p]
    cut_reasons: list[str] = ["chapter_start"]
    cur_start = start_p

    for idx in range(1, k):
        remaining_parts = k - idx + 1
        remaining_pages = end_p - cur_start + 1
        ideal_len = int(round(remaining_pages / float(remaining_parts)))
        target_p = cur_start + ideal_len
        # Ensure neither left nor right exceeds max_chapter_pages where feasible
        min_allowed = max(cur_start + 1, end_p - (k - idx) * max_chapter_pages + 1)
        max_allowed = min(end_p - (k - idx) + 1, cur_start + max_chapter_pages)
        if min_allowed > max_allowed:
            chosen_p = max(cur_start + 1, min(end_p, target_p))
            reason = "midpoint"
        else:
            cand_p, reason, _ = _find_best_subsplit_page(
                cur_start, end_p, target_p, subsections, features, body_size
            )
            if min_allowed <= cand_p <= max_allowed:
                chosen_p = cand_p
            else:
                chosen_p = max(min_allowed, min(max_allowed, target_p))
                reason = "midpoint"
        cut_starts.append(chosen_p)
        cut_reasons.append(reason)
        cur_start = chosen_p

    out_parts: list[dict[str, Any]] = []
    for i, s_p in enumerate(cut_starts):
        e_p = (cut_starts[i + 1] - 1) if i + 1 < len(cut_starts) else end_p
        letter = chr(ord("a") + i) if i < 26 else f"p{i + 1}"
        out_parts.append(
            {
                "prefix": f"{base_num}{letter}",
                "title": f"{title} (Part {i + 1}/{len(cut_starts)})",
                "start_page": s_p,
                "end_page": e_p,
                "pages": e_p - s_p + 1,
                "auto_subdivided": True,
                "split_basis": cut_reasons[i],
            }
        )
    return out_parts


def _is_part_entry(entry: dict[str, Any]) -> bool:
    if entry.get("is_part_divider"):
        return True
    title = str(entry.get("title") or "").strip()
    return bool(_PART_LABEL_RE.match(title))


def _build_split_plan(
    total_pages: int,
    primary_chapters: list[dict[str, Any]],
    all_subsections: list[dict[str, Any]],
    *,
    max_chapter_pages: int = DEFAULT_MAX_CHAPTER_PAGES,
    features: list[dict[str, Any]] | None = None,
    body_size: float = 10.0,
    page_label_hints: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Build a contiguous 1..total_pages split plan with separate Front/Back matter and >100p auto-split."""
    # Sort and deduplicate identical start pages (preferring a real chapter over a same-page Part divider)
    ordered = sorted(
        [c for c in primary_chapters if 1 <= int(c["pdf_page"]) <= total_pages],
        key=lambda c: int(c["pdf_page"]),
    )
    deduped: list[dict[str, Any]] = []
    for ch in ordered:
        p = int(ch["pdf_page"])
        if deduped and int(deduped[-1]["pdf_page"]) == p:
            if _is_part_entry(deduped[-1]) and not _is_part_entry(ch):
                ch_copy = dict(ch)
                ch_copy["absorbed_part_divider"] = True
                deduped[-1] = ch_copy
            continue
        # Absorb 1-2 page Part dividers into the immediately following chapter (never dropping pages)
        if (
            deduped
            and _is_part_entry(deduped[-1])
            and (p - int(deduped[-1]["pdf_page"])) <= 2
            and not _is_part_entry(ch)
        ):
            ch_copy = dict(ch)
            ch_copy["pdf_page"] = int(deduped[-1]["pdf_page"])
            ch_copy.pop("is_part_divider", None)
            ch_copy["absorbed_part_divider"] = True
            deduped[-1] = ch_copy
            continue
        deduped.append(dict(ch))

    if not deduped:
        return []

    # Separate leading front-matter entries into a single clean 00_front_matter section
    first_body_idx = 0
    while first_body_idx < len(deduped) - 1 and _FRONT_MATTER_RE.match(
        str(deduped[first_body_idx].get("title", "")).strip()
    ):
        first_body_idx += 1

    # Safe front-matter anchor lookahead: handles books (Pressbooks, AsciiDoc, DocBook, Word)
    # whose opening bookmark(s) are the book title or short publisher notes BEFORE Contents/Preface/Acknowledgments.
    # Strictly stops before any chapter opener, Part divider, Introduction, or chapter-sized (>=12p) entry.
    max_fm_page = min(40, int(total_pages * 0.15))
    last_fm_anchor: int | None = None
    scan_limit = min(len(deduped) - 1, first_body_idx + 10)
    for idx_fm in range(first_body_idx, scan_limit):
        cand = deduped[idx_fm]
        cand_p = int(cand["pdf_page"])
        if cand_p > max_fm_page:
            break
        if cand.get("is_part_divider") or cand.get("absorbed_part_divider"):
            break
        ct = str(cand.get("title") or "").strip()
        cl = str(cand.get("label") or "").strip()
        if (
            _BODY_START_STOP_RE.match(ct)
            or _BODY_START_STOP_RE.match(cl)
            or (_parse_bare_roman_part(ct) is not None)
        ):
            break
        span = int(deduped[idx_fm + 1]["pdf_page"]) - cand_p
        if _FRONT_MATTER_RE.match(ct):
            last_fm_anchor = idx_fm
        elif span >= 12:
            break
    if last_fm_anchor is not None:
        first_body_idx = last_fm_anchor + 1

    # Strict PageLabels front-matter folding: only when non-Arabic labels (e.g. i..xix) precede Arabic 1
    if page_label_hints and page_label_hints.get("has_non_arabic_prefix"):
        arabic_printed = page_label_hints.get("arabic_start_printed")
        arabic_pdf = int(page_label_hints.get("arabic_start_pdf_page") or 0)
        if arabic_printed == 1 and 2 <= arabic_pdf <= max_fm_page:
            while first_body_idx < len(deduped) - 1:
                cand = deduped[first_body_idx]
                if int(cand["pdf_page"]) >= arabic_pdf:
                    break
                cand_title = str(cand.get("title") or "").strip()
                cand_label = str(cand.get("label") or "").strip()
                if (
                    cand.get("is_part_divider")
                    or cand.get("absorbed_part_divider")
                    or _EXPLICIT_CHAPTER_OR_PART_RE.match(cand_title)
                    or _EXPLICIT_CHAPTER_OR_PART_RE.match(cand_label)
                ):
                    break
                first_body_idx += 1

    body_entries = deduped[first_body_idx:]
    first_body_page = int(body_entries[0]["pdf_page"])

    parts: list[dict[str, Any]] = []
    if first_body_page > 1:
        parts.append(
            {
                "name": "00_front_matter",
                "title": "Front Matter",
                "role": "front_matter",
                "start_page": 1,
                "end_page": first_body_page - 1,
                "pages": first_body_page - 1,
                "auto_subdivided": False,
            }
        )

    num_width = max(2, len(str(len(body_entries))))
    for idx, ch in enumerate(body_entries):
        s_p = int(ch["pdf_page"])
        e_p = (int(body_entries[idx + 1]["pdf_page"]) - 1) if idx + 1 < len(body_entries) else total_pages
        if e_p < s_p:
            continue
        title = str(ch.get("title") or ch.get("label") or f"Chapter {idx + 1}").strip()
        label = str(ch.get("label") or "").strip()
        display_title = f"{label}: {title}" if (label and label.lower() not in title.lower()) else title
        is_back = bool(_BACK_MATTER_RE.match(title)) or bool(_BACK_MATTER_RE.match(label))
        role = "back_matter" if is_back else "chapter"

        chapter_subs = [s for s in all_subsections if s_p < int(s["pdf_page"]) <= e_p]
        base_num = str(idx + 1).zfill(num_width)
        sub_parts = _subdivide_long_chapter(
            base_num,
            display_title,
            s_p,
            e_p,
            max_chapter_pages,
            chapter_subs,
            features,
            body_size,
        )
        for sp in sub_parts:
            slug = _slugify_segment(sp["title"])
            item = {
                "name": f"{sp['prefix']}_{slug}",
                "title": sp["title"],
                "role": role,
                "start_page": sp["start_page"],
                "end_page": sp["end_page"],
                "pages": sp["pages"],
                "auto_subdivided": sp["auto_subdivided"],
            }
            if "split_basis" in sp:
                item["split_basis"] = sp["split_basis"]
            if "confidence" in ch:
                item["confidence"] = ch["confidence"]
            parts.append(item)

    return parts


# ------------------------------------------------------------------------------
# Tier 1 Multi-Signal Alignment Engine (Offset + Title Fuzzy + Monotonic DP)
# ------------------------------------------------------------------------------


def _build_offset_model(
    features: list[dict[str, Any]],
    page_label_hints: dict[str, Any],
    toc_pages: set[int],
) -> dict[str, Any]:
    """Estimate global & piecewise offset (`pdf_page - printed_page`) from running headers/footers."""
    by_page_nums: dict[int, set[int]] = {
        f["pdf_page"]: set(f["hf_nums"]) for f in features if f["pdf_page"] not in toc_pages
    }
    supported_anchors: list[tuple[int, int, int]] = []  # (pdf_page, printed_page, offset)
    offset_counts: Counter[int] = Counter()

    for p, nums in by_page_nums.items():
        for n in nums:
            # Check consecutive or odd/even page neighbors
            supported = (
                ((p - 1) in by_page_nums and (n - 1) in by_page_nums[p - 1])
                or ((p + 1) in by_page_nums and (n + 1) in by_page_nums[p + 1])
                or ((p - 2) in by_page_nums and (n - 2) in by_page_nums[p - 2])
                or ((p + 2) in by_page_nums and (n + 2) in by_page_nums[p + 2])
            )
            if supported:
                off = p - n
                supported_anchors.append((p, n, off))
                offset_counts[off] += 1

    global_offset: int | None = None
    if offset_counts:
        top_off, top_cnt = offset_counts.most_common(1)[0]
        if top_cnt >= 3:
            global_offset = top_off
    if global_offset is None and "page_label_offset" in page_label_hints:
        global_offset = int(page_label_hints["page_label_offset"])

    # Keep anchors consistent with major clusters (>= 2 occurrences) to avoid stray list numbers
    valid_offsets = {off for off, cnt in offset_counts.items() if cnt >= 2}
    clean_anchors = [a for a in supported_anchors if a[2] in valid_offsets]
    clean_anchors.sort(key=lambda a: a[1])  # sort by printed_page

    return {
        "global_offset": global_offset,
        "anchors": clean_anchors,
        "offset_clusters": dict(offset_counts.most_common(5)),
        "supported_anchor_count": len(clean_anchors),
    }


def _predict_pdf_page_from_offset(printed_page: int, offset_model: dict[str, Any], total_pages: int) -> tuple[int | None, bool]:
    """Predict PDF page for `printed_page` using nearest piecewise anchors, returning `(pdf_page, is_anchored)`."""
    anchors: list[tuple[int, int, int]] = offset_model["anchors"]
    if anchors:
        # Exact printed_page match in header/footer anchors
        exact = [a for a in anchors if a[1] == printed_page]
        if exact:
            return exact[0][0], True
        # Find nearest anchor(s) bracketing printed_page
        prev_a = [a for a in anchors if a[1] < printed_page]
        next_a = [a for a in anchors if a[1] > printed_page]
        if prev_a and next_a:
            p_anc = prev_a[-1]
            n_anc = next_a[0]
            # If both brackets share the exact same offset -> rock-solid interpolation
            if p_anc[2] == n_anc[2]:
                cand = printed_page + p_anc[2]
                if 1 <= cand <= total_pages:
                    return cand, True
            # Otherwise pick the closer anchor by printed page distance
            closer = p_anc if (printed_page - p_anc[1]) <= (n_anc[1] - printed_page) else n_anc
            cand = printed_page + closer[2]
            if 1 <= cand <= total_pages:
                return cand, (abs(printed_page - closer[1]) <= 15)
        elif prev_a or next_a:
            closer = prev_a[-1] if prev_a else next_a[0]
            cand = printed_page + closer[2]
            if 1 <= cand <= total_pages:
                return cand, (abs(printed_page - closer[1]) <= 20)

    g_off = offset_model["global_offset"]
    if g_off is not None:
        cand = printed_page + g_off
        if 1 <= cand <= total_pages:
            return cand, False
    return None, False


def _extract_query_tokens(text_ascii: str) -> tuple[str, ...]:
    toks = [t for t in text_ascii.split() if len(t) >= 2 and t not in _STOPWORDS]
    if not toks:
        toks = text_ascii.split()
    return tuple(toks)


def _token_match_score(
    query_norm: str,
    query_ascii: str,
    target_norm: str,
    target_ascii: str,
    *,
    q_tokens: tuple[str, ...] | None = None,
    t_tokens: frozenset[str] | None = None,
) -> float:
    """Compute robust fuzzy match score in [0.0, 1.0] combining token recall and sequence similarity."""
    if not query_norm or not target_norm:
        return 0.0
    if query_norm == target_norm or (query_ascii and query_ascii == target_ascii):
        return 1.0
    if len(query_norm) >= 5 and (query_norm in target_norm or (query_ascii and query_ascii in target_ascii)):
        # Strong containment; slightly discount if target is dramatically longer
        len_ratio = min(1.0, len(query_norm) / float(max(1, len(target_norm))))
        return 0.85 + 0.15 * len_ratio

    qt_list = q_tokens if q_tokens is not None else _extract_query_tokens(query_ascii)
    tt_set = t_tokens if t_tokens is not None else frozenset(target_ascii.split())
    if not qt_list or not tt_set:
        return 0.0

    hits = 0.0
    t_len = len(tt_set)
    for qt in qt_list:
        if qt in tt_set:
            hits += 1.0
        elif len(qt) >= 4 and t_len <= 24:
            q_len = len(qt)
            max_diff = max(2, int(q_len * 0.25))
            q_chars = set(qt)
            best_tok = 0.0
            for tt in tt_set:
                if abs(len(tt) - q_len) > max_diff:
                    continue
                if len(q_chars.intersection(tt)) < 2:
                    continue
                r = difflib.SequenceMatcher(None, qt, tt).ratio()
                if r > best_tok:
                    best_tok = r
                    if best_tok >= 0.95:
                        break
            if best_tok >= 0.82:
                hits += best_tok

    recall = hits / float(len(qt_list))
    # Mathematically, when recall == 0.0 then 0.70*0 + 0.30*seq <= 0.30 (< 0.35 threshold in caller).
    if recall <= 0.0:
        return 0.0
    sm = difflib.SequenceMatcher(None, query_ascii, target_ascii)
    if 0.70 * recall + 0.30 * sm.quick_ratio() < 0.34:
        return 0.0
    return min(1.0, 0.70 * recall + 0.30 * sm.ratio())


def _prepare_entry_query(entry: dict[str, Any]) -> dict[str, Any]:
    """Pre-compute normalized query strings and tokens once per TOC entry before page scanning."""
    raw_title = str(entry.get("title") or "").strip()
    raw_label = str(entry.get("label") or "").strip()
    q_title = _normalize_text(raw_title)
    q_title_a = _normalize_text(raw_title, strip_accents=True)
    q_label = _normalize_text(raw_label)
    q_label_a = _normalize_text(raw_label, strip_accents=True)
    q_full = _normalize_text(f"{raw_label} {raw_title}") if raw_label else q_title
    q_full_a = _normalize_text(f"{raw_label} {raw_title}", strip_accents=True) if raw_label else q_title_a
    return {
        "q_title": q_title,
        "q_title_a": q_title_a,
        "q_title_tokens": _extract_query_tokens(q_title_a) if q_title_a else (),
        "q_label": q_label,
        "q_label_a": q_label_a,
        "q_full": q_full,
        "q_full_a": q_full_a,
        "q_full_tokens": _extract_query_tokens(q_full_a) if q_full_a else (),
    }


def _score_title_on_page(
    entry: dict[str, Any],
    feat: dict[str, Any],
    body_size: float,
    *,
    q_info: dict[str, Any] | None = None,
) -> tuple[float, bool]:
    """Score how well `entry`'s title/label matches prominent headings on page `feat`."""
    qi = q_info if q_info is not None else _prepare_entry_query(entry)
    q_title = qi["q_title"]
    q_title_a = qi["q_title_a"]
    q_title_tokens = qi["q_title_tokens"]
    q_label = qi["q_label"]
    q_label_a = qi["q_label_a"]
    q_full = qi["q_full"]
    q_full_a = qi["q_full_a"]
    q_full_tokens = qi["q_full_tokens"]

    best_score = 0.0
    prominent_hit = False

    for h in feat["headings"]:
        h_tokens = h.get("tokens_ascii")
        s_title = (
            _token_match_score(
                q_title,
                q_title_a,
                h["norm"],
                h["norm_ascii"],
                q_tokens=q_title_tokens,
                t_tokens=h_tokens,
            )
            if q_title
            else 0.0
        )
        s_full = (
            _token_match_score(
                q_full,
                q_full_a,
                h["norm"],
                h["norm_ascii"],
                q_tokens=q_full_tokens,
                t_tokens=h_tokens,
            )
            if q_label
            else 0.0
        )
        raw_sim = max(s_title, s_full)
        if raw_sim < 0.35:
            continue
        if h["size"] >= body_size * 1.22:
            weight = 1.0
            if raw_sim >= 0.65:
                prominent_hit = True
        elif h["size"] >= body_size * 1.10 or h["bold"]:
            weight = 0.82
            if raw_sim >= 0.72:
                prominent_hit = True
        else:
            weight = 0.55
        sc = raw_sim * weight
        if q_label and (q_label_a in h["norm_ascii"]):
            sc = min(1.0, sc + 0.12)
        if sc > best_score:
            best_score = sc

    # Also check label-only prominence (e.g. "Chapter 5" alone on a divider line)
    if best_score < 0.45 and q_label and len(q_label_a) >= 4:
        for h in feat["headings"]:
            if h["size"] >= body_size * 1.22 and q_label_a in h["norm_ascii"]:
                best_score = max(best_score, 0.55)
                prominent_hit = True

    # Weak fallback in top body text (helps when heading font equals body font)
    if best_score < 0.35 and q_title and len(q_title_a) >= 8 and feat["top_body_ascii"]:
        if q_title_a in feat["top_body_ascii"]:
            best_score = max(best_score, 0.32)

    return round(best_score, 3), prominent_hit


def _parse_printed_page(val: Any) -> tuple[int | None, str]:
    """Return `(int_page_or_None, normalized_label_str)`."""
    if val is None:
        return None, ""
    if isinstance(val, int) and val >= 1:
        return val, str(val)
    s = str(val).strip()
    if s.isdigit():
        n = int(s)
        return (n if n >= 1 else None), s
    return None, s.lower()


def _align_entries_dp(
    entries: list[dict[str, Any]],
    features: list[dict[str, Any]],
    body_size: float,
    offset_model: dict[str, Any],
    toc_pages: set[int],
    doc_labels: dict[str, int],
    *,
    min_page: int = 1,
    max_page: int | None = None,
) -> list[dict[str, Any]]:
    """Align TOC entries onto strictly increasing PDF pages using multi-signal dynamic programming."""
    total_pages = len(features)
    hi_page = min(total_pages, max_page if max_page is not None else total_pages)
    lo_page = max(1, min_page)
    if not entries or lo_page > hi_page:
        return []

    # Pre-score candidate pages per entry
    candidates_per_entry: list[list[dict[str, Any]]] = []
    for entry in entries:
        printed_int, printed_lbl = _parse_printed_page(entry.get("printed_page"))
        expected_p: int | None = None
        is_anchored = False
        if printed_int is not None:
            expected_p, is_anchored = _predict_pdf_page_from_offset(printed_int, offset_model, total_pages)
            if expected_p is not None and not (lo_page <= expected_p <= hi_page):
                expected_p = None

        # Exact native PDF page label hit (works for chapter-numbered pages like "2-1" too!)
        label_pdf_p = doc_labels.get(printed_lbl) if printed_lbl else None
        if label_pdf_p is not None and not (lo_page <= label_pdf_p <= hi_page):
            label_pdf_p = None

        # Two-stage title search: scan local offset window first; widen to full book only when
        # no offset prediction exists or the local window lacks a strong heading match (< 0.65).
        q_info = _prepare_entry_query(entry)
        title_hits: list[tuple[float, bool, int]] = []
        scanned_global = False
        if expected_p is not None:
            win_lo = max(lo_page, expected_p - 15)
            win_hi = min(hi_page, expected_p + 15)
            for p in range(win_lo, win_hi + 1):
                if p in toc_pages:
                    continue
                ts, prom = _score_title_on_page(entry, features[p - 1], body_size, q_info=q_info)
                if ts >= 0.30:
                    title_hits.append((ts, prom, p))
            best_local_ts = max((x[0] for x in title_hits), default=0.0)
            if best_local_ts < 0.65:
                title_hits.clear()
                scanned_global = True
        else:
            scanned_global = True

        if scanned_global:
            for p in range(lo_page, hi_page + 1):
                if p in toc_pages:
                    continue
                ts, prom = _score_title_on_page(entry, features[p - 1], body_size, q_info=q_info)
                if ts >= 0.30:
                    title_hits.append((ts, prom, p))
        elif label_pdf_p is not None and label_pdf_p not in toc_pages and not (win_lo <= label_pdf_p <= win_hi):
            ts, prom = _score_title_on_page(entry, features[label_pdf_p - 1], body_size, q_info=q_info)
            if ts >= 0.30:
                title_hits.append((ts, prom, label_pdf_p))

        title_hits.sort(key=lambda x: (-x[0], x[2]))
        title_score_by_p = {p: (ts, prom) for ts, prom, p in title_hits}

        cand_pages: set[int] = set()
        if expected_p is not None:
            for p in range(max(lo_page, expected_p - 12), min(hi_page, expected_p + 12) + 1):
                if p not in toc_pages:
                    cand_pages.add(p)
        if label_pdf_p is not None and label_pdf_p not in toc_pages:
            cand_pages.add(label_pdf_p)
        for _, _, p in title_hits[:12]:
            cand_pages.add(p)
        if not cand_pages:
            # Emergency fallback: sample evenly so DP never starves
            step = max(1, (hi_page - lo_page + 1) // 20)
            for p in range(lo_page, hi_page + 1, step):
                if p not in toc_pages:
                    cand_pages.add(p)

        scored_cands: list[dict[str, Any]] = []
        for p in sorted(cand_pages):
            feat = features[p - 1]
            ts, prom = title_score_by_p.get(p, (0.0, False))
            # Check non-numeric chapter-page label in header/footer (e.g. "2-1")
            hf_label_hit = bool(printed_lbl and not printed_lbl.isdigit() and printed_lbl in feat["hf_labels"])
            exact_hf_num = bool(printed_int is not None and printed_int in feat["hf_nums"])

            off_score = 0.0
            off_diff: int | None = None
            if expected_p is not None:
                off_diff = abs(p - expected_p)
                if off_diff == 0:
                    off_score = 4.2 if is_anchored else 3.2
                elif off_diff == 1:
                    off_score = 2.6 if is_anchored else 2.0
                elif off_diff <= 3:
                    off_score = 1.2
                elif off_diff <= 8:
                    off_score = 0.3
                else:
                    off_score = -0.8

            lbl_score = 2.5 if (label_pdf_p == p or hf_label_hit) else 0.0
            title_pts = ts * (5.5 if prom else 3.5)
            opener_pts = 0.45 if feat["has_large_top_heading"] else 0.0
            hf_bonus = 0.6 if exact_hf_num else 0.0
            unary = off_score + lbl_score + title_pts + opener_pts + hf_bonus

            scored_cands.append(
                {
                    "pdf_page": p,
                    "unary": unary,
                    "title_score": ts,
                    "prominent_title": prom,
                    "off_diff": off_diff,
                    "is_anchored": is_anchored,
                    "exact_hf_num": exact_hf_num,
                    "label_hit": (label_pdf_p == p or hf_label_hit),
                    "expected_p": expected_p,
                }
            )
        candidates_per_entry.append(scored_cands)

    # Dynamic Programming over entries (strictly increasing PDF pages)
    m = len(entries)
    dp: list[list[float]] = []
    back: list[list[int]] = []

    dp.append([c["unary"] for c in candidates_per_entry[0]])
    back.append([-1] * len(candidates_per_entry[0]))

    printed_ints = [_parse_printed_page(e.get("printed_page"))[0] for e in entries]

    for i in range(1, m):
        cur_cands = candidates_per_entry[i]
        prev_cands = candidates_per_entry[i - 1]
        cur_dp = [-1e9] * len(cur_cands)
        cur_back = [-1] * len(cur_cands)
        p_prev_printed = printed_ints[i - 1]
        p_cur_printed = printed_ints[i]
        expected_delta = (
            (p_cur_printed - p_prev_printed)
            if (p_prev_printed is not None and p_cur_printed is not None and p_cur_printed > p_prev_printed)
            else None
        )

        for cj_idx, cj in enumerate(cur_cands):
            pj = cj["pdf_page"]
            best_val = -1e9
            best_pi = -1
            for pi_idx, pi in enumerate(prev_cands):
                prev_p = pi["pdf_page"]
                if pj <= prev_p:
                    continue
                trans = 0.0
                if expected_delta is not None:
                    actual_delta = pj - prev_p
                    delta_err = abs(actual_delta - expected_delta)
                    if delta_err == 0:
                        trans = 3.2
                    elif delta_err == 1:
                        trans = 2.0
                    elif delta_err <= 3:
                        trans = 0.8
                    elif delta_err <= 8:
                        trans = -0.5
                    else:
                        trans = -2.2
                val = dp[i - 1][pi_idx] + cj["unary"] + trans
                if val > best_val:
                    best_val = val
                    best_pi = pi_idx
            # If no strictly increasing predecessor existed in pruned window, allow soft continuation
            if best_pi == -1 and prev_cands:
                best_pi = max(range(len(prev_cands)), key=lambda idx_: dp[i - 1][idx_])
                best_val = dp[i - 1][best_pi] + cj["unary"] - 8.0
            cur_dp[cj_idx] = best_val
            cur_back[cj_idx] = best_pi
        dp.append(cur_dp)
        back.append(cur_back)

    # Backtrack optimal alignment
    best_last = max(range(len(dp[-1])), key=lambda idx_: dp[-1][idx_])
    chosen_indices = [0] * m
    chosen_indices[-1] = best_last
    for i in range(m - 1, 0, -1):
        chosen_indices[i - 1] = back[i][chosen_indices[i]]

    resolved: list[dict[str, Any]] = []
    for i, entry in enumerate(entries):
        cand = candidates_per_entry[i][chosen_indices[i]]
        # Pairwise delta check with neighbor(s) for confidence scoring
        delta_ok = False
        if i > 0 and printed_ints[i] is not None and printed_ints[i - 1] is not None:
            prev_cand = candidates_per_entry[i - 1][chosen_indices[i - 1]]
            exp_d = printed_ints[i] - printed_ints[i - 1]
            act_d = cand["pdf_page"] - prev_cand["pdf_page"]
            if exp_d > 0 and abs(act_d - exp_d) <= 1:
                delta_ok = True
        if i + 1 < m and printed_ints[i] is not None and printed_ints[i + 1] is not None:
            next_cand = candidates_per_entry[i + 1][chosen_indices[i + 1]]
            exp_d = printed_ints[i + 1] - printed_ints[i]
            act_d = next_cand["pdf_page"] - cand["pdf_page"]
            if exp_d > 0 and abs(act_d - exp_d) <= 1:
                delta_ok = True

        ts = cand["title_score"]
        prom = cand["prominent_title"]
        off_diff = cand["off_diff"]
        anchored = cand["is_anchored"]
        label_hit = cand["label_hit"]

        # Classify confidence strictly
        if (
            (ts >= 0.70 and off_diff is not None and off_diff <= 2)
            or (ts >= 0.85 and prom)
            or (label_hit and ts >= 0.55)
            or (off_diff == 0 and anchored and delta_ok)
            or (off_diff == 0 and cand["exact_hf_num"] and delta_ok)
        ):
            confidence = "high"
        elif (
            (off_diff is not None and off_diff <= 1 and (anchored or delta_ok))
            or (ts >= 0.65 and (off_diff is None or off_diff <= 5))
            or label_hit
        ):
            confidence = "medium"
        else:
            confidence = "low"

        # Verify strict monotonicity against previous resolved page
        if resolved and cand["pdf_page"] <= resolved[-1]["pdf_page"]:
            confidence = "low"

        res_item = {
            "label": str(entry.get("label") or "").strip(),
            "title": str(entry.get("title") or "").strip(),
            "printed_page": entry.get("printed_page"),
            "level": int(entry.get("level", 1)),
            "pdf_page": cand["pdf_page"],
            "confidence": confidence,
            "signals": {
                "title_score": ts,
                "prominent_title": prom,
                "offset_diff": off_diff,
                "anchored_offset": anchored,
                "delta_consistent": delta_ok,
            },
        }
        resolved.append(res_item)

    return resolved


def _build_candidate_snippets(
    resolved: list[dict[str, Any]],
    features: list[dict[str, Any]],
    body_size: float,
    toc_pages: set[int],
) -> tuple[list[dict[str, Any]], bool]:
    """Attach bounded verification snippets (<=12 entries x <=5 pages x <=700 chars, <=24 KB total)."""
    uncertain = [r for r in resolved if r["confidence"] == "low"]
    if len(uncertain) < MAX_SNIPPET_ENTRIES:
        meds = [r for r in resolved if r["confidence"] == "medium"]
        uncertain.extend(meds[: max(0, MAX_SNIPPET_ENTRIES - len(uncertain))])

    out: list[dict[str, Any]] = []
    total_bytes = 0
    truncated = False
    total_pages = len(features)

    for item in uncertain[:MAX_SNIPPET_ENTRIES]:
        center = int(item["pdf_page"])
        cand_pages = [
            p
            for p in range(max(1, center - 2), min(total_pages, center + 2) + 1)
            if p not in toc_pages
        ][:MAX_SNIPPET_CANDIDATES]
        page_snips: list[dict[str, Any]] = []
        for p in cand_pages:
            f = features[p - 1]
            lines_txt = "\n".join(f["head_lines"])
            if f["tail_lines"]:
                lines_txt += "\n---\n" + "\n".join(f["tail_lines"])
            if len(lines_txt) > MAX_SNIPPET_CHARS:
                lines_txt = lines_txt[:MAX_SNIPPET_CHARS].rstrip() + "..."
            snip_obj = {
                "pdf_page": p,
                "max_font_pt": f["max_font_pt"],
                "body_font_pt": body_size,
                "hf_nums": f["hf_nums"],
                "excerpt": lines_txt,
            }
            size_b = len(json.dumps(snip_obj, ensure_ascii=False).encode("utf-8"))
            if total_bytes + size_b > MAX_SNIPPET_TOTAL_BYTES:
                truncated = True
                break
            page_snips.append(snip_obj)
            total_bytes += size_b
        if page_snips:
            out.append(
                {
                    "label": item["label"],
                    "title": item["title"],
                    "printed_page": item["printed_page"],
                    "predicted_pdf_page": center,
                    "confidence": item["confidence"],
                    "candidates": page_snips,
                }
            )
        if truncated:
            break

    if len([r for r in resolved if r["confidence"] == "low"]) > MAX_SNIPPET_ENTRIES:
        truncated = True
    return out, truncated


# ------------------------------------------------------------------------------
# Public Action 1: InspectBook
# ------------------------------------------------------------------------------


def inspect_book(
    pdf_path: str | Path,
    *,
    probe_pages: str = "",
    max_chapter_pages: int = DEFAULT_MAX_CHAPTER_PAGES,
    plan_out: str | Path = "",
    max_pages: int = MAX_SPLIT_PAGES,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Inspect a standard PDF book in `input/`: reject scans, read Tier 0 bookmarks or Tier 1 TOC text."""
    target_pdf = resolve_confined_input_pdf(pdf_path, repo_root=repo_root)
    plan_out_path = (
        resolve_confined_work_plan_out(plan_out, repo_root=repo_root)
        if str(plan_out or "").strip()
        else None
    )
    pymupdf = ensure_pymupdf()

    doc = pymupdf.open(str(target_pdf))
    try:
        if doc.needs_pass:
            raise RuntimeError(f"PDF is password-protected/encrypted and cannot be split: {target_pdf}")
        total_pages = len(doc)
        if total_pages == 0:
            raise ValueError(f"PDF has 0 pages: {target_pdf}")
        if max_pages > 0 and total_pages > max_pages:
            raise ValueError(
                f"PDF has {total_pages} pages, exceeding the book-splitter safety limit of {max_pages} pages."
            )

        is_scanned, scan_stats = _detect_scanned_pdf(doc)
        if is_scanned:
            raise ValueError(
                f"SCANNED_PDF: '{target_pdf.name}' appears to be a scanned/image-only PDF "
                f"(text detected on only {scan_stats['text_pages']}/{scan_stats['sampled']} sampled pages). "
                "Smart book splitting only supports standard PDFs with a text layer."
            )

        page_label_hints = _extract_page_label_hints(doc)

        # Explicit -ProbePages mode (allows Agent to fetch additional TOC text window cleanly)
        if probe_pages and probe_pages.strip():
            req_pages = _parse_page_list(probe_pages, total_pages)
            if len(req_pages) > MAX_PROBE_PAGES:
                req_pages = req_pages[:MAX_PROBE_PAGES]
                probe_capped = True
            else:
                probe_capped = False
            pages_text, truncated = _extract_bounded_pages_text(
                doc, req_pages, max_pages=MAX_PROBE_PAGES, max_bytes=MAX_TOC_BYTES_OUT
            )
            payload: dict[str, Any] = {
                "pdf": str(target_pdf),
                "book_stem": target_pdf.stem,
                "total_pages": total_pages,
                "mode": "probe_pages",
                "scan_check": scan_stats,
                "page_labels": page_label_hints,
                "toc_pages": [it["pdf_page"] for it in pages_text],
                "toc_pages_truncated": truncated or probe_capped,
                "toc_pages_text": pages_text,
            }
            _print_book_json("BOOK INSPECT", payload)
            return payload

        # Tier 0: Native PDF Bookmarks / Outlines
        raw_toc = doc.get_toc(simple=True) or []
        toc_ok, norm_toc, primary_lvl = _validate_embedded_toc(raw_toc, total_pages)
        if toc_ok:
            primaries, subs = _extract_primary_and_subs(norm_toc, primary_lvl)
            # Emit compact primary-level bookmarks (plus parent Part level when primary_lvl > 1)
            # while still retaining `subs` internally for >100p chapter auto-subdivision.
            display_toc = [e for e in norm_toc if e["level"] <= primary_lvl]
            bounded_toc: list[dict[str, Any]] = []
            toc_bytes = 0
            toc_truncated = False
            for item in display_toc[:MAX_BOOKMARK_ITEMS]:
                b = len(json.dumps(item, ensure_ascii=False).encode("utf-8"))
                if toc_bytes + b > MAX_BOOKMARK_BYTES:
                    toc_truncated = True
                    break
                bounded_toc.append(item)
                toc_bytes += b
            if len(display_toc) > MAX_BOOKMARK_ITEMS:
                toc_truncated = True

            # Only run heading scan if any chapter exceeds max_chapter_pages without subsections
            need_heading_scan = False
            for i, ch in enumerate(primaries):
                s_p = ch["pdf_page"]
                e_p = (primaries[i + 1]["pdf_page"] - 1) if i + 1 < len(primaries) else total_pages
                if (e_p - s_p + 1) > max_chapter_pages:
                    has_subs = any(s_p < s["pdf_page"] <= e_p for s in subs)
                    if not has_subs:
                        need_heading_scan = True
                        break
            feats, body_sz = _extract_book_page_features(doc) if need_heading_scan else (None, 10.0)
            suggested_plan = _build_split_plan(
                total_pages,
                primaries,
                subs,
                max_chapter_pages=max_chapter_pages,
                features=feats,
                body_size=body_sz,
                page_label_hints=page_label_hints,
            )

            payload = {
                "pdf": str(target_pdf),
                "book_stem": target_pdf.stem,
                "total_pages": total_pages,
                "tier": "tier0_bookmarks",
                "confidence": "high",
                "needs_confirmation": False,
                "scan_check": scan_stats,
                "page_labels": page_label_hints,
                "recommended_split_level": primary_lvl,
                "total_bookmarks_in_pdf": len(raw_toc),
                "bookmarks_count": len(display_toc),
                "subsection_bookmarks_count": len(subs),
                "bookmarks_truncated": toc_truncated,
                "bookmarks": bounded_toc,
                "suggested_plan": suggested_plan,
                "suggested_plan_total_count": len(suggested_plan),
                "suggested_plan_truncated": False,
            }
            stdout_payload = dict(payload)
            if plan_out_path is not None and suggested_plan:
                _write_plan_out_json(plan_out_path, suggested_plan)
                payload["plan_out"] = str(plan_out_path)
                stdout_payload["plan_out"] = str(plan_out_path)
                compact_plan, plan_trunc = _compact_items_for_stdout(suggested_plan)
                if plan_trunc:
                    payload["suggested_plan_truncated"] = True
                    stdout_payload["suggested_plan_truncated"] = True
                    stdout_payload["suggested_plan"] = compact_plan
            print(
                f"Inspected book (Tier 0 bookmarks) -> {target_pdf.name} "
                f"({total_pages} pages, {len(suggested_plan)} planned parts)"
            )
            _print_book_json("BOOK INSPECT", stdout_payload)
            return payload

        # Tier 1: Auto-locate printed Table of Contents in first 60 pages
        detected_toc_pages = _detect_printed_toc_pages(doc)
        if detected_toc_pages:
            pages_text, truncated = _extract_bounded_pages_text(
                doc, detected_toc_pages, max_pages=MAX_TOC_PAGES_OUT, max_bytes=MAX_TOC_BYTES_OUT
            )
            payload = {
                "pdf": str(target_pdf),
                "book_stem": target_pdf.stem,
                "total_pages": total_pages,
                "tier": "tier1_printed_toc",
                "scan_check": scan_stats,
                "page_labels": page_label_hints,
                "toc_pages": [it["pdf_page"] for it in pages_text],
                "toc_pages_truncated": truncated,
                "toc_pages_text": pages_text,
            }
            print(
                f"Inspected book (Tier 1 printed TOC) -> {target_pdf.name} "
                f"({total_pages} pages, TOC pages {payload['toc_pages'][0]}-{payload['toc_pages'][-1]})"
            )
            _print_book_json("BOOK INSPECT", payload)
            return payload

        # Tier 2 Fallback: No bookmarks and no clear printed TOC detected in front 60 pages
        fallback_probe = list(range(1, min(15, total_pages) + 1))
        pages_text, truncated = _extract_bounded_pages_text(
            doc, fallback_probe, max_pages=15, max_bytes=MAX_TOC_BYTES_OUT
        )
        feats, body_sz = _extract_book_page_features(doc)
        headings = _detect_fallback_headings(feats, body_sz, exclude_pages=set())
        payload = {
            "pdf": str(target_pdf),
            "book_stem": target_pdf.stem,
            "total_pages": total_pages,
            "tier": "tier2_no_toc_detected",
            "needs_confirmation": True,
            "scan_check": scan_stats,
            "page_labels": page_label_hints,
            "toc_pages": [it["pdf_page"] for it in pages_text],
            "toc_pages_truncated": truncated,
            "toc_pages_text": pages_text,
            "detected_headings": headings,
        }
        print(
            f"Inspected book (Tier 2 fallback) -> {target_pdf.name} "
            f"({total_pages} pages, {len(headings)} candidate headings detected)"
        )
        _print_book_json("BOOK INSPECT", payload)
        return payload
    finally:
        doc.close()


# ------------------------------------------------------------------------------
# Public Action 2: ResolveSplit
# ------------------------------------------------------------------------------


def resolve_split(
    pdf_path: str | Path,
    spec_json: str | Path,
    *,
    max_chapter_pages: int = DEFAULT_MAX_CHAPTER_PAGES,
    plan_out: str | Path = "",
    max_pages: int = MAX_SPLIT_PAGES,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Resolve AI-parsed TOC entries (`[{label, title, printed_page, level}]`) to real PDF pages."""
    target_pdf = resolve_confined_input_pdf(pdf_path, repo_root=repo_root)
    spec_path = resolve_confined_spec_json(spec_json, repo_root=repo_root)
    plan_out_path = (
        resolve_confined_work_plan_out(plan_out, repo_root=repo_root)
        if str(plan_out or "").strip()
        else None
    )

    raw_spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    if isinstance(raw_spec, list):
        raw_entries = raw_spec
        toc_pages_hint: list[int] = []
    elif isinstance(raw_spec, dict):
        raw_entries = raw_spec.get("entries") or raw_spec.get("chapters") or []
        toc_pages_hint = [int(p) for p in raw_spec.get("toc_pages", []) if str(p).isdigit()]
    else:
        raise ValueError("ResolveSplit spec JSON must be a list of entries or an object with 'entries'.")

    if not raw_entries:
        raise ValueError("ResolveSplit spec JSON contains no TOC entries.")

    entries: list[dict[str, Any]] = []
    for item in raw_entries:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()
        label = str(item.get("label") or "").strip()
        if not title and not label:
            continue
        entries.append(
            {
                "label": label,
                "title": title,
                "printed_page": item.get("printed_page"),
                "level": max(1, int(item.get("level", 1))),
            }
        )
    if not entries:
        raise ValueError("No valid TOC entries found in spec JSON.")

    pymupdf = ensure_pymupdf()
    doc = pymupdf.open(str(target_pdf))
    try:
        if doc.needs_pass:
            raise RuntimeError(f"PDF is password-protected/encrypted and cannot be split: {target_pdf}")
        total_pages = len(doc)
        if max_pages > 0 and total_pages > max_pages:
            raise ValueError(
                f"PDF has {total_pages} pages, exceeding the book-splitter safety limit of {max_pages} pages."
            )
        is_scanned, scan_stats = _detect_scanned_pdf(doc)
        if is_scanned:
            raise ValueError(
                f"SCANNED_PDF: '{target_pdf.name}' appears to be a scanned/image-only PDF "
                f"({scan_stats['text_pages']}/{scan_stats['sampled']} text pages)."
            )

        page_label_hints = _extract_page_label_hints(doc)
        doc_labels: dict[str, int] = {}
        if page_label_hints.get("has_page_labels"):
            for idx in range(total_pages):
                try:
                    lbl = (doc[idx].get_label() or "").strip().lower()
                except Exception:
                    lbl = ""
                if lbl and lbl not in doc_labels:
                    doc_labels[lbl] = idx + 1

        toc_pages_set = set(toc_pages_hint) if toc_pages_hint else set(_detect_printed_toc_pages(doc))
        features, body_size = _extract_book_page_features(doc)
        offset_model = _build_offset_model(features, page_label_hints, toc_pages_set)

        primary_lvl = _choose_primary_level(entries, total_pages=total_pages)
        raw_primaries, _ = _extract_primary_and_subs(entries, primary_lvl)
        # Skip unnumbered Part dividers in DP alignment so they never produce false low-confidence hits
        primary_entries = [
            e
            for e in raw_primaries
            if not (e.get("is_part_divider") and e.get("printed_page") in (None, ""))
        ]
        if not primary_entries:
            primary_entries = entries
            primary_lvl = min(e["level"] for e in entries)

        # Avoid matching printed TOC pages themselves as chapter starts
        min_body_p = (max(toc_pages_set) + 1) if toc_pages_set and max(toc_pages_set) < total_pages else 1

        resolved_primaries = _align_entries_dp(
            primary_entries,
            features,
            body_size,
            offset_model,
            toc_pages_set,
            doc_labels,
            min_page=min_body_p,
            max_page=total_pages,
        )

        # Preserve `is_part_divider` flag on aligned Part entries for 1-2p divider absorption
        for orig_e, res_e in zip(primary_entries, resolved_primaries):
            if orig_e.get("is_part_divider"):
                res_e["is_part_divider"] = True

        # Resolve level-2 subsections scoped strictly within their parent chapter boundaries
        sub_entries = [e for e in entries if e["level"] == primary_lvl + 1]
        resolved_subs: list[dict[str, Any]] = []
        if sub_entries:
            # Partition sub_entries by their position in the original `entries` list
            parent_idx = -1
            subs_by_parent: dict[int, list[dict[str, Any]]] = {}
            for e in entries:
                if e["level"] == primary_lvl:
                    parent_idx += 1
                elif e["level"] == primary_lvl + 1 and parent_idx >= 0:
                    subs_by_parent.setdefault(parent_idx, []).append(e)

            # Map primary_lvl ordinal to resolved_primaries index (skipping non-primary_lvl entries)
            primary_lvl_indices = [
                idx for idx, orig_e in enumerate(primary_entries) if orig_e["level"] == primary_lvl
            ]
            for p_ord, group_subs in subs_by_parent.items():
                if p_ord >= len(primary_lvl_indices):
                    continue
                r_idx = primary_lvl_indices[p_ord]
                ch_start = int(resolved_primaries[r_idx]["pdf_page"])
                ch_end = (
                    int(resolved_primaries[r_idx + 1]["pdf_page"]) - 1
                    if r_idx + 1 < len(resolved_primaries)
                    else total_pages
                )
                if (ch_end - ch_start + 1) <= max_chapter_pages:
                    continue
                sub_res = _align_entries_dp(
                    group_subs,
                    features,
                    body_size,
                    offset_model,
                    toc_pages_set,
                    doc_labels,
                    min_page=ch_start + 1,
                    max_page=ch_end,
                )
                resolved_subs.extend(sub_res)

        suggested_plan = _build_split_plan(
            total_pages,
            resolved_primaries,
            resolved_subs,
            max_chapter_pages=max_chapter_pages,
            features=features,
            body_size=body_size,
            page_label_hints=page_label_hints,
        )

        conf_counts = Counter(r["confidence"] for r in resolved_primaries)
        low_count = conf_counts.get("low", 0)
        med_count = conf_counts.get("medium", 0)
        too_many_low = (low_count > MAX_SNIPPET_ENTRIES) or (
            len(resolved_primaries) > 0 and (low_count / float(len(resolved_primaries))) > 0.50
        )
        needs_confirmation = low_count > 0 or (
            len(resolved_primaries) > 0 and ((low_count + med_count) / float(len(resolved_primaries))) > 0.40
        )

        snippets: list[dict[str, Any]] = []
        snippets_truncated = False
        if (low_count > 0 or med_count > 0) and not too_many_low:
            snippets, snippets_truncated = _build_candidate_snippets(
                resolved_primaries, features, body_size, toc_pages_set
            )

        payload: dict[str, Any] = {
            "pdf": str(target_pdf),
            "book_stem": target_pdf.stem,
            "total_pages": total_pages,
            "body_font_pt": body_size,
            "offset_model": {
                "global_offset": offset_model["global_offset"],
                "supported_anchor_count": offset_model["supported_anchor_count"],
                "offset_clusters": offset_model["offset_clusters"],
            },
            "confidence_summary": {
                "high": conf_counts.get("high", 0),
                "medium": med_count,
                "low": low_count,
            },
            "needs_confirmation": needs_confirmation,
            "too_many_uncertain": too_many_low,
            "resolved_entries": resolved_primaries,
            "resolved_entries_total_count": len(resolved_primaries),
            "resolved_entries_truncated": False,
            "suggested_plan": suggested_plan,
            "suggested_plan_total_count": len(suggested_plan),
            "suggested_plan_truncated": False,
            "verification_snippets": snippets,
            "snippets_truncated": snippets_truncated,
        }
        stdout_payload = dict(payload)
        if plan_out_path is not None and suggested_plan:
            _write_plan_out_json(plan_out_path, suggested_plan)
            payload["plan_out"] = str(plan_out_path)
            stdout_payload["plan_out"] = str(plan_out_path)
            compact_plan, plan_trunc = _compact_items_for_stdout(suggested_plan)
            if plan_trunc:
                payload["suggested_plan_truncated"] = True
                stdout_payload["suggested_plan_truncated"] = True
                stdout_payload["suggested_plan"] = compact_plan
            compact_res, res_trunc = _compact_items_for_stdout(resolved_primaries)
            if res_trunc:
                payload["resolved_entries_truncated"] = True
                stdout_payload["resolved_entries_truncated"] = True
                stdout_payload["resolved_entries"] = compact_res
        print(
            f"Resolved split boundaries -> {target_pdf.name} "
            f"(high={conf_counts.get('high', 0)}, medium={med_count}, low={low_count}, "
            f"planned_parts={len(suggested_plan)})"
        )
        _print_book_json("BOOK RESOLVE", stdout_payload)
        return payload
    finally:
        doc.close()


# ------------------------------------------------------------------------------
# Public Action 3: SplitBook (100% page conservation + safe book-split/ output)
# ------------------------------------------------------------------------------


def _validate_and_normalize_parts(
    raw_parts: list[dict[str, Any]],
    total_pages: int,
    *,
    max_chapter_pages: int = DEFAULT_MAX_CHAPTER_PAGES,
    features: list[dict[str, Any]] | None = None,
    body_size: float = 10.0,
) -> list[dict[str, Any]]:
    """Validate 100% contiguous page conservation (1..total_pages, 0 gaps, 0 overlaps) and enforce <=max_chapter_pages."""
    if not raw_parts:
        raise ValueError("Split plan contains no parts.")

    normalized: list[dict[str, Any]] = []
    for idx, p in enumerate(raw_parts):
        if not isinstance(p, dict):
            raise ValueError(f"Invalid part entry at index {idx}: expected object.")
        if "start_page" not in p or "end_page" not in p:
            raise ValueError(f"Part entry at index {idx} is missing 'start_page' or 'end_page'.")
        s = int(p["start_page"])
        e = int(p["end_page"])
        if s < 1 or e < s or e > total_pages:
            raise ValueError(
                f"Invalid page range ({s}..{e}) at part index {idx} for {total_pages}-page PDF."
            )
        raw_name = str(p.get("name") or p.get("title") or f"part_{idx + 1:02d}").strip()
        normalized.append(
            {
                "name": raw_name,
                "title": str(p.get("title") or raw_name).strip(),
                "start_page": s,
                "end_page": e,
                "allow_over_limit": bool(p.get("allow_over_limit", False)),
                "subsections": p.get("subsections") or [],
            }
        )

    # Verify strict contiguous coverage of 1..total_pages
    if normalized[0]["start_page"] != 1:
        raise ValueError(
            f"Page conservation failed: first part starts at page {normalized[0]['start_page']} instead of 1 "
            "(100% of front-matter pages must be preserved)."
        )
    for i in range(len(normalized) - 1):
        cur_end = normalized[i]["end_page"]
        nxt_start = normalized[i + 1]["start_page"]
        if nxt_start <= cur_end:
            raise ValueError(
                f"Page conservation failed: overlap between part {i + 1} (ends p.{cur_end}) "
                f"and part {i + 2} (starts p.{nxt_start})."
            )
        if nxt_start != cur_end + 1:
            raise ValueError(
                f"Page conservation failed: gap between page {cur_end} and page {nxt_start} "
                "(100% of book pages must be covered)."
            )
    if normalized[-1]["end_page"] != total_pages:
        raise ValueError(
            f"Page conservation failed: last part ends at page {normalized[-1]['end_page']} instead of {total_pages} "
            "(100% of back-matter pages must be preserved)."
        )

    # Safety net: auto-subdivide any part still exceeding max_chapter_pages (unless explicitly opted out)
    final_parts: list[dict[str, Any]] = []
    for part in normalized:
        count = part["end_page"] - part["start_page"] + 1
        if max_chapter_pages > 0 and count > max_chapter_pages and not part["allow_over_limit"]:
            # Preserve numeric prefix if present (e.g. "04_chapter_name" -> base "04", rest "chapter_name")
            m_pre = re.match(r"^(\d+)[_-](.+)$", part["name"])
            base_num = m_pre.group(1) if m_pre else ""
            base_title = part["title"]
            subs = [s for s in part["subsections"] if isinstance(s, dict) and "pdf_page" in s]
            sub_list = _subdivide_long_chapter(
                base_num or "part",
                base_title,
                part["start_page"],
                part["end_page"],
                max_chapter_pages,
                subs,
                features,
                body_size,
            )
            for sp in sub_list:
                slug = _slugify_segment(sp["title"])
                prefix = sp["prefix"] if base_num else f"{part['name']}_{sp['prefix']}"
                final_parts.append(
                    {
                        "name": f"{prefix}_{slug}" if base_num else prefix,
                        "title": sp["title"],
                        "start_page": sp["start_page"],
                        "end_page": sp["end_page"],
                        "pages": sp["pages"],
                    }
                )
        else:
            final_parts.append(
                {
                    "name": part["name"],
                    "title": part["title"],
                    "start_page": part["start_page"],
                    "end_page": part["end_page"],
                    "pages": count,
                }
            )
    return final_parts


def _choose_unique_book_subdir(out_root: Path, book_stem: str) -> tuple[Path, bool]:
    """Create a sanitized, collision-free subdirectory `<out_root>/<book_stem>` (auto-numbered `_2`, `_3`...)."""
    sanitized_leaf, _ = sanitize_output_filename(out_root / f"{book_stem}.pdf")
    clean_stem = sanitized_leaf.stem or "book"
    base_dir = out_root / clean_stem
    if not os.path.lexists(base_dir):
        dest = assert_safe_output_path(base_dir, label="-OutDir", is_directory=True)
        assert dest is not None
        return dest, False

    for idx in range(2, MAX_SUBDIR_COLLISIONS + 1):
        cand = out_root / f"{clean_stem}_{idx}"
        if not os.path.lexists(cand):
            dest = assert_safe_output_path(cand, label="-OutDir", is_directory=True)
            assert dest is not None
            return dest, True
    raise RuntimeError(
        f"Too many output directory collisions under '{out_root}' for '{clean_stem}' (>{MAX_SUBDIR_COLLISIONS})."
    )


def _filter_subdoc_toc(src_toc: list[list[Any]], start_page: int, end_page: int) -> list[list[Any]]:
    """Filter and rebase native bookmarks that fall inside `[start_page, end_page]`."""
    out: list[list[Any]] = []
    min_lvl = None
    for item in src_toc:
        if len(item) < 3:
            continue
        lvl, title, pg = int(item[0]), _clean_bookmark_title(item[1]), int(item[2])
        if not title:
            continue
        if start_page <= pg <= end_page:
            if min_lvl is None or lvl < min_lvl:
                min_lvl = lvl
            out.append([lvl, title, pg - start_page + 1])
    if not out or min_lvl is None:
        return []
    # Normalize minimum level to 1 (PyMuPDF requires TOC hierarchy to start at level 1)
    shift = min_lvl - 1
    normalized: list[list[Any]] = []
    prev_lvl = 0
    for lvl, title, pg in out:
        adj = max(1, lvl - shift)
        if prev_lvl == 0:
            adj = 1
        elif adj > prev_lvl + 1:
            adj = prev_lvl + 1
        normalized.append([adj, title, pg])
        prev_lvl = adj
    return normalized


def split_book(
    pdf_path: str | Path,
    spec_json: str | Path,
    *,
    out_dir: str | Path = "book-split",
    max_chapter_pages: int = DEFAULT_MAX_CHAPTER_PAGES,
    clean_dir: str = "",
    max_pages: int = MAX_SPLIT_PAGES,
    repo_root: Path | None = None,
) -> dict[str, Any]:
    """Execute lossless PDF splitting into `book-split/<book_stem>/` with 100% page conservation."""
    target_pdf = resolve_confined_input_pdf(pdf_path, repo_root=repo_root)
    spec_path = resolve_confined_spec_json(spec_json, repo_root=repo_root)
    out_root = resolve_confined_book_split_root(out_dir, repo_root=repo_root, create=True)

    # Validate -CleanDir upfront before writing any files
    if clean_dir and clean_dir.strip():
        validate_clean_dir(clean_dir, protected_paths=[out_root], repo_root=repo_root)

    raw_spec = json.loads(spec_path.read_text(encoding="utf-8-sig"))
    if isinstance(raw_spec, list):
        raw_parts = raw_spec
    elif isinstance(raw_spec, dict):
        raw_parts = raw_spec.get("parts") or raw_spec.get("suggested_plan") or []
    else:
        raise ValueError("SplitBook spec JSON must be a list of parts or an object with 'parts'.")

    pymupdf = ensure_pymupdf()
    doc = pymupdf.open(str(target_pdf))
    try:
        if doc.needs_pass:
            raise RuntimeError(f"PDF is password-protected/encrypted and cannot be split: {target_pdf}")
        total_pages = len(doc)
        if max_pages > 0 and total_pages > max_pages:
            raise ValueError(
                f"PDF has {total_pages} pages, exceeding the book-splitter safety limit of {max_pages} pages."
            )

        # Check if any part needs heading scan for >max_chapter_pages auto-subdivision
        need_feats = any(
            isinstance(p, dict)
            and "start_page" in p
            and "end_page" in p
            and not p.get("allow_over_limit", False)
            and max_chapter_pages > 0
            and (int(p["end_page"]) - int(p["start_page"]) + 1) > max_chapter_pages
            and not p.get("subsections")
            for p in raw_parts
        )
        feats, body_sz = _extract_book_page_features(doc) if need_feats else (None, 10.0)
        parts = _validate_and_normalize_parts(
            raw_parts,
            total_pages,
            max_chapter_pages=max_chapter_pages,
            features=feats,
            body_size=body_sz,
        )

        # Final 100% conservation assertion after any auto-subdivision
        covered = sum(p["pages"] for p in parts)
        if covered != total_pages:
            raise ValueError(f"Internal page conservation error: covered {covered} != {total_pages}.")

        book_dir, collided = _choose_unique_book_subdir(out_root, target_pdf.stem)
        if collided:
            print(f"Output collision avoided; auto-numbered -> {book_dir}")
        book_dir.mkdir(parents=True, exist_ok=True)

        src_toc = doc.get_toc(simple=True) or []
        pg_width = max(3, len(str(total_pages)))
        written_files: list[dict[str, Any]] = []
        used_names: set[str] = set()

        for part in parts:
            s_p = int(part["start_page"])
            e_p = int(part["end_page"])
            raw_stem = _slugify_segment(part["name"], max_len=64)
            base_fname = f"{raw_stem}_p{s_p:0{pg_width}d}-{e_p:0{pg_width}d}.pdf"
            cand_path, _ = sanitize_output_filename(book_dir / base_fname)
            fname = cand_path.name
            dedup_i = 2
            while fname.lower() in used_names:
                fname = f"{cand_path.stem}_{dedup_i}.pdf"
                dedup_i += 1
            used_names.add(fname.lower())
            out_file = assert_safe_output_path(book_dir / fname, label="SplitPartPdf", is_directory=False)
            assert out_file is not None

            sub_doc = pymupdf.open()
            try:
                sub_doc.insert_pdf(doc, from_page=s_p - 1, to_page=e_p - 1, links=True, annots=True)
                sub_toc = _filter_subdoc_toc(src_toc, s_p, e_p)
                if sub_toc:
                    try:
                        sub_doc.set_toc(sub_toc)
                    except Exception:
                        pass
                sub_doc.save(str(out_file), garbage=3, deflate=True)
            finally:
                sub_doc.close()

            written_files.append(
                {
                    "file": fname,
                    "path": str(out_file),
                    "title": part["title"],
                    "start_page": s_p,
                    "end_page": e_p,
                    "pages": part["pages"],
                    "bytes": out_file.stat().st_size,
                }
            )
    finally:
        doc.close()

    print(
        f"[SPLIT QA PASS] Parts: {len(written_files)} | "
        f"Total pages: {total_pages}/{total_pages} (100% covered, 0 gaps, 0 overlaps)"
    )
    print(f"Split book into -> {book_dir} ({len(written_files)} files, {total_pages} pages)")
    if len(written_files) <= MAX_SPLIT_STDOUT_FILES:
        for wf in written_files:
            print(f"  - {wf['file']} (p.{wf['start_page']}-{wf['end_page']}, {wf['pages']} pages)")
    else:
        head_n = min(40, max(1, (MAX_SPLIT_STDOUT_FILES * 2) // 3))
        tail_n = min(20, max(0, MAX_SPLIT_STDOUT_FILES - head_n))
        for wf in written_files[:head_n]:
            print(f"  - {wf['file']} (p.{wf['start_page']}-{wf['end_page']}, {wf['pages']} pages)")
        omitted = len(written_files) - head_n - tail_n
        if omitted > 0:
            print(f"  ... ({omitted} more files written in {book_dir}) ...")
        if tail_n > 0:
            for wf in written_files[-tail_n:]:
                print(f"  - {wf['file']} (p.{wf['start_page']}-{wf['end_page']}, {wf['pages']} pages)")

    if clean_dir and clean_dir.strip():
        clean_dir_after_outputs(clean_dir, protected_paths=[book_dir], repo_root=repo_root)

    return {
        "out_dir": str(book_dir),
        "total_pages": total_pages,
        "parts": written_files,
    }


_BOOK_JSON_MARKERS: dict[str, tuple[str, str]] = {
    "BOOK INSPECT": ("=== BOOK INSPECT JSON START ===", "=== BOOK INSPECT JSON END ==="),
    "BOOK RESOLVE": ("=== BOOK RESOLVE JSON START ===", "=== BOOK RESOLVE JSON END ==="),
}


def _print_book_json(tag: str, payload: dict[str, Any]) -> None:
    start_marker, end_marker = _BOOK_JSON_MARKERS[tag]
    print(start_marker)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    print(end_marker)
