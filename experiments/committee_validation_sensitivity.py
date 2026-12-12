"""POST-HOC sensitivity: name-only committee join (NOT pre-specified).

This is a post-hoc sensitivity analysis, explicitly labelled as such. It is
NOT a pre-specified analysis and does NOT replace the feasibility-limited
headline in committee_validation.py (exact name+constituency join matched
47.7% of the 677-winner validation panel, below the 50% pre-set feasibility
threshold; headline any_member capability OR=1.019, 95% CI [1.006, 1.032],
p=0.003, n=677, 323 events).

Design (post-hoc, chosen after seeing the exact-join feasibility result):
roster person-terms from committee_validation.build_roster are joined to GE
winners (committee_validation.load_ge_winners) on name_key ONLY (Sansad
sansad_name_key vs GE NAME_K, both title-stripped) within the same LS term
(15:2009, 16:2014). Constituency, party and directory matching are NOT used
for the name-only join; the directory is not required.

Ambiguity rule: if a roster name_key matches >1 distinct GE winner in the
term (distinct by TCPD candidate id `pid` if present, else by constituency),
that roster match is ambiguous and is EXCLUDED from the headline sensitivity
fit (no first-match is silently picked). By symmetry, a GE winner matched by
>1 distinct roster person-term is likewise flagged and excluded from the
headline sensitivity fit; both ambiguity types are counted and reported.
Ambiguous/excluded and unmatched validation winners remain in the panel
coded 0 memberships (see manifest caveat).

Models are refit with committee_validation.fit_models on the name-only
sample (any_member logit, n_committees OLS, chairperson logit if events>=20).
A sanity replication refits the exact-join sample through the same code
path and checks it reproduces the OR=1.019 headline.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
import statsmodels.api as sm

import committee_validation as cv
from electoral_pipeline import drop_redundant_columns, environment_info

ROOT = cv.ROOT
OUT_DIR = cv.OUT_DIR
TERMS_SENS = {15: 2009, 16: 2014}
YEARS_SENS = sorted(TERMS_SENS.values())

ORIGINAL_SUMMARY = OUT_DIR / "committee_validation_summary.csv"


def winner_distinct_id(row) -> str:
    """Distinct GE winner id: TCPD pid if present/non-blank, else constituency."""
    pid = "" if pd.isna(row.pid) else str(row.pid).strip()
    if pid and pid.lower() not in {"nan", "none"}:
        return pid
    return f"CONST:{row.CONST_K}"


def match_name_only(roster: pd.DataFrame, winners_ge: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Join roster person-terms (LS15/16) to GE winners on name_key only.

    Returns headline matched rows (one per pid+year) after excluding
    roster-side ambiguous matches (>1 distinct GE winner for the name) and
    winner-side multi-roster matches (>1 roster person-term for one winner),
    plus audit stats. No first-match is picked for ambiguous cases.
    """
    eligible = roster[roster["ls_term"].isin(list(TERMS_SENS))
                      & roster["name_k"].ne("")].copy()
    ge_terms = winners_ge[winners_ge["Year"].isin(YEARS_SENS)].copy()
    ge_index: dict[tuple[str, int], pd.DataFrame] = {}
    for key, grp in ge_terms.groupby(["NAME_K", "Year"], sort=False):
        ge_index[(str(key[0]), int(key[1]))] = grp

    candidate_rows: list[dict] = []
    n_unmatched = 0
    n_ambiguous_roster = 0
    ambiguous_candidates: set[tuple[str, int]] = set()
    ambiguous_detail: list[dict] = []
    for r in eligible.itertuples(index=False):
        year = int(r.year)
        grp = ge_index.get((str(r.name_k), year))
        if grp is None or len(grp) == 0:
            n_unmatched += 1
            continue
        distinct_ids = {winner_distinct_id(g) for g in grp.itertuples(index=False)}
        if len(distinct_ids) > 1:
            n_ambiguous_roster += 1
            for did in sorted(distinct_ids):
                if not did.startswith("CONST:"):
                    ambiguous_candidates.add((did, year))
            ambiguous_detail.append({
                "name_key": str(r.name_k), "year": year,
                "ls_term": int(r.ls_term), "memberId": str(r.memberId_str),
                "member_name_sansad": str(r.member_name),
                "n_distinct_ge_winners": int(len(distinct_ids)),
                "candidate_winner_ids": sorted(distinct_ids),
                "candidate_constituencies": sorted(
                    str(c) for c in grp["Constituency_Name"].unique()),
            })
            continue
        ge_row = grp.iloc[0]
        pid = "" if pd.isna(ge_row["pid"]) else str(ge_row["pid"]).strip()
        candidate_rows.append({
            "pid": pid, "year": year, "ls_term": int(r.ls_term),
            "memberId": str(r.memberId_str),
            "member_name_sansad": str(r.member_name),
            "constituency_sansad": str(r.const_name),
            "directory_matched": bool(r.directory_matched),
            "candidate_ge": str(ge_row["Candidate"]),
            "party_ge": str(ge_row["Party"]),
            "n_committee_records": int(r.n_records),
            "n_committees": int(r.n_committees),
            "is_chairperson": int(r.is_chairperson),
        })

    cand = pd.DataFrame(candidate_rows)
    # Winner-side ambiguity: >1 distinct roster person-term for one pid+year.
    multi_roster_winners: set[tuple[str, int]] = set()
    n_multi_roster_excluded = 0
    if len(cand):
        counts = (cand.groupby(["pid", "year"], sort=False)["memberId"]
                  .nunique().reset_index(name="n_roster_persons"))
        multi = counts[counts["n_roster_persons"] > 1]
        multi_roster_winners = {(str(r.pid), int(r.year))
                                for r in multi.itertuples(index=False)}
        n_multi_roster_excluded = int(len(multi))
        keep_mask = [(str(r.pid), int(r.year)) not in multi_roster_winners
                     for r in cand.itertuples(index=False)]
        matched = cand.loc[keep_mask].copy().reset_index(drop=True)
        # pid-present only can join to the validation panel; count blank-pid rows.
        n_blank_pid = int(matched["pid"].eq("").sum())
        matched = matched[matched["pid"].ne("")].reset_index(drop=True)
    else:
        matched = cand
        n_blank_pid = 0

    stats = {
        "terms": {str(k): v for k, v in sorted(TERMS_SENS.items())},
        "eligible_roster_person_terms_name_nonblank": int(len(eligible)),
        "eligible_roster_by_term": {str(int(k)): int(v) for k, v in
                                    eligible["ls_term"].value_counts().sort_index().items()},
        "roster_unmatched_to_ge_winners_nameonly": int(n_unmatched),
        "roster_ambiguous_gt1_distinct_ge_winner": int(n_ambiguous_roster),
        "ambiguous_candidate_pid_years": sorted(f"{p}:{y}" for p, y in ambiguous_candidates),
        "n_ambiguous_candidate_pid_years": int(len(ambiguous_candidates)),
        "ambiguous_detail": ambiguous_detail,
        "candidate_matches_before_winner_side_exclusion": int(len(cand)),
        "winner_side_multi_roster_winners_excluded": int(n_multi_roster_excluded),
        "winner_side_multi_roster_pid_years": sorted(
            f"{p}:{y}" for p, y in multi_roster_winners),
        "headline_matched_roster_to_ge_pairs": int(len(matched)),
        "headline_matched_blank_pid_rows_dropped": n_blank_pid,
        "directory_matched_among_headline_matches": int(matched["directory_matched"].sum())
        if len(matched) else 0,
    }
    return matched, stats


def build_frame(validation: pd.DataFrame, ge_winners: pd.DataFrame) -> pd.DataFrame:
    """Validation winner panel (2009/2014, GE Position==1), as in original main."""
    ge_by = (ge_winners.groupby([ge_winners["pid"].astype(str),
                                  ge_winners["Year"].astype(int)], sort=False)
             .size().rename("n_ge_winner_rows").reset_index())
    winner_keys = {(str(r.pid), int(r.Year)) for r in ge_by.itertuples(index=False)}
    val = validation.copy()
    val["pid"] = val["pid"].astype(str)
    val = val[val["Year"].isin(YEARS_SENS)].copy()
    val["is_winner"] = [(p, int(y)) in winner_keys for p, y in zip(val["pid"], val["Year"])]
    winners = val[val["is_winner"]].copy()
    winners = winners.drop_duplicates(subset=["pid", "Year"], keep="first")
    data = pd.DataFrame({
        "pid": winners["pid"].astype(str).values,
        "year": winners["Year"].astype(int).values,
        "ls_term": winners["Year"].map(cv.YEAR_TO_LS).astype(int).values,
        "female": winners["FEMALE"].astype(int).values,
        "capability": pd.to_numeric(winners["CAPABILITY"], errors="coerce").values,
    })
    return data.reset_index(drop=True)


def attach_outcomes(frame: pd.DataFrame, matched: pd.DataFrame,
                    matched_cols: dict[str, str]) -> pd.DataFrame:
    """Attach committee outcomes from a matched table; unmatched coded 0."""
    data = frame.copy()
    idx = {}
    if len(matched):
        for r in matched.itertuples(index=False):
            idx[(str(r.pid), int(r.year))] = r
    def mget(row, field, default=""):
        m = idx.get((row["pid"], int(row["year"])))
        return getattr(m, field) if m is not None and hasattr(m, field) else default

    data["committee_matched"] = [(p, int(y)) in idx for p, y in zip(data["pid"], data["year"])]
    data["any_member"] = data["committee_matched"].astype(int)
    data["n_committees"] = [int(mget(r, "n_committees", 0)) if r["committee_matched"] else 0
                            for _, r in data.iterrows()]
    data["chairperson"] = [int(mget(r, "is_chairperson", 0)) if r["committee_matched"] else 0
                           for _, r in data.iterrows()]
    data["matched_member_id"] = [mget(r, "memberId", "") for _, r in data.iterrows()]
    data["member_name_sansad"] = [mget(r, "member_name_sansad", "") for _, r in data.iterrows()]
    data["candidate_ge"] = [mget(r, "candidate_ge", "") for _, r in data.iterrows()]
    data["constituency_sansad"] = [mget(r, "constituency_sansad", "") for _, r in data.iterrows()]
    data["party_ge"] = [mget(r, "party_ge", "") for _, r in data.iterrows()]
    data["n_committee_records"] = [int(mget(r, "n_committee_records", 0))
                                   if r["committee_matched"] else 0
                                   for _, r in data.iterrows()]
    if "directory_matched" in matched_cols:
        data["directory_matched_roster"] = [
            bool(mget(r, "directory_matched", False)) if r["committee_matched"] else False
            for _, r in data.iterrows()]
    return data


def female_stratified(sample: pd.DataFrame) -> dict:
    """Female-only any_member logit (capability + year FE, HC1) if events>=20."""
    sub = sample[sample["female"] == 1].copy()
    events = int(sub["any_member"].sum())
    out: dict = {"n_female": int(len(sub)), "any_member_events_female": events,
                 "events_sufficient_ge20": bool(events >= 20)}
    if events < 20:
        out["reason_not_fit"] = "female any_member events < 20; stratified fit not run"
        return out
    year_dummies = pd.get_dummies(sub["year"].astype(int), prefix="YEAR",
                                  drop_first=True, dtype=float)
    base = pd.concat([sub[["capability"]].astype(float).reset_index(drop=True),
                      year_dummies.reset_index(drop=True)], axis=1)
    x_frame = drop_redundant_columns(base.copy(), keep=["capability"])
    x = sm.add_constant(x_frame, has_constant="add")
    fit = sm.Logit(sub["any_member"].astype(float).reset_index(drop=True), x).fit(
        cov_type="HC1", disp=0)
    if "capability" in fit.params:
        coef, se, p = (float(fit.params["capability"]), float(fit.bse["capability"]),
                       float(fit.pvalues["capability"]))
        out["capability"] = {
            "coef": coef, "se": se, "p_value": p,
            "coef_ci_lo": coef - 1.959964 * se, "coef_ci_hi": coef + 1.959964 * se,
            "odds_ratio": float(np.exp(coef)),
            "or_ci_lo": float(np.exp(coef - 1.959964 * se)),
            "or_ci_hi": float(np.exp(coef + 1.959964 * se)),
        }
    return out


def rate_block(data: pd.DataFrame, col: str) -> dict:
    female = data[data["female"] == 1]
    male = data[data["female"] == 0]
    return {
        "matched": int(data[col].sum()), "n": int(len(data)),
        "rate_overall": float(data[col].mean()) if len(data) else float("nan"),
        "rate_female": float(female[col].mean()) if len(female) else float("nan"),
        "n_female": int(len(female)), "matched_female": int(female[col].sum()),
        "rate_male": float(male[col].mean()) if len(male) else float("nan"),
        "n_male": int(len(male)), "matched_male": int(male[col].sum()),
        "by_year": {str(int(y)): {"matched": int(g[col].sum()), "n": int(len(g)),
                                  "rate": float(g[col].mean())}
                    for y, g in data.groupby("year", sort=True)},
    }


def main() -> None:
    # No-network guard: caches must already exist (ensure_sources would fetch).
    for path in (cv.COMMITTEE_CACHE, cv.DIRECTORY_CACHE, cv.VALIDATION_PATH, cv.GE_PATH):
        if not path.exists():
            raise FileNotFoundError(
                f"Missing local input {path}; aborting rather than triggering network fetch")
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    committees_cache, directory_cache = cv.ensure_sources()
    validation = pd.read_csv(cv.VALIDATION_PATH, low_memory=False)
    ge_winners, ge_stats = cv.load_ge_winners()
    roster, roster_stats = cv.build_roster(committees_cache, directory_cache)

    frame = build_frame(validation, ge_winners)

    # --- Sanity replication: exact join through same code path ---
    exact_matched, exact_stats = cv.match_roster_to_winners(roster, ge_winners)
    exact_data = attach_outcomes(frame, exact_matched,
                                 {"directory_matched": "directory_matched"})
    exact_modelled = exact_data[exact_data["capability"].notna()].copy()
    exact_summary, exact_headline = cv.fit_models(
        exact_modelled, int(exact_modelled["chairperson"].sum()))
    exact_cap = exact_headline["any_member"]["capability"]
    sanity: dict = {
        "exact_refit_any_member_capability": exact_cap,
        "exact_refit_n": int(len(exact_modelled)),
        "exact_refit_events": int(exact_modelled["any_member"].sum()),
        "exact_match_rate": rate_block(exact_data, "committee_matched"),
    }
    if ORIGINAL_SUMMARY.exists():
        orig = pd.read_csv(ORIGINAL_SUMMARY)
        row = orig[(orig["outcome"] == "any_member") & (orig["term"] == "capability")]
        if len(row) == 1:
            o = row.iloc[0]
            sanity["original_any_member_capability"] = {
                "coef": float(o["coef"]), "se": float(o["se"]),
                "p_value": float(o["p_value"]),
                "odds_ratio": float(o["odds_ratio"]),
                "or_ci_lo": float(o["or_ci_lo"]), "or_ci_hi": float(o["or_ci_hi"]),
                "n": int(o["n"]), "events": int(o["events"]),
            }
            sanity["abs_diff_coef"] = abs(exact_cap["coef"] - float(o["coef"]))
            sanity["abs_diff_odds_ratio"] = abs(exact_cap["odds_ratio"] - float(o["odds_ratio"]))
            sanity["abs_diff_p"] = abs(exact_cap["p_value"] - float(o["p_value"]))
            sanity["replicates_headline_OR_1.019"] = bool(
                abs(exact_cap["odds_ratio"] - float(o["odds_ratio"])) < 1e-9
                and abs(exact_cap["coef"] - float(o["coef"])) < 1e-9
                and int(exact_modelled["any_member"].sum()) == int(o["events"])
                and len(exact_modelled) == int(o["n"]))
            sanity["verdict"] = ("MATCH" if sanity["replicates_headline_OR_1.019"]
                                 else "MISMATCH")

    # --- Name-only sensitivity ---
    nameonly_matched, nameonly_stats = match_name_only(roster, ge_winners)
    data = attach_outcomes(frame, nameonly_matched, {"directory_matched": "directory_matched"})

    ambiguous_set = set()
    for item in nameonly_stats["ambiguous_candidate_pid_years"]:
        p, y = item.rsplit(":", 1)
        ambiguous_set.add((p, int(y)))
    multi_set = set()
    for item in nameonly_stats["winner_side_multi_roster_pid_years"]:
        p, y = item.rsplit(":", 1)
        multi_set.add((p, int(y)))
    data["nameonly_ambiguous_candidate"] = [
        (p, int(y)) in ambiguous_set for p, y in zip(data["pid"], data["year"])]
    data["nameonly_multi_roster_candidate"] = [
        (p, int(y)) in multi_set for p, y in zip(data["pid"], data["year"])]
    data["exact_matched"] = exact_data["committee_matched"].values

    # Distinct GE winners sharing this winner's name_key in term (audit).
    ge_by_pid_year = {}
    for r in ge_winners.itertuples(index=False):
        ge_by_pid_year[(str(r.pid), int(r.Year))] = str(r.NAME_K)
    name_counts: dict[tuple[str, int], int] = {}
    for (nm, yr), grp in ge_winners[ge_winners["Year"].isin(YEARS_SENS)].groupby(
            ["NAME_K", "Year"], sort=False):
        ids = {winner_distinct_id(g) for g in grp.itertuples(index=False)}
        name_counts[(str(nm), int(yr))] = len(ids)
    data["n_distinct_ge_winners_same_name_term"] = [
        name_counts.get((ge_by_pid_year.get((p, int(y)), ""), int(y)), 0)
        for p, y in zip(data["pid"], data["year"])]

    modelled = data[data["capability"].notna()].copy()
    chair_events = int(modelled["chairperson"].sum())
    summary, headline = cv.fit_models(modelled, chair_events)
    strat = female_stratified(modelled)

    data.to_csv(OUT_DIR / "committee_validation_sensitivity_dataset.csv", index=False)
    summary.to_csv(OUT_DIR / "committee_validation_sensitivity_summary.csv", index=False)

    def cache_source(path: Path, cache: dict, kind: str) -> dict:
        sha, nbytes = cv.sha256_and_bytes(path)
        return {"kind": kind, "path": str(path.relative_to(ROOT)),
                "bytes": int(nbytes), "sha256": sha,
                "records": int(len(cache.get("records", []))),
                "requests": cache.get("requests", [])}

    sources = [
        cache_source(cv.COMMITTEE_CACHE, committees_cache, "committee_members"),
        cache_source(cv.DIRECTORY_CACHE, directory_cache, "member_directory"),
        {"kind": "validation_dataset", "path": str(cv.VALIDATION_PATH.relative_to(ROOT)),
         "bytes": int(cv.VALIDATION_PATH.stat().st_size),
         "sha256": cv.sha256_and_bytes(cv.VALIDATION_PATH)[0],
         "rows": int(len(validation))},
        {"kind": "tcpd_ge", "path": str(cv.GE_PATH.relative_to(ROOT)),
         "bytes": int(cv.GE_PATH.stat().st_size),
         "sha256": cv.sha256_and_bytes(cv.GE_PATH)[0], **ge_stats},
    ]
    match_rates = {
        "frame_n": int(len(data)),
        "nameonly": rate_block(data, "committee_matched"),
        "exact": rate_block(exact_data.assign(committee_matched=exact_data["committee_matched"]),
                            "committee_matched"),
        "nameonly_ambiguous_candidate_winners_in_frame": int(
            data["nameonly_ambiguous_candidate"].sum()),
        "nameonly_multi_roster_candidate_winners_in_frame": int(
            data["nameonly_multi_roster_candidate"].sum()),
        "nameonly_any_member_events": int(data["any_member"].sum()),
        "nameonly_chairperson_events": int(data["chairperson"].sum()),
        "exact_any_member_events": int(exact_data["any_member"].sum()),
        "exact_chairperson_events": int(exact_data["chairperson"].sum()),
    }
    manifest = {
        "post_hoc": True,
        "pre_specified": False,
        "analysis_type": "POST-HOC sensitivity (name-only join); NOT pre-specified",
        "rationale": ("Exact name+constituency join matched 47.7% of the 677-winner panel, "
                      "below the 50% pre-set feasibility threshold, so the headline was "
                      "declared feasibility-limited INFEASIBLE-AS-SPECIFIED. This post-hoc "
                      "sensitivity asks whether the capability association is sensitive to "
                      "dropping the constituency requirement (and the directory requirement) "
                      "from the join. It does not replace the feasibility-limited headline "
                      "and its p-values are not pre-specified confirmatory evidence."),
        "does_not_replace_headline": True,
        "environment": environment_info(),
        "sources": sources,
        "definitions": {
            "join_rule_nameonly": ("roster person-term (LS15:2009, LS16:2014; name_k non-blank) "
                                  "joined to GE winners on sansad_name_key == GE NAME_K within "
                                  "same election year only; no constituency, party or directory "
                                  "requirement"),
            "ambiguity_rule": ("roster-side: name_key matching >1 distinct GE winner in term "
                               "(distinct by TCPD pid if present/non-blank else constituency) "
                               "= ambiguous, EXCLUDED from headline sensitivity, no first-match "
                               "picked; winner-side: GE winner matched by >1 distinct roster "
                               "person-term likewise excluded and counted"),
            "caveat_unmatched_winners_coded_zero": (
                "Unmatched winners coded 0 memberships: validation winners with no headline "
                "name-only match (including ambiguous and winner-side-multi-roster exclusions) "
                "are coded any_member=0, n_committees=0, chairperson=0, so non-matching is "
                "indistinguishable from genuinely holding no committee membership in the "
                "source term. This coding is inherited from the original exact-join analysis."),
            "frame": ("677 validation winners elected 2009+2014 (GE Position==1 on pid+Year) "
                      "from tcpd_future_performance_validation_dataset.csv"),
            "models": ("committee_validation.fit_models: Logit HC1 any_member ~ capability "
                       "+ female + year FE; OLS HC1 n_committees same; Logit chairperson "
                       "same if events>=20 else counts only"),
            "female_stratified": ("female-only any_member logit (capability + year FE, HC1) "
                                  "run in manifest only if female events>=20"),
            "inherited_caveats": (
                "Inherited from committee_validation.py and shared with the exact-join headline: "
                "frame dedup keeps the first validation row per (pid, Year), although a small "
                "number of pid-years have multiple rows with differing CAPABILITY values; and "
                "roster person-terms are collapsed by (term, memberId) in build_roster, although "
                "memberId is not house-unique in the source API, so a small number of "
                "person-terms merge different parliamentarians with committee counts following "
                "the first-record name. Direction is under-ascertainment (false negatives), "
                "not inflation of matches."),
        },
        "nameonly_roster_matching": nameonly_stats,
        "exact_roster_matching": exact_stats,
        "roster_stats_full_terms_built": roster_stats,
        "match_rates": match_rates,
        "sanity_replication_exact_join": sanity,
        "headline_nameonly_models": headline,
        "female_stratified_any_member": strat,
    }
    (OUT_DIR / "committee_validation_sensitivity_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "frame_n": int(len(data)),
        "nameonly_match_rate": match_rates["nameonly"],
        "exact_match_rate": match_rates["exact"],
        "n_ambiguous_roster": nameonly_stats["roster_ambiguous_gt1_distinct_ge_winner"],
        "n_multi_roster_excluded": nameonly_stats["winner_side_multi_roster_winners_excluded"],
        "headline_nameonly": headline,
        "female_stratified": strat,
        "sanity": sanity,
    }, indent=2))
    print(f"winners_n={len(data)} modelled_n={len(modelled)} chair_events={chair_events}")
    print("Saved committee_validation_sensitivity outputs.")


if __name__ == "__main__":
    main()
