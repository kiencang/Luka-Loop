"""Truth Linter for Book Ground Truth JSON files (schema_version 1.0 / 1.1).

Validates every hard structural invariant against the real PDF on disk:
  - Exact SHA-256 and total_pages match
  - Valid enums for book_profile, printed_toc, zones, and semantic_type
  - Exact 100% contiguous zone coverage (frontmatter / bodymatter / backmatter)
  - Exact 100% contiguous unit coverage (1..total_pages, allowing end==next.start ONLY when shared_start_page=True)
  - Printed TOC consistency (toc_pages strictly sorted, within page bounds, disjoint from loi_lot units)
  - Long-unit (>60p) subsection completeness and monotonic bounds
  - Visual eye-verification flags on every unit and subsection
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pymupdf

VALID_CATEGORIES = {
    "textbook", "monograph", "handbook_manual", "report_policy",
    "literature_humanities", "law_reference", "proceedings_collection", "other",
}
VALID_LAYOUTS = {"single_page", "2up_spread", "mixed"}
VALID_BM_QUALITY = {"none", "good", "noisy_or_partial", "off_by_one", "broken"}
VALID_PAGE_LABELS_QUALITY = {"none", "good", "shifted", "utf16_prefixed", "broken"}
VALID_TOC_LAYOUTS = {
    "none", "single_col", "two_col", "three_col_cards",
    "half_2up", "table_grid", "hyperlinked_no_nums",
}
VALID_TOC_NUM_STYLES = {
    "none", "trailing", "leading", "chapter_prefixed", "alpha_prefixed", "goto_links_only",
}
VALID_ZONES = ("frontmatter", "bodymatter", "backmatter")
VALID_SEMANTIC_BY_ZONE = {
    "frontmatter": {
        "prelims", "toc", "loi_lot", "foreword", "preface", "acknowledgments",
        "abstract", "executive_summary", "notation", "introduction_front", "errata", "front_other",
    },
    "bodymatter": {
        "part", "volume", "prologue", "chapter", "epilogue", "conclusion", "interlude",
    },
    "backmatter": {
        "appendix", "annex", "bibliography", "references", "glossary", "notes",
        "answers", "index", "colophon", "afterword", "about_author", "credits", "back_cover", "back_other",
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def lint_one(truth_path: Path, pdf_dir: Path, *, check_sha: bool = True) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        data: dict[str, Any] = json.loads(truth_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"JSON parse error: {exc}"], []

    if data.get("schema_version") not in ("1.0", "1.1"):
        errors.append(f"schema_version must be '1.0' or '1.1' (got {data.get('schema_version')!r})")
    if data.get("split") not in ("train", "holdout", "tune"):
        errors.append(f"split must be 'train', 'holdout', or 'tune' (got {data.get('split')!r})")

    fname = str(data.get("filename") or "")
    pdf_path = pdf_dir / fname
    if not fname or not pdf_path.is_file():
        errors.append(f"PDF not found: {pdf_path}")
        return errors, warnings

    with pymupdf.open(str(pdf_path)) as doc:
        actual_pages = len(doc)
    total_pages = data.get("total_pages")
    if total_pages != actual_pages:
        errors.append(f"total_pages mismatch: truth={total_pages} != pdf={actual_pages}")
    if check_sha:
        actual_sha = sha256_file(pdf_path)
        if data.get("sha256") != actual_sha:
            errors.append(f"sha256 mismatch: truth={data.get('sha256')} != pdf={actual_sha}")

    # book_profile
    prof = data.get("book_profile") or {}
    if prof.get("category") not in VALID_CATEGORIES:
        errors.append(f"Invalid book_profile.category: {prof.get('category')!r}")
    if prof.get("layout") not in VALID_LAYOUTS:
        errors.append(f"Invalid book_profile.layout: {prof.get('layout')!r}")
    if prof.get("bookmark_quality") not in VALID_BM_QUALITY:
        errors.append(f"Invalid book_profile.bookmark_quality: {prof.get('bookmark_quality')!r}")
    if "page_labels_quality" in prof and prof.get("page_labels_quality") not in VALID_PAGE_LABELS_QUALITY:
        errors.append(f"Invalid book_profile.page_labels_quality: {prof.get('page_labels_quality')!r}")

    # printed_toc
    ptoc = data.get("printed_toc") or {}
    has_ptoc = ptoc.get("has_printed_toc")
    if not isinstance(has_ptoc, bool):
        errors.append("printed_toc.has_printed_toc must be bool")
    if ptoc.get("toc_layout") not in VALID_TOC_LAYOUTS:
        errors.append(f"Invalid printed_toc.toc_layout: {ptoc.get('toc_layout')!r}")
    if ptoc.get("toc_page_num_style") not in VALID_TOC_NUM_STYLES:
        errors.append(f"Invalid printed_toc.toc_page_num_style: {ptoc.get('toc_page_num_style')!r}")
    toc_pages = ptoc.get("toc_pages")
    if not isinstance(toc_pages, list) or any(not isinstance(p, int) or p < 1 or p > actual_pages for p in toc_pages):
        errors.append(f"Invalid printed_toc.toc_pages: {toc_pages!r}")
    elif toc_pages != sorted(set(toc_pages)):
        errors.append(f"printed_toc.toc_pages must be strictly increasing unique ints: {toc_pages}")
    elif has_ptoc and not toc_pages:
        errors.append("printed_toc.has_printed_toc=True but toc_pages is empty")
    elif not has_ptoc and toc_pages:
        errors.append("printed_toc.has_printed_toc=False but toc_pages is non-empty")

    brief_toc = ptoc.get("brief_toc_pages", [])
    if not isinstance(brief_toc, list) or any(not isinstance(p, int) or p < 1 or p > actual_pages for p in brief_toc):
        errors.append(f"Invalid printed_toc.brief_toc_pages: {brief_toc!r}")
    if "omitted_major_sections" in ptoc:
        oms = ptoc.get("omitted_major_sections")
        if not isinstance(oms, list) or any(not isinstance(x, str) or not x.strip() for x in oms):
            errors.append(f"Invalid printed_toc.omitted_major_sections: {oms!r}")

    # zones
    zones = data.get("zones") or {}
    zone_spans: list[tuple[str, int, int]] = []
    for z in VALID_ZONES:
        zv = zones.get(z)
        if zv is None:
            continue
        if not (isinstance(zv, list) and len(zv) == 2 and all(isinstance(x, int) for x in zv)):
            errors.append(f"zones.{z} must be [start, end] or null (got {zv!r})")
            continue
        s, e = zv
        if s < 1 or e > actual_pages or s > e:
            errors.append(f"zones.{z} out of range: [{s}, {e}]")
        zone_spans.append((z, s, e))

    if not zone_spans:
        errors.append("zones has no active spans")
    else:
        if zone_spans[0][1] != 1:
            errors.append(f"First active zone ({zone_spans[0][0]}) must start at page 1 (got {zone_spans[0][1]})")
        if zone_spans[-1][2] != actual_pages:
            errors.append(f"Last active zone ({zone_spans[-1][0]}) must end at page {actual_pages} (got {zone_spans[-1][2]})")
        for (z1, _, e1), (z2, s2, _) in zip(zone_spans, zone_spans[1:]):
            # Allow s2 == e1 ONLY if first unit of z2 has shared_start_page=True (checked below)
            if s2 != e1 + 1 and s2 != e1:
                errors.append(f"Zone gap/overlap between {z1} (end {e1}) and {z2} (start {s2})")

    # units
    units = data.get("units")
    if not isinstance(units, list) or not units:
        errors.append("units must be a non-empty list")
        return errors, warnings

    seen_ids: set[str] = set()
    loi_pages: set[int] = set()
    sub_thresh = int((data.get("annotation_meta") or {}).get("subsection_threshold_pages", 60))

    for i, u in enumerate(units):
        uid = u.get("id", f"idx_{i}")
        if uid in seen_ids:
            errors.append(f"Duplicate unit id: {uid}")
        seen_ids.add(uid)
        z = u.get("zone")
        st = u.get("semantic_type")
        if z not in VALID_SEMANTIC_BY_ZONE:
            errors.append(f"Unit {uid}: invalid zone {z!r}")
            continue
        if st not in VALID_SEMANTIC_BY_ZONE[z]:
            errors.append(f"Unit {uid}: semantic_type {st!r} not valid for zone {z!r}")
        sp, ep = u.get("start_page"), u.get("end_page")
        if not isinstance(sp, int) or not isinstance(ep, int) or sp < 1 or ep > actual_pages or sp > ep:
            errors.append(f"Unit {uid}: invalid page range [{sp}, {ep}]")
            continue
        z_rng = zones.get(z)
        if z_rng is None or sp < z_rng[0] or ep > z_rng[1]:
            errors.append(f"Unit {uid}: [{sp}, {ep}] lies outside zones.{z}={z_rng}")
        if u.get("verified_by_eye") is not True:
            errors.append(f"Unit {uid}: verified_by_eye must be True")
        if not isinstance(u.get("shared_start_page"), bool):
            errors.append(f"Unit {uid}: shared_start_page must be bool")
        if not isinstance(u.get("in_printed_toc"), bool):
            errors.append(f"Unit {uid}: in_printed_toc must be bool")
        if "toc_printed_page" in u:
            tpp = u.get("toc_printed_page")
            if tpp is not None and not isinstance(tpp, str):
                errors.append(f"Unit {uid}: toc_printed_page must be string or null")
            if not u.get("in_printed_toc"):
                warnings.append(f"Unit {uid}: toc_printed_page set while in_printed_toc=False")
        if st == "part" and not isinstance(u.get("is_divider_only"), bool):
            errors.append(f"Unit {uid}: semantic_type='part' requires boolean is_divider_only")
        if st == "loi_lot":
            prev_is_toc = i > 0 and units[i - 1].get("semantic_type") == "toc"
            start_excl = sp + 1 if (u.get("shared_start_page") and prev_is_toc) else sp
            loi_pages.update(range(start_excl, ep + 1))

        # Contiguity check
        if i == 0 and sp != 1:
            errors.append(f"First unit {uid} must start at page 1 (got {sp})")
        if i > 0:
            prev = units[i - 1]
            p_ep = prev.get("end_page")
            shared = bool(u.get("shared_start_page"))
            if shared:
                if sp != p_ep:
                    errors.append(f"Unit {uid} has shared_start_page=True so start_page ({sp}) must equal prev end_page ({p_ep})")
            else:
                if sp != p_ep + 1:
                    errors.append(f"Gap/overlap between {prev.get('id')} (end {p_ep}) and {uid} (start {sp})")

        # Long chapter (>sub_thresh) subsection check
        length = ep - sp + 1
        if z in ("bodymatter", "backmatter") and length > sub_thresh:
            has_subs = u.get("has_internal_subsections")
            subs = u.get("subsections")
            if not isinstance(has_subs, bool):
                errors.append(f"Unit {uid} ({length}p > {sub_thresh}p) missing boolean has_internal_subsections")
            elif has_subs:
                if not isinstance(subs, list) or not subs:
                    errors.append(f"Unit {uid}: has_internal_subsections=True but subsections is empty")
                else:
                    prev_sub_p = sp - 1
                    for si, sub in enumerate(subs):
                        ssp = sub.get("start_page")
                        if not isinstance(ssp, int) or ssp < sp or ssp > ep:
                            errors.append(f"Unit {uid} sub[{si}]: start_page {ssp} outside [{sp}, {ep}]")
                        elif ssp < prev_sub_p:
                            errors.append(f"Unit {uid} sub[{si}]: non-monotonic start_page {ssp} < {prev_sub_p}")
                        else:
                            if ssp - prev_sub_p > 80 and si > 0:
                                warnings.append(f"Unit {uid} sub[{si}] ({sub.get('title')}): gap of {ssp - prev_sub_p}p from previous subsection")
                            prev_sub_p = ssp
                        if sub.get("verified_by_eye") is not True:
                            errors.append(f"Unit {uid} sub[{si}]: verified_by_eye must be True")

    if units[-1].get("end_page") != actual_pages:
        errors.append(f"Last unit {units[-1].get('id')} must end at page {actual_pages} (got {units[-1].get('end_page')})")

    if isinstance(toc_pages, list) and loi_pages and (set(toc_pages) & loi_pages):
        errors.append(f"printed_toc.toc_pages overlaps loi_lot pages: {sorted(set(toc_pages) & loi_pages)}")

    return errors, warnings


def main() -> None:
    ap = argparse.ArgumentParser(description="Lint Ground Truth JSON files against real PDFs")
    ap.add_argument("truth_path", type=Path, help="Single .json file or directory of .json files")
    ap.add_argument("--pdf-dir", type=Path, default=Path("no-upload-dev/book-pdf/train"))
    ap.add_argument("--skip-sha", action="store_true")
    args = ap.parse_args()

    files = (
        [args.truth_path]
        if args.truth_path.is_file()
        else sorted(p for p in args.truth_path.glob("*.json") if not p.name.startswith("_"))
    )
    if not files:
        print("No truth JSON files found.")
        sys.exit(1)

    total_err = 0
    for f in files:
        errs, warns = lint_one(f, args.pdf_dir, check_sha=not args.skip_sha)
        status = "PASS" if not errs else "FAIL"
        print(f"[{status}] {f.name} ({len(errs)} errors, {len(warns)} warnings)")
        for w in warns:
            print(f"  WARN: {w}")
        for e in errs:
            print(f"  ERR : {e}")
        total_err += len(errs)

    print(f"\nLinted {len(files)} file(s): {'ALL PASSED' if total_err == 0 else f'{total_err} ERROR(S)'}")
    sys.exit(0 if total_err == 0 else 1)


if __name__ == "__main__":
    main()
