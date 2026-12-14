# Regression and replay scope

The study passed **11 historical groups in explicit legacy mode plus 4 new
default/compatibility groups**. Original sources and recorded logs are retained
under `archive/` and `results/review7/`. These are historical results, not a claim
that a fresh checkout can reproduce private document-dependent tests unaided.

The portable adapters change paths/imports only. `test_room.py` retains the four
original test bodies; `test_support.py` supplies the same placement, repair and
comparison functions without importing private salts. The legacy test checks six
saved development documents against their old caps/actions; it needs the original
private `thread0_work/groundtruth.csv` and document files including saved repair
details. It cannot run from hashed records alone. The source corpus is not bundled.

Full execution requires the pinned Census input, 12 Liberation faces, local
Stirling-PDF 3.5.0 on port 8088, the CC0 pdf-redactor Python module under
`$RWAUDIT_PRIVATE_DATA/tools/pdf-redactor/pdf_redactor.py`, and those saved
development fixtures. Missing inputs fail explicitly; no group is skipped.

```bash
python tests/run_regressions.py --out local_results/regressions
python tests/reproduce_tables.py --out local_results/replay
```

The second command requires only the public numeric files and NumPy/SciPy.
It regenerates 11 metric tables, checks 24 primary-cohort identities, coverage,
weights and the two numerical references. Reference checks here average the
published per-cell geometry summaries, not a rerender or private cache rebuild.
No repair or attack is rerun by table replay. Source privacy checks are distinct
from document repair verification.

Full-package privacy check (requires the private assignment inventory):

```bash
python tests/privacy_scan.py --out local_results/privacy.json
```

The two original reviewed statistical-label occurrences are scoped to exact
protocol file and context in `privacy_scopes.json`. The original study privacy
result remains unchanged under `results/review7/`.
