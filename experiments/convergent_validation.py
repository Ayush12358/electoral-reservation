"""Convergent validation: does electoral CAPABILITY predict ministerial appointment?

Pre-specified plan (fixed before modelling; see U3 research, agent all-understand-3):

Data sources (downloaded to ``data/raw/`` on demand by this script when missing):
  primary : https://raw.githubusercontent.com/tcpd/cabinet_data-1/master/cabinet_data_release.csv
            -> data/raw/cabinet_data_release.csv
            (``ls_pid`` is the TCPD person pid shared with the validation dataset)
  master  : https://raw.githubusercontent.com/tcpd/cabinet_data/master/TCPD_Indian_Cabinet_1990_2021.csv
            -> data/raw/TCPD_Indian_Cabinet_1990_2021.csv
            (name-matching fallback, esp. 17th Lok Sabha; its ``pid`` is NOT a person pid)

Sample: ``experiments/results/tcpd_future_performance_validation_dataset.csv``
(pid, Year, FEMALE, CAPABILITY, ...), LEFT JOINed to cabinet spells on pid = ls_pid.
Cabinet spells are deduplicated to person x ls_number (appointments = spell count).
Source Lok Sabha: 2004->14, 2009->15, 2014->16 (2019->17 enters only via next term).

Outcomes (per validation row):
  minister_in_source_term : any spell with ls_number == source LS
  minister_by_next_term   : any spell with ls_number in {source, source+1}

Enrichment: for validation pids absent from the ls_pid join entirely, master
Lok Sabha spells are matched to local ``data/TCPD_GE_All_States_2026-7-26.csv.gz``
on clean_key(name) + clean_key(Constituency_Name) + Year == master.year +
clean_key(Party) (exact after normalisation; spells matching >1 distinct GE pid
are ambiguous and dropped), then mapped via GE.pid. Enriched rows are flagged
``source = master_match``; direct rows ``source = direct``. Counts of each are
reported. No enrichment is invented beyond this exact rule.

Main test restrict: source-term WINNERS only (GE Position == 1 joined on
pid + Year; a pid+Year with several GE rows -- e.g. contested two seats --
counts as winner if any row has Position == 1; winner-match rate reported).
Models: statsmodels Logit (HC1 robust SEs), outcome ~ CAPABILITY + FEMALE +
YEAR dummies (2004 reference), and a baseline without CAPABILITY; same for both
outcomes. Reported: coef/SE/p/OR for CAPABILITY (and every term), n, events,
female events, in-sample AUC baseline vs +CAPABILITY (labelled in-sample),
plus an OLS linear-probability sensitivity (HC1). Redundant columns are dropped
via ``electoral_pipeline.drop_redundant_columns``. A selection/missingness
table (join match rate by Year x FEMALE) is written to the manifest.

Outputs (experiments/results/): convergent_validation_dataset.csv,
convergent_validation_summary.csv, convergent_validation_female_matches.csv
(all female minister matches for hand audit), convergent_validation_manifest.json
(environment_info() + source URLs/sha256/rows + definitions + match rates +
selection table). Provenance entries (path/bytes/sha256, existing schema) are
appended to data/provenance_checksums.json, never altering existing entries.
"""

from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.metrics import roc_auc_score

from electoral_pipeline import clean_key, drop_redundant_columns, environment_info

ROOT = Path(__file__).resolve().parent.parent
PRIMARY_PATH = ROOT / "data/raw/cabinet_data_release.csv"
MASTER_PATH = ROOT / "data/raw/TCPD_Indian_Cabinet_1990_2021.csv"
PRIMARY_URL = "https://raw.githubusercontent.com/tcpd/cabinet_data-1/master/cabinet_data_release.csv"
MASTER_URL = "https://raw.githubusercontent.com/tcpd/cabinet_data/master/TCPD_Indian_Cabinet_1990_2021.csv"
VALIDATION_PATH = ROOT / "experiments/results/tcpd_future_performance_validation_dataset.csv"
GE_PATH = ROOT / "data/TCPD_GE_All_States_2026-7-26.csv.gz"
PROVENANCE_PATH = ROOT / "data/provenance_checksums.json"
OUT_DIR = ROOT / "experiments/results"

YEAR_TO_LS = {2004: 14, 2009: 15, 2014: 16, 2019: 17}
# Lower = higher office; used only to summarise rank across a person's spells in one LS.
RANK_PRECEDENCE = {"PM": 0, "DPM": 1, "CM": 2, "MoS(IC)": 3, "MoS": 4, "DCM": 5, "DM": 6, "Other": 7}


def sha256_and_bytes(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest(), path.stat().st_size


def append_provenance(sources: list[dict]) -> None:
    """Append path/bytes/sha256 entries in the existing schema; never alter existing ones.

    Insertion is textual (before the closing ``]`` of ``files``) so the
    existing bytes/line endings of every prior entry are preserved verbatim.
    """
    text = PROVENANCE_PATH.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    for src in sources:
        if f'"path": "{src["path"]}"' in text:
            continue
        block = newline.join([
            "    {",
            f'      "path": {json.dumps(src["path"])},',
            f'      "bytes": {src["bytes"]},',
            f'      "sha256": {json.dumps(src["sha256"])}',
            "    }",
        ])
        closing = text.rfind("\n  ]")
        if closing == -1:
            raise ValueError("provenance file: cannot locate closing ']' of files array")
        before = text[:closing].rstrip("\r\n")
        after = text[closing + len("\n  ]"):]
        text = before + "," + newline + block + newline + "  ]" + after
    PROVENANCE_PATH.write_bytes(text.encode("utf-8"))


def ensure_sources() -> None:
    """Download cabinet sources to data/raw/ when missing (frozen tar excludes raw data)."""
    for path, url in ((PRIMARY_PATH, PRIMARY_URL), (MASTER_PATH, MASTER_URL)):
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(url, path)  # noqa: S310 - fixed canonical URLs above


def load_ge() -> pd.DataFrame:
    ge = pd.read_csv(
        GE_PATH, low_memory=False,
        usecols=["pid", "Year", "Position", "Candidate", "Constituency_Name", "Party"],
    )
    ge["NAME_K"] = ge["Candidate"].map(clean_key)
    ge["CONST_K"] = ge["Constituency_Name"].map(clean_key)
    ge["PARTY_K"] = ge["Party"].map(clean_key)
    return ge


def dedup_spells(frame: pd.DataFrame, pid_col: str, source: str) -> pd.DataFrame:
    """Collapse cabinet spells to person x ls_number with an audit-friendly summary."""
    frame = frame.copy()
    frame["pid_person"] = frame[pid_col].astype(str).str.strip()
    frame["ls_number"] = pd.to_numeric(frame["ls_number"], errors="coerce")
    frame = frame[frame["pid_person"].ne("") & frame["pid_person"].ne("nan") & frame["ls_number"].notna()]
    frame["ls_number"] = frame["ls_number"].astype(int)
    frame["rank_clean"] = frame["rank"].astype(str).str.strip()

    def highest_rank(ranks: pd.Series) -> str:
        return sorted(set(ranks), key=lambda r: RANK_PRECEDENCE.get(r, 99))[0]

    def first_real(values: pd.Series) -> str:
        for v in values:
            s = "" if pd.isna(v) else str(v).strip()
            if s and s.upper() != "NOT_APPLICABLE":
                return s
        return ""

    grouped = frame.groupby(["pid_person", "ls_number"], sort=True)
    out = grouped.agg(
        name=("name", first_real),
        party=("party", first_real),
        constituency=("constituency", first_real),
        gender=("gender", first_real),
        rank=("rank_clean", highest_rank),
        ranks_all=("rank_clean", lambda s: ";".join(sorted(set(s)))),
        departments=("department" if "department" in frame.columns else "name",
                     lambda s: ";".join(sorted({str(v) for v in s if pd.notna(v)}))),
        appointments=("rank_clean", "size"),
    ).reset_index()
    out["source"] = source
    return out


def build_master_enrichment(master: pd.DataFrame, ge: pd.DataFrame, validation_pids: set[str],
                            direct_pids: set[str]) -> tuple[pd.DataFrame, dict]:
    """Exact-match master LS spells to GE on normalised name+constituency+Year+party."""
    spells = master[master["house"].astype(str).str.strip().str.lower().eq("lok sabha")].copy()
    spells["NAME_K"] = spells["name"].map(clean_key)
    spells["CONST_K"] = spells["constituency"].map(clean_key)
    spells["PARTY_K"] = spells["party"].map(clean_key)
    spells["year_num"] = pd.to_numeric(spells["year"], errors="coerce")
    spells = spells[spells["year_num"].notna() & spells["NAME_K"].ne("") & spells["CONST_K"].ne("")]
    spells["spell_id"] = np.arange(len(spells))
    # Master's own ``pid`` is a spell id, not a person id; drop it so the GE
    # person ``pid`` survives the merge unsuffixed.
    spells = spells.drop(columns=["pid"])

    matched = spells.merge(
        ge, left_on=["NAME_K", "CONST_K", "year_num", "PARTY_K"],
        right_on=["NAME_K", "CONST_K", "Year", "PARTY_K"], how="inner", suffixes=("", "_ge"),
    )
    # A spell matching several distinct GE pids is ambiguous: drop it entirely.
    pids_per_spell = matched.groupby("spell_id")["pid"].nunique()
    ambiguous = int((pids_per_spell > 1).sum())
    matched = matched[matched["spell_id"].isin(pids_per_spell[pids_per_spell == 1].index)]
    matched = matched.rename(columns={"pid": "pid_person"})
    unrestricted_matched = int(matched["spell_id"].nunique()) if len(matched) else 0
    # Only validation pids with no direct ls_pid presence at all are enriched.
    matched = matched[matched["pid_person"].isin(validation_pids - direct_pids)]
    matched["department"] = matched.get("portfolio", "")
    enriched = dedup_spells(matched, "pid_person", "master_match") if len(matched) else \
        pd.DataFrame(columns=["pid_person", "ls_number", "name", "party", "constituency",
                              "gender", "rank", "ranks_all", "departments", "appointments", "source"])
    stats = {
        "master_ls_spells_considered": int(len(spells)),
        "master_spells_exact_matched_unrestricted": unrestricted_matched,
        "master_spells_exact_matched_restricted": int(matched["spell_id"].nunique()) if len(matched) else 0,
        "master_spells_ambiguous_dropped": ambiguous,
        "enriched_person_ls_rows": int(len(enriched)),
        "enriched_unique_pids": int(enriched["pid_person"].nunique()) if len(enriched) else 0,
    }
    return enriched, stats


def fit_models(sample: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rows: list[dict] = []
    headline: dict = {}
    year_dummies = pd.get_dummies(sample["Year"].astype(int), prefix="YEAR", drop_first=True, dtype=float)
    base = pd.concat([sample[["CAPABILITY", "FEMALE"]].astype(float).reset_index(drop=True),
                      year_dummies.reset_index(drop=True)], axis=1)
    for outcome in ("minister_in_source_term", "minister_by_next_term"):
        y = sample[outcome].astype(float).reset_index(drop=True)
        n_events = int(y.sum())
        female_events = int(sample.loc[sample["FEMALE"] == 1, outcome].sum())
        aucs: dict[str, float] = {}
        for label, cols in (("baseline", [c for c in base.columns if c != "CAPABILITY"]),
                            ("capability", list(base.columns))):
            x_frame = drop_redundant_columns(base[cols].copy(), keep=[c for c in cols if c == "CAPABILITY"])
            x = sm.add_constant(x_frame, has_constant="add")
            logit = sm.Logit(y, x).fit(cov_type="HC1", disp=0)
            ols = sm.OLS(y, x).fit(cov_type="HC1")
            aucs[label] = float(roc_auc_score(y, logit.predict(x))) if y.nunique() == 2 else float("nan")
            for model_name, fit in (("logit", logit), ("ols_lpm", ols)):
                for term in x.columns:
                    rows.append({
                        "outcome": outcome, "model": model_name, "spec": label, "term": term,
                        "coef": float(fit.params[term]), "se": float(fit.bse[term]),
                        "p_value": float(fit.pvalues[term]),
                        "odds_ratio": float(np.exp(fit.params[term])) if model_name == "logit" else np.nan,
                        "n": int(len(sample)), "events": n_events, "female_events": female_events,
                        "auc_in_sample": aucs[label],
                    })
            if label == "capability":
                headline[outcome] = {
                    "logit_coef": float(logit.params["CAPABILITY"]), "logit_se": float(logit.bse["CAPABILITY"]),
                    "logit_p": float(logit.pvalues["CAPABILITY"]),
                    "logit_or": float(np.exp(logit.params["CAPABILITY"])),
                    "ols_coef": float(ols.params["CAPABILITY"]), "ols_se": float(ols.bse["CAPABILITY"]),
                    "ols_p": float(ols.pvalues["CAPABILITY"]),
                    "auc_baseline_in_sample": aucs["baseline"],
                    "auc_capability_in_sample": aucs["capability"],
                    "n": int(len(sample)), "events": n_events, "female_events": female_events,
                }
    return pd.DataFrame(rows), headline


def main() -> None:
    ensure_sources()
    for path in (VALIDATION_PATH, GE_PATH):
        if not path.exists():
            raise FileNotFoundError(f"Missing input {path}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    primary = pd.read_csv(PRIMARY_PATH, encoding="utf-8-sig", low_memory=False)
    master = pd.read_csv(MASTER_PATH, low_memory=False)
    validation = pd.read_csv(VALIDATION_PATH, low_memory=False)
    ge = load_ge()

    sources = []
    for path, url, frame in ((PRIMARY_PATH, PRIMARY_URL, primary), (MASTER_PATH, MASTER_URL, master)):
        sha, nbytes = sha256_and_bytes(path)
        sources.append({"url": url, "path": str(path.relative_to(ROOT)), "bytes": nbytes,
                        "sha256": sha, "rows": int(len(frame))})
    append_provenance(sources)

    direct_spells = dedup_spells(primary, "ls_pid", "direct") if primary["ls_pid"].notna().any() else \
        pd.DataFrame(columns=["pid_person", "ls_number", "name", "party", "constituency",
                              "gender", "rank", "ranks_all", "departments", "appointments", "source"])
    direct_pids = set(direct_spells["pid_person"]) if len(direct_spells) else set()
    validation_pids = set(validation["pid"].astype(str))
    enriched_spells, enrich_stats = build_master_enrichment(master, ge, validation_pids, direct_pids)

    # Winner flag: any GE row for pid+Year with Position == 1 (dedup first, so
    # multi-seat candidacies cannot duplicate validation rows).
    ge_by_pid_year = ge.groupby([ge["pid"].astype(str), ge["Year"]], sort=False)["Position"].apply(
        lambda s: int((pd.to_numeric(s, errors="coerce") == 1).any())).rename("IS_WINNER").reset_index()
    ge_matched_keys = set(zip(ge_by_pid_year["pid"], ge_by_pid_year["Year"]))

    data = validation.copy()
    data["pid"] = data["pid"].astype(str)
    data["source_ls"] = data["Year"].map(YEAR_TO_LS)
    wmap = {(str(r.pid), int(r.Year)): int(r.IS_WINNER)
            for r in ge_by_pid_year.itertuples(index=False)}
    data["is_winner_source"] = [wmap.get((p, int(y)), np.nan) for p, y in zip(data["pid"], data["Year"])]
    data["ge_matched"] = [(p, int(y)) in ge_matched_keys for p, y in zip(data["pid"], data["Year"])]
    data["direct_ever"] = data["pid"].isin(direct_pids)

    def spell_keys(spells: pd.DataFrame) -> set[tuple[str, int]]:
        return {(r.pid_person, int(r.ls_number)) for r in spells.itertuples(index=False)}

    direct_in = spell_keys(direct_spells)
    enrich_in = spell_keys(enriched_spells)

    def flags(row) -> tuple[int, int, str]:
        pid, ls = row["pid"], row["source_ls"]
        in_d = (pid, ls) in direct_in
        next_d = in_d or (pid, ls + 1) in direct_in
        in_e = (pid, ls) in enrich_in
        next_e = in_e or (pid, ls + 1) in enrich_in
        src = "direct" if (in_d or next_d) else ("master_match" if (in_e or next_e) else "none")
        return int(in_d or in_e), int(next_d or next_e), src

    applied = data.apply(flags, axis=1, result_type="expand")
    data["minister_in_source_term"] = applied[0].astype(int)
    data["minister_by_next_term"] = applied[1].astype(int)
    data["source"] = applied[2]

    # Selection / missingness: direct (+ any) join match rate by Year x FEMALE.
    data["enriched_ever"] = data["pid"].isin(set(enriched_spells["pid_person"])) if len(enriched_spells) else False
    selection = (data.groupby(["Year", "FEMALE"], dropna=False)
                 .agg(n=("pid", "size"), n_direct_ever=("direct_ever", "sum"),
                      n_enriched_ever=("enriched_ever", "sum"),
                      n_winner=("is_winner_source", lambda s: int((s == 1).sum())),
                      n_ge_matched=("ge_matched", "sum"),
                      source_term_events=("minister_in_source_term", "sum"),
                      by_next_events=("minister_by_next_term", "sum"))
                 .reset_index())
    selection["direct_match_rate"] = selection["n_direct_ever"] / selection["n"]
    selection["any_match_rate"] = (selection["n_direct_ever"] + selection["n_enriched_ever"]) / selection["n"]
    selection["winner_match_rate_among_ge_matched"] = selection["n_winner"] / selection["n_ge_matched"]

    winners = data[data["is_winner_source"] == 1].copy()
    summary, headline = fit_models(winners)

    # Female hand-audit file: every minister person x LS spell for validation pids with FEMALE=1.
    female_pids = set(data.loc[data["FEMALE"] == 1, "pid"])
    female_gender = data.drop_duplicates("pid").set_index("pid")["FEMALE"].to_dict()
    all_spells = pd.concat([direct_spells, enriched_spells], ignore_index=True)
    female_matches = all_spells[all_spells["pid_person"].isin(female_pids)].copy()
    female_matches = female_matches.rename(columns={
        "pid_person": "pid", "ls_number": "ls", "ranks_all": "ranks_all_spells"})
    female_matches["validation_FEMALE"] = female_matches["pid"].map(female_gender)
    female_matches = female_matches.sort_values(["pid", "ls"]).reset_index(drop=True)
    female_audit = female_matches[["pid", "name", "party", "constituency", "ls", "rank",
                                   "appointments", "ranks_all_spells", "gender", "source",
                                   "validation_FEMALE"]]

    data.to_csv(OUT_DIR / "convergent_validation_dataset.csv", index=False)
    summary.to_csv(OUT_DIR / "convergent_validation_summary.csv", index=False)
    female_audit.to_csv(OUT_DIR / "convergent_validation_female_matches.csv", index=False)

    match_rates = {
        "validation_rows": int(len(data)),
        "validation_unique_pids": int(data["pid"].nunique()),
        "direct_unique_pids": int(len(validation_pids & direct_pids)),
        "direct_row_rate": float(data["direct_ever"].mean()),
        "any_row_rate": float((data["direct_ever"] | data["enriched_ever"]).mean()),
        "ge_pid_year_matched_rows": int(data["ge_matched"].sum()),
        "ge_match_rate": float(data["ge_matched"].mean()),
        "winner_rows": int((data["is_winner_source"] == 1).sum()),
        "winner_rate_among_ge_matched": float((data["is_winner_source"] == 1).sum() / max(data["ge_matched"].sum(), 1)),
        "winner_source_term_events": int(winners["minister_in_source_term"].sum()),
        "winner_by_next_events": int(winners["minister_by_next_term"].sum()),
        "row_source_counts": {str(k): int(v) for k, v in data["source"].value_counts().items()},
        **enrich_stats,
    }
    manifest = {
        "environment": environment_info(),
        "sources": sources,
        "definitions": {
            "source_ls_by_year": YEAR_TO_LS,
            "minister_in_source_term": "any deduped cabinet spell with ls_number == source LS (direct ls_pid, or master_match enrichment)",
            "minister_by_next_term": "any spell with ls_number in {source LS, source LS + 1}",
            "enrichment_rule": "master Lok Sabha spells exact-matched to GE on clean_key(name)+clean_key(constituency)+year+clean_key(party); ambiguous (>1 GE pid) dropped; only pids absent from ls_pid join",
            "winner_rule": "GE Position==1 on pid+Year (any row if pid+Year duplicated in GE)",
            "main_models": "statsmodels Logit HC1 and OLS LPM HC1 on source-term winners: outcome ~ CAPABILITY + FEMALE + YEAR dummies (2004 ref); baseline drops CAPABILITY",
            "auc_note": "AUCs are in-sample (fitted on the same winner sample), not cross-validated",
            "primary_house_note": "direct ls_pid spells include Rajya Sabha spells (person-level pid join, pre-specified); master enrichment is Lok Sabha only",
        },
        "match_rates": match_rates,
        "selection_table_year_x_female": selection.to_dict(orient="records"),
        "headline_winner_models": headline,
        "female_minister_matches_rows": int(len(female_audit)),
        "female_minister_matches_unique_pids": int(female_audit["pid"].nunique()) if len(female_audit) else 0,
        "provenance_file": str(PROVENANCE_PATH.relative_to(ROOT)),
    }
    (OUT_DIR / "convergent_validation_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({"match_rates": match_rates, "headline": headline}, indent=2))
    print(f"female audit rows={len(female_audit)} winners_n={len(winners)}")
    print("Saved convergent_validation outputs.")


if __name__ == "__main__":
    main()
