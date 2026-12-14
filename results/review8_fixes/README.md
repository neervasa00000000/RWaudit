# Review 8 local corrections

This directory is new evidence. Released `results/`, `records/` and `protocol/`
files outside this directory are read-only inputs, verified by
`released_manifest.json`. The only tracked source edits are `rwaudit/fix.py` and
`rwaudit/__main__.py`. No outside-content gate is enabled. No commit or push.

## Inputs

The original surrounding Guard checkout and private study inputs remain local.
Set `RWAUDIT_STUDY_ROOT` to its `experiments/v3/realworld` directory,
`RWAUDIT_PRIVATE_DATA` to that study's `data_raw`, and `RWAUDIT_CENSUS` to the
original Census CSV. `r8_common.py` checks required inputs and stops if missing;
it never substitutes synthetic data for a study result. Original name/hash
assignments, salt and saved exact-redacted PDFs are required for D4 and drawings.

The benchmark step-model code and original per-list span/prior NPZ caches are
read from the existing sibling `Guard/Guard_ieee` checkout. Their hashes are
recorded in `table1_status.json`. No cached per-name widths are exported.

## Commands

Run from the RWaudit root, with `PYTHONDONTWRITEBYTECODE=1`:

```bash
python results/review8_fixes/test_fail_closed.py
python results/review8_fixes/test_d4_planner.py
python results/review8_fixes/rebuild_table1.py
python results/review8_fixes/rebuild_d4.py
python results/review8_fixes/drawing_analysis.py --workers 2
python results/review8_fixes/drawing_visibility.py --limit 1 --workers 1
python tests/reproduce_tables.py --out results/review8_fixes/public_replay
python results/review8_fixes/finish_review8.py
```

The drawing analysis reuses private per-document checkpoints. It performs
repair/inspection only, never candidate attacks. PDFs are retained under
`data_raw/repaired/<doc_hash>/<policy>.pdf`. This entire nested `data_raw` tree
is ignored by Git and by the public privacy export; it must remain private.
It also holds the isolated synthetic fixtures and symlinks used by the existing
regression runner. Those links keep fixture writes away from original inputs.

The visibility command deliberately checks one real document: its pixel counts
are not population rates. It strips SVG text nodes and compares remaining nodes
in RAM; no SVG, page image, recovered string or font is exported. The native
operator classification, which covers the whole primary cohort, is the main
drawing evidence. The unchanged decision phase reconstructs bar masks without
repairing documents again for this visibility diagnostic.

## Result interpretation

`report.md` is the sourced report. New D4 output feasibility and the original
width-observation window are distinct: zero exclusions by the outcome prior
does not imply zero misses by the unchanged width likelihood. Both are reported.
The statistical replay estimator is unchanged, with document-bootstrap settings
and type weights preserved. No new parameter is fitted on held-out data.

`table1_cells_with_C16.csv` adds the verified fixed 16-pixel class. It is 1 em
only at a font size of 16 pixels. All original size/list/font cells are retained;
population-specific headline comparisons are separate files.

The root `SHA256SUMS` is the historical release index and intentionally retains
its old source hashes. Review 8 gets its own checksum index covering the edited
source and new public evidence; it excludes private `data_raw` contents.
