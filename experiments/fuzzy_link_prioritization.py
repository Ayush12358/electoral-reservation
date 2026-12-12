"""Rank the 440 fuzzy-link adjudication queue by reviewer-relevant stakes.

Pre-specified rule: LARGE_CAP = |CAPABILITY| >= 10 pp. Tiers prioritise
female candidates first, then winners, then large-|CAPABILITY| rows:
T1 female+winner+large, T2 female+winner+small, T3 female+nonwinner+large,
T4 female+nonwinner+small, T5 male+winner+large, T6 male+winner+small,
T7 male+nonwinner+large, T8 male+nonwinner+small. Within a tier, sort by
|CAPABILITY| descending, then match_score descending (review_id ascending is
the deterministic final tie-break). This script fills NO adjudication
decisions: decision/evidence_reference/reviewer/reviewed_at_utc/notes stay
blank for human reviewers.

Cross-check note: the female counts in the commissioned spec (female=28,
female winners=3, T1=2/T2=1/T3=6/T4=19, and the three named female winners)
reproduce exactly from the inputs. Its male counts (winners=37,
T5=11/T6=23/T7=47/T8=331) do NOT: joining the template to
merge_audit_exact.csv on PARL_ROW_ID under the stated rule gives winners=41
and T5=14/T6=24/T7=45/T8=329 (all four female tiers unchanged). The script
asserts the counts that the stated rule actually produces on the stated
inputs and records the discrepancy in the summary JSON instead of
reclassifying rows to match the erroneous expectation.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from electoral_pipeline import environment_info  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "experiments" / "results"
TEMPLATE_PATH = RESULTS / "entity_resolution_adjudication_template.csv"
AUDIT_PATH = RESULTS / "merge_audit_exact.csv"
QUEUE_PATH = RESULTS / "entity_resolution_prioritized_queue.csv"
SUMMARY_PATH = RESULTS / "entity_resolution_prioritization_summary.json"

LARGE_CAP_THRESHOLD_PP = 10.0
DECISION_COLUMNS = ["decision", "evidence_reference", "reviewer", "reviewed_at_utc", "notes"]
ADDED_COLUMNS = ["rank", "tier", "FEMALE", "WINNER", "CAPABILITY", "LARGE_CAP"]

# Counts produced by the stated rule on the stated inputs (asserted below).
EXPECTED_TIER_COUNTS = {"T1": 2, "T2": 1, "T3": 6, "T4": 19, "T5": 14, "T6": 24, "T7": 45, "T8": 329}
EXPECTED_FEMALE = 28
EXPECTED_WINNERS = 41
EXPECTED_FEMALE_WINNERS = 3
# PARL_ROW_ID -> (expected rounded CAPABILITY, review_priority) for female winners.
EXPECTED_FEMALE_WINNERS_DETAIL = {
    154: (19.69, "P4"),    # MAYA WATI, 2004
    11202: (6.80, "P2"),   # RANJEET RANJAN, 2004
    11485: (24.46, "P3"),  # MIRA KUMAR, 2004
}
# Commissioned spec expectations that the inputs contradict (recorded, not asserted).
SPEC_EXPECTED = {
    "female": 28,
    "winners": 37,
    "female_winners": 3,
    "tier_counts": {"T1": 2, "T2": 1, "T3": 6, "T4": 19, "T5": 11, "T6": 23, "T7": 47, "T8": 331},
}


def sha256_and_bytes(path: Path) -> dict:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return {"path": str(path.relative_to(ROOT)), "sha256": digest.hexdigest(), "bytes": path.stat().st_size}


def assign_tier(female: int, winner: int, large_cap: int) -> str:
    if female:
        if winner:
            return "T1" if large_cap else "T2"
        return "T3" if large_cap else "T4"
    if winner:
        return "T5" if large_cap else "T6"
    return "T7" if large_cap else "T8"


def main() -> None:
    template = pd.read_csv(TEMPLATE_PATH, dtype={"review_priority": str})
    audit = pd.read_csv(AUDIT_PATH, usecols=["PARL_ROW_ID", "FEMALE", "WINNER", "CAPABILITY"])

    assert len(template) == 440, f"expected 440 template rows, got {len(template)}"
    assert template["PARL_ROW_ID"].is_unique, "template PARL_ROW_IDs are not unique"
    assert audit["PARL_ROW_ID"].is_unique, "merge-audit PARL_ROW_IDs are not unique"
    for column in DECISION_COLUMNS:
        assert template[column].isna().all(), f"template column {column!r} is not blank"

    queue = template.merge(
        audit, on="PARL_ROW_ID", how="left", validate="one_to_one", indicator=True
    )
    assert (queue["_merge"] == "both").all(), "a template row failed to join to merge_audit_exact.csv on PARL_ROW_ID"
    queue = queue.drop(columns=["_merge"])
    assert queue[["FEMALE", "WINNER", "CAPABILITY"]].notna().all().all(), "joined FEMALE/WINNER/CAPABILITY has missing values"

    queue["FEMALE"] = queue["FEMALE"].astype(int)
    queue["WINNER"] = queue["WINNER"].astype(int)
    queue["ABS_CAPABILITY"] = queue["CAPABILITY"].abs()
    queue["LARGE_CAP"] = (queue["ABS_CAPABILITY"] >= LARGE_CAP_THRESHOLD_PP).astype(int)
    queue["tier"] = [
        assign_tier(f, w, large)
        for f, w, large in zip(queue["FEMALE"], queue["WINNER"], queue["LARGE_CAP"], strict=True)
    ]

    tier_order = {f"T{i}": i for i in range(1, 9)}
    queue = queue.assign(_tier_num=queue["tier"].map(tier_order)).sort_values(
        by=["_tier_num", "ABS_CAPABILITY", "match_score", "review_id"],
        ascending=[True, False, False, True],
        kind="mergesort",
    )
    queue = queue.drop(columns=["_tier_num", "ABS_CAPABILITY"]).reset_index(drop=True)
    queue.insert(0, "rank", range(1, len(queue) + 1))

    # --- Cross-checks (fail loudly on any mismatch) ---
    tier_counts = {tier: int((queue["tier"] == tier).sum()) for tier in tier_order}
    female_count = int((queue["FEMALE"] == 1).sum())
    winner_count = int((queue["WINNER"] == 1).sum())
    female_winners = queue.loc[(queue["FEMALE"] == 1) & (queue["WINNER"] == 1)]
    assert tier_counts == EXPECTED_TIER_COUNTS, f"tier counts {tier_counts} != {EXPECTED_TIER_COUNTS}"
    assert tier_counts["T1"] + tier_counts["T2"] + tier_counts["T3"] + tier_counts["T4"] == EXPECTED_FEMALE
    assert female_count == EXPECTED_FEMALE, f"female={female_count} != {EXPECTED_FEMALE}"
    assert winner_count == EXPECTED_WINNERS, f"winners={winner_count} != {EXPECTED_WINNERS}"
    assert len(female_winners) == EXPECTED_FEMALE_WINNERS, (
        f"female winners={len(female_winners)} != {EXPECTED_FEMALE_WINNERS}"
    )
    assert set(female_winners["PARL_ROW_ID"]) == set(EXPECTED_FEMALE_WINNERS_DETAIL), (
        f"female-winner PARL_ROW_IDs {sorted(female_winners['PARL_ROW_ID'])} != "
        f"{sorted(EXPECTED_FEMALE_WINNERS_DETAIL)}"
    )
    for parl_row_id, (cap_rounded, priority) in EXPECTED_FEMALE_WINNERS_DETAIL.items():
        row = female_winners.loc[female_winners["PARL_ROW_ID"] == parl_row_id].iloc[0]
        assert round(float(row["CAPABILITY"]), 2) == cap_rounded, (
            f"PARL_ROW_ID {parl_row_id}: CAPABILITY {row['CAPABILITY']} rounds to "
            f"{round(float(row['CAPABILITY']), 2)}, expected {cap_rounded}"
        )
        assert str(row["review_priority"]) == priority, (
            f"PARL_ROW_ID {parl_row_id}: review_priority {row['review_priority']} != {priority}"
        )
    assert queue["rank"].tolist() == list(range(1, 441)), "rank is not exactly 1..440"
    for column in DECISION_COLUMNS:
        assert queue[column].isna().all(), f"output column {column!r} must stay blank"

    output_columns = list(template.columns) + ADDED_COLUMNS
    queue[output_columns].to_csv(QUEUE_PATH, index=False)

    top_members: dict[str, list[dict]] = {}
    top_review_ids: dict[str, list[int]] = {}
    for tier in ("T1", "T2", "T3"):
        members = queue.loc[queue["tier"] == tier].head(10)
        top_review_ids[tier] = [int(v) for v in members["review_id"]]
        top_members[tier] = [
            {
                "rank": int(r["rank"]),
                "review_id": int(r["review_id"]),
                "PARL_ROW_ID": int(r["PARL_ROW_ID"]),
                "parliament_name": str(r["parliament_name"]),
                "YEAR": int(r["YEAR"]),
                "CAPABILITY": float(r["CAPABILITY"]),
                "match_score": float(r["match_score"]),
                "review_priority": str(r["review_priority"]),
            }
            for _, r in members.iterrows()
        ]

    discrepancy = None
    if SPEC_EXPECTED["tier_counts"] != tier_counts or SPEC_EXPECTED["winners"] != winner_count:
        discrepancy = {
            "commissioned_spec_expected": SPEC_EXPECTED,
            "computed_from_inputs_under_stated_rule": {
                "female": female_count,
                "winners": winner_count,
                "female_winners": int(len(female_winners)),
                "tier_counts": tier_counts,
            },
            "note": (
                "Female counts and the three named female winners reproduce exactly; the "
                "spec's male-winner counts do not. Joining the 440-row template to "
                "merge_audit_exact.csv on PARL_ROW_ID and applying the stated tiers gives "
                "4 more (male) winners than the spec expected: 3 large-|CAPABILITY| and "
                "1 small. Rows were NOT reclassified to match the spec."
            ),
        }

    summary = {
        "description": (
            "Prioritized human-adjudication work queue for the 440 conservative fuzzy "
            "entity links. No decisions are filled; decision columns remain blank."
        ),
        "definitions": {
            "LARGE_CAP": f"|CAPABILITY| >= {LARGE_CAP_THRESHOLD_PP:g} pp",
            "tiers": {
                "T1": "female + winner + large",
                "T2": "female + winner + small",
                "T3": "female + nonwinner + large",
                "T4": "female + nonwinner + small",
                "T5": "male + winner + large",
                "T6": "male + winner + small",
                "T7": "male + nonwinner + large",
                "T8": "male + nonwinner + small",
            },
            "sort": "tier ascending, then |CAPABILITY| descending, then match_score descending, then review_id ascending (deterministic tie-break)",
            "join": "entity_resolution_adjudication_template.csv left-join merge_audit_exact.csv on PARL_ROW_ID (one-to-one)",
        },
        "headline_counts": {
            "n_rows": int(len(queue)),
            "female": female_count,
            "winners": winner_count,
            "female_winners": int(len(female_winners)),
            "tier_counts": tier_counts,
        },
        "tier_counts": tier_counts,
        "female_count": female_count,
        "winner_count": winner_count,
        "female_winner_count": int(len(female_winners)),
        "female_winners": [
            {
                "PARL_ROW_ID": int(pid),
                "parliament_name": str(
                    female_winners.loc[female_winners["PARL_ROW_ID"] == pid, "parliament_name"].iloc[0]
                ),
                "YEAR": int(female_winners.loc[female_winners["PARL_ROW_ID"] == pid, "YEAR"].iloc[0]),
                "CAPABILITY": float(female_winners.loc[female_winners["PARL_ROW_ID"] == pid, "CAPABILITY"].iloc[0]),
                "tier": str(female_winners.loc[female_winners["PARL_ROW_ID"] == pid, "tier"].iloc[0]),
                "review_priority": str(
                    female_winners.loc[female_winners["PARL_ROW_ID"] == pid, "review_priority"].iloc[0]
                ),
            }
            for pid in sorted(EXPECTED_FEMALE_WINNERS_DETAIL)
        ],
        "top_review_ids_by_tier": top_review_ids,
        "top_members_t1_t3": top_members,
        "spec_cross_check_discrepancy": discrepancy,
        "sources": [
            {**sha256_and_bytes(TEMPLATE_PATH), "rows": int(len(template))},
            {**sha256_and_bytes(AUDIT_PATH), "rows": int(len(audit))},
        ],
        "output": {**sha256_and_bytes(QUEUE_PATH), "rows": int(len(queue))},
        "environment": {**environment_info(), "platform_full": platform.platform()},
        "decision_columns_blank": DECISION_COLUMNS,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {QUEUE_PATH.relative_to(ROOT)} and {SUMMARY_PATH.relative_to(ROOT)}")
    print(f"headline_counts: {summary['headline_counts']}")
    if discrepancy is not None:
        print("WARNING: commissioned spec male-winner/tier counts do not reproduce; see spec_cross_check_discrepancy in summary JSON.")


if __name__ == "__main__":
    main()
