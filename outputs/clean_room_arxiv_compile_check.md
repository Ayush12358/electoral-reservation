# Clean-room compile check of the arXiv ZIP

- Date: 2026-12-12 (re-run by parent after the final v0.1.1 rebuild; supersedes
  an earlier same-day check of the previous ZIP build)
- Target ZIP: `release/electoral_reservation_arxiv_v0.1.zip`
- Observed sha256: `5e325c4df560642434112652c91e4e222c0d453a9f9128f2ac6f6822553c268d`
- Observed size: 140438 bytes

## Verdict

**PASS** — the ZIP extracts standalone and compiles with `pdflatex` twice,
producing a 30-page `main.pdf` with no `^!` errors, no undefined
citation/reference warnings, and no `LaTeX Warning` lines in the final
(pass-2) log. No bibtex cycle is applicable: the manuscript uses
`\input{main.bbl}` with a builder-generated bibliography, so the headline
verdict is the pdflatex-x2 result, matching the arXiv pre-submission check
in `outputs/submission_readiness_checklist.md` B4.

## Procedure (exact commands)

Fresh directory under `/tmp`; only the ZIP was extracted there. All build
artifacts stayed in `/tmp`; no repo file was modified by this check.

```bash
rm -rf /tmp/cleanroom_final2 && mkdir -p /tmp/cleanroom_final2
/tmp/regen-venv/bin/python -c "
import zipfile, hashlib, pathlib
zp = pathlib.Path('release/electoral_reservation_arxiv_v0.1.zip')
print('ZIP_SHA', hashlib.sha256(zp.read_bytes()).hexdigest(), zp.stat().st_size)
z = zipfile.ZipFile(zp)
for i in z.infolist(): print('MEMBER', i.filename, i.file_size, i.compress_size)
z.extractall('/tmp/cleanroom_final2')
"
cd /tmp/cleanroom_final2
pdflatex -interaction=nonstopmode -halt-on-error main.tex > /tmp/cr_pass1.log 2>&1  # exit 0
pdflatex -interaction=nonstopmode -halt-on-error main.tex > /tmp/cr_pass2.log 2>&1  # exit 0
grep -c '^!' main.log            # 0
grep -ci undefined main.log      # 0
grep -c 'LaTeX Warning' main.log # 0
```

Retained evidence in `/tmp` (not in repo): `/tmp/cr_pass1.log`,
`/tmp/cr_pass2.log`, `/tmp/cleanroom_final2/main.log`,
`/tmp/cleanroom_final2/main.pdf`.

## ZIP members (6, in archive order)

| Member | Uncompressed bytes | Compressed bytes |
|---|---:|---:|
| `main.tex` | 111315 | 35727 |
| `references.bib` | 9331 | 3779 |
| `main.bbl` | 9450 | 3828 |
| `measurement_model_concepts.png` | 100549 | 94709 |
| `arxiv_metadata.txt` | 2544 | 1316 |
| `README.md` | 686 | 427 |

Extracted listing before compiling (only these 6 files): `README.md`,
`arxiv_metadata.txt`, `main.bbl`, `main.tex`,
`measurement_model_concepts.png`, `references.bib`.

## Compile results

| Pass | Exit code | `Output written on` line |
|---|---:|---|
| 1 | 0 | `Output written on main.pdf (30 pages, 627079 bytes).` |
| 2 | 0 | `Output written on main.pdf (30 pages, 627055 bytes).` |

Final-log (pass-2 `main.log`) greps: `^!` errors 0; case-insensitive
`undefined` 0 (covers citations and references); `LaTeX Warning` lines 0.

## Comparison vs `arxiv/main.pdf`

- `arxiv/main.pdf`: 627055 bytes, sha256
  `0d2c6a328dd92f8aa2233efd1608dc409e612b89eb305b098caedf40711d23e5`, 30 pages
- Clean-room pass-2 `main.pdf`: 627055 bytes, sha256
  `ec8412f4c4e803b4b2441a644ddadb41400e991a05bc4a4f977f9aea9035bf54`, 30 pages
- Page count and byte size identical; sha256 differs only via embedded PDF
  build timestamps/IDs.

## Conclusion

PASS: `release/electoral_reservation_arxiv_v0.1.zip`
(sha256 `5e325c4df560642434112652c91e4e222c0d453a9f9128f2ac6f6822553c268d`,
140438 bytes, 6 members) compiles standalone in a fresh `/tmp` directory
with two `pdflatex -interaction=nonstopmode -halt-on-error main.tex` runs
(both exit 0), yielding a 30-page `main.pdf` with zero `^!` errors, zero
undefined citation/reference warnings, and zero `LaTeX Warning` lines in
the final log.
