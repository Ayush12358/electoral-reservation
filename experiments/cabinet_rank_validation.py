"""Cabinet-rank descriptive sensitivity on the convergent-validation winner pool.

DESCRIPTIVE sensitivity only (NOT a convergent-validity claim): on the same
1,013 source-term winners as ``experiments/convergent_validation.py``, does a
higher-cased rank of ministerial office in the source term pattern with
electoral capability / gender? Rank is summarised from the same direct
``ls_pid`` spells plus the same master-match enrichment used there; no new
sample, adjudication, or outcome construction is introduced.

Pre-specification (verbatim scout spec):
    source_rank = min(RANK_PRECEDENCE[r] for spells with ls_number == source_ls);
    next_rank likewise source_ls+1;
    top_rank_source = 1(source_rank<=2) [PM/DPM/CM per repo RANK_PRECEDENCE];
    promotion = 1(next_rank < source_rank) both defined;
    ordinal = source_rank 0..7, unknown codes -> 7 (never 99).
    RANK_PRECEDENCE: copy exact dict from convergent_validation.py:
    {"PM": 0, "DPM": 1, "CM": 2, "MoS(IC)": 3, "MoS": 4, "DCM": 5, "DM": 6, "Other": 7}

Operationalisation of the pre-specification:
- ``source_rank`` is undefined (blank in the dataset) when the winner has no
  cabinet spell with ``ls_number == source_ls``; ``unknown-code -> 7`` applies
  to spell rank strings present in a spell but absent from RANK_PRECEDENCE.
  The minimum is taken over every rank string in the person's spells for that
  LS (the ``ranks_all`` set produced by convergent_validation.dedup_spells),
  so the internal 99 fallback inside dedup_spells (used only to pick a
  representative rank string) never enters the numeric coding.
- ``top_rank_source = 0`` for winners without a source-term spell (they did
  not hold a top-rank office), so the logit is on the full winner pool.
- ``promotion`` is defined only when both ranks are defined: 1 if
  ``next_rank < source_rank``, else 0; blank otherwise. Its event denominator
  is the both-defined subset, reported alongside the count.
- Event counts (overall and female) are reported FIRST. Models are fit ONLY
  if events allow: logit ``top_rank_source ~ capability + female + year FE``
  if top-rank events >= 30 (female coefficient reported but flagged
  uninformative if female top-rank events < 10; if female top-rank events
  < 10, female-stratified inference is not attempted); OLS
  ``source_rank ~ capability + female + year FE`` among source-term ministers
  if estimable. Verdict is always DESCRIPTIVE_ONLY.

Outputs (experiments/results/): cabinet_rank_dataset.csv (winner-level),
cabinet_rank_summary.csv (event counts first, then model terms),
cabinet_rank_manifest.json (environment, sources, definitions, counts,
verdict DESCRIPTIVE_ONLY).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
import statsmodels.api as sm

import convergent_validation as cv
from convergent_validation import (
    GE_PATH,
    MASTER_PATH,
    MASTER_URL,
    PRIMARY_PATH,
    PRIMARY_URL,
    RANK_PRECEDENCE,
    VALIDATION_PATH,
    YEAR_TO_LS,
    build_master_enrichment,
    dedup_spells,
    ensure_sources,
    load_ge,
    sha256_and_bytes,
)
from electoral_pipeline import drop_redundant_columns, environment_info

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "experiments/results"

TOP_EVENTS_MIN = 30
FEMALE_EVENTS_MIN = 10
ORDINAL_MIN_N = 30


def rank_from_ranks_all(ranks_all: object) -> int:
    """min RANK_PRECEDENCE[r] over the spell rank set; unknown codes -> 7."""
    if ranks_all is None or (isinstance(ranks_all, float) and np.isnan(ranks_all)):
        return 7
    codes = [str(r).strip() for r in str(ranks_all).split(";")]
    codes = [c for c in codes if c != ""]
    if not codes:
        return 7
    return int(min(RANK_PRECEDENCE.get(c, 7) for c in codes))


def build_rank_map(all_spells: pd.DataFrame) -> dict[tuple[str, int], int]:
    """(pid_person, ls_number) -> source-style rank code (unknown -> 7)."""
    out: dict[tuple[str, int], int] = {}
    if len(all_spells) == 0:
        return out
    for r in all_spells.itertuples(index=False):
        key = (str(r.pid_person), int(r.ls_number))
        code = rank_from_ranks_all(r.ranks_all)
        out[key] = code if key not in out else min(out[key], code)
    return out


def design(frame: pd.DataFrame) -> pd.DataFrame:
    """capability + female + year FE (first year dropped), convergent-style."""
    years = pd.get_dummies(frame["year"].astype(int), prefix="YEAR", drop_first=True, dtype=float)
    base = pd.concat(
        [frame[["capability", "female"]].astype(float).reset_index(drop=True),
         years.reset_index(drop=True)],
        axis=1,
    )
    return drop_redundant_columns(base.copy(), keep=["capability"])


def fit_logit(winners: pd.DataFrame, events: int) -> tuple[list[dict], dict]:
    if events < TOP_EVENTS_MIN:
        return [], {"fit": False, "reason": f"top-rank events {events} < {TOP_EVENTS_MIN}"}
    sample = winners.dropna(subset=["capability", "female", "year"]).copy()
    y = sample["top_rank_source"].astype(float).reset_index(drop=True)
    if y.nunique() < 2 or int(y.sum()) < TOP_EVENTS_MIN:
        return [], {"fit": False, "reason": "top-rank outcome degenerate / events < 30 after dropna"}
    x_frame = design(sample)
    x = sm.add_constant(x_frame, has_constant="add")
    if np.linalg.matrix_rank(x.to_numpy(dtype=float)) < x.shape[1]:
        return [], {"fit": False, "reason": "design matrix rank-deficient after drop_redundant_columns"}
    fit = sm.Logit(y, x).fit(cov_type="HC1", disp=0)
    rows = []
    for term in x.columns:
        rows.append({
            "row_type": "model", "outcome": "top_rank_source", "model": "logit_hc1",
            "term": term, "coef": float(fit.params[term]), "se": float(fit.bse[term]),
            "p_value": float(fit.pvalues[term]),
            "odds_ratio": float(np.exp(fit.params[term])),
            "n": int(len(sample)), "events": int(y.sum()),
            "female_events": int(sample.loc[sample["female"] == 1, "top_rank_source"].sum()),
        })
    headline = {
        "fit": True, "n_used": int(len(sample)),
        "n_dropped_missing": int(len(winners) - len(sample)),
        "capability_coef": float(fit.params["capability"]),
        "capability_se": float(fit.bse["capability"]),
        "capability_p": float(fit.pvalues["capability"]),
        "capability_odds_ratio": float(np.exp(fit.params["capability"])),
        "female_coef": float(fit.params["female"]) if "female" in fit.params else None,
        "female_se": float(fit.bse["female"]) if "female" in fit.params else None,
        "female_p": float(fit.pvalues["female"]) if "female" in fit.params else None,
        "female_odds_ratio": float(np.exp(fit.params["female"])) if "female" in fit.params else None,
    }
    return rows, headline


def fit_ols_ordinal(winners: pd.DataFrame) -> tuple[list[dict], dict]:
    sample = winners.loc[winners["any_minister"] == 1].dropna(
        subset=["capability", "female", "year", "source_rank"]).copy()
    n = int(len(sample))
    if n < ORDINAL_MIN_N:
        return [], {"fit": False, "reason": f"minister n {n} < {ORDINAL_MIN_N}", "n_used": n}
    y = sample["source_rank"].astype(float).reset_index(drop=True)
    if y.nunique() < 2:
        return [], {"fit": False, "reason": "source_rank degenerate among ministers", "n_used": n}
    x_frame = design(sample)
    x = sm.add_constant(x_frame, has_constant="add")
    if np.linalg.matrix_rank(x.to_numpy(dtype=float)) < x.shape[1]:
        return [], {"fit": False, "reason": "design matrix rank-deficient after drop_redundant_columns", "n_used": n}
    fit = sm.OLS(y, x).fit(cov_type="HC1")
    rows = []
    for term in x.columns:
        rows.append({
            "row_type": "model", "outcome": "source_rank_ordinal", "model": "ols_hc1",
            "term": term, "coef": float(fit.params[term]), "se": float(fit.bse[term]),
            "p_value": float(fit.pvalues[term]), "odds_ratio": np.nan,
            "n": n, "events": n,
            "female_events": int((sample["female"] == 1).sum()),
        })
    headline = {
        "fit": True, "n_used": n,
        "n_female_ministers": int((sample["female"] == 1).sum()),
        "capability_coef": float(fit.params["capability"]),
        "capability_se": float(fit.bse["capability"]),
        "capability_p": float(fit.pvalues["capability"]),
        "female_coef": float(fit.params["female"]) if "female" in fit.params else None,
        "female_se": float(fit.bse["female"]) if "female" in fit.params else None,
        "female_p": float(fit.pvalues["female"]) if "female" in fit.params else None,
    }
    return rows, headline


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
    for path, url, frame in ((PRIMARY_PATH, PRIMARY_URL, primary),
                             (MASTER_PATH, MASTER_URL, master),
                             (VALIDATION_PATH, None, validation),
                             (GE_PATH, None, ge)):
        sha, nbytes = sha256_and_bytes(path)
        sources.append({"url": url, "path": str(path.relative_to(ROOT)), "bytes": nbytes,
                        "sha256": sha, "rows": int(len(frame))})

    # --- Winner pool / spell join: identical construction to convergent_validation.main ---
    direct_spells = dedup_spells(primary, "ls_pid", "direct") if primary["ls_pid"].notna().any() else \
        pd.DataFrame(columns=["pid_person", "ls_number", "name", "party", "constituency",
                              "gender", "rank", "ranks_all", "departments", "appointments", "source"])
    direct_pids = set(direct_spells["pid_person"]) if len(direct_spells) else set()
    validation_pids = set(validation["pid"].astype(str))
    enriched_spells, enrich_stats = build_master_enrichment(master, ge, validation_pids, direct_pids)
    all_spells = pd.concat([direct_spells, enriched_spells], ignore_index=True)
    rank_map = build_rank_map(all_spells)

    ge_by_pid_year = ge.groupby([ge["pid"].astype(str), ge["Year"]], sort=False)["Position"].apply(
        lambda s: int((pd.to_numeric(s, errors="coerce") == 1).any())).rename("IS_WINNER").reset_index()
    wmap = {(str(r.pid), int(r.Year)): int(r.IS_WINNER)
            for r in ge_by_pid_year.itertuples(index=False)}

    data = validation.copy()
    data["pid"] = data["pid"].astype(str)
    data["source_ls"] = data["Year"].map(YEAR_TO_LS)
    data["is_winner_source"] = [wmap.get((p, int(y)), np.nan) for p, y in zip(data["pid"], data["Year"])]
    winners_src = data[data["is_winner_source"] == 1].copy()

    # --- Rank derivation (pre-specification) ---
    source_ranks: list[object] = []
    next_ranks: list[object] = []
    for pid, ls in zip(winners_src["pid"], winners_src["source_ls"]):
        s = rank_map.get((str(pid), int(ls)))
        nxt = rank_map.get((str(pid), int(ls) + 1))
        source_ranks.append(int(s) if s is not None else np.nan)
        next_ranks.append(int(nxt) if nxt is not None else np.nan)

    winners = pd.DataFrame({
        "pid": winners_src["pid"].astype(str).to_numpy(),
        "year": winners_src["Year"].astype(int).to_numpy(),
        "female": winners_src["FEMALE"].astype(int).to_numpy(),
        "capability": pd.to_numeric(winners_src["CAPABILITY"], errors="coerce").to_numpy(dtype=float),
        "source_rank": source_ranks,
        "next_rank": next_ranks,
    })
    winners["any_minister"] = winners["source_rank"].notna().astype(int)
    winners["top_rank_source"] = [
        int(s is not pd.NA and not (isinstance(s, float) and np.isnan(s)) and float(s) <= 2)
        for s in winners["source_rank"]
    ]
    winners["promotion"] = [
        (int(float(n) < float(s))
         if not (isinstance(s, float) and np.isnan(s)) and not (isinstance(n, float) and np.isnan(n))
         else np.nan)
        for s, n in zip(winners["source_rank"], winners["next_rank"])
    ]
    winners = winners[["pid", "year", "female", "capability", "any_minister",
                       "source_rank", "top_rank_source", "next_rank", "promotion"]]
    winners["source_rank"] = pd.to_numeric(winners["source_rank"], errors="coerce")
    winners["next_rank"] = pd.to_numeric(winners["next_rank"], errors="coerce")
    winners["promotion"] = pd.to_numeric(winners["promotion"], errors="coerce")

    # --- Event counts FIRST (overall + female) ---
    def count(mask: pd.Series, col: str) -> tuple[int, int]:
        sub = winners.loc[mask]
        defined = sub[col].notna()
        return int(defined.sum()), int((sub.loc[defined, col] == 1).sum())

    female_mask = winners["female"] == 1
    overall_mask = pd.Series(True, index=winners.index)
    female_counts = {}
    for _outcome, _col in (("any_minister", "any_minister"), ("top_rank_source", "top_rank_source"), ("promotion_both_defined", "promotion")):
        _dn, _ev = count(female_mask, _col)
        female_counts[_outcome] = _ev
    event_counts: dict[str, dict] = {}
    summary_rows: list[dict] = []
    for label, mask in (("overall", overall_mask), ("female", female_mask)):
        n_sub = int(mask.sum())
        any_n, any_ev = count(mask, "any_minister")
        top_n, top_ev = count(mask, "top_rank_source")
        promo_n, promo_ev = count(mask, "promotion")
        ministers = winners.loc[mask & (winners["any_minister"] == 1)]
        ordinal_dist = {str(int(k)): int(v) for k, v in
                        ministers["source_rank"].value_counts().sort_index().items()}
        event_counts[label] = {
            "n": n_sub,
            "any_minister": {"events": any_ev, "denominator": any_n},
            "top_rank_source": {"events": top_ev, "denominator": top_n},
            "promotion": {"events": promo_ev, "denominator_both_ranks_defined": promo_n},
            "source_rank_distribution_among_ministers": ordinal_dist,
            "n_source_rank_undefined": int(n_sub - len(ministers)),
        }
        for outcome, denom, ev in (
            ("any_minister", any_n, any_ev),
            ("top_rank_source", top_n, top_ev),
            ("promotion_both_defined", promo_n, promo_ev),
        ):
            summary_rows.append({
                "row_type": "event_count", "outcome": outcome, "model": "", "term": "",
                "subgroup": label, "n": n_sub, "denominator": denom, "events": ev,
                "female_events": female_counts[outcome],
                "share": float(ev / denom) if denom else np.nan,
                "coef": np.nan, "se": np.nan, "p_value": np.nan, "odds_ratio": np.nan,
                "note": "promotion denominator = both ranks defined" if outcome.startswith("promotion") else "",
            })
        for code in range(8):
            c = ordinal_dist.get(str(code), 0)
            summary_rows.append({
                "row_type": "event_count", "outcome": f"source_rank_distribution_code_{code}",
                "model": "", "term": "", "subgroup": label, "n": n_sub,
                "denominator": int(len(ministers)), "events": int(c),
                "female_events": np.nan,
                "share": float(c / len(ministers)) if len(ministers) else np.nan,
                "coef": np.nan, "se": np.nan, "p_value": np.nan, "odds_ratio": np.nan,
                "note": "ordinal distribution among any_minister==1",
            })

    female_top_events = event_counts["female"]["top_rank_source"]["events"]
    top_events = event_counts["overall"]["top_rank_source"]["events"]
    female_uninformative = bool(female_top_events < FEMALE_EVENTS_MIN)

    # --- Models ONLY if events allow ---
    logit_rows, logit_headline = ([], {"fit": False, "reason": f"top-rank events {top_events} < {TOP_EVENTS_MIN}"}) \
        if top_events < TOP_EVENTS_MIN else fit_logit(winners, top_events)
    if logit_rows and female_uninformative:
        for r in logit_rows:
            if r["term"] == "female":
                r["note"] = "uninformative: female top-rank events < 10"
    ols_rows, ols_headline = fit_ols_ordinal(winners)

    for r in logit_rows + ols_rows:
        r.setdefault("subgroup", "")
        r.setdefault("denominator", r["n"])
        r.setdefault("share", np.nan)
        r.setdefault("note", "")
        summary_rows.append(r)

    summary = pd.DataFrame(summary_rows, columns=[
        "row_type", "outcome", "model", "term", "subgroup", "n", "denominator",
        "events", "female_events", "share", "coef", "se", "p_value", "odds_ratio", "note",
    ])

    winners.to_csv(OUT_DIR / "cabinet_rank_dataset.csv", index=False)
    summary.to_csv(OUT_DIR / "cabinet_rank_summary.csv", index=False)

    manifest = {
        "strategy": "cabinet-rank descriptive sensitivity on the convergent-validation winner pool",
        "verdict": "DESCRIPTIVE_ONLY",
        "environment": environment_info(),
        "sources": sources,
        "definitions": {
            "pre_specification": (
                "source_rank = min(RANK_PRECEDENCE[r] for spells with ls_number == source_ls); "
                "next_rank likewise source_ls+1; top_rank_source = 1(source_rank<=2) "
                "[PM/DPM/CM per repo RANK_PRECEDENCE]; promotion = 1(next_rank < source_rank) "
                "both defined; ordinal = source_rank 0..7, unknown codes -> 7 (never 99). "
                "RANK_PRECEDENCE copied exact from convergent_validation.py."
            ),
            "RANK_PRECEDENCE": {str(k): int(v) for k, v in RANK_PRECEDENCE.items()},
            "source_ls_by_year": {str(k): int(v) for k, v in YEAR_TO_LS.items()},
            "winner_pool": "identical to convergent_validation.py: validation rows with GE Position==1 on pid+Year (1013 expected)",
            "spell_join": "identical direct ls_pid spells + master_match enrichment (exact name+constituency+year+party match, ambiguous dropped, only pids absent from ls_pid), via imported convergent_validation functions; rank minimum recomputed over ranks_all with unknown->7 (never 99)",
            "top_rank_source_coding": "1 if source_rank<=2 else 0, including 0 for winners without a source-term spell",
            "promotion_coding": "blank/undefined unless both source_rank and next_rank defined; then 1 if next_rank < source_rank else 0; denominator = both-defined subset",
            "ordinal_coding": "source_rank 0..7 among any_minister==1; unknown spell codes -> 7",
            "models": (
                "logit top_rank_source ~ capability + female + year FE (HC1) only if top-rank events >= 30; "
                "female coefficient flagged uninformative if female top-rank events < 10; if female top-rank "
                "events < 10 female-stratified inference is not attempted. "
                "OLS source_rank ~ capability + female + year FE (HC1) among any_minister==1 only if estimable (n>=30, full-rank design)."
            ),
            "not_a_convergent_validity_claim": "rank patterning is descriptive sensitivity only; no capability-validity inference is drawn from rank",
        },
        "enrichment_stats": {k: (int(v) if isinstance(v, (int, np.integer)) else v) for k, v in enrich_stats.items()},
        "n_winners": int(len(winners)),
        "n_winners_female": int(female_mask.sum()),
        "capability_missing_winners": int(winners["capability"].isna().sum()),
        "event_counts": event_counts,
        "female_top_rank_events": int(female_top_events),
        "female_coef_uninformative": female_uninformative,
        "female_stratified_inference_attempted": bool(not female_uninformative),
        "female_stratified_note": (
            "female-stratified inference is not attempted (female top-rank events < 10)"
            if female_uninformative else "female top-rank events >= 10"
        ),
        "logit_top_rank": logit_headline,
        "ols_ordinal": ols_headline,
        "include_in_paper_recommendation": (
            "include only if top-rank events>=30" if top_events >= TOP_EVENTS_MIN
            else "do not include in PAPER (top-rank events < 30; counts/manifest only)"
        ),
        "paper_inclusion_criterion_met": bool(top_events >= TOP_EVENTS_MIN),
    }
    (OUT_DIR / "cabinet_rank_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print("EVENT COUNTS (overall / female)")
    print(json.dumps(event_counts, indent=2))
    print("LOGIT_TOP_RANK", json.dumps(logit_headline, indent=2))
    print("OLS_ORDINAL", json.dumps(ols_headline, indent=2))
    print(f"watershed: winners_n={len(winners)} female_n={int(female_mask.sum())} "
          f"female_top_events={female_top_events} female_uninformative={female_uninformative}")
    print("Saved cabinet_rank outputs.")


if __name__ == "__main__":
    main()
