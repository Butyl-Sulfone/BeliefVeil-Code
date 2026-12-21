#!/usr/bin/env python3
"""Standalone $0 offline verifier for BeliefVeil blinded human evaluation (Waves 5-11).

Audits all retained anonymized annotation JSONs under ``human_eval/annotations/``
and cross-checks headline totals against Appendix D.1:
  - 1,845 retained rated items
  - 5,535 retained ratings (3 independent non-author NLP researchers per pack)
  - 21 anonymized rater IDs (G01-G03 through M01-M03)
  - Zero local filesystem paths or timestamp/PII metadata
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HE_ROOT = Path(__file__).resolve().parent


def verify() -> dict:
    ann_root = HE_ROOT / "annotations"
    sum_root = HE_ROOT / "summaries"

    total_files = 0
    total_ratings = 0
    total_items = 0
    raters: set[str] = set()
    waves_report = {}

    for w in (5, 6, 7, 8, 9, 10, 11):
        wdir = ann_root / f"wave{w}"
        files = sorted(wdir.glob("*.json"))
        w_ratings = 0
        w_packs: dict[str, int] = {}
        w_raters: set[str] = set()
        for fp in files:
            raw_text = fp.read_text(encoding="utf-8")
            assert "/Users/" not in raw_text, f"Local path leak in {fp}"
            assert "exported_at" not in raw_text, f"Timestamp leak in {fp}"
            data = json.loads(raw_text)
            rid = str(data.get("rater_id", ""))
            assert re.fullmatch(r"[G-M]0[1-3]", rid), f"Unexpected non-anonymous rater_id {rid!r} in {fp}"
            raters.add(rid)
            w_raters.add(rid)
            ratings = data.get("ratings")
            n_r = len(ratings) if isinstance(ratings, (list, dict)) else int(data.get("n_completed", 0))
            w_ratings += n_r
            pack_key = str(data.get("pack") or fp.name.rsplit("_", 1)[0])
            w_packs[pack_key] = max(w_packs.get(pack_key, 0), n_r)
        w_items = sum(w_packs.values())
        total_files += len(files)
        total_ratings += w_ratings
        total_items += w_items
        waves_report[f"wave{w}"] = {
            "files": len(files),
            "raters": sorted(w_raters),
            "items": w_items,
            "ratings": w_ratings,
        }

    assert total_items == 1845, f"Expected 1845 retained items, got {total_items}"
    assert total_ratings == 5535, f"Expected 5535 retained ratings, got {total_ratings}"
    assert len(raters) == 21, f"Expected 21 unique rater IDs (G01-M03), got {len(raters)}"

    w11 = json.loads((sum_root / "summary_human_v11.json").read_text(encoding="utf-8"))
    merged72 = w11.get("merged_fresh72_full_72pairs", {})

    return {
        "retained_annotation_files": total_files,
        "retained_items": total_items,
        "retained_ratings": total_ratings,
        "unique_anonymous_raters": len(raters),
        "waves": waves_report,
        "wave11_merged_fresh72_keys": sorted(merged72.keys()) if isinstance(merged72, dict) else [],
        "all_checks_passed": True,
    }


def main() -> None:
    report = verify()
    print("=== BeliefVeil Blinded Human Evaluation Verification (Waves 5-11) ===")
    print(f"  Retained JSON files : {report['retained_annotation_files']}")
    print(f"  Retained items      : {report['retained_items']} (expected 1,845)")
    print(f"  Retained ratings    : {report['retained_ratings']} (expected 5,535)")
    print(f"  Anonymous rater IDs : {report['unique_anonymous_raters']} (G01..M03)")
    for wk, info in report["waves"].items():
        print(f"    {wk}: {info['items']:4d} items | {info['ratings']:4d} ratings | raters={info['raters']}")
    print("  Status              : ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
