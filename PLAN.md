# Remaining Revision Plan

This file tracks only work that is still open. Completed implementation details
are recorded in `experiments/results/plan_implementation_manifest.json`, and the
current manuscript and reproducibility package are the authoritative baseline.

## Open tasks

| Priority | Remaining revision | Status |
|---|---|---|
| **P0** | Add convergent validation beyond the subsequent-election criterion | Partial: cabinet validation implemented (winner-conditional, preliminary); committee validation implemented but feasibility-limited — exact join matched 47.7% of winners, below the pre-set 50% threshold, so reported as corroborative (`experiments/committee_validation.py`); cabinet-rank leadership summarized descriptively only (48 top-rank events, 5 female; capability unrelated to top-rank office, p = 0.800); committee name-only-join post-hoc sensitivity implemented (match 52.4%, capability OR = 1.016, p = 0.015; not pre-specified, exact-join headline unchanged); leadership/expert outcomes remain open as formal tests |
| **P0** | Complete exit-test calibration and define distributional breadth | Partial: threshold/persistence sensitivity complete (100 combinations); decision-theoretic rationale in PAPER §3.4 (not a legal derivation); within-group breadth now has a proposed operationalization (`experiments/exit_test_breadth_benchmark.py`: male-referenced entropy ratio, point-estimate pass in all cycles, bootstrap CIs include values below threshold) — memo (`outputs/exit_test_legal_derivation_memo.md`) finds no numeric legal derivation exists — procedural analogy plus Article 334/334A calendar sunsets only (107th retains 15-year cessation from 106th commencement) |
| **P1** | Complete the external claim/source aggregation audit | Partial: 40 claim clusters audited (27 original + extension rows 28–40); Row 11 ADR counts recomputed from ADR state-wise table (subset 10.41%; ADR narrative 10.2% misassigned — erratum still owed by ADR); rows 29/30/33/35/37/38 close-out appended 2026-12-12 (30/33/35 Supported; 29 Partial-abstract-verified at the Erikson paywall; 37 Linden year corrected 2001→2004; 38 Bhavnani (2009) disclaimer corrected to his tentative-evidence wording, Spary clause abstract-ceiling partial with PAPER wording already scoped), tracked in `outputs/external_claims_source_audit_2026-07-17.md` |
| **P2** | Adjudicate fuzzy matches if they materially affect conclusions | Open: 440-link queue now materiality-ranked (`experiments/fuzzy_link_prioritization.py`; women-first tiers T1–T3 = 9 links) and consumer ready; evidence dossiers prepared (T1–T4 detailed blocks, all-440 evidence CSV) and author decision packets for the 9 T1–T3 links (`outputs/fuzzy_T1_T3_decision_packets.md`); human decisions remain |
| **P2** | Deposit the frozen package as a separate Zenodo Publication record and obtain a paper DOI (existing DOI `10.5281/zenodo.21591947` is the GitHub software archive, not a paper DOI) | Open: local archive and deposition metadata are ready |

## 1. Convergent validation

The TCPD subsequent-election vote-share and winning analyses provide a criterion
outcome distinct from 2009 renomination, but they are selected among recontesters
and provide little incremental signal. Cabinet appointment (TCPD Indian Council of Ministers, joined on stable candidate identifiers) is now analyzed in `experiments/convergent_validation.py` among source-election winners; Committee appointment is also analyzed (`experiments/committee_validation.py`) but its exact join matched only 47.7% of winners, below the pre-set feasibility threshold, so it is corroborative only. A post-hoc name-only-join sensitivity (`experiments/committee_validation_sensitivity.py`) raises the match to 52.4% with a similar capability association (OR = 1.016, p = 0.015) but does not replace the pre-specified exact-join headline; leadership and expert-assessment outcomes remain open.

For any added outcome:

- pre-specify the expected relationship and why it is a distinct construct;
- report missingness and selection into the validation sample;
- compare baseline and residual-inclusive specifications;
- use robustness checks appropriate to the outcome; and
- separate predictive, incremental, and convergent validity.

If no suitable outcome data can be assembled, retain the current narrowed claims
and state that validation remains preliminary.

## 2. Exit-test calibration and breadth

The threshold/persistence sensitivity artifact already tests 100 parity and
persistence combinations. A proposed decision-theoretic rationale is drafted in PAPER.md §3.4; no defensible legal derivation of the numeric thresholds exists (`outputs/exit_test_legal_derivation_memo.md`), and the within-group breadth benchmark is operationalized only as a proposed diagnostic (next paragraph).

The distributional-breadth condition now has a proposed (not pre-registered) operationalization in `experiments/exit_test_breadth_benchmark.py`; report the exit test only as an empirical diagnostic under stated design choices, do not treat the proposed breadth benchmark as settled, and do not make a normative recommendation about removing institutional correction.

Relevant artifacts:

- `experiments/exit_test_sensitivity.py`
- `experiments/results/exit_test_sensitivity.csv`
- `experiments/results/exit_test_sensitivity_manifest.json`

## 3. External claim/source aggregation

Extend the existing official-source audit to every remaining time-sensitive or
external substantive claim in `PAPER.md`. For each claim, record the source,
date/snapshot, denominator, and whether the statement is official, research-based,
or interpretive. In particular, keep ADR ticket and aggregation claims explicitly
scoped to their published universe, and preserve the legal distinction between the
106th Amendment being in force and its seat-reservation provisions not yet being
operative.

Artifact: `outputs/external_claims_source_audit_2026-07-17.md`.

## 4. Fuzzy-link adjudication

Review `experiments/results/entity_resolution_adjudication_template.csv`, working the materiality-ranked order in `experiments/results/entity_resolution_prioritized_queue.csv` first (tiers T1–T3, women-linked, = 9 links). For each
of the 440 links, enter `accept` or `reject`, an evidence reference, reviewer, UTC
timestamp, and notes. Then run:

```bash
python experiments/apply_entity_resolution_adjudication.py --require-complete
```

Author decision packets for the 9 T1–T3 links (blank decision fields, no recommendations) are in `outputs/fuzzy_T1_T3_decision_packets.md`. The exact-match sample remains the main analysis until decisions are complete.
After review, inspect `fuzzy_match_adjudicated_summary.csv`; change the main sample
only if the adjudicated links materially alter the substantive conclusion.

## 5. DOI deposition

The local archive and metadata are prepared. Before submission, run:

```bash
python scripts/build_release.py
python experiments/verify_release.py
```

Upload `release/electoral_reservation_frozen_2026-07-17.tar.gz` and the associated
metadata to Zenodo, then record the issued DOI in `CITATION.cff`, `README.md`, and
the release documentation. Verify that the DOI resolves to the same frozen archive
checksum.

## Definition of completion

The remaining revision is complete when:

- at least one convergent outcome is analyzed, or the preliminary-validation
  limitation is explicitly retained;
- the exit-test primary values and breadth condition are justified or clearly
  labeled as uncalibrated diagnostics;
- external claims have source, date, and denominator records;
- all fuzzy links have auditable human decisions, or remain explicitly excluded;
- the frozen archive is deposited and has a DOI; and
- `PAPER.md`, saved outputs, and the release manifest remain internally consistent.

Bayesian uncertainty propagation and new exploratory estimators remain optional
unless a reviewer identifies a specific validity concern that requires them.
