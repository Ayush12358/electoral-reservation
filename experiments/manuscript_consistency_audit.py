"""Audit major manuscript quantitative claims against reproducible result artifacts.

This is deliberately a claim registry rather than a text scraper: every listed
claim identifies its artifact, computation, and the prose fragment expected in
PAPER.md.  Add a registry entry whenever a new headline numerical claim is added.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "experiments" / "results"
PAPER = ROOT / "PAPER.md"
OUTPUT = ROOT / "outputs" / "manuscript_consistency_audit.md"


def read_series(name: str) -> pd.Series:
    return pd.read_csv(RESULTS / name, index_col=0).iloc[:, 0]


def require_close(label: str, observed: float, expected: float, tolerance: float = 0.0006):
    if abs(observed - expected) > tolerance:
        raise AssertionError(f"{label}: observed {observed}, expected {expected}")


def main():
    paper = PAPER.read_text(encoding="utf-8")
    checks: list[tuple[str, str, str, bool]] = []

    core = read_series("summary_with_controls.csv")
    require_close("Core female coefficient", float(core["full_controls_female_coef"]), -0.5983)
    checks.append(("Core full-control female coefficient", "summary_with_controls.csv", "−0.60 pp", "−0.60 pp" in paper))

    renom = read_series("validation_renomination.csv")
    require_close("Renomination CV AUC", float(renom["cv_auc_mean"]), 0.6696)
    checks.append(("Renomination CV AUC", "validation_renomination.csv", "0.670", "CV AUC = 0.670" in paper))

    future = pd.read_csv(RESULTS / "tcpd_future_performance_validation.csv")
    vote = future.loc[future["outcome"] == "next_election_vote_share"].iloc[0]
    win = future.loc[future["outcome"] == "next_election_win"].iloc[0]
    require_close("Future vote-share coefficient", float(vote["capability_coefficient"]), -0.060312)
    require_close("Future-win odds ratio", float(win["capability_odds_ratio"]), 1.001332)
    checks.extend([
        ("Future vote-share criterion coefficient", "tcpd_future_performance_validation.csv", "−0.060 pp", "−0.060 pp" in paper),
        ("Future-win criterion odds ratio", "tcpd_future_performance_validation.csv", "1.001", "odds ratio is 1.001" in paper),
    ])

    fuzzy = pd.read_csv(RESULTS / "fuzzy_match_sensitivity.csv")
    fuzzy_all = fuzzy.loc[fuzzy["scenario"] == "exact_plus_fuzzy_score_ge_0.94"].iloc[0]
    if int(fuzzy_all["n_fuzzy"]) != 440:
        raise AssertionError("Fuzzy sensitivity does not contain the expected 440 candidate links")
    require_close("Accept-all fuzzy coefficient", float(fuzzy_all["female_coef"]), -0.712446)
    checks.append(("Accept-all fuzzy-link sensitivity", "fuzzy_match_sensitivity.csv", "−0.71 pp", "−0.71 pp" in paper))

    exit_sensitivity = pd.read_csv(RESULTS / "exit_test_sensitivity.csv")
    if len(exit_sensitivity) != 100:
        raise AssertionError(f"Expected 100 exit-test configurations, found {len(exit_sensitivity)}")
    if exit_sensitivity["five_condition_exit_pass"].any():
        raise AssertionError("An exit-test configuration unexpectedly passed all five conditions")
    checks.append(("Exit-test sensitivity design", "exit_test_sensitivity.csv", "100 combinations", "100 combinations" in paper))

    extended = read_series("extended_summary.csv")
    if int(extended["n_total"]) != 24095 or int(extended["n_female"]) != 1774:
        raise AssertionError("TCPD Lok Sabha sample totals differ from audited values")
    checks.append(("TCPD Lok Sabha panel size", "extended_summary.csv", "24,095 candidates (1,774 female, 7.4%)", "24,095 candidates (1,774 female, 7.4%)" in paper))

    vidhan = read_series("vidhansabha_summary.csv")
    require_close("Vidhan Sabha pooled female coefficient", float(vidhan["overall_female_coef"]), -0.4922)
    checks.append(("Vidhan Sabha pooled coefficient", "vidhansabha_summary.csv", "−0.49 pp", "−0.49 pp" in paper))

    spec_summary = pd.read_csv(RESULTS / "specification_curve_summary.csv").iloc[0]
    # Shares are counts over n_specs; tolerance must exceed one-spec quantum (1/n).
    require_close("Core spec-curve share p<0.05", float(spec_summary["share_p_lt_0_05"]), 0.0081018518518518, tolerance=3 / 1728)
    core_ci_pct = f"{float(spec_summary['share_ci_includes_zero']) * 100:.1f}%"
    checks.append(("Core spec-curve CI-includes-zero share", "specification_curve_summary.csv", core_ci_pct, f"{core_ci_pct} of confidence intervals include zero" in paper))

    ext_spec_summary = pd.read_csv(RESULTS / "extended_spec_curve_summary.csv").iloc[0]
    require_close("Extended spec-curve share p<0.05", float(ext_spec_summary["share_p_lt_0_05"]), 0.0506756756756756, tolerance=3 / 888)
    ext_ci_pct = f"{float(ext_spec_summary['share_ci_includes_zero']) * 100:.1f}%"
    checks.append(("Extended spec-curve CI-includes-zero share", "extended_spec_curve_summary.csv", ext_ci_pct, f"{ext_ci_pct} of CIs including zero" in paper))

    conv = pd.read_csv(RESULTS / "convergent_validation_summary.csv")
    conv_cap = conv.loc[(conv["outcome"] == "minister_in_source_term") & (conv["model"] == "logit") & (conv["term"] == "CAPABILITY")].iloc[0]
    require_close("Convergent cabinet-appointment OR", float(conv_cap["odds_ratio"]), 1.0221817458170965, tolerance=0.002)
    checks.append(("Convergent cabinet-appointment association", "convergent_validation_summary.csv", "OR = 1.022", "OR = 1.022, HC1 SE (coef) = 0.008, p = 0.005" in paper))

    breadth = pd.read_csv(RESULTS / "exit_test_breadth_year_metrics.csv")
    b2019 = float(breadth.loc[breadth["year"] == 2019, "B"].iloc[0])
    require_close("Exit-test breadth ratio 2019", b2019, 0.8116619251, tolerance=0.002)
    checks.append(("Exit-test breadth ratio 2019 (proposed operationalization)", "exit_test_breadth_year_metrics.csv", "0.812", "0.812 (2019)" in paper))

    committee = pd.read_csv(RESULTS / "committee_validation_summary.csv")
    comm_cap = committee.loc[(committee["outcome"] == "any_member") & (committee["model"] == "logit") & (committee["term"] == "capability")].iloc[0]
    require_close("Committee-appointment capability OR", float(comm_cap["odds_ratio"]), 1.0188556317, tolerance=0.002)
    checks.append(("Committee-appointment convergent association (feasibility-limited)", "committee_validation_summary.csv", "OR = 1.019", "OR = 1.019, 95% CI [1.006, 1.032], p = 0.003" in paper))

    comm_sens = pd.read_csv(RESULTS / "committee_validation_sensitivity_summary.csv")
    comm_sens_cap = comm_sens.loc[(comm_sens["outcome"] == "any_member") & (comm_sens["model"] == "logit") & (comm_sens["term"] == "capability")].iloc[0]
    require_close("Committee name-only sensitivity capability OR", float(comm_sens_cap["odds_ratio"]), 1.0156313976, tolerance=0.002)
    checks.append(("Committee name-only sensitivity association (post-hoc)", "committee_validation_sensitivity_summary.csv", "OR = 1.016", "OR = 1.016, 95% CI [1.003, 1.028], p = 0.015" in paper))

    clustered = pd.read_csv(RESULTS / "clustered_se_summary.csv")
    clus_core = clustered.loc[(clustered["spec"] == "core") & (clustered["covariance"] == "cluster_PCxYEAR")].iloc[0]
    require_close("Core clustered (PCxYEAR) SE", float(clus_core["se"]), 0.4073292791, tolerance=0.002)
    checks.append(("Core clustered-SE robustness (PCxYEAR)", "clustered_se_summary.csv", "SE 0.407", "constituency×year clustering gives SE 0.407" in paper))

    crank = pd.read_csv(RESULTS / "cabinet_rank_summary.csv")
    crank_top = crank.loc[(crank["row_type"] == "event_count") & (crank["outcome"] == "top_rank_source")].iloc[0]
    if int(crank_top["events"]) != 48 or int(crank_top["female_events"]) != 5:
        raise AssertionError("Cabinet top-rank event counts differ from audited values")
    checks.append(("Cabinet top-rank events (descriptive)", "cabinet_rank_summary.csv", "48 (5 women)", "48 (5 women) held top-rank office" in paper))

    failed_text = [label for label, _, _, present in checks if not present]
    if failed_text:
        raise AssertionError("Manuscript text missing audited claim(s): " + ", ".join(failed_text))

    lines = [
        "# Manuscript Consistency Audit",
        "",
        "Generated by `experiments/manuscript_consistency_audit.py`.",
        "",
        "## Scope",
        "",
        "Audits the major quantitative claims introduced or relied on by the current revision. It verifies both the saved-artifact value and the corresponding prose fragment in `PAPER.md`; it is not a substitute for source verification of external news, legal, or literature claims.",
        "",
        "## Verified claims",
        "",
        "| Claim | Artifact | Manuscript value | Status |",
        "|---|---|---|---|",
    ]
    lines.extend(f"| {label} | `{artifact}` | {value} | verified |" for label, artifact, value, _ in checks)
    lines.extend([
        "",
        "## Remaining audit scope",
        "",
        "- External-source claims require source-by-source verification.",
        "- Every newly added headline numerical claim must be added to this registry before submission.",
    ])
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Verified {len(checks)} major quantitative claims. Wrote {OUTPUT}.")


if __name__ == "__main__":
    main()
