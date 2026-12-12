"""Dependence-robust (clustered) SE robustness for the two headline FEMALE coefficients.

Refits the CORE and EXTENDED full-controls specifications exactly as in the
headline pipelines (identical design matrices), then replaces the HC3
covariance with clustered covariances (use_correction=True):

  CORE     CAPABILITY ~ FEMALE + HAS_CRIMINAL + LOG_ASSETS + EDU_NUM
             + EDU_MISSING + YEAR_2009            (experiments/results/analysis_with_controls.csv, N=7639)
  EXTENDED CAPABILITY ~ FEMALE + INCUMBENT + NATIONAL_PARTY + IS_INDEPENDENT
             + EDU_NUM + IS_PROFESSIONAL + IS_BUSINESS + IS_AGRICULTURE
             + YEAR_2009 + YEAR_2014 + YEAR_2019  (TCPD GE 2004-2019 pooled)

Clusterings per spec: HC3 (baseline), PC x YEAR, PARTY_CLEAN,
PC x YEAR + PARTY_CLEAN (two-way, cov_cluster_2groups), STATE x YEAR.

HC3 replication asserts: coefficient matches the headline to 1e-6 (exact
saved core value; extended vs a direct tcpd_pipeline.fit_ols_female HC3
replicate) and SE to 1e-3 (also matches the rounded headline SEs).
This script changes no headline number; it only re-covariances the same fits.
"""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd
import statsmodels.api as sm

from electoral_pipeline import drop_redundant_columns, environment_info
from tcpd_pipeline import (
    OUTPUT_DIR,
    TCPD_GE_PATH,
    add_tcpd_expected_vote_share,
    fit_ols_female,
    load_tcpd_ge,
)

CORE_CSV = OUTPUT_DIR / "analysis_with_controls.csv"
CORE_REGRESSORS = ["FEMALE", "HAS_CRIMINAL", "LOG_ASSETS", "EDU_NUM", "EDU_MISSING", "YEAR_2009"]
EXTENDED_REGRESSORS = [
    "FEMALE", "INCUMBENT", "NATIONAL_PARTY", "IS_INDEPENDENT", "EDU_NUM",
    "IS_PROFESSIONAL", "IS_BUSINESS", "IS_AGRICULTURE",
    "YEAR_2009", "YEAR_2014", "YEAR_2019",
]
# Headline HC3 targets: (coef, SE, p) as reported (rounded), plus exact core fit
# from experiments/results/regression_table.csv "Full controls" row.
CORE_HEADLINE = (-0.59832, 0.40344, 0.1381)
CORE_HEADLINE_EXACT = (-0.5983156865076957, 0.4034350881653707, 0.13806028466700862)
EXTENDED_HEADLINE = (-0.1731, 0.2324, 0.4564)


def sha256_and_bytes(path) -> tuple[str, int]:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest(), path.stat().st_size


def build_design(df: pd.DataFrame, regressors: list[str], dep_var: str = "CAPABILITY"):
    """Identical preprocessing to tcpd_pipeline.fit_ols_female.

    Drop rows missing dep/regressors, de-duplicate regressor list,
    drop_redundant_columns(keep={"FEMALE"}), add_constant(has_constant="add").
    Returns (retained_frame, X, y) with rows aligned for cluster groups.
    """
    d = df.dropna(subset=[dep_var] + regressors).copy()
    seen: set[str] = set()
    unique_cols: list[str] = []
    for c in regressors:
        if c not in seen:
            seen.add(c)
            unique_cols.append(c)
    X_frame = drop_redundant_columns(d[unique_cols].astype(float), keep={"FEMALE"})
    X = sm.add_constant(X_frame, has_constant="add")
    y = d[dep_var].astype(float)
    return d, X, y


def interaction(series_a: pd.Series, series_b: pd.Series) -> pd.Series:
    return series_a.astype(str) + "|" + series_b.astype(str)


def coded(series: pd.Series) -> np.ndarray:
    return pd.factorize(series, sort=True)[0].astype(int)


def cluster_stats(series: pd.Series) -> dict:
    counts = series.value_counts(dropna=False)
    return {
        "n_clusters": int(len(counts)),
        "singletons": int((counts == 1).sum()),
        "max_cluster_size": int(counts.max()) if len(counts) else 0,
    }


def fit_female(y, X, covariance: str, groups=None):
    """Refit the identical OLS design under the requested covariance."""
    if covariance == "HC3":
        res = sm.OLS(y, X).fit(cov_type="HC3")
    else:
        # 1-group: 1-d codes; two-way: 2-column codes -> cov_cluster_2groups.
        res = sm.OLS(y, X).fit(
            cov_type="cluster",
            cov_kwds={"groups": groups, "use_correction": True},
        )
    ci = res.conf_int().loc["FEMALE"]
    return {
        "coef": float(res.params["FEMALE"]),
        "se": float(res.bse["FEMALE"]),
        "p": float(res.pvalues["FEMALE"]),
        "ci_lo": float(ci.iloc[0]),
        "ci_hi": float(ci.iloc[1]),
        "n": int(res.nobs),
    }


def run_spec(spec: str, df: pd.DataFrame, regressors: list[str],
             cluster_dims: dict[str, list[tuple[str, object]]],
             headline: tuple[float, float, float],
             exact_ref: tuple[float, float, float]) -> tuple[list[dict], dict]:
    """cluster_dims maps covariance label -> [(dimension name, builder), ...].

    Each builder maps the RETAINED frame (after dropna in build_design) to its
    cluster series, so groups always align row-for-row with y/X.
    """
    d, X, y = build_design(df, regressors)
    results: list[dict] = []
    cluster_meta: dict[str, dict] = {}
    hc3_se: float | None = None

    defs: list[tuple[str, str, object]] = [("HC3", "", None)]
    for label, dims in cluster_dims.items():
        defs.append((label, " + ".join(name for name, _ in dims), dims))

    for label, definition, dims in defs:
        if dims is None:
            out = fit_female(y, X, "HC3")
            n_cl, sing = "", ""
        else:
            series_list = [(name, builder(d)) for name, builder in dims]
            for name, s in series_list:
                assert len(s) == len(d) and s.notna().all(), (spec, label, name)
            stats = {name: cluster_stats(s) for name, s in series_list}
            cluster_meta[label] = {
                "definition": definition,
                "dimensions": {name: st for name, st in stats.items()},
            }
            codes_list = [coded(s) for _, s in series_list]
            groups = codes_list[0] if len(codes_list) == 1 else np.column_stack(codes_list)
            out = fit_female(y, X, "cluster", groups=groups)
            n_cl = ";".join(str(stats[name]["n_clusters"]) for name, _ in series_list)
            sing = ";".join(str(stats[name]["singletons"]) for name, _ in series_list)
        if hc3_se is None:
            hc3_se = out["se"]
            # HC3 replication asserts: coef to 1e-6, SE to 1e-3 (exact refs);
            # rounded headline SE also within 1e-3.
            assert abs(out["coef"] - exact_ref[0]) < 1e-6, (spec, out, exact_ref)
            assert abs(out["se"] - exact_ref[1]) < 1e-3, (spec, out, exact_ref)
            assert abs(out["se"] - headline[1]) < 1e-3, (spec, out, headline)
        results.append({
            "spec": spec,
            "covariance": label,
            "cluster_definition": definition or "HC3 (baseline, no clustering)",
            "coef": out["coef"],
            "se": out["se"],
            "p": out["p"],
            "ci_lo": out["ci_lo"],
            "ci_hi": out["ci_hi"],
            "n": out["n"],
            "n_clusters": n_cl,
            "singletons": sing,
            "se_ratio_vs_hc3": out["se"] / hc3_se if hc3_se else np.nan,
        })
    dropped_cols = [c for c in regressors if c not in X.columns]
    assert "FEMALE" in X.columns and len(d) == len(y) == len(X)
    return results, {
        "n": int(len(d)),
        "regressors": regressors,
        "design_columns": list(X.columns),
        "dropped_by_drop_redundant_columns": dropped_cols,
        "clusterings": cluster_meta,
    }


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # ---- CORE ----
    core_sha, core_bytes = sha256_and_bytes(CORE_CSV)
    core_df = pd.read_csv(CORE_CSV, low_memory=False)
    core_clusters = {
        "cluster_PCxYEAR": [
            ("PC_CLEAN|YEAR", lambda d: interaction(d["PC_CLEAN"], d["YEAR"])),
        ],
        "cluster_PARTY_CLEAN": [("PARTY_CLEAN", lambda d: d["PARTY_CLEAN"])],
        "cluster_PCxYEAR+PARTY_CLEAN": [
            ("PC_CLEAN|YEAR", lambda d: interaction(d["PC_CLEAN"], d["YEAR"])),
            ("PARTY_CLEAN", lambda d: d["PARTY_CLEAN"]),
        ],
        "cluster_STATExYEAR": [
            ("STATE|YEAR", lambda d: interaction(d["STATE"], d["YEAR"])),
        ],
    }
    core_rows, core_meta = run_spec(
        "core", core_df, CORE_REGRESSORS, core_clusters, CORE_HEADLINE, CORE_HEADLINE_EXACT
    )

    # ---- EXTENDED ----
    ext_sha, ext_bytes = sha256_and_bytes(TCPD_GE_PATH)
    ge = load_tcpd_ge(years=(2004, 2009, 2014, 2019))
    n_loaded = len(ge)
    ext_df = add_tcpd_expected_vote_share(ge)
    ext_df["YEAR_2009"] = (ext_df["Year"] == 2009).astype(int)
    ext_df["YEAR_2014"] = (ext_df["Year"] == 2014).astype(int)
    ext_df["YEAR_2019"] = (ext_df["Year"] == 2019).astype(int)
    ext_df["EDU_NUM"] = ext_df["EDU_NUM"].fillna(0)
    # Exact HC3 reference via the headline pipeline's own fit function.
    ref_coef, ref_se, ref_p, _, _, _, _ = fit_ols_female(ext_df, EXTENDED_REGRESSORS[1:])
    assert abs(ref_coef - EXTENDED_HEADLINE[0]) < 1e-3 and abs(ref_se - EXTENDED_HEADLINE[1]) < 1e-3
    ext_clusters = {
        "cluster_PCxYEAR": [
            ("PC_CLEAN|Year", lambda d: interaction(d["PC_CLEAN"], d["Year"])),
        ],
        "cluster_PARTY_CLEAN": [("PARTY_CLEAN", lambda d: d["PARTY_CLEAN"])],
        "cluster_PCxYEAR+PARTY_CLEAN": [
            ("PC_CLEAN|Year", lambda d: interaction(d["PC_CLEAN"], d["Year"])),
            ("PARTY_CLEAN", lambda d: d["PARTY_CLEAN"]),
        ],
        "cluster_STATExYEAR": [
            ("STATE_CLEAN|Year", lambda d: interaction(d["STATE_CLEAN"], d["Year"])),
        ],
    }
    ext_rows, ext_meta = run_spec(
        "extended", ext_df, EXTENDED_REGRESSORS, ext_clusters,
        EXTENDED_HEADLINE, (ref_coef, ref_se, ref_p),
    )

    summary = pd.DataFrame(core_rows + ext_rows, columns=[
        "spec", "covariance", "cluster_definition", "coef", "se", "p",
        "ci_lo", "ci_hi", "n", "n_clusters", "singletons", "se_ratio_vs_hc3",
    ])
    summary.to_csv(OUTPUT_DIR / "clustered_se_summary.csv", index=False)

    def verdict(spec_name: str) -> dict:
        sub = summary[summary["spec"] == spec_name]
        cl = sub[sub["covariance"] != "HC3"]
        return {
            "nonsig_all_clustered": bool((cl["p"] > 0.05).all()),
            "nonsig_all_incl_hc3": bool((sub["p"] > 0.05).all()),
            "any_significant_at_0_05_clustered": bool((cl["p"] <= 0.05).any()),
            "min_p_clustered": float(cl["p"].min()),
            "max_se_ratio_vs_hc3": float(cl["se_ratio_vs_hc3"].max()),
            "min_se_ratio_vs_hc3": float(cl["se_ratio_vs_hc3"].min()),
        }

    core_v, ext_v = verdict("core"), verdict("extended")
    manifest = {
        "strategy": "clustered-SE robustness for the two headline FEMALE coefficients (HC3 baseline unchanged)",
        "environment": environment_info(),
        "sources": [
            {
                "path": str(CORE_CSV), "bytes": int(core_bytes), "sha256": core_sha,
                "rows": int(len(core_df)), "role": "core spec dataset (saved analysis_with_controls.csv)",
            },
            {
                "path": str(TCPD_GE_PATH), "bytes": int(ext_bytes), "sha256": ext_sha,
                "rows_after_load_tcpd_ge": int(n_loaded),
                "rows_after_add_tcpd_expected_vote_share": int(len(ext_df)),
                "loader": "experiments/tcpd_pipeline.load_tcpd_ge(years=(2004,2009,2014,2019)) then add_tcpd_expected_vote_share",
                "role": "extended spec dataset (rebuilt via pipeline functions; design identical to headline)",
            },
        ],
        "definitions": {
            "core": {
                "dependent_variable": "CAPABILITY",
                "regressors": CORE_REGRESSORS,
                "n": core_meta["n"],
                "design_columns": core_meta["design_columns"],
                "dropped_by_drop_redundant_columns": core_meta["dropped_by_drop_redundant_columns"],
                "clusters": {
                    "cluster_PCxYEAR": "PC_CLEAN x YEAR",
                    "cluster_PARTY_CLEAN": "PARTY_CLEAN",
                    "cluster_PCxYEAR+PARTY_CLEAN": "two-way PC_CLEAN x YEAR + PARTY_CLEAN (cov_cluster_2groups)",
                    "cluster_STATExYEAR": "STATE x YEAR",
                },
            },
            "extended": {
                "dependent_variable": "CAPABILITY",
                "regressors": EXTENDED_REGRESSORS,
                "n": ext_meta["n"],
                "design_columns": ext_meta["design_columns"],
                "dropped_by_drop_redundant_columns": ext_meta["dropped_by_drop_redundant_columns"],
                "clusters": {
                    "cluster_PCxYEAR": "PC_CLEAN x Year",
                    "cluster_PARTY_CLEAN": "PARTY_CLEAN",
                    "cluster_PCxYEAR+PARTY_CLEAN": "two-way PC_CLEAN x Year + PARTY_CLEAN (cov_cluster_2groups)",
                    "cluster_STATExYEAR": "STATE_CLEAN x Year",
                },
                "note": "Pooled full-controls spec of experiments/extended_loksabha_analysis.py; YEAR_2009/2014/2019 and EDU_NUM fillna(0) applied there, reproduced here.",
            },
            "covariances": {
                "HC3": "baseline replicate (statsmodels cov_type='HC3'); coef asserted <1e-6 and SE <1e-3 vs headline exact refs",
                "clustered": "cov_type='cluster', use_correction=True; groups integer-coded, two-way passed as 2-column array -> cov_cluster_2groups",
                "n_clusters/singletons": "per clustering dimension (semicolon-joined for two-way); HC3 rows blank",
            },
            "headline_hc3_targets": {
                "core": {"coef": CORE_HEADLINE[0], "se": CORE_HEADLINE[1], "p": CORE_HEADLINE[2],
                         "exact_coef": CORE_HEADLINE_EXACT[0], "exact_se": CORE_HEADLINE_EXACT[1]},
                "extended": {"coef": EXTENDED_HEADLINE[0], "se": EXTENDED_HEADLINE[1], "p": EXTENDED_HEADLINE[2],
                             "exact_coef_via_fit_ols_female": ref_coef, "exact_se_via_fit_ols_female": ref_se},
            },
        },
        "cluster_counts": {
            "core": core_meta["clusterings"],
            "extended": ext_meta["clusterings"],
        },
        "verdict": {
            "core_nonsig_all": core_v["nonsig_all_clustered"],
            "extended_nonsig_all": ext_v["nonsig_all_clustered"],
            "core": core_v,
            "extended": ext_v,
            "max_se_ratio_vs_hc3": {
                "core": core_v["max_se_ratio_vs_hc3"],
                "extended": ext_v["max_se_ratio_vs_hc3"],
                "overall": float(max(core_v["max_se_ratio_vs_hc3"], ext_v["max_se_ratio_vs_hc3"])),
            },
            "any_clustering_significant_at_0_05": bool(
                core_v["any_significant_at_0_05_clustered"] or ext_v["any_significant_at_0_05_clustered"]
            ),
        },
    }
    with open(OUTPUT_DIR / "clustered_se_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(summary.to_string(index=False))
    print(
        f"Verdict: core_nonsig_all={core_v['nonsig_all_clustered']} "
        f"(min clustered p={core_v['min_p_clustered']:.4f}, max SE ratio={core_v['max_se_ratio_vs_hc3']:.4f}); "
        f"extended_nonsig_all={ext_v['nonsig_all_clustered']} "
        f"(min clustered p={ext_v['min_p_clustered']:.4f}, max SE ratio={ext_v['max_se_ratio_vs_hc3']:.4f})."
    )
    print("Saved clustered_se outputs.")


if __name__ == "__main__":
    main()
