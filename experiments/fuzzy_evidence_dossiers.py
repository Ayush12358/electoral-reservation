"""Build human-adjudication evidence dossiers for the 440 fuzzy entity links.

Joins the prioritized queue to (a) the parliament side of
``merge_audit_exact.csv`` on ``PARL_ROW_ID`` and (b) the MyNeta rows behind
``MYNETA_ROW_ID`` via ``electoral_pipeline.load_myneta()``, and derives, for
every link, why the clean-key exact merge (NAME_CLEAN=CANDIDATE_CLEAN,
PC_CLEAN=CONSTITUENCY_CLEAN, PARTY_CLEAN=PARTY_CLEAN, YEAR=YEAR; see
``electoral_pipeline.exact_merge``) failed: ``name_variant``,
``party_variant``, or ``both``.

No adjudication decisions are made anywhere: this script writes no decision
columns, leaves the template and queue untouched, and records decisions only
as a reviewer instruction (write them in the adjudication template).
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from electoral_pipeline import clean_key, environment_info, load_myneta  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "experiments" / "results"
QUEUE_PATH = RESULTS / "entity_resolution_prioritized_queue.csv"
TEMPLATE_PATH = RESULTS / "entity_resolution_adjudication_template.csv"
AUDIT_PATH = RESULTS / "merge_audit_exact.csv"
OUT_CSV_PATH = RESULTS / "fuzzy_evidence_all440.csv"
OUT_MD_PATH = RESULTS / "fuzzy_evidence_dossiers.md"

LARGE_CAP_THRESHOLD_PP = 10.0
DECISION_COLUMNS = ["decision", "evidence_reference", "reviewer", "reviewed_at_utc", "notes"]
# Counts from experiments/fuzzy_link_prioritization.py (asserted there and here).
EXPECTED_TIER_COUNTS = {"T1": 2, "T2": 1, "T3": 6, "T4": 19, "T5": 14, "T6": 24, "T7": 45, "T8": 329}
DETAIL_TIERS = ("T1", "T2", "T3", "T4")  # the 28 women-linked links get dossier blocks

OUTPUT_COLUMNS = [
    "rank", "tier", "review_id", "PARL_ROW_ID", "MYNETA_ROW_ID", "YEAR", "PC",
    "parliament_name", "parliament_party", "myneta_name", "myneta_party",
    "match_score", "name_score", "party_score", "review_priority",
    "FEMALE", "WINNER", "CAPABILITY", "LARGE_CAP",
    # Parliament side (merge_audit_exact.csv, via PARL_ROW_ID).
    "SEX", "AGE", "STATE", "CATEGORY", "VOTES", "VOTE_SHARE", "COALITION",
    "VOTES_CAST", "ELECTORS", "TOTAL_VOTES", "EXPECTED_VOTE_SHARE",
    "parliament_NAME_CLEAN", "parliament_PARTY_CLEAN", "parliament_PC_CLEAN",
    # MyNeta side (load_myneta(); actual raw column names where they exist).
    # MyNeta has no age column; AGE above is the parliament-side age.
    "myneta_Constituency", "myneta_CANDIDATE_CLEAN", "myneta_PARTY_CLEAN",
    "myneta_CONSTITUENCY_CLEAN", "myneta_Sno", "myneta_ID",
    "Education", "EDU_NUM", "Total Assets", "Total Liabilities",
    "LOG_ASSETS", "Criminal Cases", "HAS_CRIMINAL",
    "exact_fail_reason",
]


def sha256_and_bytes(path: Path) -> dict:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return {"path": str(path.relative_to(ROOT)), "sha256": digest.hexdigest(), "bytes": path.stat().st_size}


def fmt(value: object, ndigits: int | None = None) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)) or (not isinstance(value, (list, dict)) and pd.isna(value)):
        return "— (missing)"
    if isinstance(value, float):
        return f"{value:.{ndigits}f}" if ndigits is not None else str(value)
    return str(value).replace("|", "\\|").replace("\n", " ")


def one_line(row: pd.Series) -> str:
    return (
        f"rank {int(row['rank'])} {row['tier']} review_id={int(row['review_id'])} "
        f"{int(row['YEAR'])} {row['PC']}: parliament '{row['parliament_name']}' ({row['parliament_party']}) "
        f"vs MyNeta '{row['myneta_name']}' ({row['myneta_party']}); "
        f"match={row['match_score']:.4f} name={row['name_score']:.4f} party={row['party_score']:.4f}; "
        f"exact_fail={row['exact_fail_reason']}; priority={row['review_priority']}; "
        f"FEMALE={int(row['FEMALE'])} WINNER={int(row['WINNER'])} "
        f"CAPABILITY={row['CAPABILITY']:.2f}pp LARGE_CAP={int(row['LARGE_CAP'])}"
    )


def dossier_block(row: pd.Series) -> list[str]:
    sex = str(row["SEX"])
    female_txt = "woman (SEX=F)" if int(row["FEMALE"]) == 1 else "man (SEX=M)"
    winner_txt = "winner in this constituency-year" if int(row["WINNER"]) == 1 else "non-winner"
    large_txt = f"large |CAPABILITY| (>= {LARGE_CAP_THRESHOLD_PP:g} pp)" if int(row["LARGE_CAP"]) == 1 else \
        f"small |CAPABILITY| (< {LARGE_CAP_THRESHOLD_PP:g} pp)"
    lines = [
        f"### Rank {int(row['rank'])} — Tier {row['tier']} — review_id {int(row['review_id'])} "
        f"({int(row['YEAR'])}, {row['PC']})",
        "",
        f"One-line evidence: {one_line(row)}",
        "",
        f"Stakes context (not evidence of identity): {female_txt}, {winner_txt}, {large_txt} "
        f"(CAPABILITY {row['CAPABILITY']:.2f} pp, LARGE_CAP={int(row['LARGE_CAP'])}). "
        f"Exact clean-key merge failed because: `{row['exact_fail_reason']}` "
        f"(name cleaned: '{row['parliament_NAME_CLEAN']}' vs '{row['myneta_CANDIDATE_CLEAN']}'; "
        f"party cleaned: '{row['parliament_PARTY_CLEAN']}' vs '{row['myneta_PARTY_CLEAN']}'; "
        f"constituency cleaned: '{row['parliament_PC_CLEAN']}' vs '{row['myneta_CONSTITUENCY_CLEAN']}').",
        "",
        "| Field | Parliament (merge_audit_exact.csv) | MyNeta (load_myneta row) |",
        "|---|---|---|",
        f"| Name (raw) | {fmt(row['parliament_name'])} | {fmt(row['myneta_name'])} |",
        f"| Party (raw) | {fmt(row['parliament_party'])} | {fmt(row['myneta_party'])} |",
        f"| Name (clean_key) | {fmt(row['parliament_NAME_CLEAN'])} | {fmt(row['myneta_CANDIDATE_CLEAN'])} |",
        f"| Party (clean_key) | {fmt(row['parliament_PARTY_CLEAN'])} | {fmt(row['myneta_PARTY_CLEAN'])} |",
        f"| Constituency | {fmt(row['PC'])} (clean: {fmt(row['parliament_PC_CLEAN'])}) | "
        f"{fmt(row['myneta_Constituency'])} (clean: {fmt(row['myneta_CONSTITUENCY_CLEAN'])}) |",
        f"| Year | {int(row['YEAR'])} | {int(row['YEAR'])} |",
        f"| Sex / Female | SEX={fmt(row['SEX'])}, FEMALE={int(row['FEMALE'])} | — (not in MyNeta) |",
        f"| Age | {fmt(row['AGE'])} | — (MyNeta has no age column) |",
        f"| State / Category | {fmt(row['STATE'])} / {fmt(row['CATEGORY'])} | — |",
        f"| Votes / vote share | {fmt(row['VOTES'])} / {fmt(row['VOTE_SHARE'], 2)}% "
        f"(total votes {fmt(row['TOTAL_VOTES'])}) | — |",
        f"| Winner | WINNER={int(row['WINNER'])} | — |",
        f"| Coalition | {fmt(row['COALITION'])} | — |",
        f"| Capability context | CAPABILITY={fmt(row['CAPABILITY'], 2)} pp, "
        f"EXPECTED_VOTE_SHARE={fmt(row['EXPECTED_VOTE_SHARE'], 2)}%, LARGE_CAP={int(row['LARGE_CAP'])} | — |",
        f"| Education | — | {fmt(row['Education'])} (EDU_NUM={fmt(row['EDU_NUM'])}) |",
        f"| Assets | — | Total Assets={fmt(row['Total Assets'])}, "
        f"Total Liabilities={fmt(row['Total Liabilities'])}, LOG_ASSETS={fmt(row['LOG_ASSETS'], 4)} |",
        f"| Criminal cases | — | Criminal Cases={fmt(row['Criminal Cases'])}, "
        f"HAS_CRIMINAL={fmt(row['HAS_CRIMINAL'])} |",
        f"| Affidavit trace | — | Sno={fmt(row['myneta_Sno'])}, ID={fmt(row['myneta_ID'])} |",
        f"| Match scores | match_score={fmt(row['match_score'], 4)}, name_score={fmt(row['name_score'], 4)}, "
        f"party_score={fmt(row['party_score'], 4)}, review_priority={fmt(row['review_priority'])} | "
        f"exact_fail_reason=`{row['exact_fail_reason']}` |",
        "",
    ]
    return lines


def main() -> None:
    queue = pd.read_csv(QUEUE_PATH, dtype={"review_priority": str})
    template = pd.read_csv(TEMPLATE_PATH, dtype={"review_priority": str})
    audit = pd.read_csv(AUDIT_PATH, low_memory=False)
    myneta = load_myneta()

    # --- Structural asserts: 440 rows, unique and 1:1 on both sides ---
    assert len(queue) == 440, f"expected 440 queue rows, got {len(queue)}"
    assert len(template) == 440, f"expected 440 template rows, got {len(template)}"
    assert queue["rank"].tolist() == list(range(1, 441)), "rank is not exactly 1..440"
    for key in ("review_id", "PARL_ROW_ID", "MYNETA_ROW_ID"):
        assert queue[key].is_unique, f"queue {key} is not unique"
        assert template[key].is_unique, f"template {key} is not unique"
    for column in DECISION_COLUMNS:
        assert template[column].isna().all(), f"template column {column!r} is not blank"
        assert queue[column].isna().all(), f"queue column {column!r} is not blank"

    # Queue and template must describe the same 440 links (order differs).
    check = queue.merge(template, on="review_id", suffixes=("_q", "_t"), validate="one_to_one")
    assert len(check) == 440
    for key in ("PARL_ROW_ID", "MYNETA_ROW_ID", "YEAR", "PC"):
        assert (check[f"{key}_q"].astype(str) == check[f"{key}_t"].astype(str)).all(), f"queue/template mismatch on {key}"
    for key in ("match_score", "name_score", "party_score"):
        assert (check[f"{key}_q"] - check[f"{key}_t"]).abs().max() == 0.0, f"queue/template score mismatch on {key}"

    tier_counts = {tier: int((queue["tier"] == tier).sum()) for tier in sorted(queue["tier"].unique())}
    assert tier_counts == EXPECTED_TIER_COUNTS, f"tier counts {tier_counts} != {EXPECTED_TIER_COUNTS}"

    # --- Parliament side: merge_audit_exact.csv on PARL_ROW_ID (1:1) ---
    assert audit["PARL_ROW_ID"].is_unique, "merge_audit PARL_ROW_IDs are not unique"
    parl_cols = [
        "PARL_ROW_ID", "STATE", "SEX", "AGE", "CATEGORY", "VOTES", "COALITION",
        "VOTES_CAST", "ELECTORS", "TOTAL_VOTES", "VOTE_SHARE", "EXPECTED_VOTE_SHARE",
        "NAME_CLEAN", "PC_CLEAN", "PARTY_CLEAN",
    ]
    parl = audit[parl_cols].rename(columns={
        "NAME_CLEAN": "parliament_NAME_CLEAN",
        "PC_CLEAN": "parliament_PC_CLEAN",
        "PARTY_CLEAN": "parliament_PARTY_CLEAN",
    })
    df = queue.merge(parl, on="PARL_ROW_ID", how="left", validate="one_to_one", indicator=True)
    assert (df["_merge"] == "both").all(), "a queue row failed to join merge_audit_exact.csv on PARL_ROW_ID"
    df = df.drop(columns=["_merge"])
    for col in ("STATE", "SEX", "AGE", "CATEGORY", "VOTES", "VOTE_SHARE"):
        assert df[col].notna().all(), f"parliament join introduced missing {col} fields"
    assert (df["parliament_NAME_CLEAN"].map(clean_key) == df["parliament_name"].map(clean_key)).all()
    assert (df["parliament_PARTY_CLEAN"].map(clean_key) == df["parliament_party"].map(clean_key)).all()

    # --- MyNeta side: verify MYNETA_ROW_ID mapping against the template ---
    assert myneta["MYNETA_ROW_ID"].is_unique, "loaded MyNeta MYNETA_ROW_IDs are not unique"
    myneta_cols = [
        "MYNETA_ROW_ID", "Constituency", "CANDIDATE_CLEAN", "CONSTITUENCY_CLEAN", "PARTY_CLEAN",
        "Sno", "ID", "Education", "EDU_NUM", "Total Assets", "Total Liabilities",
        "LOG_ASSETS", "Criminal Cases", "HAS_CRIMINAL", "YEAR",
    ]
    for col in ("Candidate", "Party", "Constituency", "Education", "Total Assets", "Criminal Cases"):
        assert col in myneta.columns, f"MyNeta column {col!r} not found in load_myneta() output"
    assert "Age" not in myneta.columns and "AGE" not in myneta.columns, "MyNeta unexpectedly gained an age column"
    myneta_side = myneta[myneta_cols].rename(columns={
        "Constituency": "myneta_Constituency",
        "CANDIDATE_CLEAN": "myneta_CANDIDATE_CLEAN",
        "CONSTITUENCY_CLEAN": "myneta_CONSTITUENCY_CLEAN",
        "PARTY_CLEAN": "myneta_PARTY_CLEAN",
        "Sno": "myneta_Sno",
        "ID": "myneta_ID",
        "YEAR": "myneta_YEAR",
    })
    df = df.merge(myneta_side, on="MYNETA_ROW_ID", how="left", validate="one_to_one", indicator=True)
    assert (df["_merge"] == "both").all(), "a queue row failed to join loaded MyNeta on MYNETA_ROW_ID"
    df = df.drop(columns=["_merge"])
    # Row-id construction check versus the template's name/party/year claims.
    by_template = template.set_index("MYNETA_ROW_ID")
    assert (df["myneta_CANDIDATE_CLEAN"].to_numpy()
            == df["MYNETA_ROW_ID"].map(by_template["myneta_name"]).map(clean_key).to_numpy()).all(), \
        "MYNETA_ROW_ID mapping does not reproduce template myneta_name under clean_key"
    assert (df["myneta_PARTY_CLEAN"].to_numpy()
            == df["MYNETA_ROW_ID"].map(by_template["myneta_party"]).map(clean_key).to_numpy()).all(), \
        "MYNETA_ROW_ID mapping does not reproduce template myneta_party under clean_key"
    assert (df["myneta_YEAR"].astype(int) == df["YEAR"].astype(int)).all(), "MyNeta YEAR mismatch"

    # --- exact_fail_reason from cleaned keys (exact merge needs all four) ---
    name_eq = clean_key_vector(df["parliament_NAME_CLEAN"]) == clean_key_vector(df["myneta_CANDIDATE_CLEAN"])
    party_eq = clean_key_vector(df["parliament_PARTY_CLEAN"]) == clean_key_vector(df["myneta_PARTY_CLEAN"])
    pc_eq = clean_key_vector(df["parliament_PC_CLEAN"]) == clean_key_vector(df["myneta_CONSTITUENCY_CLEAN"])
    assert pc_eq.all(), "a fuzzy link crosses constituencies; exact-fail vocabulary cannot describe it"
    reasons = []
    for n_eq, p_eq in zip(name_eq, party_eq, strict=True):
        if not n_eq and not p_eq:
            reasons.append("both")
        elif not n_eq:
            reasons.append("name_variant")
        elif not p_eq:
            reasons.append("party_variant")
        else:
            reasons.append("neither")
    assert "neither" not in reasons, "a fuzzy link would have matched the exact clean-key merge"
    df["exact_fail_reason"] = reasons
    exact_counts = {r: int(reasons.count(r)) for r in ("name_variant", "party_variant", "both")}

    # --- Derived columns reproduce the queue exactly ---
    df["LARGE_CAP_CHECK"] = (df["CAPABILITY"].abs() >= LARGE_CAP_THRESHOLD_PP).astype(int)
    assert (df["LARGE_CAP_CHECK"] == df["LARGE_CAP"]).all(), "LARGE_CAP does not reproduce from CAPABILITY"
    df = df.drop(columns=["LARGE_CAP_CHECK", "myneta_YEAR"])
    assert len(df) == 440
    for column in DECISION_COLUMNS:
        assert df[column].isna().all(), f"decision column {column!r} is not blank in queue"
    df = df.drop(columns=DECISION_COLUMNS)
    assert not any(c in df.columns for c in DECISION_COLUMNS), "decision columns must not enter the evidence pack"

    out = df.sort_values("rank", kind="mergesort")[OUTPUT_COLUMNS].reset_index(drop=True)
    assert out["tier"].value_counts().sort_index().to_dict() == EXPECTED_TIER_COUNTS

    doclines = [
        "# Fuzzy-link evidence dossiers (440 links) — human adjudication pack",
        "",
        "## Reviewer instructions (read first)",
        "",
        "- **No decisions have been made.** This pack contains evidence only. No agent "
        "accepted or rejected any link, and no `decision` column is filled here.",
        "- **Write decisions only in `entity_resolution_adjudication_template.csv`** "
        "(`decision`, `evidence_reference`, `reviewer`, `reviewed_at_utc`, `notes`). "
        "Do not edit this dossier file, `fuzzy_evidence_all440.csv`, or the prioritized "
        "queue when recording a decision.",
        "- **Aim: under 1 minute per link.** Work in rank order (lowest rank first). "
        "Detailed dossiers below cover T1–T4 (the 28 women-linked links); T5–T8 are in "
        "`fuzzy_evidence_all440.csv` only (counts below).",
        "- **How to decide:** accept only if the parliament row and the MyNeta affidavit "
        "row are the same person contesting the same election (same YEAR and constituency). "
        "Name variants are usually spelling / spacing / transliteration differences "
        "(honorifics such as SHRI/SMTI/DR are already stripped by `clean_key`); party "
        "variants are usually abbreviations or aliases. Reject if the names point to "
        "different people, if the party/constituency/year do not line up, or if you "
        "cannot tell — and say which in `notes`.",
        "- **Scores are aids, not verdicts.** `match_score`/`name_score`/`party_score` "
        "and `review_priority` (P1–P4) come from the fuzzy-matching queue; a high score "
        "does not decide the link. `WINNER`/`CAPABILITY`/`LARGE_CAP` record what is at "
        "stake if the link is accepted (female/winner/large-|CAPABILITY| links can move "
        "results), not evidence that the rows are the same person.",
        f"- **`exact_fail_reason`** says why the clean-key exact merge "
        f"(`experiments/electoral_pipeline.py:exact_merge`, keys NAME_CLEAN=CANDIDATE_CLEAN, "
        f"PC_CLEAN=CONSTITUENCY_CLEAN, PARTY_CLEAN (both sides), YEAR) failed: "
        f"`name_variant` (cleaned names differ, cleaned parties equal), "
        f"`party_variant` (cleaned parties differ, cleaned names equal), or `both`. "
        f"All 440 links share YEAR and cleaned constituency, so only these three cases occur.",
        "- **Field notes:** parliament-side fields (`SEX`, `AGE`, `VOTES`, `VOTE_SHARE`, "
        "…) come from `merge_audit_exact.csv` via `PARL_ROW_ID`. MyNeta-side fields use the "
        "actual `load_myneta()` column names (`Education`, `Total Assets`, "
        "`Total Liabilities`, `Criminal Cases`, plus derived `EDU_NUM`, `LOG_ASSETS`, "
        "`HAS_CRIMINAL`). **MyNeta has no age column** — `AGE` in this pack is the "
        "parliament-side age.",
        "",
        "## Coverage",
        "",
        "| Tier | Meaning | Links | Dossier detail |",
        "|---|---|---|---|",
        "| T1 | female + winner + large \\|CAPABILITY\\| | 2 | below |",
        "| T2 | female + winner + small \\|CAPABILITY\\| | 1 | below |",
        "| T3 | female + non-winner + large \\|CAPABILITY\\| | 6 | below |",
        "| T4 | female + non-winner + small \\|CAPABILITY\\| | 19 | below |",
        "| T5 | male + winner + large \\|CAPABILITY\\| | 14 | CSV only |",
        "| T6 | male + winner + small \\|CAPABILITY\\| | 24 | CSV only |",
        "| T7 | male + non-winner + large \\|CAPABILITY\\| | 45 | CSV only |",
        "| T8 | male + non-winner + small \\|CAPABILITY\\| | 329 | CSV only |",
        "",
        f"T5–T8 total **412 links** appear only in `fuzzy_evidence_all440.csv` (one row per link, "
        f"rank order). T1–T4 total **28 women-linked links** get detailed blocks below.",
        "",
        "Exact-fail reasons across all 440 links: "
        + ", ".join(f"`{k}` = {v}" for k, v in exact_counts.items()) + ".",
        "",
        "## Detailed dossiers — T1–T4 (28 women-linked links)",
        "",
    ]
    detail = out[out["tier"].isin(DETAIL_TIERS)]
    assert len(detail) == 28, f"expected 28 T1-T4 links, got {len(detail)}"
    for _, row in detail.iterrows():
        doclines.extend(dossier_block(row))

    source_rows = {}
    for label, path, frame in (
        ("prioritized queue", QUEUE_PATH, queue),
        ("adjudication template", TEMPLATE_PATH, template),
        ("merge audit (exact)", AUDIT_PATH, audit),
        ("MyNeta loaded (2004+2009)", None, myneta),
    ):
        if path is None:
            source_rows[label] = {"rows": int(len(frame)), "note": "experiments/electoral_pipeline.load_myneta()"}
        else:
            source_rows[label] = {**sha256_and_bytes(path), "rows": int(len(frame))}

    out.to_csv(OUT_CSV_PATH, index=False)
    csv_info = sha256_and_bytes(OUT_CSV_PATH)
    doclines.extend([
        "## T5–T8 (CSV only)",
        "",
        f"T5: {EXPECTED_TIER_COUNTS['T5']} links; T6: {EXPECTED_TIER_COUNTS['T6']} links; "
        f"T7: {EXPECTED_TIER_COUNTS['T7']} links; T8: {EXPECTED_TIER_COUNTS['T8']} links — "
        f"412 links in total, in `fuzzy_evidence_all440.csv` in rank order, with the same "
        f"columns (both source rows' fields, scores, and `exact_fail_reason`).",
        "",
        "## Provenance",
        "",
        f"- Script: `experiments/fuzzy_evidence_dossiers.py` (run with "
        f"`/tmp/regen-venv/bin/python`).",
        f"- Output CSV: `{csv_info['path']}` ({csv_info['bytes']} bytes, sha256 `{csv_info['sha256']}`), "
        f"440 rows in rank order.",
        f"- Definitions: tiers and `LARGE_CAP` (|CAPABILITY| >= {LARGE_CAP_THRESHOLD_PP:g} pp) as in "
        f"`experiments/fuzzy_link_prioritization.py`; exact-fail reason derived by comparing "
        f"`clean_key` outputs (parliament `NAME_CLEAN`/`PARTY_CLEAN` vs MyNeta "
        f"`CANDIDATE_CLEAN`/`PARTY_CLEAN`; YEAR and cleaned constituency asserted equal for all 440).",
        f"- Environment: {environment_info()}",
        "",
        "Sources:",
        "",
    ])
    for label, info in source_rows.items():
        extra = f", rows {info['rows']}" if "rows" in info else ""
        note = f" ({info['note']})" if "note" in info else ""
        sha_txt = f", sha256 `{info['sha256']}`" if "sha256" in info else ""
        path_txt = f"`{info['path']}`" if "path" in info else "combined `data/raw/myneta_2004.csv` + `data/raw/myneta_2009.csv`"
        doclines.append(f"- {label}: {path_txt}{extra}{sha_txt}{note}")

    OUT_MD_PATH.write_text("\n".join(doclines) + "\n", encoding="utf-8")
    print(f"Saved {OUT_CSV_PATH.relative_to(ROOT)} (440 rows) and {OUT_MD_PATH.relative_to(ROOT)}")
    print(f"tier_counts: {tier_counts}")
    print(f"exact_fail_reason counts (440): {exact_counts}")
    print("T1-T3 members (one-line evidence):")
    for _, row in out[out["tier"].isin(("T1", "T2", "T3"))].iterrows():
        print("  " + one_line(row))


def clean_key_vector(series: pd.Series) -> pd.Series:
    return series.map(clean_key)


if __name__ == "__main__":
    main()
