"""Standardized, versioned benchmark evaluator for `book_splitter`. Dev-only tool.

Separates immutable industry-standard Ground Truth (NISO BITS + W3C EPUB 3 + ICDAR BSE,
schema_version 1.1) from Luka-Loop's operational splitting policy (`SplitPolicy`) via an
explicit Policy Projection layer, and measures 4 orthogonal axes:

  Axis 1 — Printed TOC Detection & Extraction (Tier 1 Stage 1, pure code)
  Axis 2 — Boundary Alignment / ResolveSplit (Tier 1 Stage 2, 100% LLM-independent)
  Axis 3 — End-to-End Split Plan (both Auto Tier 0/1 and Forced Tier 1):
           pure BITS/EPUB Zone Exact & Page Role Acc + Policy-aware Boundary F1 & Clean Subsplit
  Axis 4 — Safety (100% Page Conservation), Visual Guard FP/FN, and Latency

Examples (system Python with PyMuPDF; third-party books never enter git):
  python -X utf8 dev\\eval_book_splitter.py
  python -X utf8 dev\\eval_book_splitter.py --snapshot-out work-dev\\book-pilot\\pilot_snapshot.json --verbose
  python -X utf8 dev\\eval_book_splitter.py --compare work-dev\\book-pilot\\baseline.json
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import hashlib
import json
import math
import statistics
import subprocess
import sys
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "tools" / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import pymupdf  # noqa: E402

from book_splitter.actions import _resolve_entries_on_doc  # noqa: E402
from book_splitter.constants import (  # noqa: E402
    DEFAULT_MAX_CHAPTER_PAGES,
    DEFAULT_MIN_CHAPTER_PAGES,
    MAX_TOC_BYTES_OUT,
    MAX_TOC_PAGES_OUT,
    MIN_PAGES_FOR_TINY_MERGE,
    _clean_bookmark_title,
    _normalize_text,
)
from book_splitter.features import (  # noqa: E402
    _detect_scanned_pdf,
    _extract_book_page_features,
    _extract_page_label_hints,
)
from book_splitter.planner import _build_split_plan  # noqa: E402
from book_splitter.toc import (  # noqa: E402
    _check_toc_page_coverage,
    _detect_garbled_toc_adjacent_pages,
    _detect_printed_toc_pages,
    _extract_bounded_pages_text,
    _extract_primary_and_subs,
    _snap_off_by_one_bookmarks,
    _validate_embedded_toc,
)

EVAL_SCHEMA_VERSION = "1.0"
ZONE_TO_ROLE_DEFAULT = {
    "frontmatter": "front_matter",
    "bodymatter": "chapter",
    "backmatter": "back_matter",
}


# ==============================================================================
# Policy & Fingerprinting
# ==============================================================================


@dataclass(frozen=True)
class SplitPolicy:
    """Operational splitting policy projected onto immutable Ground Truth."""

    name: str = "luka_loop_default"
    min_part_pages: int = DEFAULT_MIN_CHAPTER_PAGES
    max_chapter_pages: int = DEFAULT_MAX_CHAPTER_PAGES
    min_pages_for_tiny_merge: int = MIN_PAGES_FOR_TINY_MERGE
    absorb_part_divider_max: int = 2
    absorb_non_body_divider_max: int = 2
    epilogue_role: str = "chapter"  # "chapter" or "back_matter"
    fold_frontmatter: bool = True
    allow_shared_page_slack: bool = True


def code_fingerprint(book_splitter_dir: Path) -> str:
    """Deterministic SHA-256 fingerprint of all Python files in `tools/src/book_splitter/`."""
    h = hashlib.sha256()
    for path in sorted(book_splitter_dir.glob("*.py")):
        rel = path.relative_to(book_splitter_dir).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(path.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def dataset_fingerprint(truth_files: list[Path]) -> str:
    """Deterministic SHA-256 fingerprint of all evaluated Ground Truth JSON files."""
    h = hashlib.sha256()
    for path in sorted(truth_files, key=lambda p: p.name):
        h.update(path.name.encode("utf-8"))
        h.update(b"\0")
        h.update(path.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


def git_info(repo_root: Path) -> tuple[str, bool]:
    """Return `(short_commit_hash, is_dirty)` or `('unknown', False)`."""
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(repo_root),
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        status = subprocess.check_output(
            ["git", "status", "--porcelain", "--", "tools/src/book_splitter"],
            cwd=str(repo_root),
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return commit or "unknown", bool(status)
    except Exception:
        return "unknown", False


# ==============================================================================
# Policy Projection (Ground Truth -> Expected Boundaries & Zone Maps)
# ==============================================================================


@dataclass
class BoundarySlot:
    """One expected structural boundary after Policy Projection."""

    slot_id: str
    kind: str  # "zone_cut" | "mandatory_cut" | "divider_cut" | "tiny_bridge_cut"
    canonical_page: int
    accepted_pages: set[int]
    optional_extra_pages: set[int]
    label: str
    mandatory: bool = True


@dataclass
class ProjectedTruth:
    """Policy-free zone map + Policy-projected boundary expectations for one book."""

    total_pages: int
    page_allowed_roles: list[set[str]]  # 1-indexed via [p - 1]
    front_to_body_allowed: set[int] | None
    body_to_back_allowed: set[int] | None
    mandatory_slots: list[BoundarySlot]
    optional_pages: set[int]
    long_units: list[dict[str, Any]]  # units with len > policy.max_chapter_pages
    effective_units: list[dict[str, Any]]


def _unit_role(unit: dict[str, Any], policy: SplitPolicy) -> str:
    z = str(unit["zone"])
    st = str(unit.get("semantic_type") or "")
    if st == "epilogue" and policy.epilogue_role in ("chapter", "back_matter"):
        return policy.epilogue_role
    return ZONE_TO_ROLE_DEFAULT[z]


def _is_absorbable_divider(
    u: dict[str, Any],
    nxt: dict[str, Any] | None,
    policy: SplitPolicy,
) -> bool:
    if nxt is None:
        return False
    length = int(u["end_page"]) - int(u["start_page"]) + 1
    st = str(u.get("semantic_type") or "")
    if st == "part" and bool(u.get("is_divider_only")) and length <= policy.absorb_part_divider_max:
        return _unit_role(u, policy) == _unit_role(nxt, policy)
    if (
        u.get("zone") == "backmatter"
        and st == "back_other"
        and length <= policy.absorb_non_body_divider_max
        and nxt.get("parent_id") == u.get("id")
    ):
        return _unit_role(u, policy) == _unit_role(nxt, policy)
    return False


def _accepted_start_pages(u: dict[str, Any], total_pages: int, policy: SplitPolicy) -> set[int]:
    sp = int(u["start_page"])
    out = {sp}
    if policy.allow_shared_page_slack and bool(u.get("shared_start_page")) and sp < total_pages:
        out.add(sp + 1)
    return out


def project_ground_truth(truth: dict[str, Any], policy: SplitPolicy) -> ProjectedTruth:
    """Derive pure BITS/EPUB zone maps AND Luka-Loop Policy Projection expectations."""
    total_pages = int(truth["total_pages"])
    units: list[dict[str, Any]] = list(truth["units"])

    # 1. Per-page allowed roles (handles shared_start_page across zone boundaries cleanly)
    page_allowed_roles: list[set[str]] = [set() for _ in range(total_pages)]
    for u in units:
        role = _unit_role(u, policy)
        for p in range(int(u["start_page"]), int(u["end_page"]) + 1):
            page_allowed_roles[p - 1].add(role)

    # 2. Pure zone boundary allowed sets
    first_body_u = next((u for u in units if _unit_role(u, policy) == "chapter"), None)
    first_back_u = next((u for u in units if _unit_role(u, policy) == "back_matter"), None)
    has_front = any(_unit_role(u, policy) == "front_matter" for u in units)

    front_to_body_allowed: set[int] | None = None
    if has_front and first_body_u is not None:
        front_to_body_allowed = _accepted_start_pages(first_body_u, total_pages, policy)
        # If first body unit is an absorbable Part divider, also accept its start (never drop body start)
        # Note: standard body starts at the Part divider itself, so first_body_u.start_page is primary.

    body_to_back_allowed: set[int] | None = None
    if first_back_u is not None:
        body_to_back_allowed = _accepted_start_pages(first_back_u, total_pages, policy)

    # 3. Build non-front effective units (collapsing <=2p dividers into their first child)
    non_front = [u for u in units if _unit_role(u, policy) != "front_matter"] if policy.fold_frontmatter else units
    effective: list[dict[str, Any]] = []
    i = 0
    while i < len(non_front):
        u = non_front[i]
        nxt = non_front[i + 1] if i + 1 < len(non_front) else None
        if _is_absorbable_divider(u, nxt, policy):
            assert nxt is not None
            div_acc = _accepted_start_pages(u, total_pages, policy)
            child_acc = _accepted_start_pages(nxt, total_pages, policy)
            effective.append(
                {
                    "id": f"{u['id']}+{nxt['id']}",
                    "role": _unit_role(nxt, policy),
                    "title": nxt["title"],
                    "start_page": int(u["start_page"]),
                    "end_page": int(nxt["end_page"]),
                    "pages": int(nxt["end_page"]) - int(u["start_page"]) + 1,
                    "accepted_starts": div_acc | child_acc,
                    "optional_extras": child_acc,
                    "had_divider": True,
                    "shared_start_page": bool(u.get("shared_start_page")),
                    "source_units": [u, nxt],
                }
            )
            i += 2
        else:
            acc = _accepted_start_pages(u, total_pages, policy)
            effective.append(
                {
                    "id": str(u["id"]),
                    "role": _unit_role(u, policy),
                    "title": u["title"],
                    "start_page": int(u["start_page"]),
                    "end_page": int(u["end_page"]),
                    "pages": int(u["end_page"]) - int(u["start_page"]) + 1,
                    "accepted_starts": acc,
                    "optional_extras": set(),
                    "had_divider": False,
                    "shared_start_page": bool(u.get("shared_start_page")),
                    "source_units": [u],
                }
            )
            i += 1

    # 4. Build mandatory & optional boundary slots across effective units
    tiny_merge_active = (
        policy.min_part_pages > 1 and total_pages >= policy.min_pages_for_tiny_merge
    )
    mandatory_slots: list[BoundarySlot] = []
    optional_pages: set[int] = set()

    # Track divider internal child starts as optional extras (not FP if kept separate)
    for eu in effective:
        optional_pages.update(eu["optional_extras"])

    # Zone boundary slot: front_matter -> first non-front unit
    if has_front and effective:
        e0 = effective[0]
        mandatory_slots.append(
            BoundarySlot(
                slot_id=f"zone_front_body:{e0['id']}",
                kind="zone_cut",
                canonical_page=int(e0["start_page"]),
                accepted_pages=set(e0["accepted_starts"]),
                optional_extra_pages=set(e0["optional_extras"]),
                label=f"front->{e0['role']}: {e0['title']}",
            )
        )

    # Walk effective units per contiguous role segment (chapter segment, back_matter segment)
    seg_start = 0
    while seg_start < len(effective):
        seg_role = effective[seg_start]["role"]
        seg_end = seg_start
        while seg_end + 1 < len(effective) and effective[seg_end + 1]["role"] == seg_role:
            seg_end += 1

        # Zone transition into this segment from previous segment (e.g. chapter -> back_matter)
        if seg_start > 0:
            e_first = effective[seg_start]
            mandatory_slots.append(
                BoundarySlot(
                    slot_id=f"zone_{effective[seg_start - 1]['role']}_{seg_role}:{e_first['id']}",
                    kind="zone_cut",
                    canonical_page=int(e_first["start_page"]),
                    accepted_pages=set(e_first["accepted_starts"]),
                    optional_extra_pages=set(e_first["optional_extras"]),
                    label=f"{effective[seg_start - 1]['role']}->{seg_role}: {e_first['title']}",
                )
            )

        seg = effective[seg_start : seg_end + 1]
        if not tiny_merge_active:
            for k in range(1, len(seg)):
                ek = seg[k]
                mandatory_slots.append(
                    BoundarySlot(
                        slot_id=f"cut:{ek['id']}",
                        kind="divider_cut" if ek["had_divider"] else "mandatory_cut",
                        canonical_page=int(ek["start_page"]),
                        accepted_pages=set(ek["accepted_starts"]),
                        optional_extra_pages=set(ek["optional_extras"]),
                        label=ek["title"],
                    )
                )
        else:
            # Partition segment around substantial (>= min_part_pages) units so tiny units
            # may merge backward OR forward (or stay separate), while two substantial units
            # can NEVER merge together without at least one cut between them.
            big_indices = [k for k, ek in enumerate(seg) if int(ek["pages"]) >= policy.min_part_pages]
            # Leading tiny units before first substantial unit:
            # If the combined leading run is itself >= min_part_pages, it can stand as its own
            # part and must be separated from seg[first_big] (tiny_bridge_cut); otherwise it may
            # legitimately merge forward into seg[first_big] (purely optional).
            first_big = big_indices[0] if big_indices else len(seg)
            if first_big > 0 and first_big < len(seg):
                lead_pages = sum(int(seg[k]["pages"]) for k in range(first_big))
                lead_acc: set[int] = set()
                for k in range(1, first_big + 1):
                    lead_acc.update(seg[k]["accepted_starts"])
                if lead_pages >= policy.min_part_pages:
                    er = seg[first_big]
                    mandatory_slots.append(
                        BoundarySlot(
                            slot_id=f"leading:{seg[0]['id']}..{er['id']}",
                            kind="tiny_bridge_cut",
                            canonical_page=int(er["start_page"]),
                            accepted_pages=lead_acc,
                            optional_extra_pages=lead_acc,
                            label=f"sep(leading {seg[0]['title']}.. | {er['title']})",
                        )
                    )
                optional_pages.update(lead_acc)
            elif first_big == len(seg):
                for k in range(1, len(seg)):
                    optional_pages.update(seg[k]["accepted_starts"])
            # Trailing tiny units after last substantial unit:
            # Symmetrically require a separation cut if the trailing run totals >= min_part_pages.
            if big_indices:
                last_big = big_indices[-1]
                if last_big + 1 < len(seg):
                    trail_pages = sum(int(seg[k]["pages"]) for k in range(last_big + 1, len(seg)))
                    trail_acc: set[int] = set()
                    for k in range(last_big + 1, len(seg)):
                        trail_acc.update(seg[k]["accepted_starts"])
                    if trail_pages >= policy.min_part_pages:
                        el = seg[last_big]
                        mandatory_slots.append(
                            BoundarySlot(
                                slot_id=f"trailing:{el['id']}..{seg[-1]['id']}",
                                kind="tiny_bridge_cut",
                                canonical_page=int(seg[last_big + 1]["start_page"]),
                                accepted_pages=trail_acc,
                                optional_extra_pages=trail_acc,
                                label=f"sep({el['title']} | trailing {seg[last_big + 1]['title']}..)",
                            )
                        )
                    optional_pages.update(trail_acc)
            # Pairs of consecutive substantial units (big_indices[b], big_indices[b+1])
            for b in range(len(big_indices) - 1):
                i_left = big_indices[b]
                i_right = big_indices[b + 1]
                if i_right == i_left + 1:
                    # Directly adjacent substantial units -> strictly mandatory cut
                    er = seg[i_right]
                    mandatory_slots.append(
                        BoundarySlot(
                            slot_id=f"cut:{er['id']}",
                            kind="divider_cut" if er["had_divider"] else "mandatory_cut",
                            canonical_page=int(er["start_page"]),
                            accepted_pages=set(er["accepted_starts"]),
                            optional_extra_pages=set(er["optional_extras"]),
                            label=er["title"],
                        )
                    )
                else:
                    # Tiny bridge unit(s) between i_left and i_right:
                    # Any cut in [i_left+1 .. i_right] separates i_left from i_right cleanly;
                    # additional cuts within the bridge are optional (not FP).
                    bridge_acc: set[int] = set()
                    for k in range(i_left + 1, i_right + 1):
                        bridge_acc.update(seg[k]["accepted_starts"])
                    er = seg[i_right]
                    mandatory_slots.append(
                        BoundarySlot(
                            slot_id=f"bridge:{seg[i_left]['id']}..{er['id']}",
                            kind="tiny_bridge_cut",
                            canonical_page=int(er["start_page"]),
                            accepted_pages=bridge_acc,
                            optional_extra_pages=bridge_acc,
                            label=f"sep({seg[i_left]['title']} | {er['title']})",
                        )
                    )
                    optional_pages.update(bridge_acc)

        seg_start = seg_end + 1

    # 5. Long units (> max_chapter_pages) for subsplit quality scoring
    long_units = [
        u
        for u in units
        if u["zone"] in ("bodymatter", "backmatter")
        and (int(u["end_page"]) - int(u["start_page"]) + 1) > policy.max_chapter_pages
    ]

    return ProjectedTruth(
        total_pages=total_pages,
        page_allowed_roles=page_allowed_roles,
        front_to_body_allowed=front_to_body_allowed,
        body_to_back_allowed=body_to_back_allowed,
        mandatory_slots=mandatory_slots,
        optional_pages=optional_pages,
        long_units=long_units,
        effective_units=effective,
    )


# ==============================================================================
# Ground Truth TOC Spec Builder (Single Source of Truth -> ResolveSplit input)
# ==============================================================================


def build_gt_toc_entries(truth: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract clean ResolveSplit TOC entries directly from `truth['units']` (`in_printed_toc=True`)."""
    entries: list[dict[str, Any]] = []
    for u in truth["units"]:
        if not u.get("in_printed_toc"):
            continue
        toc_title = str(u.get("toc_title") or u.get("title") or "").strip()
        toc_label = str(u.get("toc_label") or "").strip()
        printed_p = u.get("toc_printed_page") if "toc_printed_page" in u else u.get("printed_page")
        lvl = int(u.get("level", 1))
        entries.append(
            {
                "label": toc_label,
                "title": toc_title,
                "printed_page": printed_p,
                "level": lvl,
                "_gt_unit_id": u["id"],
                "_gt_start_page": int(u["start_page"]),
                "_gt_shared_start": bool(u.get("shared_start_page")),
                "_gt_printed_page": u.get("printed_page"),
                "_gt_toc_printed_page": printed_p,
                "_gt_semantic_type": u.get("semantic_type"),
                "_gt_is_divider_only": bool(u.get("is_divider_only", False)),
            }
        )
        # Include printed-TOC subsections for long units (>60p) when marked in_printed_toc
        for sub in u.get("subsections") or []:
            if sub.get("in_printed_toc"):
                entries.append(
                    {
                        "label": str(sub.get("toc_label") or "").strip(),
                        "title": str(sub.get("toc_title") or sub.get("title") or "").strip(),
                        "printed_page": sub.get("toc_printed_page", sub.get("printed_page")),
                        "level": lvl + int(sub.get("sub_depth", 1)),
                        "_gt_unit_id": f"{u['id']}::sub",
                        "_gt_start_page": int(sub["start_page"]),
                        "_gt_shared_start": False,
                        "_gt_is_sub": True,
                    }
                )
    return entries


# ==============================================================================
# Direct Production-Code Pipeline Runners (no input/ confinement bypass needed)
# ==============================================================================


def run_tier0_on_doc(doc: Any, *, max_chapter_pages: int) -> dict[str, Any] | None:
    """Run exact Tier 0 pipeline from `book_splitter.actions.inspect_book`. Returns None if Tier 0 rejects."""
    total_pages = len(doc)
    raw_toc = doc.get_toc(simple=True) or []
    toc_ok, norm_toc, primary_lvl = _validate_embedded_toc(raw_toc, total_pages)
    if not toc_ok:
        return None
    page_label_hints = _extract_page_label_hints(doc)
    primaries, subs = _extract_primary_and_subs(norm_toc, primary_lvl)
    primaries = _snap_off_by_one_bookmarks(doc, primaries, subs, total_pages)

    need_heading_scan = False
    for i, ch in enumerate(primaries):
        s_p = int(ch["pdf_page"])
        e_p = (int(primaries[i + 1]["pdf_page"]) - 1) if i + 1 < len(primaries) else total_pages
        if (e_p - s_p + 1) > max_chapter_pages:
            if not any(s_p < int(s["pdf_page"]) <= e_p for s in subs):
                need_heading_scan = True
                break
    feats, body_sz = _extract_book_page_features(doc) if need_heading_scan else (None, 10.0)
    plan = _build_split_plan(
        total_pages,
        primaries,
        subs,
        max_chapter_pages=max_chapter_pages,
        features=feats,
        body_size=body_sz,
        page_label_hints=page_label_hints,
        doc=doc,
    )
    return {
        "tier": "tier0_bookmarks",
        "primary_level": primary_lvl,
        "primaries_count": len(primaries),
        "subs_count": len(subs),
        "suggested_plan": plan,
        "needs_confirmation": False,
        "needs_toc_visual_check": False,
    }


def run_tier1_toc_detect_on_doc(doc: Any) -> dict[str, Any]:
    """Run exact Tier 1 Stage 1 TOC detection & text extraction."""
    total_pages = len(doc)
    detected_toc_pages = _detect_printed_toc_pages(doc)
    if not detected_toc_pages:
        return {
            "detected_toc_pages": [],
            "garbled_adj": [],
            "toc_coverage_warning": None,
            "toc_pages_truncated": False,
            "toc_pages_text": [],
        }
    garbled_adj = _detect_garbled_toc_adjacent_pages(doc, detected_toc_pages)
    toc_cov_warn = _check_toc_page_coverage(doc, detected_toc_pages, total_pages)
    pages_text, truncated = _extract_bounded_pages_text(
        doc, detected_toc_pages, max_pages=MAX_TOC_PAGES_OUT, max_bytes=MAX_TOC_BYTES_OUT
    )
    return {
        "detected_toc_pages": [int(it["pdf_page"]) for it in pages_text],
        "garbled_adj": garbled_adj,
        "toc_coverage_warning": toc_cov_warn,
        "toc_pages_truncated": truncated,
        "toc_pages_text": pages_text,
    }


def run_tier1_resolve_on_doc(
    doc: Any,
    gt_entries: list[dict[str, Any]],
    *,
    toc_pages_hint: list[int],
    max_chapter_pages: int,
) -> dict[str, Any]:
    """Run exact Tier 1 Stage 2 (`resolve_split`) DP alignment & plan builder."""
    entries: list[dict[str, Any]] = []
    for item in gt_entries:
        title = _clean_bookmark_title(item.get("title") or "")
        label = _clean_bookmark_title(item.get("label") or "")
        if not title and not label:
            continue
        e = {
            "label": label,
            "title": title,
            "printed_page": item.get("printed_page"),
            "level": max(1, int(item.get("level", 1))),
        }
        for k, v in item.items():
            if k.startswith("_gt_"):
                e[k] = v
        entries.append(e)

    res = _resolve_entries_on_doc(
        doc,
        entries,
        toc_pages_hint=toc_pages_hint,
        max_chapter_pages=max_chapter_pages,
    )
    conf_counts = res["conf_counts"]
    return {
        "tier": "tier1_printed_toc",
        "primary_level": res["primary_level"],
        "offset_model": res["offset_model"],
        "confidence_summary": {
            "high": conf_counts.get("high", 0),
            "medium": res["med_count"],
            "low": res["low_count"],
        },
        "needs_confirmation": res["needs_confirmation"],
        "needs_toc_visual_check": res["needs_toc_visual_check"],
        "suspicious_long_chapters": res["suspicious_long_chapters"],
        "resolved_entries": res["resolved_primaries"],
        "suggested_plan": res["suggested_plan"],
    }


# ==============================================================================
# 4-Axis Scorers
# ==============================================================================


def score_axis1_toc(truth: dict[str, Any], toc_res: dict[str, Any]) -> dict[str, Any]:
    """Axis 1: Printed TOC detection & text coverage."""
    ptoc = truth["printed_toc"]
    gt_pages = set(int(p) for p in ptoc.get("toc_pages") or [])
    brief_pages = set(int(p) for p in ptoc.get("brief_toc_pages") or [])
    det_pages = set(int(p) for p in toc_res["detected_toc_pages"])

    inter = len(gt_pages & det_pages)
    prec = (inter / len(det_pages)) if det_pages else (1.0 if not gt_pages else 0.0)
    rec = (inter / len(gt_pages)) if gt_pages else (1.0 if not det_pages else 0.0)
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    exact = det_pages == gt_pages
    exact_or_brief = exact or (bool(brief_pages) and det_pages == (gt_pages | brief_pages))

    # Order & coverage of in_printed_toc units inside extracted toc_pages_text.
    # Match contiguous normalized tokens (preserving short words like "to", "by", "of", "ai").
    full_toc_norm = _normalize_text(
        "\n".join(str(it.get("text") or "") for it in toc_res["toc_pages_text"]),
        strip_accents=True,
    )
    toc_units = [u for u in truth["units"] if u.get("in_printed_toc")]
    covered_in_order = 0
    cursor = 0
    for u in toc_units:
        raw_t = str(u.get("toc_title") or u.get("title") or "")
        t_norm = _normalize_text(raw_t, strip_accents=True)
        toks = t_norm.split()
        if not toks:
            covered_in_order += 1
            continue
        pos = -1
        matched_len = 0
        for k in (min(len(toks), 5), min(len(toks), 3), min(len(toks), 2)):
            cand = " ".join(toks[:k])
            if not cand:
                continue
            p_found = full_toc_norm.find(cand, cursor)
            if p_found >= 0:
                pos = p_found
                matched_len = len(cand)
                break
        if pos >= 0:
            covered_in_order += 1
            cursor = pos + matched_len
        # If only found before `cursor`, entry is out of order (e.g. 2-col scramble) -> not counted in-order.
    cov_ratio = (covered_in_order / len(toc_units)) if toc_units else 1.0

    missed_gt_pages = sorted(gt_pages - det_pages)
    warned = bool(
        toc_res["toc_coverage_warning"] is not None
        or toc_res["garbled_adj"]
        or toc_res["toc_pages_truncated"]
    )
    silent_truncation = bool(missed_gt_pages) and not warned

    return {
        "gt_toc_pages": sorted(gt_pages),
        "det_toc_pages": sorted(det_pages),
        "toc_exact": exact,
        "toc_exact_or_brief": exact_or_brief,
        "toc_page_precision": round(prec, 4),
        "toc_page_recall": round(rec, 4),
        "toc_page_f1": round(f1, 4),
        "toc_entries_in_order": covered_in_order,
        "toc_entries_total": len(toc_units),
        "toc_order_coverage": round(cov_ratio, 4),
        "missed_gt_pages": missed_gt_pages,
        "extra_det_pages": sorted(det_pages - gt_pages),
        "warned": warned,
        "silent_truncation": silent_truncation,
    }


def score_axis2_alignment(
    truth: dict[str, Any],
    resolve_res: dict[str, Any],
    policy: SplitPolicy,
) -> dict[str, Any]:
    """Axis 2: ResolveSplit alignment accuracy against visually verified Ground Truth."""
    total_pages = int(truth["total_pages"])
    needs_conf = bool(resolve_res["needs_confirmation"])
    resolved = resolve_res["resolved_entries"]
    toc_pages_set = set(int(p) for p in truth["printed_toc"].get("toc_pages") or [])
    min_body_p = (max(toc_pages_set) + 1) if toc_pages_set else 1
    body_zone = (truth.get("zones") or {}).get("bodymatter")
    first_body_p = int(body_zone[0]) if body_zone else (total_pages + 1)

    evaluated = 0
    exact_0p = 0
    within_1p = 0
    severe_gt1p = 0
    silent_high_conf = 0
    skipped_pre_toc = 0
    pre_toc_bleed = 0
    mismatches: list[dict[str, Any]] = []

    for r in resolved:
        gt_p = r.get("_gt_start_page")
        if gt_p is None:
            continue
        gt_p = int(gt_p)
        pred_p = int(r["pdf_page"])
        # When a front-matter entry (e.g. a Preface on p.5) precedes the printed TOC,
        # ResolveSplit clamps `min_page = max(toc_pages)+1`:
        #   - If it stays inside frontmatter (< first_body_p), it safely folds into front_matter (skip).
        #   - If it bleeds into bodymatter/backmatter (>= first_body_p), count it as a severe bleed error!
        if gt_p < min_body_p:
            if pred_p < first_body_p:
                skipped_pre_toc += 1
                continue
            evaluated += 1
            severe_gt1p += 1
            pre_toc_bleed += 1
            is_silent_hc = (r.get("confidence") == "high") and (not needs_conf)
            if is_silent_hc:
                silent_high_conf += 1
            mismatches.append(
                {
                    "unit_id": r.get("_gt_unit_id"),
                    "title": r.get("title"),
                    "gt_page": gt_p,
                    "pred_page": pred_p,
                    "diff": pred_p - gt_p,
                    "confidence": r.get("confidence"),
                    "silent_high_conf": is_silent_hc,
                    "pre_toc_bleed": True,
                    "toc_printed_page": r.get("_gt_toc_printed_page"),
                    "true_printed_page": r.get("_gt_printed_page"),
                }
            )
            continue
        evaluated += 1
        shared = bool(r.get("_gt_shared_start")) and policy.allow_shared_page_slack
        accepted = {gt_p, min(total_pages, gt_p + 1)} if shared else {gt_p}
        err = min(abs(pred_p - ap) for ap in accepted)
        if err == 0:
            exact_0p += 1
            within_1p += 1
        elif err == 1:
            within_1p += 1
            mismatches.append(
                {
                    "unit_id": r.get("_gt_unit_id"),
                    "title": r.get("title"),
                    "gt_page": gt_p,
                    "pred_page": pred_p,
                    "diff": pred_p - gt_p,
                    "confidence": r.get("confidence"),
                    "toc_printed_page": r.get("_gt_toc_printed_page"),
                    "true_printed_page": r.get("_gt_printed_page"),
                }
            )
        else:
            severe_gt1p += 1
            is_silent_hc = (r.get("confidence") == "high") and (not needs_conf)
            if is_silent_hc:
                silent_high_conf += 1
            mismatches.append(
                {
                    "unit_id": r.get("_gt_unit_id"),
                    "title": r.get("title"),
                    "gt_page": gt_p,
                    "pred_page": pred_p,
                    "diff": pred_p - gt_p,
                    "confidence": r.get("confidence"),
                    "silent_high_conf": is_silent_hc,
                    "toc_printed_page": r.get("_gt_toc_printed_page"),
                    "true_printed_page": r.get("_gt_printed_page"),
                }
            )

    return {
        "evaluated_entries": evaluated,
        "skipped_pre_toc_entries": skipped_pre_toc,
        "pre_toc_bleed_errors": pre_toc_bleed,
        "align_exact_0p": exact_0p,
        "align_within_1p": within_1p,
        "align_severe_gt1p": severe_gt1p,
        "silent_high_conf_errors": silent_high_conf,
        "align_exact_pct": round(exact_0p / evaluated, 4) if evaluated else 1.0,
        "align_within_1p_pct": round(within_1p / evaluated, 4) if evaluated else 1.0,
        "needs_confirmation": needs_conf,
        "needs_toc_visual_check": bool(resolve_res["needs_toc_visual_check"]),
        "global_offset": resolve_res["offset_model"].get("global_offset"),
        "mismatches": mismatches,
    }


def _check_page_conservation(plan: list[dict[str, Any]], total_pages: int, max_ch: int) -> tuple[bool, bool, str]:
    if not plan:
        return False, False, "empty_plan"
    if int(plan[0]["start_page"]) != 1:
        return False, False, f"first_start={plan[0]['start_page']}"
    cap_ok = True
    for idx, p in enumerate(plan):
        s, e = int(p["start_page"]), int(p["end_page"])
        if s > e or s < 1 or e > total_pages:
            return False, False, f"invalid_range={s}..{e}"
        if int(p.get("pages", e - s + 1)) != (e - s + 1):
            return False, False, f"pages_mismatch_at_{idx}"
        if max_ch > 0 and (e - s + 1) > max_ch:
            cap_ok = False
        if idx > 0:
            prev_e = int(plan[idx - 1]["end_page"])
            if s != prev_e + 1:
                return False, False, f"gap_or_overlap:{prev_e}->{s}"
    if int(plan[-1]["end_page"]) != total_pages:
        return False, False, f"last_end={plan[-1]['end_page']}"
    return True, cap_ok, "ok"


def _match_boundaries(
    slots: list[BoundarySlot],
    pred_cuts: list[int],
    optional_pages: set[int],
    *,
    tol: int,
) -> dict[str, Any]:
    """Match predicted cut pages against mandatory BoundarySlots with tolerance `tol`."""
    remaining_preds = sorted(set(pred_cuts))
    used_preds: set[int] = set()
    matched_slots: list[dict[str, Any]] = []
    missed_slots: list[dict[str, Any]] = []

    # Greedy closest match per slot (slots are ordered monotonically along the book)
    for slot in slots:
        best_p: int | None = None
        best_d = tol + 1
        for p in remaining_preds:
            if p in used_preds:
                continue
            d = min(abs(p - ap) for ap in slot.accepted_pages)
            if d <= tol and d < best_d:
                best_d = d
                best_p = p
        if best_p is not None:
            used_preds.add(best_p)
            matched_slots.append(
                {
                    "slot_id": slot.slot_id,
                    "kind": slot.kind,
                    "label": slot.label,
                    "expected": sorted(slot.accepted_pages),
                    "pred": best_p,
                    "dist": best_d,
                }
            )
        else:
            missed_slots.append(
                {
                    "slot_id": slot.slot_id,
                    "kind": slot.kind,
                    "label": slot.label,
                    "expected": sorted(slot.accepted_pages),
                }
            )

    # Unmatched predicted cuts: ignore if they match an optional cut (within tol)
    false_positives: list[int] = []
    optional_used: list[int] = []
    for p in remaining_preds:
        if p in used_preds:
            continue
        if optional_pages and any(abs(p - op) <= tol for op in optional_pages):
            optional_used.append(p)
        else:
            false_positives.append(p)

    tp = len(matched_slots)
    fn = len(missed_slots)
    fp = len(false_positives)
    prec = tp / (tp + fp) if (tp + fp) > 0 else 1.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 1.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "matched": matched_slots,
        "missed": missed_slots,
        "false_positives": false_positives,
        "optional_kept": optional_used,
    }


def score_axis3_plan(
    truth: dict[str, Any],
    proj: ProjectedTruth,
    plan: list[dict[str, Any]],
    policy: SplitPolicy,
) -> dict[str, Any]:
    """Axis 3 + Axis 4 safety: score an end-to-end split plan against both pure BITS zones & Policy Projection."""
    total_pages = int(truth["total_pages"])
    cons_ok, cap_ok, cons_msg = _check_page_conservation(plan, total_pages, policy.max_chapter_pages)

    # 1. Pure BITS/EPUB per-page role accuracy & Zone Exact
    role_order = {"front_matter": 0, "chapter": 1, "back_matter": 2}
    correct_role_pages = 0
    pred_front_end: int | None = None
    pred_first_body: int | None = None
    pred_first_back: int | None = None
    zone_monotonic = True
    max_role_ord = -1
    for part in plan:
        role = str(part.get("role") or "chapter")
        r_ord = role_order.get(role, 1)
        if r_ord < max_role_ord:
            zone_monotonic = False
        else:
            max_role_ord = r_ord
        s, e = int(part["start_page"]), int(part["end_page"])
        if role == "front_matter":
            pred_front_end = e
        elif role == "chapter" and pred_first_body is None:
            pred_first_body = s
        elif role == "back_matter" and pred_first_back is None:
            pred_first_back = s
        for p in range(max(1, s), min(total_pages, e) + 1):
            if role in proj.page_allowed_roles[p - 1]:
                correct_role_pages += 1

    page_role_acc = (correct_role_pages / total_pages) if total_pages else 1.0
    if proj.front_to_body_allowed is None:
        zone_front_ok = pred_front_end is None
    else:
        zone_front_ok = (pred_first_body in proj.front_to_body_allowed)
    if proj.body_to_back_allowed is None:
        zone_back_ok = pred_first_back is None
    else:
        zone_back_ok = (pred_first_back in proj.body_to_back_allowed)
    zone_exact = zone_front_ok and zone_back_ok and zone_monotonic and (correct_role_pages == total_pages)

    # 2. Separate internal >max_chapter_pages subsplits from top-level structural cuts
    pred_cuts_all = [int(p["start_page"]) for p in plan[1:]]
    subsplit_cuts: list[dict[str, Any]] = []
    structural_cuts: list[int] = []

    for part in plan[1:]:
        sp = int(part["start_page"])
        # Check if this cut lies strictly inside a ground-truth >max_chapter_pages unit
        containing_long = None
        for lu in proj.long_units:
            if int(lu["start_page"]) < sp <= int(lu["end_page"]):
                containing_long = lu
                break
        if containing_long is not None:
            valid_subs = {int(s["start_page"]) for s in containing_long.get("subsections") or []}
            has_subs = bool(containing_long.get("has_internal_subsections"))
            if sp in valid_subs:
                cls = "clean_subsplit"
            elif not has_subs:
                cls = "unavoidable_midpoint"
            else:
                # Check if any valid subsection was within ±22% window around sp
                span = int(containing_long["end_page"]) - int(containing_long["start_page"]) + 1
                win = max(5, int(span * 0.22))
                has_nearby_sub = any(abs(vs - sp) <= win for vs in valid_subs)
                cls = "bad_subsplit" if has_nearby_sub else "unavoidable_midpoint"
            subsplit_cuts.append(
                {
                    "page": sp,
                    "unit_id": containing_long["id"],
                    "class": cls,
                    "split_basis": part.get("split_basis", ""),
                }
            )
        else:
            structural_cuts.append(sp)

    match_0 = _match_boundaries(proj.mandatory_slots, structural_cuts, proj.optional_pages, tol=0)
    match_1 = _match_boundaries(proj.mandatory_slots, structural_cuts, proj.optional_pages, tol=1)

    clean_sub = sum(1 for sc in subsplit_cuts if sc["class"] == "clean_subsplit")
    unavoid_sub = sum(1 for sc in subsplit_cuts if sc["class"] == "unavoidable_midpoint")
    bad_sub = sum(1 for sc in subsplit_cuts if sc["class"] == "bad_subsplit")

    clean_book = bool(
        cons_ok
        and cap_ok
        and zone_exact
        and match_1["fn"] == 0
        and match_1["fp"] == 0
        and bad_sub == 0
    )

    return {
        "parts_count": len(plan),
        "page_conservation_ok": cons_ok,
        "page_conservation_msg": cons_msg,
        "max_chapter_cap_ok": cap_ok,
        "zone_front_ok": zone_front_ok,
        "zone_back_ok": zone_back_ok,
        "zone_monotonic": zone_monotonic,
        "zone_exact": zone_exact,
        "pred_front_to_body": pred_first_body,
        "gt_front_to_body_allowed": sorted(proj.front_to_body_allowed) if proj.front_to_body_allowed else None,
        "pred_body_to_back": pred_first_back,
        "gt_body_to_back_allowed": sorted(proj.body_to_back_allowed) if proj.body_to_back_allowed else None,
        "page_role_accuracy": round(page_role_acc, 4),
        "correct_role_pages": correct_role_pages,
        "boundary_exact_0p": match_0,
        "boundary_tol_1p": match_1,
        "subsplits": {
            "total": len(subsplit_cuts),
            "clean": clean_sub,
            "unavoidable_midpoint": unavoid_sub,
            "bad": bad_sub,
            "details": subsplit_cuts,
        },
        "clean_book": clean_book,
        "pred_plan_summary": [
            {
                "name": p.get("name"),
                "role": p.get("role"),
                "start_page": int(p["start_page"]),
                "end_page": int(p["end_page"]),
                "pages": int(p["pages"]),
                "title": p.get("title"),
            }
            for p in plan
        ],
        "pred_cuts_all": pred_cuts_all,
    }


# ==============================================================================
# Single-Book & Corpus Evaluation
# ==============================================================================


def evaluate_one_book(
    truth_path: Path,
    pdf_dir: Path,
    policy: SplitPolicy,
) -> dict[str, Any]:
    truth = json.loads(truth_path.read_text(encoding="utf-8"))
    pdf_path = pdf_dir / truth["filename"]
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found for {truth_path.name}: {pdf_path}")

    proj = project_ground_truth(truth, policy)
    gt_entries = build_gt_toc_entries(truth)
    has_ptoc = bool(truth["printed_toc"].get("has_printed_toc"))

    t0 = time.perf_counter()
    with pymupdf.open(str(pdf_path)) as doc:
        is_scanned, _ = _detect_scanned_pdf(doc)
        # Always run Tier 0 check
        tier0_res = run_tier0_on_doc(doc, max_chapter_pages=policy.max_chapter_pages)

        # Always run Axis 1 (Printed TOC detection) & Axis 2 (ResolveSplit) on every book with printed TOC
        axis1: dict[str, Any] | None = None
        axis2: dict[str, Any] | None = None
        tier1_plan_score: dict[str, Any] | None = None
        tier1_res: dict[str, Any] | None = None

        if has_ptoc:
            toc_det = run_tier1_toc_detect_on_doc(doc)
            axis1 = score_axis1_toc(truth, toc_det)
            if len(gt_entries) >= 2:
                tier1_res = run_tier1_resolve_on_doc(
                    doc,
                    gt_entries,
                    toc_pages_hint=toc_det["detected_toc_pages"] or truth["printed_toc"]["toc_pages"],
                    max_chapter_pages=policy.max_chapter_pages,
                )
                axis2 = score_axis2_alignment(truth, tier1_res, policy)
                tier1_plan_score = score_axis3_plan(truth, proj, tier1_res["suggested_plan"], policy)

        # Auto end-to-end mode: Tier 0 if accepted, else Tier 1
        if tier0_res is not None:
            auto_tier = "tier0_bookmarks"
            auto_plan = tier0_res["suggested_plan"]
            auto_needs_confirm = False
            auto_visual_check = False
            auto_score = score_axis3_plan(truth, proj, auto_plan, policy)
        elif tier1_res is not None and tier1_plan_score is not None:
            auto_tier = "tier1_printed_toc"
            auto_needs_confirm = bool(tier1_res["needs_confirmation"])
            auto_visual_check = bool(tier1_res["needs_toc_visual_check"])
            auto_score = tier1_plan_score
        else:
            auto_tier = "tier2_fallback_unscored"
            auto_needs_confirm = True
            auto_visual_check = False
            auto_score = None

    elapsed = time.perf_counter() - t0
    return {
        "book_id": truth["book_id"],
        "total_pages": int(truth["total_pages"]),
        "split": truth.get("split", "holdout"),
        "category": truth["book_profile"]["category"],
        "layout": truth["book_profile"]["layout"],
        "bookmark_quality": truth["book_profile"]["bookmark_quality"],
        "page_labels_quality": truth["book_profile"].get("page_labels_quality"),
        "omitted_major_sections": truth["printed_toc"].get("omitted_major_sections", []),
        "is_scanned_detected": bool(is_scanned),
        "auto_tier": auto_tier,
        "auto_needs_confirmation": auto_needs_confirm,
        "auto_needs_visual_check": auto_visual_check,
        "elapsed_sec": round(elapsed, 3),
        "axis1_toc": axis1,
        "axis2_resolve": axis2,
        "axis3_auto": auto_score,
        "axis3_forced_tier1": tier1_plan_score,
    }


def aggregate_results(books: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute corpus-level 4-axis summary metrics."""
    n = len(books)
    total_pages = sum(b["total_pages"] for b in books)

    # Axis 1
    a1_list = [b["axis1_toc"] for b in books if b["axis1_toc"] is not None]
    a1_n = len(a1_list)
    a1_agg = {
        "books": a1_n,
        "toc_exact_pct": round(sum(1 for x in a1_list if x["toc_exact"]) / a1_n, 4) if a1_n else None,
        "toc_exact_or_brief_pct": round(sum(1 for x in a1_list if x["toc_exact_or_brief"]) / a1_n, 4) if a1_n else None,
        "toc_page_f1_mean": round(sum(x["toc_page_f1"] for x in a1_list) / a1_n, 4) if a1_n else None,
        "toc_order_coverage_mean": round(sum(x["toc_order_coverage"] for x in a1_list) / a1_n, 4) if a1_n else None,
        "silent_truncation_count": sum(1 for x in a1_list if x["silent_truncation"]),
    }

    # Axis 2
    a2_list = [b["axis2_resolve"] for b in books if b["axis2_resolve"] is not None]
    a2_entries = sum(x["evaluated_entries"] for x in a2_list)
    a2_exact = sum(x["align_exact_0p"] for x in a2_list)
    a2_w1 = sum(x["align_within_1p"] for x in a2_list)
    a2_sev = sum(x["align_severe_gt1p"] for x in a2_list)
    a2_shc = sum(x["silent_high_conf_errors"] for x in a2_list)
    a2_bleed = sum(x.get("pre_toc_bleed_errors", 0) for x in a2_list)
    a2_agg = {
        "books": len(a2_list),
        "entries": a2_entries,
        "align_exact_0p_pct": round(a2_exact / a2_entries, 4) if a2_entries else None,
        "align_within_1p_pct": round(a2_w1 / a2_entries, 4) if a2_entries else None,
        "severe_gt1p_count": a2_sev,
        "pre_toc_bleed_errors": a2_bleed,
        "silent_high_conf_errors": a2_shc,
    }

    def _agg_axis3(key: str) -> dict[str, Any]:
        items = [(b, b[key]) for b in books if b[key] is not None]
        cnt = len(items)
        if not cnt:
            return {"books": 0}
        pages_sum = sum(b["total_pages"] for b, _ in items)
        role_ok_pages = sum(s["correct_role_pages"] for _, s in items)

        tp0 = sum(s["boundary_exact_0p"]["tp"] for _, s in items)
        fp0 = sum(s["boundary_exact_0p"]["fp"] for _, s in items)
        fn0 = sum(s["boundary_exact_0p"]["fn"] for _, s in items)
        p0 = tp0 / (tp0 + fp0) if (tp0 + fp0) else 1.0
        r0 = tp0 / (tp0 + fn0) if (tp0 + fn0) else 1.0
        f1_0 = (2 * p0 * r0 / (p0 + r0)) if (p0 + r0) else 0.0

        tp1 = sum(s["boundary_tol_1p"]["tp"] for _, s in items)
        fp1 = sum(s["boundary_tol_1p"]["fp"] for _, s in items)
        fn1 = sum(s["boundary_tol_1p"]["fn"] for _, s in items)
        p1 = tp1 / (tp1 + fp1) if (tp1 + fp1) else 1.0
        r1 = tp1 / (tp1 + fn1) if (tp1 + fn1) else 1.0
        f1_1 = (2 * p1 * r1 / (p1 + r1)) if (p1 + r1) else 0.0

        sub_clean = sum(s["subsplits"]["clean"] for _, s in items)
        sub_unavoid = sum(s["subsplits"]["unavoidable_midpoint"] for _, s in items)
        sub_bad = sum(s["subsplits"]["bad"] for _, s in items)
        sub_eval = sub_clean + sub_bad

        return {
            "books": cnt,
            "page_conservation_pct": round(sum(1 for _, s in items if s["page_conservation_ok"]) / cnt, 4),
            "max_chapter_cap_pct": round(sum(1 for _, s in items if s["max_chapter_cap_ok"]) / cnt, 4),
            "zone_exact_pct": round(sum(1 for _, s in items if s["zone_exact"]) / cnt, 4),
            "page_role_accuracy": round(role_ok_pages / pages_sum, 4) if pages_sum else 1.0,
            "boundary_f1_exact_0p": round(f1_0, 4),
            "boundary_exact_counts": {"tp": tp0, "fp": fp0, "fn": fn0},
            "boundary_f1_tol_1p": round(f1_1, 4),
            "boundary_tol1_counts": {"tp": tp1, "fp": fp1, "fn": fn1},
            "clean_book_rate": round(sum(1 for _, s in items if s["clean_book"]) / cnt, 4),
            "clean_book_count": sum(1 for _, s in items if s["clean_book"]),
            "subsplits": {
                "clean": sub_clean,
                "unavoidable_midpoint": sub_unavoid,
                "bad": sub_bad,
                "clean_pct": round(sub_clean / sub_eval, 4) if sub_eval else None,
            },
        }

    times = sorted(b["elapsed_sec"] for b in books)
    p99_idx = min(len(times) - 1, int(math.ceil(0.99 * len(times))) - 1) if times else 0
    tier_counts = Counter(b["auto_tier"] for b in books)

    return {
        "books_total": n,
        "pages_total": total_pages,
        "tier_counts": dict(tier_counts),
        "axis1_toc": a1_agg,
        "axis2_resolve": a2_agg,
        "axis3_auto": _agg_axis3("axis3_auto"),
        "axis3_forced_tier1": _agg_axis3("axis3_forced_tier1"),
        "axis4_latency": {
            "median_sec": round(statistics.median(times), 3) if times else 0.0,
            "p99_sec": round(times[p99_idx], 3) if times else 0.0,
            "max_sec": round(max(times), 3) if times else 0.0,
            "total_sec": round(sum(times), 3),
        },
    }


# ==============================================================================
# Pretty Printing & Snapshot Comparison
# ==============================================================================


def _pct(val: float | None) -> str:
    return "n/a" if val is None else f"{val * 100:.1f}%"


def print_report(snapshot: dict[str, Any], *, verbose: bool = False) -> None:
    agg = snapshot["aggregate"]
    a1 = agg["axis1_toc"]
    a2 = agg["axis2_resolve"]
    a3a = agg["axis3_auto"]
    a3t = agg["axis3_forced_tier1"]
    a4 = agg["axis4_latency"]

    print("=" * 78)
    print(
        f"BOOK SPLITTER BENCHMARK | commit={snapshot['git_commit']}"
        f"{'*' if snapshot['git_dirty'] else ''} | "
        f"books={agg['books_total']} ({agg['pages_total']}p) | "
        f"policy={snapshot['policy']['name']}"
    )
    print(
        f"code_sha={snapshot['code_fingerprint_sha256'][:12]} | "
        f"data_sha={snapshot['dataset_fingerprint_sha256'][:12]} | "
        f"tiers={agg['tier_counts']}"
    )
    print("=" * 78)
    print(
        f"[Axis 1 — Printed TOC ({a1['books']} books)] "
        f"Exact={_pct(a1['toc_exact_pct'])} | PageF1={_pct(a1['toc_page_f1_mean'])} | "
        f"OrderCov={_pct(a1['toc_order_coverage_mean'])} | SilentTrunc={a1['silent_truncation_count']}"
    )
    print(
        f"[Axis 2 — ResolveSplit ({a2['books']} books, {a2['entries']} entries)] "
        f"Exact±0p={_pct(a2['align_exact_0p_pct'])} | Within±1p={_pct(a2['align_within_1p_pct'])} | "
        f"Severe>1p={a2['severe_gt1p_count']} (PreTocBleed={a2.get('pre_toc_bleed_errors', 0)}) | "
        f"SilentHighConf={a2['silent_high_conf_errors']}"
    )
    def _sub_tag(a3_dict: dict[str, Any]) -> str:
        sb = a3_dict.get("subsplits") or {}
        cl, bd = int(sb.get("clean", 0)), int(sb.get("bad", 0))
        if cl + bd == 0:
            return "SubClean=n/a"
        return f"SubClean={cl}/{cl + bd} ({_pct(sb.get('clean_pct'))})"

    print(
        f"[Axis 3a — End-to-End AUTO ({a3a['books']} books)] "
        f"ZoneExact={_pct(a3a.get('zone_exact_pct'))} | PageRole={_pct(a3a.get('page_role_accuracy'))} | "
        f"BndF1(±0p)={_pct(a3a.get('boundary_f1_exact_0p'))} | "
        f"BndF1(±1p)={_pct(a3a.get('boundary_f1_tol_1p'))} | "
        f"{_sub_tag(a3a)} | Clean={a3a.get('clean_book_count', 0)}/{a3a['books']} ({_pct(a3a.get('clean_book_rate'))})"
    )
    if a3t.get("books", 0) > 0:
        print(
            f"[Axis 3b — Forced TIER 1 ({a3t['books']} books)] "
            f"ZoneExact={_pct(a3t.get('zone_exact_pct'))} | PageRole={_pct(a3t.get('page_role_accuracy'))} | "
            f"BndF1(±0p)={_pct(a3t.get('boundary_f1_exact_0p'))} | "
            f"BndF1(±1p)={_pct(a3t.get('boundary_f1_tol_1p'))} | "
            f"{_sub_tag(a3t)} | Clean={a3t.get('clean_book_count', 0)}/{a3t['books']} ({_pct(a3t.get('clean_book_rate'))})"
        )
    print(
        f"[Axis 4 — Safety & Speed] "
        f"PageConserv={_pct(a3a.get('page_conservation_pct'))} | "
        f"Cap<=100p={_pct(a3a.get('max_chapter_cap_pct'))} | "
        f"Median={a4['median_sec']:.2f}s | P99={a4['p99_sec']:.2f}s | Max={a4['max_sec']:.2f}s"
    )
    print("-" * 78)

    for b in snapshot["books"]:
        s = b["axis3_auto"]
        r2 = b["axis2_resolve"]
        r1 = b["axis1_toc"]
        if r1:
            t1_tag = "TOC=OK" if r1["toc_exact"] else f"TOC=F1:{r1['toc_page_f1']:.2f}"
        else:
            t1_tag = "TOC=none"
        r2_tag = (
            f"Align={r2['align_exact_0p']}/{r2['evaluated_entries']}(±1:{r2['align_within_1p']},sev:{r2['align_severe_gt1p']})"
            if r2
            else "Align=n/a"
        )
        if s is not None:
            b0 = s["boundary_exact_0p"]
            b1 = s["boundary_tol_1p"]
            print(
                f"  {b['book_id']:42s} [{b['auto_tier'][:5]}] "
                f"Zone={'OK' if s['zone_exact'] else 'DIFF':4s} "
                f"Role={s['page_role_accuracy']*100:5.1f}% "
                f"F1(0)={b0['f1']*100:5.1f}% F1(1)={b1['f1']*100:5.1f}% "
                f"{'CLEAN' if s['clean_book'] else 'ISSUE':5s} | {t1_tag} | {r2_tag} ({b['elapsed_sec']:.2f}s)"
            )
            if verbose:
                if not s["zone_exact"]:
                    mono_note = "" if s.get("zone_monotonic", True) else " | NON-MONOTONIC ROLE ORDER"
                    print(
                        f"    ZONE DIFF: front->body pred={s['pred_front_to_body']} gt={s['gt_front_to_body_allowed']} | "
                        f"body->back pred={s['pred_body_to_back']} gt={s['gt_body_to_back_allowed']}{mono_note}"
                    )
                if b0["missed"] or b0["false_positives"]:
                    print(f"    BOUNDARY ±0p missed={b0['missed']} | fp={b0['false_positives']}")
                if b1["missed"] or b1["false_positives"]:
                    print(f"    BOUNDARY ±1p missed={b1['missed']} | fp={b1['false_positives']}")
                if r2 and r2["mismatches"]:
                    print(f"    RESOLVE mismatches ({len(r2['mismatches'])}): {r2['mismatches'][:6]}")


def print_comparison(cur: dict[str, Any], prev: dict[str, Any]) -> None:
    print("\n=== DIFF VS PREVIOUS SNAPSHOT ===")
    print(f"Prev: commit={prev.get('git_commit')} data_sha={str(prev.get('dataset_fingerprint_sha256'))[:12]}")
    print(f"Curr: commit={cur.get('git_commit')} data_sha={str(cur.get('dataset_fingerprint_sha256'))[:12]}")
    if prev.get("dataset_fingerprint_sha256") != cur.get("dataset_fingerprint_sha256"):
        print("WARNING: Dataset fingerprint changed between snapshots; deltas may not be apples-to-apples!")

    pairs = [
        ("Axis1 TOC Exact", ("axis1_toc", "toc_exact_pct")),
        ("Axis1 TOC Page F1", ("axis1_toc", "toc_page_f1_mean")),
        ("Axis2 Align ±0p", ("axis2_resolve", "align_exact_0p_pct")),
        ("Axis2 Align ±1p", ("axis2_resolve", "align_within_1p_pct")),
        ("Axis3a Auto Zone Exact", ("axis3_auto", "zone_exact_pct")),
        ("Axis3a Auto Page Role", ("axis3_auto", "page_role_accuracy")),
        ("Axis3a Auto Bnd F1 ±0p", ("axis3_auto", "boundary_f1_exact_0p")),
        ("Axis3a Auto Bnd F1 ±1p", ("axis3_auto", "boundary_f1_tol_1p")),
        ("Axis3a Auto Clean Rate", ("axis3_auto", "clean_book_rate")),
        ("Axis3b Tier1 Bnd F1 ±1p", ("axis3_forced_tier1", "boundary_f1_tol_1p")),
    ]
    for label, (sec, key) in pairs:
        v_prev = (prev.get("aggregate", {}).get(sec) or {}).get(key)
        v_cur = (cur.get("aggregate", {}).get(sec) or {}).get(key)
        if v_prev is None or v_cur is None:
            continue
        delta = (v_cur - v_prev) * 100.0
        sign = "+" if delta >= 0 else ""
        print(f"  {label:26s}: {v_prev*100:5.1f}% -> {v_cur*100:5.1f}% ({sign}{delta:.1f} pp)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Evaluate book_splitter against Ground Truth JSON files")
    ap.add_argument("--truth-dir", type=Path, default=Path("no-upload-dev/book-pdf/train/truth"))
    ap.add_argument("--pdf-dir", type=Path, default=Path("no-upload-dev/book-pdf/train"))
    ap.add_argument("--books", type=str, default="", help="Optional comma-separated book_id filter")
    ap.add_argument("--snapshot-out", type=Path, default=None, help="Write versioned JSON snapshot")
    ap.add_argument("--compare", type=Path, default=None, help="Compare against a previous snapshot JSON")
    ap.add_argument("--verbose", action="store_true", help="Show detailed per-book boundary & resolve diffs")
    args = ap.parse_args()

    truth_files = sorted(p for p in args.truth_dir.glob("*.json") if not p.name.startswith("_"))
    if args.books.strip():
        want = {s.strip() for s in args.books.split(",") if s.strip()}
        truth_files = [p for p in truth_files if p.stem in want]
    if not truth_files:
        print(f"No ground truth JSON files found in {args.truth_dir}")
        sys.exit(1)

    policy = SplitPolicy()
    commit, dirty = git_info(REPO_ROOT)
    books_out = [evaluate_one_book(tf, args.pdf_dir, policy) for tf in truth_files]
    agg = aggregate_results(books_out)

    snapshot: dict[str, Any] = {
        "eval_schema_version": EVAL_SCHEMA_VERSION,
        "timestamp_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_commit": commit,
        "git_dirty": dirty,
        "code_fingerprint_sha256": code_fingerprint(SRC_DIR / "book_splitter"),
        "dataset_fingerprint_sha256": dataset_fingerprint(truth_files),
        "policy": dataclasses.asdict(policy),
        "aggregate": agg,
        "books": books_out,
    }

    print_report(snapshot, verbose=args.verbose)
    if args.compare is not None and args.compare.is_file():
        prev = json.loads(args.compare.read_text(encoding="utf-8"))
        print_comparison(snapshot, prev)

    if args.snapshot_out is not None:
        args.snapshot_out.parent.mkdir(parents=True, exist_ok=True)
        args.snapshot_out.write_text(
            json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        print(f"\nWrote snapshot -> {args.snapshot_out}")


if __name__ == "__main__":
    main()
