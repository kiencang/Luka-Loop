"""Split plan builder (separate Front/Back matter, >100p auto-subdivision, 100% page conservation QA)."""

from __future__ import annotations

import math
import re
from typing import Any

from . import constants
from .constants import (
    _BACK_MATTER_INDEX_SUFFIX_RE,
    _BACK_MATTER_RE,
    _BODY_START_STOP_RE,
    _EXPLICIT_CHAPTER_OR_PART_RE,
    _FRONT_MATTER_RE,
    _PART_LABEL_RE,
    _STOPWORDS,
    DEFAULT_MAX_CHAPTER_PAGES,
    _clean_bookmark_title,
    _normalize_text,
    _parse_bare_roman_part,
    _slugify_segment,
)


def _find_heading_y_norm(
    page_num: int,
    title: str,
    *,
    doc: Any = None,
    features: list[dict[str, Any]] | None = None,
) -> float | None:
    """Return normalized vertical start (`0.0=top .. 1.0=bottom`) of `title` on `page_num`, or `None`."""
    q_norm = _normalize_text(title, strip_accents=True)
    if not q_norm:
        return None
    q_toks = [t for t in q_norm.split() if len(t) >= 3 and t not in _STOPWORDS] or q_norm.split()

    if doc is not None and 1 <= page_num <= len(doc):
        pg = doc[page_num - 1]
        h_pg = max(1.0, float(pg.rect.height))
        best_y: float | None = None
        for blk in pg.get_text("dict").get("blocks", []):
            if blk.get("type") != 0:
                continue
            for ln in blk.get("lines", []):
                y0n = float(ln["bbox"][1]) / h_pg
                if y0n < 0.065 or y0n > 0.93:
                    continue
                ltxt = _clean_bookmark_title("".join(sp.get("text", "") for sp in ln.get("spans", [])))
                ln_norm = _normalize_text(ltxt, strip_accents=True)
                if not ln_norm:
                    continue
                if (len(q_norm) >= 5 and q_norm in ln_norm) or ln_norm == q_norm:
                    if best_y is None or y0n < best_y:
                        best_y = y0n
                    continue
                ln_set = set(ln_norm.split())
                if q_toks and (sum(1 for t in q_toks if t in ln_set) / float(len(q_toks))) >= 0.60:
                    if best_y is None or y0n < best_y:
                        best_y = y0n
        return best_y

    if features is not None and 1 <= page_num <= len(features):
        feat = features[page_num - 1]
        best_y = None
        for h in feat.get("headings", []):
            y0n = float(h.get("y0", 0.5))
            if y0n < 0.065 or y0n > 0.93:
                continue
            hn = str(h.get("norm_ascii") or "")
            if not hn:
                continue
            if (len(q_norm) >= 5 and q_norm in hn) or hn == q_norm:
                if best_y is None or y0n < best_y:
                    best_y = y0n
                continue
            h_set = h.get("tokens_ascii") or frozenset(hn.split())
            if q_toks and (sum(1 for t in q_toks if t in h_set) / float(len(q_toks))) >= 0.60:
                if best_y is None or y0n < best_y:
                    best_y = y0n
        return best_y

    return None


def _find_best_subsplit_page(
    start_p: int,
    end_p: int,
    target_p: int,
    subsections: list[dict[str, Any]],
    features: list[dict[str, Any]] | None,
    body_size: float,
    *,
    doc: Any = None,
    min_allowed: int | None = None,
    max_allowed: int | None = None,
) -> tuple[int, str, str]:
    """Choose the cleanest split start page near `target_p` inside `(start_p, end_p]`."""
    window = max(5, int((end_p - start_p + 1) * 0.22))
    lo = max(start_p + 1, target_p - window)
    hi = min(end_p, target_p + window)
    if min_allowed is not None:
        lo = max(lo, min_allowed)
    if max_allowed is not None:
        hi = min(hi, max_allowed)

    # Priority 1: Level-2 subsection boundary inside `[lo, hi]`, strongly preferring subsections
    # that open cleanly near the top of their page (`y <= 0.18..0.30`) over mid/bottom-page starts.
    valid_subs = [s for s in subsections if lo <= int(s["pdf_page"]) <= hi]
    if valid_subs:
        def _sub_cost(sub: dict[str, Any]) -> tuple[float, int]:
            sp = int(sub["pdf_page"])
            dist_norm = abs(sp - target_p) / float(max(1, window))
            y_norm = _find_heading_y_norm(sp, str(sub.get("title") or ""), doc=doc, features=features)
            if y_norm is None:
                y_pen = 0.25
            elif y_norm <= 0.25:
                y_pen = 0.0
            elif y_norm <= 0.38:
                y_pen = 0.25
            elif y_norm <= 0.60:
                y_pen = 0.75
            else:
                y_pen = 1.35
            return (0.60 * dist_norm + y_pen, abs(sp - target_p))

        chosen = min(valid_subs, key=_sub_cost)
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
    *,
    doc: Any = None,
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
                cur_start,
                end_p,
                target_p,
                subsections,
                features,
                body_size,
                doc=doc,
                min_allowed=min_allowed,
                max_allowed=max_allowed,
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
    doc: Any = None,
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
        title = _clean_bookmark_title(
            ch.get("title") or ch.get("label") or f"Chapter {idx + 1}",
            max_chars=constants.MAX_BOOKMARK_TITLE_CHARS,
        ) or f"Chapter {idx + 1}"
        label = _clean_bookmark_title(ch.get("label") or "", max_chars=constants.MAX_BOOKMARK_TITLE_CHARS)
        display_title = f"{label}: {title}" if (label and label.lower() not in title.lower()) else title
        is_unnumbered_back_index = bool(
            s_p >= int(total_pages * 0.65)
            and len(title.split()) <= 6
            and not _EXPLICIT_CHAPTER_OR_PART_RE.match(title)
            and not re.match(r"^\d", title)
            and _BACK_MATTER_INDEX_SUFFIX_RE.match(title)
        )
        is_back = bool(_BACK_MATTER_RE.match(title)) or bool(_BACK_MATTER_RE.match(label)) or is_unnumbered_back_index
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
            doc=doc,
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


def _validate_and_normalize_parts(
    raw_parts: list[dict[str, Any]],
    total_pages: int,
    *,
    max_chapter_pages: int = DEFAULT_MAX_CHAPTER_PAGES,
    features: list[dict[str, Any]] | None = None,
    body_size: float = 10.0,
    doc: Any = None,
) -> list[dict[str, Any]]:
    """Validate 100% contiguous page conservation (1..total_pages, 0 gaps, 0 overlaps) and enforce <=max_chapter_pages."""
    if not raw_parts:
        raise ValueError("Split plan contains no parts.")
    if constants.MAX_SPLIT_PARTS > 0 and len(raw_parts) > constants.MAX_SPLIT_PARTS:
        raise ValueError(
            f"Split plan has {len(raw_parts)} parts, exceeding the safety limit of {constants.MAX_SPLIT_PARTS} "
            "output PDFs (group smaller sections or increase -MaxChapterPages)."
        )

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
        raw_name = _clean_bookmark_title(
            p.get("name") or p.get("title") or f"part_{idx + 1:02d}",
            max_chars=constants.MAX_BOOKMARK_TITLE_CHARS,
        ) or f"part_{idx + 1:02d}"
        normalized.append(
            {
                "name": raw_name,
                "title": _clean_bookmark_title(
                    p.get("title") or raw_name,
                    max_chars=constants.MAX_BOOKMARK_TITLE_CHARS,
                ) or raw_name,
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
                doc=doc,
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
    if constants.MAX_SPLIT_PARTS > 0 and len(final_parts) > constants.MAX_SPLIT_PARTS:
        raise ValueError(
            f"Split plan has {len(final_parts)} parts after auto-subdivision, exceeding the safety limit of "
            f"{constants.MAX_SPLIT_PARTS} output PDFs (group smaller sections or increase -MaxChapterPages)."
        )
    return final_parts
