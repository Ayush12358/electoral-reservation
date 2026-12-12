# Submission Readiness Checklist — Author Actions

State at writing (2026-12-12): **Working Paper, Version 0.1.1 — December 2026**.
Code-side fixes from the readiness audit are done (see "Code fixes applied"
below); what remains is author-only: accounts, endorsement, and license/access
decisions, then the deposits themselves. Ordered action lists follow.

## GO / NO-GO summary

| Deposit | Verdict after fixes | Blocking items |
|---|---|---|
| Zenodo Publication (working paper) | **Conditional GO** — no code blockers; do not publish until the author decisions in A1–A2 are made (publishing is permanent, and the metadata deliberately defaults to closed access with no license) | Author Zenodo account; `access_right`/license decision; ORCID/affiliation decision |
| arXiv (`stat.AP`) | **Conditional GO** — no code blockers; do not submit until B1–B3 are resolved (account, possible endorsement, license choice in the form) | Author arXiv account; `stat.AP` endorsement if requested; license choice in the form |

## A. Zenodo Publication deposit (ordered)

1. **Account.** Sign in to Zenodo with the author's account (create one if
   needed) and verify the account email/identity.
2. **Author decisions (before creating/publishing the record):**
   - **License and access.** `zenodo/zenodo_metadata.json` currently sets
     `"access_right": "closed"` and contains no `license` field — deliberately,
     so the record cannot silently default to CC BY. Decide the manuscript
     license (after checking intended journal preprint/self-archiving policies)
     and the access right; if the record is to be open, change `access_right`
     accordingly and select/set the license in the form and in
     `zenodo_metadata.json` before publishing.
   - **ORCID / affiliation.** Add ORCID and affiliation for creator
     "Maurya, Ayush" in the form (and `identifiers` in
     `zenodo_metadata.json`) if applicable; do not invent an ORCID.
   - **DOI timing.** Reserve the DOI before publication if the paper DOI
     should appear inside the PDF (that requires rebuilding the PDF with the
     DOI first); otherwise publish, then record the assigned DOI in step 6.
3. **Pre-upload verification (done 2026-12-12; re-run the checks before
   uploading).** The final v0.1.1 rebuild is complete: the Zenodo copies were
   rebuilt from the current arXiv ZIP/PDF and re-hashed, and the sizes/hashes
   below are recorded from those rebuilt files. Do not upload any other copies:
   - Rebuild: `python scripts/build_arxiv_package.py`, then
     `python scripts/build_zenodo_package.py` (the Zenodo LaTeX ZIP is a copy
     of `release/electoral_reservation_arxiv_v0.1.zip`, and the Zenodo PDF is
     a copy of `arxiv/main.pdf`).
   - Verify: `sha256sum -c zenodo/SHA256SUMS.txt`; confirm the replication
     tarball has 134 members and excludes raw data; confirm no
     compressed TCPD or other third-party raw datasets are in the tarball.
   - Sizes/hashes below were recorded 2026-12-12 from the rebuilt `zenodo/`
     files and cross-checked against `zenodo/SHA256SUMS.txt` (PDF, LaTeX ZIP
     and tarball hashes) and `release/v0.1.1_SHA256SUMS.txt` (ZIP and tarball
     hashes).
   - Machine check: `python experiments/verify_submission_payloads.py` —
     19/19 PASS on 2026-12-12 (`outputs/submission_payload_verification.md`):
     Zenodo payloads byte-identical to release counterparts, both
     SHA256SUMS files verify (3 entries each), ZIP member sets and nested
     payloads exact, tarball member count matches the frozen manifest and
     contains no raw-data files (derived results CSVs included by design).
4. **Files to upload individually** (values recorded 2026-12-12 from the final
   v0.1.1 rebuild; Zenodo copies are byte-identical to the release counterparts):

   | File (`zenodo/`) | Bytes | SHA-256 |
   |---|---|---|
   | `electoral_capability_working_paper_v0.1.1.pdf` | 627055 | `0d2c6a328dd92f8aa2233efd1608dc409e612b89eb305b098caedf40711d23e5` |
   | `electoral_capability_latex_source_v0.1.1.zip` | 140438 | `5e325c4df560642434112652c91e4e222c0d453a9f9128f2ac6f6822553c268d` (byte-identical copy of `release/electoral_reservation_arxiv_v0.1.zip`) |
   | `electoral_reservation_replication_v0.1.1.tar.gz` | 10621734 | `250f21fd73517df6d041db0f3c966f0d79cbeec122d07d2a71607293b8a24fd7` (134 members, raw data excluded; byte-identical to `release/electoral_reservation_frozen_2026-07-17.tar.gz`) |
   | `SHA256SUMS.txt` | 337 | `d5e195c9f489b4100447d7018c2a07e96aede568d2d237d91c128f5b25b0aced` (lists the three payload hashes above) |

   `zenodo_metadata.json` and `zenodo/README.md` are form inputs, not deposit
   files.
5. **Create the upload and populate the form from
   `zenodo/zenodo_metadata.json`:** `upload_type: publication`,
   `publication_type: workingpaper`, `publication_date: 2026-12-12` (update if
   the deposit date differs), title, creator "Maurya, Ayush", description,
   `version: 0.1.1`, `language: eng`, keywords, related identifier
   (GitHub repository, `isSupplementedBy`, software), and the notes field
   stating raw/third-party data are excluded and not relicensed. Upload the
   four files from step 4, preview the record, then publish.
6. **Post-deposit DOI propagation (after publication):**
   - Record the new paper DOI (and any concept/all-versions DOI) — it is
     distinct from the GitHub software-archive DOIs
     `10.5281/zenodo.21591947` (v0.1.0) and `10.5281/zenodo.21591946`
     (all versions), which must stay labelled as software-archive DOIs.
   - `README.md`: add the paper DOI to the header links/current-version area
     and correct the "future Publication deposit; no paper DOI" paragraph.
   - `PAPER.md`: correct the front-matter `**DOI:**` field (it currently
     points at the v0.1.0 software-archive DOI) to the new paper DOI; if the
     DOI must appear in the compiled PDF, rebuild/recompile and deposit a new
     Zenodo version rather than editing the published record's files.
   - `CITATION.cff`: add the paper DOI/URL, keeping the software-archive
     DOIs labelled as such.
   - Release notes: add a deposit entry (new DOI, upload date, file hashes)
     to the `v0.1.1` release notes and refresh `v0.1.1_SHA256SUMS.txt` after
     any rebuild; tick the steps in `release/zenodo_submission.md` and record
     the DOI there.
   - In the Zenodo UI, remove the stale reference to an accompanying arXiv
     paper from the existing v0.1.0 software record (`10.5281/zenodo.21591947`).
   - Re-run checksum verification (`sha256sum -c`) against the published
     files' hashes as shown on the record.

## B. arXiv submission (ordered)

1. **Account and endorsement check.** Create or confirm the submitting
   author's arXiv account (affiliation/ORCID on the profile if applicable).
   Check whether a first `stat.AP` submission requires endorsement and, if so,
   request it early — endorsement is the one step with lead time outside the
   author's control.
2. **Category.** Primary category `stat.AP` (already set in
   `arxiv/arxiv_metadata.txt` and the package README). Decide on any
   cross-list separately; none is encoded in the package.
3. **License.** Choose the manuscript license deliberately in the arXiv
   submission form; no selection is encoded in the package (the license
   applies to the manuscript only and does not relicense third-party data).
4. **Files.** Upload `release/electoral_reservation_arxiv_v0.1.zip`
   (final v0.1.1 build, 2026-12-12: 140438 bytes, SHA-256
   `5e325c4df560642434112652c91e4e222c0d453a9f9128f2ac6f6822553c268d`).
   Six members: `main.tex`,
   `main.bbl` (45 bibliography entries), `references.bib`,
   `measurement_model_concepts.png`, `arxiv_metadata.txt`, `README.md`.
   Do not upload repository datasets as ancillary files. Clean-extraction
   compile check done 2026-12-12: fresh extraction of the ZIP, two
   `pdflatex -interaction=nonstopmode -halt-on-error` passes, both exit 0,
   30 pages, no errors and no undefined citations/references in the final log
   (`outputs/clean_room_arxiv_compile_check.md`). Still inspect arXiv's own
   generated proof after submitting (step 6).
5. **Form fields.** Title/author as in `arxiv_metadata.txt`; abstract from
   the same file; comments field: "Working paper. Code, data documentation,
   and reproducibility materials are available at
   https://github.com/Ayush12358/electoral-reservation." (Page-count-neutral
   by design — the builder runs before compilation; the author may add the
   actual page count from the compiled PDF in the form if desired.)
6. **Submit and inspect** arXiv's generated PDF/proof; fix any source errors
   in `PAPER.md`/the builder and resubmit as a new version if needed.
7. **Post-submit propagation.** Record the assigned identifier
   (`arXiv: pending` → the real ID) in `release/arxiv_submission.md`, and add
   the arXiv URL/identifier to `README.md` (replacing "arXiv submission is
   pending / will be added here" text), `PAPER.md`, and `CITATION.cff`.
   Add the arXiv identifier to the Zenodo record/`zenodo_metadata.json`
   related identifiers once both deposits exist.

## Code fixes applied in this pass

- `scripts/build_arxiv_package.py`: version/date is now derived at build time
  (`working_paper_version_line()` parses `**Version:**`/`**Date:**` from
  `PAPER.md` front matter, falling back to the `CITATION.cff`
  version/date-released pair, since `PAPER.md` currently has no Version
  field). The hardcoded "Version 0.1 — July 2026" strings in the generated
  `main.tex` header, `arxiv_metadata.txt`, and package `README.md` are gone;
  the builder was re-run once and produced "Working Paper, Version 0.1.1 —
  December 2026" with 45 bibliography entries.
- The hardcoded "27 pages, 1 figure, and 20 tables" suggested-comments claim
  was removed (page-count-neutral wording); generated page counts cannot be
  known before PDFLaTeX runs.
- `release/zenodo_submission.md`: false completed deposit items replaced with
  an accurate not-yet-deposited checklist (all deposit steps unchecked).
- `release/arxiv_submission.md`: stale "released as v0.1.0" corrected to the
  current `v0.1.1` (December 2026) state.

## Remaining author-only blockers

- Zenodo account sign-in; license/`access_right` decision (metadata currently
  closed, no license set); ORCID/affiliation decision; DOI timing decision.
- arXiv account; possible `stat.AP` endorsement; license choice in the arXiv
  form; cross-list decision.
- Post-deposit propagation edits (DOIs/identifiers into
  README/PAPER/CITATION/release notes) can only be done once each deposit
  assigns its identifier.
