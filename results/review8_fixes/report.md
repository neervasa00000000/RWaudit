# Review 8 — fail-closed publication, drawings, D4 and C16

All changes are local on `review8-fail-closed-d4`; HEAD and local main remain `97cbcff0f9bd1d96acd2245c841534d5a4bc890a`. No commit, push, PR or history rewrite. The released result/record files and protocol snapshots are unchanged. Sources: verification.json; released_manifest.json; git_diff_summary.txt.

## Task 1 — saved-file checks

Confirmed baseline: the only publication gate was one saved bar of planned width (0.02 pt tolerance). Word-order mismatch and broad glyph overlap were only counted; optional name verification ran after replacement. Sources: baseline_fix.py; baseline_main.py.

The writer now validates the temporary saved PDF before replacement: single bar/width, relayout mismatch, any counted text under detected boxes, a reopened-file glyph recount, and optional whole-file inserted-name verification. Validation and I/O failures clean up the temporary PDF; the CLI returns non-zero and writes no new audit sidecar. Existing destinations and existing audits remain unchanged on validation failure. Passing audits preserve the existing counts and include saved_text_under_box and optional verify_checked/verify_failures. Sources: ../../rwaudit/fix.py; ../../rwaudit/__main__.py; fail_closed_tests.json.

**The text-under-box count covers any non-space glyph overlapping any detected box by more than 20% of glyph area. It is not restricted to a synthetic surname or a modified bar. A legitimately visible glyph overlapping a detected box therefore blocks the file under this requested rule.** Sources: ../../rwaudit/fix.py:_text_under; fail_closed_tests.log.

The following counts use the same evaluated page subset as Review 7, across the primary files. The full-file CLI can examine additional pages. Source-position matches confirm unchanged glyph identity/bounds at the same source location. They establish that the gate can concern pre-existing source glyphs; matching alone does not prove visible ink or the legitimacy of each overlap. The synthetic partially visible glyph test demonstrates that limitation directly. Sources: fail_closed_study_counts.csv; drawing_per_document.csv; fail_closed_tests.log.

| Policy | Files | In-memory glyph count | Saved glyph count | Files with overlap | Source-position overlaps | Files blocked by new counters |
|---|---:|---:|---:|---:|---:|---:|
| class_0.5em | 165 | 108 | 108 | 3 | 108 | 4 |
| class_1em | 165 | 108 | 108 | 3 | 108 | 4 |
| class_2em | 165 | 108 | 108 | 3 | 108 | 4 |
| field | 165 | 123 | 123 | 4 | 123 | 4 |

No policy geometry, class widths, refusal decisions or T3 relocation code changed: every original repair helper except fix_pdf has identical AST. The additional checks can block an entire output, rather than relabel individual slots. Sources: verification.json; drawing_per_document.csv.

## Task 2 — drawing changes

Every primary file was repaired under the same original page/policy scope, with the resulting PDFs kept locally under the ignored data_raw/repaired subtree. These are diagnostic artifacts; a file that would fail the new publication counters is not claimed as published by the fail-closed CLI. Source: drawing_status.json.

| Policy | Affected / files | Same-geometry rewrite | Moved/resized | Removed | Added | Other | Operator-verified white additions |
|---|---:|---:|---:|---:|---:|---:|---:|
| class_0.5em | 126 / 165 | 0 | 0 | 1 | 1259 | 0 | 1259 |
| class_1em | 121 / 165 | 0 | 0 | 0 | 1122 | 0 | 1122 |
| class_2em | 112 / 165 | 0 | 0 | 0 | 907 | 0 | 907 |
| field | 1 / 165 | 0 | 0 | 1 | 0 | 0 | 0 |

Sources: drawing_classification.csv; drawing_stage_attribution.csv; drawing_per_document.csv. Counts use the released diagnostic’s symmetric object differences and reproduce its per-file totals exactly. Each added white rectangle is independently verified in native PDF q/re/h/RG/rg/B/Q painting operators; these are not merely get_drawings() formatting changes. The code also has a PDF lexer fallback for non-whitelisted streams. Source: drawing_analysis.py.

Cause of additions: the existing T3 cleanup calls page.add_redact_annot(word.rect(), fill=(1,1,1)) on following words, then _apply calls page.apply_redactions with graphics=1. The redaction engine emits opaque white filled/stroked rectangles at those erased word locations, outside the old/new bar masks. The two reported removals also occur in _apply. No reported differences are attributed to old-bar stream removal, slot-box removal, word redrawing, or garbage=1 saving in this representation. Sources: drawing_stage_attribution.csv; ../../rwaudit/fix.py:_apply and fix_page.

**Native-operator follow-up changes the interpretation of the field result.** Its single removed object is a black stroked line present in the original carrier PDF. Its source l/S painting path is absent after repair, but its entire conservative stroked extent lies inside a planned bar. The existing area-intersection diagnostic mislabels it outside because its centreline bounding box has zero area. This is an in-bar removal, not evidence of an outside-bar field edit. At 0.5 em the removed object is a white filled/stroked rectangle: its re/B path is absent after repair, it is outside the bars, and that exact object is absent from the unmodified carrier PDF. Thus it is a removed pre-repair white patch, not an identified original-carrier graphic. No disappearance is silently called an equivalent rewrite. Sources: removed_drawing_operator_evidence.csv; removed_drawing_status.json.

| Policy | Reported differences | Actual outside removals | Outside white additions | In-bar diagnostic false positives |
|---|---:|---:|---:|---:|
| class_0.5em | 1260 | 1 | 1259 | 0 |
| class_1em | 1122 | 0 | 1122 | 0 |
| class_2em | 907 | 0 | 907 | 0 |
| field | 1 | 0 | 0 | 1 |

Source: drawing_classification_corrected.csv. The raw released-style counts above remain reproduced and are not overwritten by this corrected interpretation. The absence of other differences in that path/style representation is not a full proof about every graphics-state or clipping attribute.

### Visible-content check

A RAM-only diagnostic on one actual study PDF strips SVG text nodes, renders remaining nodes at 144 dpi, and compares the original/repair around the changed painting areas. Old/new planned bars are excluded with a 1 pt antialias/stroke margin. It exports no image, SVG or font. Significant means a difference of at least 4 in an 8-bit RGB channel. This is a one-document diagnostic, not a corpus-wide pixel failure rate. Sources: visibility_pilot.csv; drawing_visibility.py; visibility_synthetic_test.json.

| Policy | Changed non-text pixels | Significant pixels | Significant pixels outside added paint |
|---|---:|---:|---:|
| class_0.5em | 1653 | 1636 | 0 |
| class_1em | 987 | 970 | 0 |
| class_2em | 987 | 970 | 0 |
| field | 0 | 0 | 0 |

The non-text rendering differences are confined to the added painting areas in this diagnostic: there is evidence of visible added paint/occlusion outside the bars. These changes are not described as harmless. SVG conversion is an independent rendering diagnostic, not a replacement for native operator analysis or a pixel-equivalence proof. Source: visibility_pilot.csv.

### Proposed gate — not enabled

First compute genuine outside painted geometry, including the stroke footprint of zero-area line bboxes; clip against the bar union rather than treating zero intersection area as outside. Gate native drawings and images separately from intended T3 text relocation. Reject any unexplained outside added/removed/moved/resized painting, including opaque white erasure fills. Permit a white word-erasure fill only after an explicit rule proves its complete painted extent lies in an approved word-clearance region and cannot mask original non-text content; otherwise refuse the output or require a source-level repair. Permit intended T3 text changes only for the planned old/new word regions and expected word order/positions. An operator-equivalence exception would need a documented rendering/graphics-state rule. These rules require user approval; compare_outside remains diagnostic, and a test verifies an outside diagnostic failure still does not gate publication. Sources: removed_drawing_operator_evidence.csv; fail_closed_tests.log; ../../rwaudit/__main__.py; ../../rwaudit/fix.py.

## Task 3 — rebuilt D4

The new script leaves the sealed score.py and refusal_correction.py unchanged. It uses the actual detected type, box-start room, class_target rounding/cap tolerances, tool-visible following words (excluding words overlapping any detected slot), T3 overflow, and candidate-dependent other-anchor containment. It removes the erroneous extra T3 insertion-fit bound. No-anchor and enclosing-path ambiguity are held as observed candidate-independent nuisances: all candidate widths refuse and the prior is retained. Other-anchor overlap is evaluated with the candidate target and the same half-open point containment as PyMuPDF, for fixed and refused slots. Refused/unmatched slots retain their exact observations in end-to-end rates. Sources: rebuild_d4.py; d4_status.json; d4_planner_tests.json.

### Acceptance and remaining observation-model misses — before rates

| Policy | Fixed slots | True name infeasible under tool-outcome rule | True name excluded by outcome prior |
|---|---:|---:|---:|
| class_0.5em | 362 | 0 | 0 |
| class_1em | 349 | 0 | 0 |
| class_2em | 323 | 0 | 0 |

Source: d4_acceptance.csv. The acceptance count concerns the outcome-feasibility filter, not a guarantee that the unchanged Liberation width likelihood always predicts the observed class.

| Policy | Released D4 final-window exclusions on fixed slots | Plain final-window exclusions | Rebuilt final-window exclusions |
|---|---:|---:|---:|
| class_0.5em | 102 | 22 | 22 |
| class_1em | 91 | 14 | 14 |
| class_2em | 71 | 2 | 2 |

The remaining fixed-slot window misses all have predicted-versus-observed class differences exceeding the 0.25 pt window. They are original width-likelihood/observation mismatches, not exclusions by the rebuilt outcome filter. The scoring retains the original Liberation metric model, initial prior and same-slot baselines for comparison; no oracle adjustment or new font model is fitted to make these misses disappear. Thus zero outcome-feasibility exclusions must not be read as zero final candidate-set exclusions. Sources: d4_candidate_exclusions.csv; d4_window_misses.csv; d4_geometry_diagnostics.csv.

### Natural-mix weighted end-to-end G1 top-10

| Policy | Plain % | Released corrected D4 % | Rebuilt % [95% CI] | Rebuilt lift pp | Higher than plain? |
|---|---:|---:|---:|---:|---|
| class_0.5em | 21.71 | 16.22 | 21.71 [17.77, 25.89] | 15.96 | equal |
| class_1em | 18.60 | 13.61 | 18.85 [14.99, 22.90] | 13.10 | yes |
| class_2em | 19.34 | 14.35 | 19.59 [15.81, 23.76] | 13.84 | yes |

Sources: d4_comparison.csv; d4_end_to_end.csv; d4_per_slot.csv. Each policy retains all 422 primary slots, G1, window ±0.25 pt. Intervals use the unchanged seeded document bootstrap (2,000 resamples, seed 20261213); weights are T1=59/512, T2=58/512, T3=395/512. Baselines are the unchanged same-slot frequency-only results. Independent public-score point and interval replay passed. Sources: verification.json; d4_status.json.

## Task 4 — Table 1 C16

Original r6lib and cached spans/priors for the same four name lists were available. All 360 existing exact/Padme/C8/C32/C64 values in the 72 cells reproduced exactly before C16 was written. The new file is table1_cells_with_C16.csv; the released table1_cells.csv and provisional provenance file remain unchanged. No name lists, widths per name, fonts or source caches are exported. Sources: table1_status.json; table1_reproduction.csv.

| Paper claim | Paper | Recomputed | Difference | Population | Matches rounding |
|---|---:|---:|---:|---|---|
| mean_bits | 1.967 | 1.966837856701 | -0.000162143299 | census_2010; six_fonts; all_sizes | True |
| percent_removed | 62.8 | 62.758473584823 | -0.041526415177 | census_2010; six_fonts; all_sizes | True |
| five_font_mean_bits | 1.865 | 1.865110306776 | +0.000110306776 | census_2010; five_proportional_fonts; 16 | True |
| six_font_mean_bits | 1.872 | 1.872171133952 | +0.000171133952 | census_2010; six_fonts; 16 | True |

Sources: table1_headline_check.csv; table1_population_means.csv; request.txt for the quoted paper figures. All four supplied figures match rounding **for the Census populations shown**, but they describe different size populations: the fixed-C16 headline averages all three sizes; the five/six-font figures use 16-pixel cells only. A fixed 16-pixel class equals 1 em only at font size 16 px. The request does not include the full manuscript table caption, so this does not verify a broader population claim. No paper value was changed.

**The pooled population does not match those Census figures:** over all 72 list/font/size cells C16 is 2.050520350148 bits and removal is 61.813463895873%; across the 24 six-font cells at 16 px C16 is 1.970773589012 bits. Therefore 1.967/62.8 and 1.865/1.872 must not be described as pooled four-list values. Sources: table1_pooled_contrasts.csv; table1_population_means.csv.

## Tests, execution, privacy and limitations

Publication-boundary tests: 12 passed. Planner tests: 4 passed, including 921 scalar/boundary cases. Existing suite: 11 historical groups in legacy compatibility mode plus 4 corrected/default groups passed. All required private development fixtures and local external tools were available on this machine; no existing group was skipped. Sources: fail_closed_tests.json; d4_planner_tests.json; existing_regressions/regressions.json.

The first synthetic fault-injection run incorrectly removed the planner’s anchor before the saved-file reader and failed one test; it was corrected to corrupt only the saved-file check. An initial D4 script had a syntax error before scoring. Boundary tests then tightened point containment and the ambiguity handling; the final scorer was run with that final logic. The first existing-suite attempt was blocked by sandbox localhost access, and passed when approved local Stirling access was used. Failure logs are retained with local path prefixes redacted; no released study result was replaced. Sources: fail_closed_tests_initial.log; d4_syntax_failure.log; existing_regressions_sandbox.log; existing_regressions.log.

This is a local CPU-only engineering/scoring correction on the same study inputs, not a fresh corpus, new name list, new font experiment or confirmatory preregistered study. Spend: AUD 0. Sources: environment.json; request.txt. The private repaired PDFs are ignored local diagnostics. The one-document visibility result is not a corpus-wide pixel claim, and the unchanged width likelihood still has the explicit final-window misses above.

The original root SHA256SUMS still describes the released commit and is intentionally not rewritten: its two edited tool-source entries differ in this working tree. The Review 8 checksum index separately covers the new evidence and edited source versions. Released data/protocol hashes remain unchanged. Sources: released_manifest.json; verification.json; SHA256SUMS.

Privacy and final checksum results are recorded separately in privacy.json and final_validation.json. Private data_raw contents are excluded from those public exports.

## Changed files and git diff summary

Tracked edits: rwaudit/fix.py (temporary-file gates/cleanup) and rwaudit/__main__.py (pre-publication index verification, non-zero failures, success-only audit). New scripts, tests and numeric evidence are under results/review8_fixes/. No other released source/result/record/protocol file was edited. Source: git_diff_summary.txt.

```text
rwaudit/__main__.py |  13 +++---
 rwaudit/fix.py      | 116 +++++++++++++++++++++++++++++++++++-----------------
 2 files changed, 86 insertions(+), 43 deletions(-)
```

