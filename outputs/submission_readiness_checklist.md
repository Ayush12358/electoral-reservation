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
3. **Pre-upload verification (after the parent rebuild of generated
   artifacts).** The arXiv-source builder was re-run for this audit, so the
   LaTeX source ZIP contents changed; the Zenodo copies must be rebuilt and
   re-hashed before upload — do not upload stale copies:
   - Rebuild: `python scripts/build_arxiv_package.py`, then
     `python scripts/build_zenodo_package.py` (the Zenodo LaTeX ZIP is a copy
     of `release/electoral_reservation_arxiv_v0.1.zip`, and the Zenodo PDF is
     a copy of `arxiv/main.pdf`).
   - Verify: `sha256sum -c zenodo/SHA256SUMS.txt`; confirm the replication
     tarball still has 119 members and excludes raw data; confirm no
     compressed TCPD or other third-party raw datasets are in the tarball.
   - Re-record the sizes/hashes below from the rebuilt `zenodo/` files.
4. **Files to upload individually** (values observed 2026-12-12; the PDF and
   TeX-source rows will change on rebuild — the tarball is unaffected by the
   arXiv-builder fix):

   | File (`zenodo/`) | Bytes | SHA-256 |
   |---|---|---|
   | `electoral_capability_working_paper_v0.1.1.pdf` | 622542 | `f1945149c7b5669205d351c0f4d630a342c8cc1216f1999586211a05d325f23cc` |
   | `electoral_capability_latex_source_v0.1.1.zip` | 139250 (pre-rebuild) | `09597b61bfa1d59291dfe566ce3dddf17bde93807acd183ae411fc2b2ea753ea` (pre-rebuild; rebuild copies the current arXiv ZIP: 139235 bytes, `3f0a87117f9f0d604a06d1c2a75aec71deb16f945833ff63375c93644905f54e`) |
   | `electoral_reservation_replication_v0.1.1.tar.gz` | 10476314 | `5a9cb988baca12bdea773580cb216f58356700dec330a8e949626d3a3fd35dbf` (119 members, raw data excluded) |
   | `SHA256SUMS.txt` | 337 (pre-rebuild) | rebuilt by `build_zenodo_package.py` |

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
   (post-fix build observed 2026-12-12: 139235 bytes, SHA-256
   `3f0a87117f9f0d604a06d1c2a75aec71deb16f945833ff63375c93644905f54e`;
   re-verify after the parent rebuild). Six members: `main.tex`,
   `main.bbl` (45 bibliography entries), `references.bib`,
   `measurement_model_concepts.png`, `arxiv_metadata.txt`, `README.md`.
   Do not upload repository datasets as ancillary files. Before submitting,
   compile twice from a clean extraction of the ZIP with PDFLaTeX and inspect
   the generated PDF.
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
