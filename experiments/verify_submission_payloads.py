#!/usr/bin/env python3
"""Verify submission payload identity, checksums, zip/tar contents.

Writes outputs/submission_payload_verification.md and prints one
PASS/FAIL line per check. Exits 1 if any check fails, else 0.
All hashes, sizes and counts are computed from the files on disk.
"""
import fnmatch
import json
import hashlib
import re
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "submission_payload_verification.md"

CHECKS = []  # (id, description, status, evidence)


def record(cid, desc, ok, evidence):
    status = "PASS" if ok else "FAIL"
    evidence = str(evidence).replace("|", "/").replace("\n", " ")
    CHECKS.append((cid, desc, status, evidence))
    print(f"{status} [{cid}] {desc}: {evidence}")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def file_info(path: Path):
    return sha256(path), path.stat().st_size


def check_identity(cid, desc, a_rel, b_rel):
    a, b = ROOT / a_rel, ROOT / b_rel
    try:
        ha, sa = file_info(a)
        hb, sb = file_info(b)
        record(cid, desc, ha == hb and sa == sb,
               f"{a_rel} sha256={ha} size={sa}; {b_rel} sha256={hb} size={sb}")
    except Exception as e:
        record(cid, desc, False, f"error: {e!r}")


def check_sums(cid_prefix, sums_rel, expected_n=None):
    sums_path = ROOT / sums_rel
    base = sums_path.parent
    try:
        lines = [ln.strip() for ln in sums_path.read_text().splitlines() if ln.strip()]
    except Exception as e:
        record(cid_prefix, f"entries in {sums_rel} verify", False, f"error: {e!r}")
        return
    n = 0
    for ln in lines:
        m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.*)$", ln)
        n += 1
        cid = f"{cid_prefix}.{n}"
        desc = f"{sums_rel} entry {n} verifies"
        if not m:
            record(cid, desc, False, f"unparseable line: {ln!r}")
            continue
        expected, name = m.group(1).lower(), m.group(2).strip()
        target = base / name
        try:
            actual, size = file_info(target)
            record(cid, desc, actual == expected,
                   f"{name} listed={expected} actual={actual} size={size} path={target.relative_to(ROOT)}")
        except Exception as e:
            record(cid, desc, False, f"{name} error: {e!r}")
    if expected_n is not None:
        record(f"{cid_prefix}.count", f"{sums_rel} entry count == {expected_n}",
               n == expected_n, f"computed_entries={n} expected={expected_n}")


def zip_members(path: Path):
    with zipfile.ZipFile(path) as z:
        return z.namelist()


def check_zip_members(cid, desc, rel, expected):
    try:
        members = zip_members(ROOT / rel)
        ok = sorted(members) == sorted(expected) and len(members) == len(expected)
        record(cid, desc, ok,
               f"{rel} members={sorted(members)} expected={sorted(expected)} count={len(members)}")
    except Exception as e:
        record(cid, desc, False, f"error: {e!r}")


def main():
    # (a) byte-identity via sha256 (and size)
    check_identity("a1", "PDF byte-identical: zenodo PDF == arxiv/main.pdf",
                   "zenodo/electoral_capability_working_paper_v0.1.1.pdf", "arxiv/main.pdf")
    check_identity("a2", "LaTeX zip byte-identical: zenodo latex zip == release arxiv zip",
                   "zenodo/electoral_capability_latex_source_v0.1.1.zip",
                   "release/electoral_reservation_arxiv_v0.1.zip")
    check_identity("a3", "Replication tarball byte-identical: zenodo tar.gz == release frozen tar.gz",
                   "zenodo/electoral_reservation_replication_v0.1.1.tar.gz",
                   "release/electoral_reservation_frozen_2026-07-17.tar.gz")

    # (b) SHA256SUMS entries verify against actual files
    check_sums("b-zenodo", "zenodo/SHA256SUMS.txt", expected_n=3)
    check_sums("b-release", "release/v0.1.1_SHA256SUMS.txt", expected_n=3)

    # (c) zip member sets and main.bbl
    arxiv_zip_rel = "release/electoral_reservation_arxiv_v0.1.zip"
    check_zip_members("c1", "arXiv zip members == expected set", arxiv_zip_rel,
                      ["main.tex", "references.bib", "main.bbl",
                       "measurement_model_concepts.png", "arxiv_metadata.txt", "README.md"])
    check_zip_members("c2", "zenodo_submission_v0.1.1.zip members == expected set",
                      "release/zenodo_submission_v0.1.1.zip",
                      ["electoral_capability_working_paper_v0.1.1.pdf",
                       "electoral_capability_latex_source_v0.1.1.zip",
                       "electoral_reservation_replication_v0.1.1.tar.gz",
                       "SHA256SUMS.txt", "zenodo_metadata.json", "README.md"])

    # c3/c4: main.bbl inside arXiv zip
    try:
        with zipfile.ZipFile(ROOT / arxiv_zip_rel) as z:
            bbl_zip = z.read("main.bbl")
            bib_zip = z.read("references.bib")
        bbl_disk = (ROOT / "arxiv/main.bbl").read_bytes()
        identical = bbl_zip == bbl_disk
        record("c3", "main.bbl in arXiv zip byte-identical to arxiv/main.bbl", identical,
               f"zip sha256={hashlib.sha256(bbl_zip).hexdigest()} size={len(bbl_zip)}; "
               f"arxiv/main.bbl sha256={hashlib.sha256(bbl_disk).hexdigest()} size={len(bbl_disk)}")
        # A .bbl has no '@' entries: entries are \bibitem. Count those; also
        # report literal '@' counts in .bbl and in the .bib source for transparency.
        n_bibitem = len(re.findall(rb"\\bibitem", bbl_zip))
        n_at_bbl = bbl_zip.count(b"@")
        n_at_bib = len(re.findall(rb"^@", bib_zip, re.M))
        record("c4", "main.bbl in arXiv zip has 45 bib entries", n_bibitem == 45,
               f"bibitem_count={n_bibitem} expected=45; literal '@' count in main.bbl={n_at_bbl}; "
               f"'@' entries (lines starting '@') in references.bib in zip={n_at_bib}")
    except Exception as e:
        record("c3", "main.bbl in arXiv zip byte-identical to arxiv/main.bbl", False, f"error: {e!r}")
        record("c4", "main.bbl in arXiv zip has 45 bib entries", False, f"error: {e!r}")

    # c5: nested members of the Zenodo submission zip byte-identical to zenodo/ files
    try:
        nested = {}
        with zipfile.ZipFile(ROOT / "release/zenodo_submission_v0.1.1.zip") as z:
            for member in ["electoral_capability_working_paper_v0.1.1.pdf",
                           "electoral_capability_latex_source_v0.1.1.zip",
                           "electoral_reservation_replication_v0.1.1.tar.gz",
                           "SHA256SUMS.txt"]:
                nested[member] = hashlib.sha256(z.read(member)).hexdigest()
        mism = [m for m, h in nested.items()
                if h != file_info(ROOT / "zenodo" / m)[0]]
        record("c5", "zenodo_submission zip nested payloads byte-identical to zenodo/ files",
               not mism, f"nested_sha256={nested}; mismatches={mism if mism else 'none'}")
    except Exception as e:
        record("c5", "zenodo_submission zip nested payloads byte-identical to zenodo/ files", False, f"error: {e!r}")

    # c6: references.bib inside arXiv zip byte-identical to disk source
    try:
        with zipfile.ZipFile(ROOT / arxiv_zip_rel) as z:
            bib_zip_bytes = z.read("references.bib")
        bib_disk_bytes = (ROOT / "arxiv/references.bib").read_bytes()
        record("c6", "references.bib in arXiv zip byte-identical to arxiv/references.bib",
               bib_zip_bytes == bib_disk_bytes,
               f"zip sha256={hashlib.sha256(bib_zip_bytes).hexdigest()} size={len(bib_zip_bytes)}; "
               f"disk sha256={hashlib.sha256(bib_disk_bytes).hexdigest()} size={len(bib_disk_bytes)}")
    except Exception as e:
        record("c6", "references.bib in arXiv zip byte-identical to arxiv/references.bib", False, f"error: {e!r}")

    # (d) replication tarball: member count and no raw-data members
    tar_rel = "zenodo/electoral_reservation_replication_v0.1.1.tar.gz"
    patterns = [
        "TCPD_GE_All_States*.csv.gz",
        "TCPD_GA_*.csv.gz",
        "TCPD_AE_*.csv.gz",
        "data/state-level-election.csv",
        "data/parliament_final.csv",
        "data/centre-level-election.csv",
        "data/myneta_*.csv",
        "*.csv.gz",
        "data/raw/*",
    ]
    try:
        with tarfile.open(ROOT / tar_rel, "r:*") as tf:
            members = tf.getnames()
        manifest = json.loads((ROOT / "release/frozen_snapshot_manifest.json").read_text())
        expected_members = int(manifest["n_members"])
        record("d1", "replication tarball member count == frozen manifest n_members",
               len(members) == expected_members,
               f"{tar_rel} computed_member_count={len(members)} expected={expected_members} "
               f"(release/frozen_snapshot_manifest.json)")
        matches = []
        for name in members:
            base = name.rsplit("/", 1)[-1]
            for pat in patterns:
                if fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(base, pat) or fnmatch.fnmatch(name, "*/" + pat):
                    matches.append(f"{name} (pattern {pat})")
                    break
        derived_csv = sum(1 for m in members
                          if m.startswith("experiments/results/") and m.endswith(".csv"))
        record("d2", "replication tarball has NO raw-data members (derived results CSVs allowed)", not matches,
               f"patterns={patterns}; matches={matches if matches else 'none'}; "
               f"checked_member_count={len(members)}; derived_results_csv_members={derived_csv} (included by design)")
    except Exception as e:
        record("d1", "replication tarball member count == frozen manifest n_members", False, f"error: {e!r}")
        record("d2", "replication tarball has NO raw-data members (derived results CSVs allowed)", False, f"error: {e!r}")

    n_pass = sum(1 for _, _, s, _ in CHECKS if s == "PASS")
    n_fail = len(CHECKS) - n_pass
    overall = "PASS" if n_fail == 0 else "FAIL"

    lines = [
        "# Submission payload verification",
        "",
        "Generated by `experiments/verify_submission_payloads.py` (all hashes, sizes "
        "and counts computed from files on disk at run time).",
        "",
        f"**Overall: {overall} ({n_pass} PASS, {n_fail} FAIL)**",
        "",
        "Raw-data member patterns checked against the replication tarball "
        "(matched against full member path, basename, and `*/pattern`): "
        "`TCPD_GE_All_States*.csv.gz`, `TCPD_GA_*.csv.gz`, `TCPD_AE_*.csv.gz`, "
        "`data/state-level-election.csv`, `data/parliament_final.csv`, "
        "`data/centre-level-election.csv`, `data/myneta_*.csv`, `*.csv.gz`, `data/raw/*`. "
        "Derived results CSVs under `experiments/results/` are included by design "
        "and are not raw-data members.",
        "",
        "Note on check c4: a `.bbl` file contains `\\bibitem` entries, not `@` entries; "
        "the 45-entry count is therefore the `\\bibitem` count in `main.bbl`, with the "
        "literal `@` counts in `main.bbl` and in `references.bib` reported as evidence.",
        "",
        "| Check | Description | Status | Evidence |",
        "|---|---|---|---|",
    ]
    for cid, desc, status, evidence in CHECKS:
        lines.append(f"| {cid} | {desc} | {status} | {evidence} |")
    lines.append("")
    lines.append(f"Summary: {n_pass} PASS, {n_fail} FAIL, {len(CHECKS)} checks total. Exit code {'0' if n_fail == 0 else '1'}.")
    lines.append("")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines))
    print(f"Summary: {n_pass} PASS, {n_fail} FAIL, {len(CHECKS)} checks total. Report: {OUT.relative_to(ROOT)}")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
