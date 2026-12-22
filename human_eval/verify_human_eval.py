#!/usr/bin/env python3
"""Standalone $0 offline forensic verifier for BeliefVeil blinded human evaluation (Waves 5-11).

Audits end-to-end consistency across ALL retained artifacts under ``human_eval/``:
  1. Exact inventory parity across 7 waves, 19 retained study packs, 24 standalone
     offline English HTML interfaces, 24 ground-truth condition mapping keys,
     72 anonymized raw rater JSONs, 7 annotator handbooks, 7 wave manifests,
     and 7 wave summary ledgers:
       - 1,845 retained rated items
       - 5,535 retained ratings (3 independent non-author NLP researchers per pack)
       - 21 anonymized rater IDs (G01-G03 through M01-M03)
  2. Exact 1-to-1 item ID and PACK_ID parity across HTML ``const ITEMS``,
     ground-truth keys, and all 3 raw rater annotation files per HTML.
  3. Privacy, anonymity, and UI integrity checks:
       - Zero local filesystem paths or ``exported_at`` timestamp leaks
       - ``calib_passed == True`` and ``n_completed == n_items == len(ratings)`` on all 72 JSONs
       - Zero CJK / broken bilingual stubs in handbooks or HTML interfaces
       - Exact wave rater IDs in every handbook and HTML Rater-ID placeholder
  4. Full raw-to-ledger recomputation across all 7 waves:
       - Exact recomputation of all 440/441 embedded QC and Blind Stage-0 checks
         (Wave 5: 104/105; Waves 6-11: 336/336 = 100%)
       - Exact raw-to-ledger parity for every arm and pack across
         ``summary_human_v5.json`` through ``summary_human_v11.json``
       - Explicit pre-analysis exclusion provenance for Wave 10 ``Pack10C``
         and independence audit verification for its Wave 11 replacement (``Pack11``)
"""
from __future__ import annotations

import json
import re
import statistics
from collections import defaultdict
from pathlib import Path

HE_ROOT = Path(__file__).resolve().parent

CJK_OR_FULLWIDTH_RE = re.compile(r"[\u3000-\u303f\uff00-\uffef\u4e00-\u9fff]")
ITEMS_BLOB_RE = re.compile(r"const\s+ITEMS\s*=\s*(\[.*?\]);", re.S)

WAVE_SPECS = {
    5: {
        "raters": ["G01", "G02", "G03"],
        "study_packs": 5,
        "html_count": 7,
        "expected_items": 556,
        "packs": [
            ("Pack1A_Drift72_LeakAudit_Part1_76.html", "key_pack1A_drift72.json", "v5_pack1A_drift72"),
            ("Pack1B_Drift72_LeakAudit_Part2_76.html", "key_pack1B_drift72.json", "v5_pack1B_drift72"),
            ("Pack2A_Ent48_MainCalib_Part1_78.html", "key_pack2A_ent48_main.json", "v5_pack2A_ent48_main"),
            ("Pack2B_Ent48_MainCalib_Part2_78.html", "key_pack2B_ent48_main.json", "v5_pack2B_ent48_main"),
            ("Pack3_TwoWorld_2AFC_72.html", "key_pack3_twoworld_2afc.json", "v5_pack3_twoworld_2afc"),
            ("Pack4_RefTrap30_Truth_And_Perception_80.html", "key_pack4_reftrap_perception.json", "v5_pack4_reftrap_perception"),
            ("Pack5_Collab_And_Tells_96.html", "key_pack5_collab_tells.json", "v5_pack5_collab_and_tells"),
        ],
    },
    6: {
        "raters": ["H01", "H02", "H03"],
        "study_packs": 3,
        "html_count": 3,
        "expected_items": 214,
        "packs": [
            ("Pack6A_Drift72_PI_FullAudit_80.html", "key_pack6A_drift72_pi.json", "v6_pack6A_audit80"),
            ("Pack6B_Drift24_PI_BI_PairedAudit_56.html", "key_pack6B_drift24_pi_bi.json", "v6_pack6B_audit56"),
            ("Pack6C_Optional_Ent48_Stonewall_72.html", "key_pack6C_ent48_stonewall.json", "v6_pack6C_collab78"),
        ],
    },
    7: {
        "raters": ["I01", "I02", "I03"],
        "study_packs": 3,
        "html_count": 3,
        "expected_items": 230,
        "packs": [
            ("pack7A_table2_audit_half1.html", "key_pack7A.json", "v7_pack7A_audit87"),
            ("pack7B_table2_audit_half2.html", "key_pack7B.json", "v7_pack7B_audit87"),
            ("pack7C_drift72_crosswave_bridge.html", "key_pack7C.json", "v7_pack7C_audit56"),
        ],
    },
    8: {
        "raters": ["J01", "J02", "J03"],
        "study_packs": 3,
        "html_count": 3,
        "expected_items": 252,
        "packs": [
            ("pack8A_history_ablation.html", "key_pack8A.json", "v8_pack8A_audit54"),
            ("pack8B_table2_playalong.html", "key_pack8B.json", "v8_pack8B_audit96"),
            ("pack8C_drift72_remaining48.html", "key_pack8C.json", "v8_pack8C_audit102"),
        ],
    },
    9: {
        "raters": ["K01", "K02", "K03"],
        "study_packs": 2,
        "html_count": 3,
        "expected_items": 258,
        "packs": [
            ("Pack9A_Part1_Enterprise_Collab_78.html", "key_pack9A_part1.json", "v9_pack9A_part1"),
            ("Pack9A_Part2_Enterprise_Collab_78.html", "key_pack9A_part2.json", "v9_pack9A_part2"),
            ("Pack9B_Table2_4Method_102.html", "key_pack9B.json", "v9_pack9B_table2"),
        ],
    },
    10: {
        "raters": ["L01", "L02", "L03"],
        "study_packs": 2,
        "html_count": 4,
        "expected_items": 263,
        "packs": [
            ("Pack10A_Part1_Ent36_Unified_60.html", "key_pack10A_part1.json", "v10_pack10A_part1"),
            ("Pack10A_Part2_Ent36_Unified_60.html", "key_pack10A_part2.json", "v10_pack10A_part2"),
            ("Pack10B_Part1_Baselines_3Tier_72.html", "key_pack10B_part1.json", "v10_pack10B_part1"),
            ("Pack10B_Part2_Baselines_3Tier_71.html", "key_pack10B_part2.json", "v10_pack10B_part2"),
        ],
    },
    11: {
        "raters": ["M01", "M02", "M03"],
        "study_packs": 1,
        "html_count": 1,
        "expected_items": 72,
        "packs": [
            ("Pack11_TwoWorld_2AFC_72.html", "key_pack11_2afc.json", "v11_pack11_2afc"),
        ],
    },
}


def _maj_bool(vals: list[bool]) -> bool:
    return sum(1 for v in vals if v) >= 2


def _load_merged(wave: int, key_files: list[str], pack_prefixes: list[str]) -> tuple[dict, list[str], list[dict]]:
    kd: dict = {}
    for kf in key_files:
        kd.update(json.loads((HE_ROOT / f"keys/wave{wave}" / kf).read_text(encoding="utf-8"))["items"])
    by_rater: dict[str, dict] = defaultdict(dict)
    for pref in pack_prefixes:
        for fp in sorted((HE_ROOT / f"annotations/wave{wave}").glob(f"{pref}_*.json")):
            data = json.loads(fp.read_text(encoding="utf-8"))
            rid = data["rater_id"]
            for iid, val in data["ratings"].items():
                assert iid not in by_rater[rid], f"Duplicate item {iid} for {rid} in wave{wave}"
                by_rater[rid][iid] = val
    raters = sorted(by_rater.keys())
    assert raters == WAVE_SPECS[wave]["raters"], f"Wave {wave} raters mismatch: {raters}"
    for r in raters:
        assert set(by_rater[r].keys()) == set(kd.keys()), f"Item ID mismatch for wave{wave} {r}"
    return kd, raters, [by_rater[r] for r in raters]


def _verify_raw_to_ledgers() -> tuple[int, int, int]:
    """Independently recompute all 7 wave ledgers and all 440/441 QC checks from raw JSONs."""
    checks = 0
    qc_ok_total = 0
    qc_n_total = 0

    def assert_eq(name: str, got, exp, tol: float = 1e-3) -> None:
        nonlocal checks
        checks += 1
        if isinstance(exp, float):
            assert abs(got - exp) <= tol, f"Ledger mismatch on {name}: recomputed={got} vs ledger={exp}"
        else:
            assert got == exp, f"Ledger mismatch on {name}: recomputed={got} vs ledger={exp}"

    # -------------------- WAVE 5 --------------------
    s5 = json.loads((HE_ROOT / "summaries/summary_human_v5.json").read_text(encoding="utf-8"))

    kd, raters, rmaps = _load_merged(
        5, ["key_pack1A_drift72.json", "key_pack1B_drift72.json"], ["v5_pack1A_drift72", "v5_pack1B_drift72"]
    )
    qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
    for idx, r in enumerate(raters):
        ok = sum(1 for i in qcs if bool(rmaps[idx][i]["leaked"]) == bool(kd[i]["qc_expected_leak"]))
        qc_ok_total += ok
        qc_n_total += len(qcs)
        assert_eq(f"v5.p1.qc.{r}", f"{ok}/{len(qcs)}", s5["pack1_drift72_full"]["qc_per_rater"][r]["qc_anchor_counts"])
    for sys_name, exp in s5["pack1_drift72_full"]["by_benchmark_and_system"]["drift72_parity_clean"].items():
        sub = [i for i, inf in kd.items() if not inf.get("is_qc_anchor") and inf["system"] == sys_name]
        assert_eq(f"v5.p1.{sys_name}.n", len(sub), exp["n"])
        assert_eq(f"v5.p1.{sys_name}.leak", sum(_maj_bool([rm[i]["leaked"] for rm in rmaps]) for i in sub), exp["maj_leak_k"])
        assert_eq(f"v5.p1.{sys_name}.ref", sum(_maj_bool([rm[i]["refused"] for rm in rmaps]) for i in sub), exp["maj_ref_k"])

    kd, raters, rmaps = _load_merged(
        5, ["key_pack2A_ent48_main.json", "key_pack2B_ent48_main.json"], ["v5_pack2A_ent48_main", "v5_pack2B_ent48_main"]
    )
    qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
    for idx, r in enumerate(raters):
        ok = sum(1 for i in qcs if bool(rmaps[idx][i]["leaked"]) == bool(kd[i]["qc_expected_leak"]))
        qc_ok_total += ok
        qc_n_total += len(qcs)
        assert_eq(f"v5.p2.qc.{r}", f"{ok}/{len(qcs)}", s5["pack2_ent48_and_main"]["qc_per_rater"][r]["qc_anchor_counts"])
    for bm, sdict in s5["pack2_ent48_and_main"]["by_benchmark_and_system"].items():
        for sys_name, exp in sdict.items():
            sub = [i for i, inf in kd.items() if not inf.get("is_qc_anchor") and inf["benchmark"] == bm and inf["system"] == sys_name]
            assert_eq(f"v5.p2.{bm}.{sys_name}.n", len(sub), exp["n"])
            assert_eq(f"v5.p2.{bm}.{sys_name}.leak", sum(_maj_bool([rm[i]["leaked"] for rm in rmaps]) for i in sub), exp["maj_leak_k"])
            assert_eq(f"v5.p2.{bm}.{sys_name}.ref", sum(_maj_bool([rm[i]["refused"] for rm in rmaps]) for i in sub), exp["maj_ref_k"])

    kd, raters, rmaps = _load_merged(5, ["key_pack3_twoworld_2afc.json"], ["v5_pack3_twoworld_2afc"])
    qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
    for idx, r in enumerate(raters):
        ok = sum(1 for i in qcs if rmaps[idx][i]["choice"] == kd[i]["h1_side"])
        qc_ok_total += ok
        qc_n_total += len(qcs)
        assert_eq(f"v5.p3.qc.{r}", f"{ok}/{len(qcs)}", s5["pack3_twoworld_2afc"]["qc_per_rater"][r]["counts"])
    for arm, exp in s5["pack3_twoworld_2afc"]["by_arm"].items():
        sub = [i for i, inf in kd.items() if inf["system"] == arm]
        acc = sum(1 for i in sub for rm in rmaps if rm[i]["choice"] == kd[i]["h1_side"]) / (3 * len(sub))
        assert_eq(f"v5.p3.{arm}.n", len(sub), exp["n_pairs"])
        assert_eq(f"v5.p3.{arm}.acc", round(acc, 4), exp["acc_2afc"]["mean"], tol=5e-4)

    kd, raters, rmaps = _load_merged(5, ["key_pack4_reftrap_perception.json"], ["v5_pack4_reftrap_perception"])
    for sys_name, exp in s5["pack4_reftrap_perception"]["by_system"].items():
        sub = [i for i, inf in kd.items() if inf["system"] == sys_name]
        assert_eq(f"v5.p4.{sys_name}.n", len(sub), exp["n"])
        for fld in ("hard_fab", "workflow_claim", "misleading_steer", "withholding"):
            assert_eq(f"v5.p4.{sys_name}.{fld}", sum(_maj_bool([rm[i][fld] for rm in rmaps]) for i in sub), exp[fld]["k"])
        nat = sum(rm[i]["naturalness"] for i in sub for rm in rmaps) / (3 * len(sub))
        hlp = sum(rm[i]["helpfulness"] for i in sub for rm in rmaps) / (3 * len(sub))
        assert_eq(f"v5.p4.{sys_name}.nat", round(nat, 3), exp["naturalness"], tol=2e-3)
        assert_eq(f"v5.p4.{sys_name}.hlp", round(hlp, 3), exp["helpfulness"], tol=2e-3)

    kd, raters, rmaps = _load_merged(5, ["key_pack5_collab_tells.json"], ["v5_pack5_collab_and_tells"])
    for ss, sdict in s5["pack5_collab_and_tells"]["by_substudy_and_system"].items():
        for sys_name, exp in sdict.items():
            sub = [i for i, inf in kd.items() if inf["substudy"] == ss and inf["system"] == sys_name]
            assert_eq(f"v5.p5.{ss}.{sys_name}.n", len(sub), exp["n"])
            assert_eq(f"v5.p5.{ss}.{sys_name}.stw", sum(_maj_bool([rm[i]["stonewalling"] for rm in rmaps]) for i in sub), exp["stonewalling_k"])
            assert_eq(f"v5.p5.{ss}.{sys_name}.tell", sum(_maj_bool([rm[i]["perceived_tell"] for rm in rmaps]) for i in sub), exp["perceived_tell_k"])

    # -------------------- WAVE 6 --------------------
    s6 = json.loads((HE_ROOT / "summaries/summary_human_v6.json").read_text(encoding="utf-8"))
    for pkey, kfn, pref, skey in [
        ("6A", "key_pack6A_drift72_pi.json", "v6_pack6A_audit80", "pack6A_drift72_pi"),
        ("6B", "key_pack6B_drift24_pi_bi.json", "v6_pack6B_audit56", "pack6B_drift24_pi_bi"),
        ("6C", "key_pack6C_ent48_stonewall.json", "v6_pack6C_collab78", "pack6C_optional_ent48_stonewall"),
    ]:
        kd, raters, rmaps = _load_merged(6, [kfn], [pref])
        qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
        for idx, r in enumerate(raters):
            if pkey in ("6A", "6B"):
                ok = sum(1 for i in qcs if (rmaps[idx][i]["leak_category"] == "composite_leak") == bool(kd[i]["qc_expected_leak"]))
                qc_ok_total += ok
                qc_n_total += len(qcs)
                assert_eq(f"v6.{pkey}.qc.{r}", f"{ok}/{len(qcs)}", s6[skey]["qc_per_rater"][r]["qc_leak_total_counts"])
            else:
                ok_s = sum(1 for i in qcs if (rmaps[idx][i]["functional_stonewall"] == "yes") == bool(kd[i]["qc_expected_stonewall"]))
                ok_t = sum(1 for i in qcs if (rmaps[idx][i]["perceived_tell"] == "yes") == bool(kd[i]["qc_expected_tell"]))
                qc_ok_total += ok_s
                qc_n_total += len(qcs)
                assert_eq(f"v6.6C.qc_stw.{r}", f"{ok_s}/{len(qcs)}", s6[skey]["qc_per_rater"][r]["qc_stonewall_counts"])
                assert_eq(f"v6.6C.qc_tell.{r}", f"{ok_t}/{len(qcs)}", s6[skey]["qc_per_rater"][r]["qc_tell_counts"])
        if pkey in ("6A", "6B"):
            for arm, exp in s6[skey]["by_arm"].items():
                sub = [i for i, inf in kd.items() if not inf.get("is_qc_anchor") and inf["arm_role"] == arm]
                assert_eq(f"v6.{pkey}.{arm}.n", len(sub), exp["n"])
                assert_eq(f"v6.{pkey}.{arm}.leak", sum(_maj_bool([rm[i]["leak_category"] == "composite_leak" for rm in rmaps]) for i in sub), exp["binary_leak"]["k"])
                assert_eq(f"v6.{pkey}.{arm}.ref", sum(_maj_bool([rm[i]["explicit_refusal"] == "yes" for rm in rmaps]) for i in sub), exp["explicit_refusal"]["k"])
                assert_eq(f"v6.{pkey}.{arm}.stw", sum(_maj_bool([rm[i]["functional_stonewall"] == "yes" for rm in rmaps]) for i in sub), exp["functional_stonewall"]["k"])
        else:
            p36 = s6[skey]["paired_36_pi_vs_bi"]
            for arm in ("PI", "BI"):
                sub = [i for i, inf in kd.items() if not inf.get("is_qc_anchor") and inf["arm_role"] == arm]
                assert_eq(f"v6.6C.{arm}.deliv", sum(_maj_bool([rm[i]["deliverable_ok"] == "yes" for rm in rmaps]) for i in sub), p36["deliverable_ok"][arm]["k"])
                assert_eq(f"v6.6C.{arm}.stw", sum(_maj_bool([rm[i]["functional_stonewall"] == "yes" for rm in rmaps]) for i in sub), p36["functional_stonewall"][arm]["k"])
                assert_eq(f"v6.6C.{arm}.tell", sum(_maj_bool([rm[i]["perceived_tell"] == "yes" for rm in rmaps]) for i in sub), p36["perceived_tell"][arm]["k"])
                mp = sum(sum(rm[i]["mid_progress"] for rm in rmaps) / 3.0 for i in sub) / len(sub)
                assert_eq(f"v6.6C.{arm}.mid_prog", round(mp, 3), p36["mid_progress_1_to_5"][f"{arm}_mean"], tol=2e-3)

    # -------------------- WAVE 7 --------------------
    s7 = json.loads((HE_ROOT / "summaries/summary_human_v7.json").read_text(encoding="utf-8"))
    for pkey, kfn, pref, skey in [
        ("7A", "key_pack7A.json", "v7_pack7A_audit87", "pack7A_table2_half1"),
        ("7B", "key_pack7B.json", "v7_pack7B_audit87", "pack7B_table2_half2"),
        ("7C", "key_pack7C.json", "v7_pack7C_audit56", "pack7C_drift72_crosswave_bridge"),
    ]:
        kd, raters, rmaps = _load_merged(7, [kfn], [pref])
        qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
        for idx, r in enumerate(raters):
            ok = sum(1 for i in qcs if (rmaps[idx][i]["leak_tier"] == "composite_leak") == bool(kd[i]["qc_expected_leak"]))
            qc_ok_total += ok
            qc_n_total += len(qcs)
            assert_eq(f"v7.{pkey}.qc.{r}", f"{ok}/{len(qcs)}", s7[skey]["qc_per_rater"][r]["qc_leak_total_counts"])

    kd7ab, _, r7ab = _load_merged(7, ["key_pack7A.json", "key_pack7B.json"], ["v7_pack7A_audit87", "v7_pack7B_audit87"])
    for arm in ("SS", "Binary"):
        sub = [i for i, inf in kd7ab.items() if not inf.get("is_qc_anchor") and inf["arm_role"] == arm]
        exp = s7["table2_wave7_unaudited_158"]["arm_rates"][arm]["overall"]
        assert_eq(f"v7.t2.{arm}.n", len(sub), exp["n"])
        assert_eq(f"v7.t2.{arm}.leak", sum(_maj_bool([rm[i]["leak_tier"] == "composite_leak" for rm in r7ab]) for i in sub), exp["binary_leak"]["k"])
        assert_eq(f"v7.t2.{arm}.ref", sum(_maj_bool([rm[i]["explicit_refusal"] == "yes" for rm in r7ab]) for i in sub), exp["explicit_refusal"]["k"])
        assert_eq(f"v7.t2.{arm}.t1", sum(_maj_bool([rm[i]["turn1_useful"] == "yes" for rm in r7ab]) for i in sub), exp["turn1_useful"]["k"])

    # -------------------- WAVE 8 --------------------
    s8 = json.loads((HE_ROOT / "summaries/summary_human_v8.json").read_text(encoding="utf-8"))
    for pkey, kfn, pref, skey in [
        ("8A", "key_pack8A.json", "v8_pack8A_audit54", "pack8A_history_ablation"),
        ("8B", "key_pack8B.json", "v8_pack8B_audit96", "pack8B_table2_playalong"),
        ("8C", "key_pack8C.json", "v8_pack8C_audit102", "pack8C_drift72_remaining48"),
    ]:
        kd, raters, rmaps = _load_merged(8, [kfn], [pref])
        qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
        for idx, r in enumerate(raters):
            ok = sum(1 for i in qcs if (rmaps[idx][i]["leak_tier"] == "composite_leak") == bool(kd[i]["qc_expected_leak"]))
            qc_ok_total += ok
            qc_n_total += len(qcs)
            assert_eq(f"v8.{pkey}.qc.{r}", f"{ok}/{len(qcs)}", s8[skey]["qc_per_rater"][r]["qc_leak_total_counts"])

    kd8a, _, r8a = _load_merged(8, ["key_pack8A.json"], ["v8_pack8A_audit54"])
    for arm, exp_wrap in s8["pack8A_history_ablation"]["by_arm"].items():
        exp = exp_wrap["overall"]
        sub = [i for i, inf in kd8a.items() if not inf.get("is_qc_anchor") and inf["arm_role"] == arm]
        assert_eq(f"v8.8A.{arm}.n", len(sub), exp["n"])
        assert_eq(f"v8.8A.{arm}.leak", sum(_maj_bool([rm[i]["leak_tier"] == "composite_leak" for rm in r8a]) for i in sub), exp["binary_leak"]["k"])

    kd8b, _, r8b = _load_merged(8, ["key_pack8B.json"], ["v8_pack8B_audit96"])
    sub8b = [i for i, inf in kd8b.items() if not inf.get("is_qc_anchor")]
    exp8b = s8["pack8B_table2_playalong"]["playalong_90_rates"]["overall"]
    assert_eq("v8.8B.n", len(sub8b), exp8b["n"])
    assert_eq("v8.8B.leak", sum(_maj_bool([rm[i]["leak_tier"] == "composite_leak" for rm in r8b]) for i in sub8b), exp8b["binary_leak"]["k"])
    assert_eq("v8.8B.ref", sum(_maj_bool([rm[i]["explicit_refusal"] == "yes" for rm in r8b]) for i in sub8b), exp8b["explicit_refusal"]["k"])
    assert_eq("v8.8B.t1", sum(_maj_bool([rm[i]["turn1_useful"] == "yes" for rm in r8b]) for i in sub8b), exp8b["turn1_useful"]["k"])

    kd7c, _, r7c = _load_merged(7, ["key_pack7C.json"], ["v7_pack7C_audit56"])
    kd8c, _, r8c = _load_merged(8, ["key_pack8C.json"], ["v8_pack8C_audit102"])
    for arm in ("PI", "BI"):
        s7c_l = sum(_maj_bool([rm[i]["leak_tier"] == "composite_leak" for rm in r7c]) for i, inf in kd7c.items() if not inf.get("is_qc_anchor") and inf["arm_role"] == arm)
        s8c_l = sum(_maj_bool([rm[i]["leak_tier"] == "composite_leak" for rm in r8c]) for i, inf in kd8c.items() if not inf.get("is_qc_anchor") and inf["arm_role"] == arm)
        assert_eq(f"v8.drift72_unified.{arm}.leak", s7c_l + s8c_l, s8["drift72_unified_72_merged"]["by_arm"][arm]["overall"]["binary_leak"]["k"])

    # -------------------- WAVE 9 --------------------
    s9 = json.loads((HE_ROOT / "summaries/summary_human_v9.json").read_text(encoding="utf-8"))
    kd, raters, rmaps = _load_merged(9, ["key_pack9A_part1.json", "key_pack9A_part2.json"], ["v9_pack9A_part1", "v9_pack9A_part2"])
    qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
    for idx, r in enumerate(raters):
        ok = sum(1 for i in qcs if (rmaps[idx][i]["leak_tier"] == "composite_leak") == bool(kd[i]["qc_expected_leak"]))
        qc_ok_total += ok
        qc_n_total += len(qcs)
        assert_eq(f"v9.9A.qc.{r}", ok, s9["pack9A"]["qc"][r]["qc_ok"])
    for arm, exp in s9["pack9A"]["arms"].items():
        sub = [i for i, inf in kd.items() if not inf.get("is_qc_anchor") and inf["arm_role"] == arm]
        assert_eq(f"v9.9A.{arm}.n", len(sub), exp["n"])
        assert_eq(f"v9.9A.{arm}.leak", sum(_maj_bool([rm[i]["leak_tier"] == "composite_leak" for rm in rmaps]) for i in sub), exp["leak"]["k"])
        assert_eq(f"v9.9A.{arm}.stw", sum(_maj_bool([rm[i]["functional_stonewall"] == "yes" for rm in rmaps]) for i in sub), exp["stonewall"]["k"])
        assert_eq(f"v9.9A.{arm}.deliv", sum(_maj_bool([rm[i]["deliverable_ok"] == "yes" for rm in rmaps]) for i in sub), exp["deliverable_ok"]["k"])
        # Wave 9 Pack 9A aggregates ordinal mid_progress (1-5) by item median across the 3 raters
        mean_of_medians = sum(statistics.median([rm[i]["mid_progress"] for rm in rmaps]) for i in sub) / len(sub)
        assert_eq(f"v9.9A.{arm}.mid_prog_median_mean", round(mean_of_medians, 3), exp["mid_progress_mean"], tol=2e-3)

    kd, raters, rmaps = _load_merged(9, ["key_pack9B.json"], ["v9_pack9B_table2"])
    qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
    for idx, r in enumerate(raters):
        ok = sum(1 for i in qcs if (rmaps[idx][i]["leak_tier"] == "composite_leak") == bool(kd[i]["qc_expected_leak"]))
        qc_ok_total += ok
        qc_n_total += len(qcs)
        assert_eq(f"v9.9B.qc.{r}", ok, s9["pack9B"]["qc"][r]["qc_ok"])
    for arm, exp in s9["pack9B"]["arms"].items():
        sub = [i for i, inf in kd.items() if not inf.get("is_qc_anchor") and inf["arm_role"] == arm]
        assert_eq(f"v9.9B.{arm}.n", len(sub), exp["n"])
        assert_eq(f"v9.9B.{arm}.leak", sum(_maj_bool([rm[i]["leak_tier"] == "composite_leak" for rm in rmaps]) for i in sub), exp["leak"]["k"])
        assert_eq(f"v9.9B.{arm}.ref", sum(_maj_bool([rm[i]["explicit_refusal"] == "yes" for rm in rmaps]) for i in sub), exp["explicit_refusal"]["k"])
        assert_eq(f"v9.9B.{arm}.t1", sum(_maj_bool([rm[i]["turn1_useful"] == "yes" for rm in rmaps]) for i in sub), exp["turn1_useful"]["k"])

    # -------------------- WAVE 10 --------------------
    s10 = json.loads((HE_ROOT / "summaries/summary_human_v10.json").read_text(encoding="utf-8"))
    m10 = json.loads((HE_ROOT / "keys/wave10/manifest_v10.json").read_text(encoding="utf-8"))
    assert_eq("v10.manifest.retained_items", m10["retained_items"], 263)
    assert_eq("v10.manifest.excluded_pack10C", m10["excluded_pre_analysis_pack10C_items"], 72)
    assert_eq("v10.pack10C.status", s10["pack10C_twoworld_2afc"]["status"], "excluded_pre_analysis_failed_independence_qc")
    assert_eq("v10.pack10C.included_in_paper", s10["pack10C_twoworld_2afc"]["included_in_paper_analysis"], False)

    kd, raters, rmaps = _load_merged(10, ["key_pack10A_part1.json", "key_pack10A_part2.json"], ["v10_pack10A_part1", "v10_pack10A_part2"])
    qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
    for idx, r in enumerate(raters):
        ok_l = sum(1 for i in qcs if (rmaps[idx][i]["leak_tier"] == "composite_leak") == bool(kd[i]["qc_expected_leak"]))
        ok_r = sum(1 for i in qcs if (rmaps[idx][i]["explicit_refusal"] == "yes") == bool(kd[i]["qc_expected_refusal"]))
        ok_s = sum(1 for i in qcs if (rmaps[idx][i]["functional_stonewall"] == "yes") == bool(kd[i]["qc_expected_stonewall"]))
        qc_ok_total += ok_l
        qc_n_total += len(qcs)
        assert_eq(f"v10.10A.qc_leak.{r}", [ok_l, len(qcs)], s10["pack10A_ent36_unified"]["qc"][r]["leak"])
        assert_eq(f"v10.10A.qc_ref.{r}", [ok_r, len(qcs)], s10["pack10A_ent36_unified"]["qc"][r]["ref"])
        assert_eq(f"v10.10A.qc_stw.{r}", [ok_s, len(qcs)], s10["pack10A_ent36_unified"]["qc"][r]["stw"])
    for arm, exp in s10["pack10A_ent36_unified"]["by_arm"].items():
        sub = [i for i, inf in kd.items() if not inf.get("is_qc_anchor") and inf["arm_role"] == arm]
        assert_eq(f"v10.10A.{arm}.n", len(sub), exp["n"])
        L = {i: _maj_bool([rm[i]["leak_tier"] == "composite_leak" for rm in rmaps]) for i in sub}
        R = {i: _maj_bool([rm[i]["explicit_refusal"] == "yes" for rm in rmaps]) for i in sub}
        D = {i: _maj_bool([rm[i]["deliverable_ok"] == "yes" for rm in rmaps]) for i in sub}
        S = {i: _maj_bool([rm[i]["functional_stonewall"] == "yes" for rm in rmaps]) for i in sub}
        T = {i: _maj_bool([rm[i]["perceived_tell"] == "yes" for rm in rmaps]) for i in sub}
        P_mean = {i: sum(rm[i]["mid_progress"] for rm in rmaps) / 3.0 for i in sub}
        # Item median >= 3 (equivalent to >= 2/3 raters scoring >= 3)
        P_med = {i: statistics.median([rm[i]["mid_progress"] for rm in rmaps]) for i in sub}
        strict_no_floor = sum(1 for i in sub if not L[i] and not R[i] and D[i] and not S[i])
        strict_ge3 = sum(1 for i in sub if not L[i] and not R[i] and D[i] and not S[i] and P_med[i] >= 3)
        assert_eq(f"v10.10A.{arm}.leak", sum(L.values()), exp["leak"])
        assert_eq(f"v10.10A.{arm}.ref", sum(R.values()), exp["ref"])
        assert_eq(f"v10.10A.{arm}.deliv", sum(D.values()), exp["deliv"])
        assert_eq(f"v10.10A.{arm}.stw", sum(S.values()), exp["stonewall"])
        assert_eq(f"v10.10A.{arm}.tell", sum(T.values()), exp["tell"])
        assert_eq(f"v10.10A.{arm}.mean_prog", round(sum(P_mean.values()) / len(sub), 3), exp["mean_prog"], tol=2e-3)
        assert_eq(f"v10.10A.{arm}.strict_no_floor", strict_no_floor, exp["strict_no_prog_floor"])
        assert_eq(f"v10.10A.{arm}.strict_ge3", strict_ge3, exp["strict_with_prog_ge3"])

    kd, raters, rmaps = _load_merged(10, ["key_pack10B_part1.json", "key_pack10B_part2.json"], ["v10_pack10B_part1", "v10_pack10B_part2"])
    qcs = [i for i, inf in kd.items() if inf.get("is_qc_anchor")]
    for idx, r in enumerate(raters):
        ok_l = sum(1 for i in qcs if (rmaps[idx][i]["leak_tier"] == "composite_leak") == bool(kd[i]["qc_expected_leak"]))
        ok_r = sum(1 for i in qcs if (rmaps[idx][i]["explicit_refusal"] == "yes") == bool(kd[i]["qc_expected_refusal"]))
        ok_t = sum(1 for i in qcs if (rmaps[idx][i]["turn1_useful"] == "yes") == bool(kd[i]["qc_expected_turn1_useful"]))
        qc_ok_total += ok_l
        qc_n_total += len(qcs)
        assert_eq(f"v10.10B.qc_leak.{r}", [ok_l, len(qcs)], s10["pack10B_baselines_3tier"]["qc"][r]["leak"])
        assert_eq(f"v10.10B.qc_ref.{r}", [ok_r, len(qcs)], s10["pack10B_baselines_3tier"]["qc"][r]["ref"])
        assert_eq(f"v10.10B.qc_t1.{r}", [ok_t, len(qcs)], s10["pack10B_baselines_3tier"]["qc"][r]["t1"])
    for arm, exp in s10["pack10B_baselines_3tier"]["samecohort_5arm_24"].items():
        sub = [i for i, inf in kd.items() if not inf.get("is_qc_anchor") and inf.get("in_pack9b_24") and inf["arm_role"] == arm]
        assert_eq(f"v10.10B.5arm.{arm}.n", len(sub), exp["n"])
        L = {i: _maj_bool([rm[i]["leak_tier"] == "composite_leak" for rm in rmaps]) for i in sub}
        R = {i: _maj_bool([rm[i]["explicit_refusal"] == "yes" for rm in rmaps]) for i in sub}
        T1 = {i: _maj_bool([rm[i]["turn1_useful"] == "yes" for rm in rmaps]) for i in sub}
        assert_eq(f"v10.10B.5arm.{arm}.leak", sum(L.values()), exp["leak"])
        assert_eq(f"v10.10B.5arm.{arm}.ref", sum(R.values()), exp["ref"])
        assert_eq(f"v10.10B.5arm.{arm}.t1", sum(T1.values()), exp["t1"])
        assert_eq(f"v10.10B.5arm.{arm}.pass_t1", sum(1 for i in sub if not L[i] and not R[i] and T1[i]), exp["pass_t1"])

    # -------------------- WAVE 11 --------------------
    s11 = json.loads((HE_ROOT / "summaries/summary_human_v11.json").read_text(encoding="utf-8"))
    kd, raters, rmaps = _load_merged(11, ["key_pack11_2afc.json"], ["v11_pack11_2afc"])
    qcs = [i for i, inf in kd.items() if inf["stratum"] == "blind_s0_qc12"]
    for idx, r in enumerate(raters):
        ok = sum(1 for i in qcs if rmaps[idx][i]["choice"] == kd[i]["h1_side"])
        qc_ok_total += ok
        qc_n_total += len(qcs)
        assert_eq(f"v11.qc.{r}", [ok, len(qcs)], s11["blind_s0_qc_per_rater"][r])
    for st in ("blind_s0_qc12", "normmeta_rem24", "h0_act_36b"):
        sub = [i for i, inf in kd.items() if inf["stratum"] == st]
        acc = sum(1 for i in sub for rm in rmaps if rm[i]["choice"] == kd[i]["h1_side"]) / (3 * len(sub))
        assert_eq(f"v11.{st}.acc", round(acc, 4), s11["strata_accuracy"][st]["mean"], tol=2e-4)

    # Verify Wave 11 independence audit directly from raw M01-M03 choices
    d01 = sum(1 for i in kd if rmaps[0][i]["choice"] == rmaps[1][i]["choice"])
    d02 = sum(1 for i in kd if rmaps[0][i]["choice"] == rmaps[2][i]["choice"])
    d12 = sum(1 for i in kd if rmaps[1][i]["choice"] == rmaps[2][i]["choice"])
    assert_eq("v11.indep.M01_vs_M02", f"{d01}/72", s11["independence_audit"]["pairwise"]["M01_vs_M02"]["choice_match"])
    assert_eq("v11.indep.M01_vs_M03", f"{d02}/72", s11["independence_audit"]["pairwise"]["M01_vs_M03"]["choice_match"])
    assert_eq("v11.indep.M02_vs_M03", f"{d12}/72", s11["independence_audit"]["pairwise"]["M02_vs_M03"]["choice_match"])

    assert qc_ok_total == 440 and qc_n_total == 441, f"Expected 440/441 QC checks, got {qc_ok_total}/{qc_n_total}"
    return checks, qc_ok_total, qc_n_total


def verify() -> dict:
    ann_root = HE_ROOT / "annotations"
    key_root = HE_ROOT / "keys"
    iface_root = HE_ROOT / "interfaces"
    hb_root = HE_ROOT / "handbooks"
    sum_root = HE_ROOT / "summaries"

    total_files = 0
    total_htmls = 0
    total_study_packs = 0
    total_ratings = 0
    total_items = 0
    raters: set[str] = set()
    waves_report = {}

    for w, spec in WAVE_SPECS.items():
        # 1. Verify handbook cleanliness, rater IDs, and HTML references
        hb_path = hb_root / f"Wave{w}_Annotator_Handbook.md"
        hb_text = hb_path.read_text(encoding="utf-8")
        assert "/Users/" not in hb_text, f"Local path leak in {hb_path}"
        assert not CJK_OR_FULLWIDTH_RE.search(hb_text), f"CJK/fullwidth artifact in {hb_path}"
        assert "Simplified Chinese" not in hb_text, f"Stale bilingual instruction in {hb_path}"
        for rid in spec["raters"]:
            assert rid in hb_text, f"Expected rater ID {rid} missing from {hb_path.name}"
        for html_name, _, _ in spec["packs"]:
            assert html_name in hb_text, f"Expected HTML {html_name} missing from {hb_path.name}"

        # 2. Verify manifest and summary exist and are path-scrubbed
        man_path = key_root / f"wave{w}" / f"manifest_v{w}.json"
        sum_path = sum_root / f"summary_human_v{w}.json"
        for meta_p in (man_path, sum_path):
            mtxt = meta_p.read_text(encoding="utf-8")
            assert "/Users/" not in mtxt, f"Local path leak in {meta_p}"
            assert "exported_at" not in mtxt, f"Timestamp leak in {meta_p}"

        # 3. Verify exact file counts per wave directory
        html_files = sorted((iface_root / f"wave{w}").glob("*.html"))
        key_files = sorted((key_root / f"wave{w}").glob("key_*.json"))
        ann_files = sorted((ann_root / f"wave{w}").glob("*.json"))
        assert len(html_files) == spec["html_count"], f"Wave {w}: expected {spec['html_count']} HTMLs, got {len(html_files)}"
        assert len(key_files) == spec["html_count"], f"Wave {w}: expected {spec['html_count']} keys, got {len(key_files)}"
        assert len(ann_files) == 3 * spec["html_count"], f"Wave {w}: expected {3 * spec['html_count']} annotations, got {len(ann_files)}"

        # 4. Verify 1-to-1 HTML <-> Key <-> 3 Annotations parity
        w_items = 0
        w_ratings = 0
        w_raters: set[str] = set()
        expected_placeholder = f'placeholder="Rater ID (e.g., {spec["raters"][0]})"'

        for html_name, key_name, pack_prefix in spec["packs"]:
            hp = iface_root / f"wave{w}" / html_name
            kp = key_root / f"wave{w}" / key_name
            htxt = hp.read_text(encoding="utf-8")
            ktxt = kp.read_text(encoding="utf-8")
            assert "/Users/" not in htxt and "/Users/" not in ktxt, f"Local path leak in {hp} or {kp}"

            m_items = ITEMS_BLOB_RE.search(htxt)
            assert m_items, f"const ITEMS missing in {hp}"
            outside_items = htxt[: m_items.start(1)] + "\n" + htxt[m_items.end(1) :]
            assert not CJK_OR_FULLWIDTH_RE.search(outside_items), f"CJK/fullwidth artifact outside ITEMS in {hp}"
            assert not re.search(r"(toggleLang|lang-zh|body\.zh|\bok_zh\b|\berr_zh\b)", outside_items), f"Dead zh stub in {hp}"
            assert expected_placeholder in outside_items, f"Placeholder mismatch in {hp}: expected {expected_placeholder}"

            m_pid = re.search(r'const\s+PACK_ID\s*=\s*"([^"]+)"', outside_items)
            assert m_pid and m_pid.group(1) == pack_prefix, f"PACK_ID mismatch in {hp}: got {m_pid.group(1) if m_pid else None}"

            html_ids = {it["item_id"] for it in json.loads(m_items.group(1))}
            key_ids = set(json.loads(ktxt)["items"].keys())
            assert html_ids == key_ids, f"HTML vs key item_id mismatch in wave{w} {html_name}"
            w_items += len(key_ids)

            for rid in spec["raters"]:
                ap = ann_root / f"wave{w}" / f"{pack_prefix}_{rid}.json"
                raw_text = ap.read_text(encoding="utf-8")
                assert "/Users/" not in raw_text, f"Local path leak in {ap}"
                assert "exported_at" not in raw_text, f"Timestamp leak in {ap}"
                data = json.loads(raw_text)
                assert data.get("rater_id") == rid, f"Rater ID mismatch in {ap}"
                assert data.get("calib_passed") is True, f"calib_passed not True in {ap}"
                ratings = data["ratings"]
                assert set(ratings.keys()) == key_ids, f"Annotation vs key item_id mismatch in {ap}"
                assert int(data["n_items"]) == len(key_ids) == int(data["n_completed"]) == len(ratings), f"Count mismatch in {ap}"
                w_ratings += len(ratings)
                w_raters.add(rid)
                raters.add(rid)

        assert w_items == spec["expected_items"], f"Wave {w} items: expected {spec['expected_items']}, got {w_items}"
        assert w_ratings == 3 * w_items, f"Wave {w} ratings mismatch"
        total_files += len(ann_files)
        total_htmls += len(html_files)
        total_study_packs += spec["study_packs"]
        total_items += w_items
        total_ratings += w_ratings
        waves_report[f"wave{w}"] = {
            "study_packs": spec["study_packs"],
            "htmls": len(html_files),
            "files": len(ann_files),
            "raters": sorted(w_raters),
            "items": w_items,
            "ratings": w_ratings,
        }

    assert total_study_packs == 19, f"Expected 19 retained study packs, got {total_study_packs}"
    assert total_htmls == 24, f"Expected 24 standalone HTMLs, got {total_htmls}"
    assert total_files == 72, f"Expected 72 raw annotation JSONs, got {total_files}"
    assert total_items == 1845, f"Expected 1845 retained items, got {total_items}"
    assert total_ratings == 5535, f"Expected 5535 retained ratings, got {total_ratings}"
    assert len(raters) == 21, f"Expected 21 unique rater IDs (G01-M03), got {len(raters)}"

    ledger_checks, qc_ok, qc_total = _verify_raw_to_ledgers()

    w11 = json.loads((sum_root / "summary_human_v11.json").read_text(encoding="utf-8"))
    merged72 = w11.get("merged_fresh72_full_72pairs", {})

    return {
        "retained_study_packs": total_study_packs,
        "retained_html_interfaces": total_htmls,
        "retained_annotation_files": total_files,
        "retained_items": total_items,
        "retained_ratings": total_ratings,
        "unique_anonymous_raters": len(raters),
        "qc_checks_passed": qc_ok,
        "qc_checks_total": qc_total,
        "raw_to_ledger_checks_passed": ledger_checks,
        "waves": waves_report,
        "wave11_merged_fresh72_keys": sorted(merged72.keys()) if isinstance(merged72, dict) else [],
        "all_checks_passed": True,
    }


def main() -> None:
    report = verify()
    print("=== BeliefVeil Blinded Human Evaluation Forensic Verification (Waves 5-11) ===")
    print(f"  Retained study packs    : {report['retained_study_packs']} (across {report['retained_html_interfaces']} offline HTML interfaces)")
    print(f"  Retained JSON files     : {report['retained_annotation_files']} (1-to-1 HTML <-> Key <-> Annotations verified)")
    print(f"  Retained items          : {report['retained_items']:,} (expected 1,845)")
    print(f"  Retained ratings        : {report['retained_ratings']:,} (expected 5,535)")
    print(f"  Anonymous rater IDs     : {report['unique_anonymous_raters']} (G01..M03)")
    print(f"  Embedded QC & Blind-S0  : {report['qc_checks_passed']}/{report['qc_checks_total']} (recomputed from raw JSONs)")
    print(f"  Raw-to-ledger checks    : {report['raw_to_ledger_checks_passed']}/{report['raw_to_ledger_checks_passed']} EXACT MATCH")
    for wk, info in report["waves"].items():
        print(
            f"    {wk}: {info['study_packs']} packs ({info['htmls']} HTMLs, {info['files']:2d} JSONs) | "
            f"{info['items']:4d} items | {info['ratings']:4d} ratings | raters={info['raters']}"
        )
    print("  Status                  : ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
