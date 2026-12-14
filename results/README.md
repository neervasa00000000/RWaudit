# Result provenance

`review7/` is the complete byte-identical accepted corrected-tool export,
including the sourced report, original numeric scores, aggregate tables,
checkpoint evidence, scripts and checksum index. Its scripts document the
historical full-checkout pipeline; use `tests/reproduce_tables.py` for the
supported standalone public replay.

`review5/` contains selected original tool/detection results and benchmark-cell
evidence needed to interpret earlier tables. It is historical/exploratory where
labelled, and must not be silently pooled with the corrected-tool results.
`reference_cells.csv` provides per-cell numerical geometry-reference summaries.
`release/` records packaging provenance and fresh public-package checks.
The full original Review 5 report references additional files in the private
working checkout; it is retained for context, not claimed complete here.

Canonical corrected results: Table 3 `review7/table3_fixed_and_refused.csv`,
Table 4 `review7/table4_end_to_end.csv`, Table 6
`review7/table6_field_rates.csv` and `review7/table6_field_pairs.csv`.
Other aggregate results for figures include `review7/window_curve.csv`,
`review7/embedded_rates.csv`, `review7/refusal_aware_end_to_end.csv`,
`review7/coverage.csv` and `review7/cost.csv`.
Units: rate fractions, fractional lifts (multiply by 100 for percentage points),
PDF-point widths, square-point areas, and bits where explicitly labelled.
Always retain population, mode, channel, attacker and weighting columns.

`table1_cells.csv` is the byte-identical 72-cell benchmark export (4 lists,
6 fonts, 3 sizes). Its numerical provenance is verified; its correspondence to
the unspecified manuscript Table 1 remains PROVISIONAL. See
`table1_provenance.json`. Confirm the table caption before manuscript citation.
