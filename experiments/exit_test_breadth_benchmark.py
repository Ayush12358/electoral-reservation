"""Distributional-breadth benchmark for the five-condition exit test (PAPER §3.4, condition 5).

Proposed operationalization adopted for this diagnostic: it is NOT pre-registered
and NOT a legal derivation of the threshold. It specifies, in advance of looking
at the verdict within this script, a within-group breadth statistic and benchmark
so that condition 5 is observable rather than "unobserved, never a pass".

Primary statistic, per election year t:
  - Universe reuses experiments/exit_test_sensitivity.py EXACTLY: TCPD GE panel via
    tcpd_pipeline.load_tcpd_ge(years=YEARS) + add_tcpd_expected_vote_share,
    General seats only (SEAT_TYPE == "General"), years 2004/2009/2014/2019.
  - Winnable == WINNABLE == 1, i.e. EXPECTED_VOTE_SHARE > 35.
  - Cells c = (party, state) = (PARTY_CLEAN, STATE_CLEAN) among cells with >=1
    winnable candidate of either gender; K = number of such occupied cells.
  - p_{g,c} = share of gender g's winnable nominees in cell c (0 if none).
  - H_g = -sum_c p_{g,c} ln p_{g,c} / ln K  (normalized Shannon entropy, shared K).
  - B_t = H_women / H_men.  Pass in year t iff B_t >= 0.8; persistence iff
    >= 3 consecutive cycles pass. 0.8 mirrors the lower bound of the primary
    [0.8, 1.2] parity band.

Robustness (reported, not headlined): the same statistic over ALL nominees in the
same General-seat universe (no WINNABLE filter). Bootstrap 95% CI for the primary
B_t: resample candidates with replacement within gender-year, 999 reps, seed
20261212. Breadth alone never licenses a five-condition pass: the other observable
conditions (experiments/results/exit_test_year_metrics.csv) do not pass.
"""

from __future__ import annotations

import gzip
import hashlib
import json

import numpy as np
import pandas as pd

from tcpd_pipeline import (
    OUTPUT_DIR,
    TCPD_GE_PATH,
    add_tcpd_expected_vote_share,
    load_tcpd_ge,
)

from electoral_pipeline import environment_info


YEARS = (2004, 2009, 2014, 2019)
BREADTH_THRESHOLD = 0.8  # mirrors lower bound of the primary [0.8, 1.2] parity band
PERSISTENCE_CYCLES = 3
N_BOOTSTRAP = 999
SEED = 20261212


def sha256_and_bytes(path) -> tuple[str, int]:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest(), path.stat().st_size


def raw_csv_gz_rows(path) -> int:
    """Data rows (excluding header) in a gzipped CSV source file."""
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return max(sum(1 for _ in fh) - 1, 0)


def normalized_entropy(cell_codes_gender: np.ndarray, K: int) -> float:
    """H = -sum p ln p / ln K over all K cells (shared denominator)."""
    n = len(cell_codes_gender)
    if n == 0 or K <= 1:
        return float("nan")
    counts = np.bincount(cell_codes_gender, minlength=K).astype(float)
    p = counts[counts > 0] / n
    return float(-(p * np.log(p)).sum() / np.log(K))


def breadth(cell_codes_women: np.ndarray, cell_codes_men: np.ndarray, K: int) -> tuple[float, float, float]:
    h_women = normalized_entropy(cell_codes_women, K)
    h_men = normalized_entropy(cell_codes_men, K)
    b = h_women / h_men if h_men and np.isfinite(h_men) and h_men > 0 else float("nan")
    return h_women, h_men, float(b)


def cell_codes(frame: pd.DataFrame) -> tuple[np.ndarray, int]:
    """Integer code per row for its (PARTY_CLEAN, STATE_CLEAN) cell; K = #occupied cells."""
    cells = pd.MultiIndex.from_frame(frame[["PARTY_CLEAN", "STATE_CLEAN"]])
    codes, uniques = pd.factorize(cells)
    return np.asarray(codes), int(len(uniques))


def max_consecutive_true(values: list[bool]) -> int:
    best = current = 0
    for value in values:
        current = current + 1 if value else 0
        best = max(best, current)
    return best


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Loading TCPD Lok Sabha data for breadth benchmark...")
    loaded = load_tcpd_ge(years=YEARS)
    df = add_tcpd_expected_vote_share(loaded)
    # Open seats approximated as General seats, exactly as exit_test_sensitivity.py.
    df = df[df["SEAT_TYPE"] == "General"].copy()

    sha256, nbytes = sha256_and_bytes(TCPD_GE_PATH)
    raw_rows = raw_csv_gz_rows(TCPD_GE_PATH)

    rng = np.random.default_rng(SEED)
    metrics = []
    bootstrap_rows = []
    for year in YEARS:
        sub = df[df["Year"] == year]
        winnable = sub[sub["WINNABLE"] == 1]

        # Primary: winnable nominees only.
        codes_win_all, k_win = cell_codes(winnable)
        is_woman_win = (winnable["FEMALE"] == 1).to_numpy()
        codes_w_win = codes_win_all[is_woman_win]
        codes_m_win = codes_win_all[~is_woman_win]
        h_w, h_m, b = breadth(codes_w_win, codes_m_win, k_win)

        # Robustness: all nominees in the same General-seat universe.
        codes_all_all, k_all = cell_codes(sub)
        is_woman_all = (sub["FEMALE"] == 1).to_numpy()
        codes_w_all = codes_all_all[is_woman_all]
        codes_m_all = codes_all_all[~is_woman_all]
        h_w_all, h_m_all, b_all = breadth(codes_w_all, codes_m_all, k_all)

        metrics.append({
            "year": int(year),
            "n_winnable_women": int(is_woman_win.sum()),
            "n_winnable_men": int((~is_woman_win).sum()),
            "n_winnable": int(len(winnable)),
            "K": int(k_win),
            "H_women": h_w,
            "H_men": h_m,
            "B": b,
            "breadth_pass": bool(np.isfinite(b) and b >= BREADTH_THRESHOLD),
            "n_all_women": int(is_woman_all.sum()),
            "n_all_men": int((~is_woman_all).sum()),
            "n_all": int(len(sub)),
            "K_all": int(k_all),
            "H_women_all": h_w_all,
            "H_men_all": h_m_all,
            "B_all": b_all,
            "breadth_pass_all": bool(np.isfinite(b_all) and b_all >= BREADTH_THRESHOLD),
        })

        # Bootstrap 95% CI for primary B_t: resample candidates with replacement
        # within gender-year; K held at its observed value (the common ln K
        # cancels in B = H_women/H_men regardless).
        b_boot = np.empty(N_BOOTSTRAP, dtype=float)
        for rep in range(N_BOOTSTRAP):
            idx_w = rng.integers(0, len(codes_w_win), size=len(codes_w_win))
            idx_m = rng.integers(0, len(codes_m_win), size=len(codes_m_win))
            _, _, b_boot[rep] = breadth(codes_w_win[idx_w], codes_m_win[idx_m], k_win)
        ci_lo, ci_hi = np.percentile(b_boot, [2.5, 97.5])
        bootstrap_rows.append({
            "year": int(year),
            "B": b,
            "ci95_lo": float(ci_lo),
            "ci95_hi": float(ci_hi),
        })

    metrics_df = pd.DataFrame(metrics)
    metrics_df.to_csv(OUTPUT_DIR / "exit_test_breadth_year_metrics.csv", index=False)
    bootstrap_df = pd.DataFrame(bootstrap_rows)
    bootstrap_df.to_csv(OUTPUT_DIR / "exit_test_breadth_bootstrap.csv", index=False)

    primary_passes = metrics_df["breadth_pass"].tolist()
    max_consecutive = max_consecutive_true(primary_passes)
    years_passing = [int(y) for y in metrics_df.loc[metrics_df["breadth_pass"], "year"]]
    robustness_passes = metrics_df["breadth_pass_all"].tolist()
    robustness_years_passing = [
        int(y) for y in metrics_df.loc[metrics_df["breadth_pass_all"], "year"]
    ]

    manifest = {
        "strategy": "distributional-breadth benchmark for the five-condition exit test (condition 5)",
        "status_note": (
            "Proposed operationalization adopted for this diagnostic; not pre-registered "
            "and not a legal derivation of any threshold."
        ),
        "environment": environment_info(),
        "sources": [{
            "path": str(TCPD_GE_PATH),
            "bytes": int(nbytes),
            "sha256": sha256,
            "rows": int(raw_rows),
            "rows_after_load_tcpd_ge": int(len(loaded)),
            "loader": (
                "experiments/tcpd_pipeline.load_tcpd_ge(years=(2004, 2009, 2014, 2019)) "
                "then add_tcpd_expected_vote_share (WINNABLE = EXPECTED_VOTE_SHARE > 35)"
            ),
        }],
        "definitions": {
            "universe": (
                "TCPD GE panel via experiments/tcpd_pipeline.py, General seats only "
                "(SEAT_TYPE == 'General'), exactly as experiments/exit_test_sensitivity.py; "
                "years 2004/2009/2014/2019; winnable defined as WINNABLE == 1 "
                "(EXPECTED_VOTE_SHARE > 35)."
            ),
            "cell": "(party, state) = (PARTY_CLEAN, STATE_CLEAN)",
            "primary_statistic": (
                "Per election t, among cells with >=1 winnable candidate of either gender: "
                "p_{g,c} = share of gender g's winnable nominees in cell c; "
                "H_g = -sum_c p_{g,c} ln p_{g,c} / ln K with shared K = number of occupied "
                "cells; B_t = H_women / H_men."
            ),
            "pass_rule": f"B_t >= {BREADTH_THRESHOLD} in year t (mirrors the lower bound of the primary [0.8, 1.2] parity band)",
            "persistence_rule": f">= {PERSISTENCE_CYCLES} consecutive cycles with B_t >= {BREADTH_THRESHOLD}",
            "robustness": (
                "Same statistic over ALL nominees (not only winnable) in the same General-seat "
                "universe, with its own occupied-cell count K_all; reported, not headlined."
            ),
            "bootstrap": {
                "method": (
                    "Resample candidates with replacement within gender-year (primary winnable "
                    "sample), recompute H_women, H_men and B_t; K fixed at its observed value "
                    "(the common ln K cancels in the ratio B_t)."
                ),
                "reps": N_BOOTSTRAP,
                "seed": SEED,
                "ci": "percentile 2.5/97.5",
            },
        },
        "years": list(YEARS),
        "headline": {
            "breadth_pass_any_window": bool(max_consecutive >= PERSISTENCE_CYCLES),
            "breadth_passes_persistence_3_cycles": bool(max_consecutive >= PERSISTENCE_CYCLES),
            "breadth_pass_any_single_year": bool(any(primary_passes)),
            "years_passing": years_passing,
            "max_consecutive_passing_years": int(max_consecutive),
            "B_by_year": {str(int(r.year)): float(r.B) for r in metrics_df.itertuples()},
        },
        "robustness_all_nominees": {
            "years_passing": robustness_years_passing,
            "max_consecutive_passing_years": int(max_consecutive_true(robustness_passes)),
            "B_by_year": {str(int(r.year)): float(r.B_all) for r in metrics_df.itertuples()},
        },
        "counts_by_year": [
            {
                "year": int(r.year),
                "n_winnable_women": int(r.n_winnable_women),
                "n_winnable_men": int(r.n_winnable_men),
                "K": int(r.K),
                "n_all_women": int(r.n_all_women),
                "n_all_men": int(r.n_all_men),
                "K_all": int(r.K_all),
            }
            for r in metrics_df.itertuples()
        ],
        "interpretation": (
            "Breadth is one of five conjunctive exit conditions. No five-condition pass is "
            "claimed from this panel alone: the observable representation and winnable-ticket "
            "conditions in exit_test_year_metrics remain far below the proposed [0.8, 1.2] band."
        ),
    }
    with open(OUTPUT_DIR / "exit_test_breadth_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(metrics_df[[
        "year", "n_winnable_women", "n_winnable_men", "K", "H_women", "H_men", "B",
        "breadth_pass", "B_all", "breadth_pass_all",
    ]].to_string(index=False))
    print(bootstrap_df.to_string(index=False))
    print(
        f"Breadth verdict: years passing (B>={BREADTH_THRESHOLD}) = {years_passing}; "
        f"max consecutive = {max_consecutive}; "
        f"breadth_pass_any_window (>= {PERSISTENCE_CYCLES} consecutive) = "
        f"{max_consecutive >= PERSISTENCE_CYCLES}."
    )
    print("Saved exit_test_breadth outputs.")


if __name__ == "__main__":
    main()
