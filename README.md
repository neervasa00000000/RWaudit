# RWaudit

Research code and public numerical evidence for auditing PDF redaction geometry.
The tool detects vector boxes and optional text gaps, measures width leakage
under a Census prior, and can replace tight boxes with wider class or field bars.
It is a research prototype: successful synthetic-slot checks do not certify an
arbitrary production PDF as safely redacted.

## Contents

| Path | Contents |
|---|---|
| `rwaudit/` | Evaluated tool source, byte-identical to the corrected Review 7 tree |
| `insertion/` | Original placement code, portable wrapper and explicit seeds |
| `tests/` | Regression sources, portable adapters and public table replay |
| `protocol/` | Unchanged protocol snapshots, seals, frozen offsets and hashes |
| `records/per_slot.csv` | 422 primary + 58 control slot instances; salted name hashes |
| `results/` | Numeric aggregate and per-slot evidence, test logs and sourced report |
| `results/table1_cells.csv` | Verified 72-cell benchmark export; manuscript Table 1 mapping provisional |

The 226 source PDFs yielded 512 qualifying primary candidates, of which 422
were inserted; the accepted no-fit control has 58 insertions. Natural weights
come from the pre-insertion type mix (59/512, 58/512, 395/512), not the retained
422. Embedded-font rendering succeeded on 114 slots; that subset is a separate
population. Read `results/review7/report.md` for exclusions and qualifications.

## Install and run

Tested on macOS arm64 with Python 3.13.2. Use an isolated environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m rwaudit --help
python tests/reproduce_tables.py --out local_results/replay
```

PDF scanning and repair also require the 2010 Census surname CSV (SHA-256
`6b4933178060b4e5ac8dd9a611ec15472d35eab98fe9027474bc5ccc5b7a8708`)
and Liberation Sans/Serif/Mono Regular/Bold/Italic/BoldItalic fonts:

```bash
export RWAUDIT_PRIVATE_DATA=/absolute/path/to/private-inputs
export RWAUDIT_CENSUS=/absolute/path/to/Names_2010Census.csv
export RWAUDIT_FONTS=/absolute/path/to/liberation-fonts
python -m rwaudit scan private.pdf --names census --out local_results/scan.json
python -m rwaudit fix private.pdf --policy class --C-em 1 --out local_results/fixed.pdf --check-outside
python -m rwaudit fix private.pdf --policy field --field-pt 10000 --out local_results/field.pdf --check-outside
```

Create the output directory first. Default `legacy_room_origin=False` measures
T1/T2 available room from box start. `--legacy-room-origin` reproduces the older
box-end measurement and finite-field behavior. A corrected field fills the
available room; the `--field-pt` argument is required by the historical CLI and
only limits legacy behavior. Refusals leave the original observation available.
`--check-outside` reports changes outside planned bars; it is diagnostic only.
Intended T3 movement is counted, and it is not a pixel/font-equivalence proof.

## Reproduction and test evidence

`results/review7/report.md` is the complete sourced analysis, including the old
versus fixed comparison, refusal leakage, window sensitivity, font mismatch,
restart limitations and post-seal implementation corrections. The public replay
reconstructs 11 statistical tables without source PDFs, recovered strings, fonts
or the salt. See `tests/README.md` for the private dependencies of full regressions.
The reported 15 passing groups comprise 11 historical compatibility groups and
4 corrected/default groups. Recorded study pass logs are not fresh-install results.

Raw `refusal_aware` rows in `main_scores.csv` remain preserved audit evidence.
Canonical D4 is the verified Review 8 **G1-only** rebuild in
`results/review7/refusal_aware_per_slot.csv`, `refusal_aware_end_to_end.csv`,
`refusal_aware_gain.csv` and `refusal_aware_by_outcome.csv`. Outcome-feasibility
flags and the separate original width-window misses are retained in the per-slot
file. Superseded versions are available in Git commit `97cbcff`; no redundant
archive of the old canonical files is included in the current checkout.
Regenerate with `python results/review7/refusal_aware_rebuilt.py --out <new-directory>`;
the compatibility command `refusal_correction.py` forwards to this generator. The optional
`--rescore` runs the archived rebuilt scorer and requires private study inputs.
Superseded canonical G2 records are in Git; no rebuilt G2 result is claimed.
The nested checksum index covers the current canonical files; previous
versions remain in Git without duplicate archive files.
Recovery metrics reproduce the legacy run; 400 secondary bits comparisons differ
in prior normalization. Neither limitation is removed from the evidence. Full
rerender/reattack requires private input mappings and is not implied by public replay.

Protocol seals use UTC dates 12 and 13 December 2026, corresponding to Melbourne
dates 13 and 14 December. Historical documents are unchanged; no OSF registration
or independent timestamp is claimed. This package was assembled after the study.

## Privacy and licensing

No raw source PDFs, page images, extracted source text, original embedded fonts,
name strings, Census row indexes or private salt are distributed. Public IDs are
salted hashes. They support grouping, not reconstruction or proof of anonymity.
The Census prior must be supplied separately. Core code is MIT (see `LICENSE`).
External software/data keep their own licenses: Census US-government data,
Liberation SIL OFL 1.1, pdf-redactor CC0 and Stirling-PDF MIT core. No proprietary
Stirling components are bundled. GovDocs1 documents are not redistributed here.

Verify the entire package with `shasum -a 256 -c SHA256SUMS`. The nested
`results/review7/SHA256SUMS` separately seals the current Review 7 public files.

The exact Table 1 caption/manuscript version was not supplied. The requested
filename contains the verified 72-cell benchmark export; confirm its manuscript
correspondence before citation (`results/table1_provenance.json`).
