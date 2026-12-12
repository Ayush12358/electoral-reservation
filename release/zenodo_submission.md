# Zenodo Submission Checklist

Status: the Publication/working-paper deposit has **not** been made. No paper
DOI has been reserved or assigned yet. The items below are unchecked until the
author completes them.

## Prepared and verified locally (not a deposit)

- Working-paper PDF, LaTeX source ZIP, and replication archive are prepared in
  `zenodo/` (see `outputs/submission_readiness_checklist.md` for the current
  file sizes and SHA-256 hashes, and for the rebuild/re-hash step required
  after the arXiv-package rebuild).
- `publication` / `workingpaper` metadata is prepared in
  `zenodo/zenodo_metadata.json` (version `0.1.1`, publication date
  `2026-12-12`, `access_right: closed`, no manuscript license selected yet).
- SHA-256 checksums are recorded in `zenodo/SHA256SUMS.txt` and
  `release/v0.1.1_SHA256SUMS.txt`. The replication tarball is verified to
  contain 119 members and to exclude raw data directories.
- GitHub software-archive version DOI (not a paper DOI):
  `10.5281/zenodo.21591947`.
- GitHub software-archive all-versions DOI: `10.5281/zenodo.21591946`.

## Deposit steps (all remaining)

- [ ] Sign in to Zenodo (create or confirm the author account) and create a
      new upload.
- [ ] Decide and record the creator identifiers: add ORCID and affiliation
      for the author if applicable.
- [ ] Decide `access_right` (currently `closed` in `zenodo_metadata.json`)
      and choose the manuscript license after checking intended journal
      policies; update `zenodo_metadata.json` before publishing an open
      record. The closed setting is deliberate so the record cannot silently
      default to a license the author did not choose.
- [ ] Reserve or assign the DOI (before publication if the DOI should appear
      inside the PDF; otherwise record the assigned DOI immediately after
      publishing).
- [ ] Upload the files from `zenodo/` individually (working-paper PDF, LaTeX
      source ZIP, replication tarball, `SHA256SUMS.txt`).
- [ ] Preview the public record and uploaded files.
- [ ] Publish the record.
- [ ] Record the assigned paper DOI and add it to the README, paper,
      citation metadata (`CITATION.cff`), and release notes, keeping the
      software-archive DOIs above labelled as software-archive DOIs.

The deposit must not include compressed TCPD or other third-party raw election
datasets unless their redistribution terms have been independently confirmed.
