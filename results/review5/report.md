# Review 5 — source audit and exploratory follow-ups

## Corrections and limitations to carry into the paper

- **A1: withdraw the general “padding changes only height” sentence.** The configured auto route uses JPDFium; exact version-tagged native source expands all four match bounds. The saved padding-labelled outputs nevertheless have identical tightest widths **and heights**, so these data do not establish either effective horizontal or vertical padding. This source/output discrepancy is retained, not explained away by the PDFBox fallback formula. Sources: a1_execution_path.csv, a1_engine_source_evidence.csv, a1_padding_deltas.csv, a1_synthetic_padding_probe.csv.

- **A4: development precision is not held-out precision.** Boxes-mode precision is lower on held-out source PDFs; both scores count unmatched native graphics as false positives under the synthetic reference. Sources: a4_detection.csv, a4_unmatched_object_counts.csv.

- **A8: document groups were confused with distinct source PDFs.** The asserted subtraction to obtain the no-slot population is invalid because the control cohort reuses source documents. Sources: a8_consistency.csv, a8_all_insertion_failure_reasons.csv.

- **B1 implementation qualification:** the initial whole-word-box removal changed other lines and is invalid for the requested policy. It is retained as b1_whole_line_* with b1_collateral_qa.csv. The corrected b1_safe_whole_line_* pass refuses unsafe rendering and uses unchanged attacker rules and the same frozen nuisance model; this is an exploratory engineering repair, not held-out model fitting. Sources: b1_rendering_correction_protocol.json, b1_corrected_code_frozen.json, b1_cost_and_safety.csv.

- **C: Git cannot independently timestamp the protocol:** the file is untracked. Local sealed hashes and access logs support chronology but are self-recorded evidence, not independent attestation. Sources: c_prereg_git_history.csv, c_provenance.json.

No paper file was edited. Part B is post-hoc and exploratory. The dated amendment and before/after hashes precede the new measurements (PREREG.md; prereg_amendment_hashes.json). No offset or statistical parameter was fitted on held-out data. All processing was local CPU work; spend is recorded in execution.json.

Metric convention: top-1/top-10/in-window are percentages; lifts are percentage-point differences from the same-slot frequency-only baseline. Intervals are 95% seeded document-cluster bootstrap intervals with 2,000 resamples, including weighted rates. Natural type weights stay fixed at T1 11.52%, T2 11.33%, T3 77.15% from the accepted pre-insertion mix; missing types are flagged and renormalized. Every metric CSV retains top-1, top-10, in-window and both lifts; bits are secondary and are NA where a likelihood score would not match the old information measure. Sources: PREREG.md; results/thread1/selection.json; a6_per_type_all_policies.csv.

## A1 — Stirling path, geometry and calibration

Source: a1_execution_path.csv.

| Setting | What ran / what source says |
|---|---|
| endpoint | POST /api/v1/security/auto-redact |
| installed_application_version | 3.5.0 |
| installed_jpdfium_version | 1.3.2 |
| engine_route | JPDFium first; PDFBox service fallback on native failure; no per-slot engine label saved |
| padding_values | 0 and 3 PDF points |
| explicit_options | useRegex=false; wholeWordSearch=true; redactColor=#000000; convertPDFToImage=false; listOfText=synthetic Census name list |
| controller_options | caseSensitive from request; removeContent=true; normalizeFonts=false; fixToUnicode=false; glyphAware=true; ligatureAware=true; bidiAware=true; graphemeSafe=true; sanitizeStructure=false; redactMetadata=true |
| fallback_text_removal_mode | false |
| manual_0.9_factor | only when isTextRemovalMode=true; not used by this auto fallback |
| native_padding_source | v1.3.2 pinned source expands left/bottom/right/top by padding; saved 0/3 geometries nevertheless coincide |
| observed_effect | no width OR height change in matched saved 0/3 observations |

Exact own-script lines (the table is the quoted source record):
Source: source_quotes.csv.

| File:line | Quoted line |
|---|---|
| scripts/stirling_redact.sh:2 | # Local Stirling-PDF auto-redact. Names file stays under data_raw/. |
| scripts/stirling_redact.sh:13 | -F "wholeWordSearch=true" \ |
| scripts/stirling_redact.sh:15 | -F "customPadding=${padding}" \ |
| scripts/stirling_redact.sh:16 | -F "convertPDFToImage=false" \ |
| scripts/stirling_redact.sh:17 | "http://127.0.0.1:8088/api/v1/security/auto-redact") |
| scripts/rw_28_thread1_run.py:170 | response=requests.post('http://127.0.0.1:8088/api/v1/security/auto-redact',files={'fileInput':('input.pdf',f,'application/pdf')}, |
| scripts/rw_28_thread1_run.py:171 | data={'listOfText':'\n'.join(used),'useRegex':'false','wholeWordSearch':'true','redactColor':'#000000', |
| scripts/rw_28_thread1_run.py:172 | 'customPadding':'3' if tool.endswith('3') else '0','convertPDFToImage':'false'},timeout=180) |

The [tagged controller](https://github.com/Stirling-Tools/Stirling-PDF/blob/v3.5.0/app/core/src/main/java/stirling/software/SPDF/controller/api/security/RedactController.java) forwards custom padding to native options and enables glyph-aware removal. The [exact native version source](https://github.com/Stirling-Tools/JPDFium/blob/f219c3f638ff4d72f9b310ae38da934f81105a47/native/bridge/src/jpdfium_redact_pattern.cpp) subtracts padding from left/bottom and adds it to right/top. The [manual fallback](https://github.com/Stirling-Tools/Stirling-PDF/blob/v3.5.0/app/core/src/main/java/stirling/software/SPDF/controller/api/security/ManualRedactionService.java) has a height-only formula, with width reduction conditional on text-removal mode; the auto fallback passes that mode as false. The available service log confirms native-success messages and no recorded fallback markers, but there is no per-slot engine/received-option echo. Sources: a1_engine_source_evidence.csv, a1_execution_path.csv, a1_engine_log_counts.csv.

Source: a1_all_cohort_geometry_summary.csv; a1_stirling_per_slot_geometry.csv.

| Split/cohort/padding label | Vector n | Ratio median [Q1,Q3] | Offset pt median [Q1,Q3] |
|---|---|---|---|
| thread0/primary/stirling_pad0 | 549 | 0.97516 [0.96284, 0.98317] | -0.76156 [-1.08255, -0.50391] |
| thread0/primary/stirling_pad3 | 549 | 0.97516 [0.96284, 0.98317] | -0.76156 [-1.08255, -0.50391] |
| thread1/primary/stirling_pad0 | 418 | 0.97836 [0.96868, 0.98493] | -0.67748 [-0.99147, -0.48003] |
| thread1/primary/stirling_pad3 | 418 | 0.97836 [0.96868, 0.98493] | -0.67748 [-0.99147, -0.48003] |
| thread1/unfit_t1/stirling_pad0 | 58 | 0.97691 [0.96537, 0.98316] | -0.76807 [-1.08096, -0.60425] |
| thread1/unfit_t1/stirling_pad3 | 58 | 0.97691 [0.96537, 0.98316] | -0.76807 [-1.08096, -0.60425] |

Source: a1_synthetic_padding_probe.csv.

| Fresh synthetic diagnostic padding | Width pt | Height pt |
|---|---|---|
| 0 | 29.327995 | 8.939941 |
| 3 | 29.327995 | 8.939941 |
| 30 | 29.327995 | 8.939941 |

A separate nondefault-color check worked with both form and query argument transport while the padding geometry stayed unchanged. This rules out a blanket claim that every option was ignored, but does not prove which internal step suppressed padding. The discrepancy remains unresolved, not a fitted explanation. The old padding regression asserted equal widths and did not establish a height change. Sources: a1_synthetic_option_transport_probe.csv; tests/test_rwaudit.py:484-505.

Missing, gap and placeholder readings are explicitly tagged in the per-slot geometry file; a non-box reading is not called a box-width ratio. The scatter uses primary vector observations only and overlays no held-out fit: [offset scatter](a1_offset_scatter.svg). Sources: geometry.csv; a1_stirling_per_slot_geometry.csv.

Source: a1_models_frozen.json; a1_model_evaluation.csv.

| T0-only model | Factor | Offset pt | T1 available n | G1 top-10 [CI] | G1 lift [CI] | G2 top-10 [CI] | G2 lift [CI] |
|---|---|---|---|---|---|---|---|
| constant | 1.00000000 | -0.76155853 | 419 | 19.96 [16.27, 23.96] | 14.18 [10.37, 18.40] | 12.97 [10.02, 16.35] | 7.19 [3.97, 10.72] |
| proportional | 0.97546658 | 0.00000000 | 419 | 19.13 [15.07, 23.79] | 13.35 [8.86, 18.52] | 12.14 [9.02, 15.49] | 6.35 [2.98, 10.02] |
| affine | 0.99214436 | -0.58590700 | 419 | 16.92 [13.47, 20.70] | 11.14 [7.25, 15.48] | 13.18 [10.13, 16.60] | 7.40 [4.08, 10.99] |

Both padding-labelled variants are reported in the CSV and agree. New fits use all positive current thread-0 vector observations against the inserted advance width. Historical offsets were −0.665300 pt in results/rw_tool_offset.csv and −0.67228125 pt in results/rw_thread1_offsets_frozen.json, from a seeded development half and an earlier observation-availability set; their numeric difference is not a held-out adjustment. Raw finite-width comparisons are in a1_historical_reader_comparison.csv. Candidates match the tool-predicted published width within the locked observation tolerance; G2 on inline slots keeps its unshifted next-word model. **Paper sentence:** “We used the native auto-redact route; its source applies padding to all sides, but the saved padding-labelled outputs showed no geometric change, so our experiment does not validate effective padding expansion.”

## A2 — cap binding

Source: a2_cap_counts.csv.

| Class | Type | Fixed n | At cap | Strictly cap-bound |
|---|---|---|---|---|
| class_0.5em | T1 | 38 | 1 | 1 |
| class_0.5em | T2 | 35 | 0 | 0 |
| class_0.5em | T3 | 251 | 0 | 0 |
| class_0.5em | all | 324 | 1 | 1 |
| class_1em | T1 | 38 | 2 | 2 |
| class_1em | T2 | 35 | 3 | 3 |
| class_1em | T3 | 238 | 0 | 0 |
| class_1em | all | 311 | 5 | 5 |
| class_2em | T1 | 38 | 4 | 4 |
| class_2em | T2 | 35 | 4 | 4 |
| class_2em | T3 | 212 | 0 | 0 |
| class_2em | all | 285 | 8 | 8 |

Source: a2_cap_metrics.csv.

| Class | Subset | Channel | n | Top-10 [CI] | Lift [CI] |
|---|---|---|---|---|---|
| class_0.5em | cap_equal | g1 | 1 | 100.00 [100.00, 100.00] | 100.00 [100.00, 100.00] |
| class_0.5em | non_cap | g1 | 323 | 17.34 [13.27, 21.66] | 12.07 [8.41, 16.09] |
| class_0.5em | cap_equal | g2 | 1 | 100.00 [100.00, 100.00] | 100.00 [100.00, 100.00] |
| class_0.5em | non_cap | g2 | 323 | 17.34 [13.27, 21.66] | 12.07 [8.41, 16.09] |
| class_1em | cap_equal | g1 | 5 | 40.00 [0.00, 80.00] | 40.00 [0.00, 80.00] |
| class_1em | non_cap | g1 | 306 | 12.42 [8.49, 16.67] | 7.19 [4.05, 10.75] |
| class_1em | cap_equal | g2 | 5 | 40.00 [0.00, 80.00] | 40.00 [0.00, 80.00] |
| class_1em | non_cap | g2 | 306 | 12.42 [8.49, 16.67] | 7.19 [4.05, 10.75] |
| class_2em | cap_equal | g1 | 8 | 50.00 [12.50, 87.50] | 25.00 [0.00, 50.00] |
| class_2em | non_cap | g1 | 277 | 8.66 [5.32, 12.46] | 4.33 [2.09, 7.04] |
| class_2em | cap_equal | g2 | 8 | 50.00 [12.50, 87.50] | 25.00 [0.00, 50.00] |
| class_2em | non_cap | g2 | 277 | 8.66 [5.32, 12.46] | 4.33 [2.09, 7.04] |

Meaning for the paper: cap-hit and non-cap populations have different type mixes; their pooled recovery contrast is descriptive, not an isolated causal effect of capping. Tiny cluster populations can have degenerate bootstrap intervals, which do not establish population certainty. Per-type and weighted results for every locked attacker are retained in a2_cap_metrics.csv.

## A3 — held-out width and area cost

Source: a3_width_area_cost.csv.

| Class | Fixed n | Width ratio mean / median | Extra area pt² mean / median |
|---|---|---|---|
| class_0.5em | 324 | 1.082628 / 1.073778 | 30.9918 / 28.6369 |
| class_1em | 311 | 1.166414 / 1.144495 | 61.4883 / 54.1986 |
| class_2em | 285 | 1.334334 / 1.308901 | 123.4605 / 116.3691 |

The earlier rounded cost figures came from medians of nonempty area-ratio rows in the pre-review development summary, not held-out means or the present fixed-only population. The source code takes a median. Current per-type mean/median width ratios, extra area in square points and fractional extra area are all in the cost CSV. Meaning for the paper: replace ambiguous cost labels with split, outcome population and statistic. Sources: a8_consistency.csv; results/rw_fix_summary.csv; scripts/rw_09_stats.py; a3_width_area_cost.csv.

## A4 — detection and non-target rectangles

Source: a4_detection.csv.

| Split | TP / FP / FN | Precision [CI] | Recall [CI] |
|---|---|---|---|
| thread0 | 546 / 159 / 10 | 77.45 [67.28, 88.18] | 98.20 [96.43, 99.64] |
| thread1 | 416 / 491 / 6 | 45.87 [23.97, 86.39] | 98.58 [96.39, 100.00] |

Source: a4_unmatched_object_counts.csv.

| Split / cohort | Unmatched policy actions | Unique original objects | Widen actions | Relayout actions |
|---|---|---|---|---|
| thread0/primary | 46 | 12 | 41 | 6 |
| thread1/primary | 4 | 1 | 4 | 0 |
| thread1/unfit_t1 | 4 | 1 | 4 | 0 |

Matching is the same greedy one-to-one IoU rule as the development boxes-mode check, on evaluated PyMuPDF pages; the threshold is documented in scripts/rw_20_modes_under.py. All unmatched modified objects are pre-existing filled rectangles by source-vector inspection. **Their semantic status is not manually labelled:** these counts cannot honestly be renamed confirmed non-redaction counts, or assigned invented table-border/shading labels. Geometric examples with dimensions and salted object IDs are in a4_unmatched_object_actions.csv; the primary/control held-out actions reuse the same original object. No content or page images are exported. Meaning for the paper: describe synthetic-reference precision and unmatched-object collateral risk, not validated detection of arbitrary real redactions.

## A5 — justified-line proxy

Source: a5_justified_counts.csv.

| Population / class | Outcome | T3 n | Proxy-justified n | Share % |
|---|---|---|---|---|
| assigned_T3/none | all | 395 | 25 | 6.33 |
| inserted_T3/none | all | 309 | 19 | 6.15 |
| inserted_T3/class_0.5em | fixed | 251 | 14 | 5.58 |
| inserted_T3/class_0.5em | refused | 54 | 3 | 5.56 |
| inserted_T3/class_0.5em | unmatched | 4 | 2 | 50.00 |
| inserted_T3/class_1em | fixed | 238 | 13 | 5.46 |
| inserted_T3/class_1em | refused | 67 | 4 | 5.97 |
| inserted_T3/class_1em | unmatched | 4 | 2 | 50.00 |
| inserted_T3/class_2em | fixed | 212 | 8 | 3.77 |
| inserted_T3/class_2em | refused | 93 | 9 | 9.68 |
| inserted_T3/class_2em | unmatched | 4 | 2 | 50.00 |
| inserted_T3/field | fixed | 0 | 0 | NA |
| inserted_T3/field | refused | 305 | 17 | 5.57 |
| inserted_T3/field | unmatched | 4 | 2 | 50.00 |

Rule, fixed before counting: the original source line ends within the protocol tolerance of the inferred column edge, has a compatible following line in the same text block, and has expanded or varying interword gaps. Exact tolerances and grouping are in PREREG.md, and the per-assigned-context flags are in a5_assigned_contexts.csv. This is a conservative geometric proxy, not a PDF semantic justification label. Meaning for the paper: qualify the inline experiment by measured proxy prevalence and distinguish assigned from insertion-success populations.

## A6 — all policies, common populations and the field comparison

Source: a6_per_type_all_policies.csv.

| Policy | Outcome | Channel | T1 top-10 / lift | T2 top-10 / lift | T3 top-10 / lift |
|---|---|---|---|---|---|
| pymupdf | tool_output | g1 | 39.29 / 35.71 | 31.58 / 26.32 | 40.78 / 34.63 |
| pymupdf | tool_output | g2 | 39.29 / 35.71 | 31.58 / 26.32 | 40.78 / 34.63 |
| stirling_pad0 | tool_output | g1 | 5.45 / 1.82 | 0.00 / -5.45 | 2.27 / -3.88 |
| stirling_pad0 | tool_output | g2 | 5.45 / 1.82 | 0.00 / -5.45 | 11.97 / 5.83 |
| stirling_pad3 | tool_output | g1 | 5.45 / 1.82 | 0.00 / -5.45 | 2.27 / -3.88 |
| stirling_pad3 | tool_output | g2 | 5.45 / 1.82 | 0.00 / -5.45 | 11.97 / 5.83 |
| pdfredactor | tool_output | g1 | 0.00 / -1.96 | 0.00 / -4.17 | 0.00 / -4.86 |
| pdfredactor | tool_output | g2 | 0.00 / -1.96 | 0.00 / -4.17 | 0.00 / -4.86 |
| class_0.5em | fixed | g1 | 21.05 / 15.79 | 5.71 / 2.86 | 18.73 / 13.15 |
| class_0.5em | fixed | g2 | 21.05 / 15.79 | 5.71 / 2.86 | 18.73 / 13.15 |
| class_1em | fixed | g1 | 15.79 / 10.53 | 5.71 / 2.86 | 13.45 / 7.98 |
| class_1em | fixed | g2 | 15.79 / 10.53 | 5.71 / 2.86 | 13.45 / 7.98 |
| class_2em | fixed | g1 | 13.16 / 7.89 | 5.71 / 2.86 | 9.91 / 4.72 |
| class_2em | fixed | g2 | 13.16 / 7.89 | 5.71 / 2.86 | 9.91 / 4.72 |
| field | fixed | g1 | 36.84 / 31.58 | 22.86 / 20.00 | NA |
| field | fixed | g2 | 36.84 / 31.58 | 22.86 / 20.00 | NA |
| class_0.5em_norel | box_only | g1 | 12.50 / 8.93 | 5.26 / 0.00 | 24.92 / 18.77 |
| class_0.5em_norel | box_only | g2 | 12.50 / 8.93 | 5.26 / 0.00 | 31.39 / 25.24 |

This compact panel uses the same bin-aware rule throughout (raw matching for producers without a class policy). The source CSV contains **all locked attackers**, both channels, all per-type/weighted rows, baselines, intervals and separate refused/unmatched/tool-failure populations. The field fixed population has no inline cases, so its weighted fixed result renormalizes only represented types; it is not a full-natural-mix protection rate.

Source: a6_common_t1t2_rates.csv; a6_common_t1t2_differences.csv.

| Common-population comparison | Policy | Channel | n | Top-10 [CI] | Lift [CI] |
|---|---|---|---|---|---|
| class_0.5em | class_0.5em | g1 | 73 | 13.45 [6.51, 21.70] | 9.38 [3.78, 16.81] |
| class_0.5em | class_0.5em | g2 | 73 | 13.45 [6.51, 21.70] | 9.38 [3.78, 16.81] |
| class_0.5em | field | g1 | 73 | 29.91 [19.31, 41.98] | 25.84 [15.49, 37.09] |
| class_0.5em | field | g2 | 73 | 29.91 [19.31, 41.98] | 25.84 [15.49, 37.09] |
| class_1em | class_1em | g1 | 73 | 10.79 [4.84, 18.72] | 6.72 [1.53, 13.23] |
| class_1em | class_1em | g2 | 73 | 10.79 [4.84, 18.72] | 6.72 [1.53, 13.23] |
| class_1em | field | g1 | 73 | 29.91 [19.31, 41.98] | 25.84 [15.49, 37.09] |
| class_1em | field | g2 | 73 | 29.91 [19.31, 41.98] | 25.84 [15.49, 37.09] |
| class_2em | class_2em | g1 | 73 | 9.47 [3.78, 17.23] | 5.40 [1.23, 11.41] |
| class_2em | class_2em | g2 | 73 | 9.47 [3.78, 17.23] | 5.40 [1.23, 11.41] |
| class_2em | field | g1 | 73 | 29.91 [19.31, 41.98] | 25.84 [15.49, 37.09] |
| class_2em | field | g2 | 73 | 29.91 [19.31, 41.98] | 25.84 [15.49, 37.09] |

These are intersections of successfully fixed field and class contexts, not independent success-selected samples; differences use paired document resampling. The implemented field bar publishes remaining slack and therefore is not an ideal constant field. Meaning for the paper: use these like-for-like rows when comparing field and class policies.

Source: a6_field_paired.csv; a6_field_paired_membership.csv.

| Field population | Channel | Pairs | Fit / unrestricted successes | Discordant b / c | Difference pp [CI] | Exact paired p |
|---|---|---|---|---|---|---|
| both_rendered | g1 | 56 | 20 / 22 | 12 / 14 | 3.57 [-14.81, 21.82] | 0.845019 |
| both_fixed | g1 | 36 | 13 / 14 | 8 / 9 | 2.78 [-21.88, 25.71] | 1.000000 |
| both_rendered | g2 | 56 | 20 / 22 | 12 / 14 | 3.57 [-14.81, 21.82] | 0.845019 |
| both_fixed | g2 | 36 | 13 / 14 | 8 / 9 | 2.78 [-21.88, 25.71] | 1.000000 |

Source: a6_field_separate_fixed.csv.

| Separate fixed-only row | Channel | n | Top-1 / top-10 | Top-10 [CI] | In-window | Top-10 lift [CI] |
|---|---|---|---|---|---|---|
| primary | g1 | 38 | 18.42 / 36.84 | 36.84 [20.51, 55.01] | 94.74 | 31.58 [16.67, 48.65] |
| primary | g2 | 38 | 18.42 / 36.84 | 36.84 [20.51, 55.01] | 94.74 | 31.58 [16.67, 48.65] |
| unfit_t1 | g1 | 39 | 15.38 / 35.90 | 35.90 [19.44, 51.28] | 94.87 | 25.64 [11.90, 40.54] |
| unfit_t1 | g2 | 39 | 15.38 / 35.90 | 35.90 [19.44, 51.28] | 94.87 | 25.64 [11.90, 40.54] |

Source: a6_unequal_fixed_difference.csv.

| Unequal fixed comparison | Channel | Fit / unrestricted n | Successes fit / unrestricted | Unrestricted minus fit pp [CI] |
|---|---|---|---|---|
| descriptive only | g1 | 38 / 39 | 14 / 14 | -0.94 [-25.00, 20.46] |
| descriptive only | g2 | 38 / 39 | 14 / 14 | -0.94 [-25.00, 20.46] |

The both-rendered population contains the shared original contexts with a saved field output in each cohort, including refusals; the both-fixed population additionally requires success in both. Exact salted membership is provided. The paired-test p is nominal at the context level; intervals resample documents. The separate fixed-only rows have unequal denominators and cannot be substituted into a paired effect or its test. Meaning for the paper: retain the fit-selected interval and label the population of each contrast explicitly.

## A7 — what the next-word reader actually measures

Source: a7_overlap_counts.csv.

| Policy, inline only | n | Next word present | Overlap | Reader start jumps | G2 falls back |
|---|---|---|---|---|---|
| pymupdf | 309 | 307 | 0 | 0 | 2 |
| stirling_pad0 | 309 | 307 | 0 | 0 | 2 |
| stirling_pad3 | 309 | 307 | 0 | 0 | 2 |
| pdfredactor | 309 | 286 | 31 | 15 | 59 |
| class_0.5em | 309 | 307 | 0 | 0 | 2 |
| class_1em | 309 | 307 | 0 | 0 | 2 |
| class_2em | 309 | 307 | 0 | 0 | 2 |
| field | 309 | 307 | 0 | 0 | 2 |
| class_0.5em_norel | 309 | 307 | 70 | 41 | 15 |

The implementation reads the first remaining **word start**, not an independently recovered first glyph. It excludes words with excessive box overlap, requires the start to lie at/after the bar end within tolerance, sorts left-to-right, and subtracts a modeled space from the chosen start-to-bar-start distance. A covered or truncated first word can therefore be skipped or yield a shifted start. If no word remains, the inherited G2 field falls back to the bar width. The exact overlap and start thresholds and formulas are quoted in source_quotes.csv from rwaudit/observe.py and scripts/rw_29_thread1_score.py.

Source: a7_overlap_metrics.csv.

| Policy | Outcome | Overlap subset | n | G2 top-10 [CI] | G2 lift [CI] |
|---|---|---|---|---|---|
| class_0.5em | fixed | no_overlap | 251 | 18.73 [13.83, 24.11] | 13.15 [8.68, 18.10] |
| class_0.5em_norel | box_only | no_overlap | 239 | 37.24 [30.89, 43.64] | 31.38 [25.19, 37.56] |
| class_0.5em_norel | box_only | overlap | 70 | 11.43 [4.48, 19.18] | 4.29 [-2.82, 12.12] |
| stirling_pad0 | tool_output | no_overlap | 309 | 11.97 [8.39, 15.71] | 5.83 [1.90, 9.87] |
| stirling_pad3 | tool_output | no_overlap | 309 | 11.97 [8.39, 15.71] | 5.83 [1.90, 9.87] |

Zero-size overlap subsets are not estimated. Full G1/G2, per-type and attacker tables are retained in the source CSV. Meaning for the paper: qualify next-glyph language and separate overlap-conditioned measurements from valid next-word distances.

## A8 — consistency items

Source: a8_consistency.csv; a8_all_insertion_failure_reasons.csv; source_quotes.csv.

| Item | Resolution |
|---|---|
| Development font-file top-10 | 34.96% on n=552; historical natural-weighted 31.17%; full unweighted 34.71% |
| Moved-word fonts | Untouched PDF objects retain their fonts; inserted names and moved words use the mapped Liberation face (the original-font-name experiment is a separately labelled exception). |
| Surname cutoff tie | Boundary count 419; 107 ties; first 2 retained in original CSV order, 105 excluded. |
| Saved-file policy checks | 993 primary synthetic + 4 primary unmatched + 156 control synthetic + 4 control unmatched; scopes overlap. |
| PDFs vs processing groups | 226 PDFs; 165 primary + 50 control groups; 166 distinct PDFs have any inserted slot. |
| No-slot PDFs | 52 without a selected context; 8 with all assigned insertions failing; reason counts in a8_all_insertion_failure_reasons.csv. |
| Step model population | 60 proportional list/font/size cells out of 72 total. |
| Measured class-doubling gain | Pooled proportional: 0.557665565883 bits; all census cells: 0.507007603546 bits. |

The two headline font-file percentages describe different populations/weighting and are not interchangeable. The earlier cost values are medians, as explained in A3. The step-size headline rounds the pooled proportional result; the census-only figure is a different population. No supporting pooled class-doubling result for the other value suggested in the review was located. Meaning for the paper: preserve population and statistic labels rather than selecting a preferred rounded number. Source: a8_consistency.csv; benchmark_step_cells.csv.

## B1 — whole observed line, exploratory

This implements the [published whole-line recommendation](https://petsymposium.org/popets/2023/popets-2023-0069.pdf) as the requested observed-line bar, not a constant column-width field. Other lines must remain unchanged; unsafe renderings produce no output. The original invalid removal pass is retained and is not the main result.

Source: b1_cost_and_safety.csv; b1_safe_whole_line_status.csv.

| Type | Assigned / rendered / refused | Words hidden mean / median | Additional words mean / median | Line word share lost |
|---|---|---|---|---|
| T1 | 56 / 42 / 14 | 5.26 / 3.00 | 4.26 / 2.00 | 100.00% |
| T2 | 57 / 28 / 29 | 8.21 / 8.00 | 7.21 / 7.00 | 100.00% |
| T3 | 309 / 248 / 61 | 10.33 / 10.00 | 9.33 / 9.00 | 100.00% |
| all | 422 / 318 / 104 | 9.47 / 10.00 | 8.47 / 9.00 | 100.00% |

Publication QA additionally checks the proposed bar against remaining visible text at 144 dpi, refusing any overlap above a one-level RGB difference. This rejected 80 of the 398 glyph-safe cases; the final 318 outputs and 104 refusals are reported here. The earlier glyph-only set remains in b1_before_visual_whole_line_*; this is cached-score filtering, with no new attacks, parameter fitting or name redraw. This raster check is finite-resolution evidence, not a proof at every resolution. Sources: b1_visual_qa.csv; b1_visual_qa_protocol.json; b1_safe_whole_line_status.csv.

Source: b1_safe_whole_line_summary.csv.

| Attacker | Channel | Rendered n | Top-1 / top-10 | In-window | Top-10 [CI] | Lift [CI] |
|---|---|---|---|---|---|---|
| line_policy_t0_nuisance | g1 | 318 | 0.62 / 2.65 | 12.63 | 2.65 [0.94, 4.70] | -3.10 [-5.87, -0.46] |
| line_policy_t0_nuisance | g2 | 318 | 0.62 / 2.65 | 12.63 | 2.65 [0.94, 4.70] | -3.10 [-5.87, -0.46] |
| line_template_oracle | g1 | 318 | 11.33 / 36.31 | 95.64 | 36.31 [31.30, 41.74] | 30.56 [25.61, 36.09] |
| line_template_oracle | g2 | 318 | 11.33 / 36.31 | 95.64 | 36.31 [31.30, 41.74] | 30.56 [25.61, 36.09] |
| tightest_exact | g1 | 318 | 0.00 / 1.10 | 2.47 | 1.10 [0.00, 2.56] | -4.65 [-7.56, -1.82] |
| tightest_exact | g2 | 318 | 0.00 / 1.10 | 2.47 | 1.10 [0.00, 2.56] | -4.65 [-7.56, -1.82] |
| tool_aware_offset | g1 | 318 | 0.00 / 1.10 | 2.47 | 1.10 [0.00, 2.56] | -4.65 [-7.56, -1.82] |
| tool_aware_offset | g2 | 318 | 0.00 / 1.10 | 2.47 | 1.10 [0.00, 2.56] | -4.65 [-7.56, -1.82] |

The nuisance-aware model learns only normalized neighbour geometry from development contexts; it is one specified attacker, not an optimal language/context adversary. The template oracle additionally knows the now-hidden line-neighbour geometry and is a strong side-information stress model, not an ordinary-observer claim or a proven bound over arbitrary context attackers. A name at a line end can change the observed line end under the rule; this channel is retained in the candidate mapping. After whole-line removal there is no visible same-line next word: displayed G2 is explicitly the inherited width fallback, not independent next-word evidence. Refused contexts have no imputed privacy score. Meaning for the paper: distinguish full-line observed endpoints from a constant-width field and state the utility and collateral constraints.

## B2 — cross-metric attackers and original embedded-font insertion

Source: b2_cross_metric_common_summary.csv.

| Metrics | Policy | Channel | Common n | Top-10 [CI] | Lift [CI] |
|---|---|---|---|---|---|
| actual_system | class_0.5em | g1 | 283 | 19.22 [15.02, 24.00] | 13.60 [9.66, 18.07] |
| actual_system | class_0.5em | g2 | 283 | 19.22 [15.02, 24.00] | 13.60 [9.66, 18.07] |
| actual_system | class_1em | g1 | 272 | 14.23 [9.89, 19.06] | 8.73 [5.09, 13.05] |
| actual_system | class_1em | g2 | 272 | 14.23 [9.89, 19.06] | 8.73 [5.09, 13.05] |
| actual_system | class_2em | g1 | 248 | 10.80 [6.95, 14.96] | 5.56 [2.76, 8.71] |
| actual_system | class_2em | g2 | 248 | 10.80 [6.95, 14.96] | 5.56 [2.76, 8.71] |
| actual_system | pymupdf | g1 | 364 | 41.81 [36.59, 47.21] | 36.26 [31.02, 41.57] |
| actual_system | pymupdf | g2 | 364 | 41.81 [36.59, 47.21] | 36.26 [31.02, 41.57] |
| base14 | class_0.5em | g1 | 283 | 19.25 [14.92, 24.14] | 13.63 [9.76, 18.09] |
| base14 | class_0.5em | g2 | 283 | 19.25 [14.92, 24.14] | 13.63 [9.76, 18.09] |
| base14 | class_1em | g1 | 272 | 14.23 [9.89, 19.06] | 8.73 [5.09, 13.05] |
| base14 | class_1em | g2 | 272 | 14.23 [9.89, 19.06] | 8.73 [5.09, 13.05] |
| base14 | class_2em | g1 | 248 | 10.48 [6.72, 14.55] | 5.24 [2.45, 8.38] |
| base14 | class_2em | g2 | 248 | 10.48 [6.72, 14.55] | 5.24 [2.45, 8.38] |
| base14 | pymupdf | g1 | 364 | 41.81 [36.59, 47.21] | 36.26 [31.02, 41.57] |
| base14 | pymupdf | g2 | 364 | 41.81 [36.59, 47.21] | 36.26 [31.02, 41.57] |
| dejavu | class_0.5em | g1 | 283 | 2.75 [0.98, 5.01] | -2.87 [-6.21, 0.45] |
| dejavu | class_0.5em | g2 | 283 | 2.75 [0.98, 5.01] | -2.87 [-6.21, 0.45] |
| dejavu | class_1em | g1 | 272 | 6.61 [3.69, 10.19] | 1.11 [-2.26, 4.94] |
| dejavu | class_1em | g2 | 272 | 6.61 [3.69, 10.19] | 1.11 [-2.26, 4.94] |
| dejavu | class_2em | g1 | 248 | 7.75 [4.55, 11.52] | 2.52 [-0.60, 6.17] |
| dejavu | class_2em | g2 | 248 | 7.75 [4.55, 11.52] | 2.52 [-0.60, 6.17] |
| dejavu | pymupdf | g1 | 364 | 0.24 [0.00, 0.84] | -5.31 [-7.73, -3.04] |
| dejavu | pymupdf | g2 | 364 | 0.24 [0.00, 0.84] | -5.31 [-7.73, -3.04] |
| matched_liberation | class_0.5em | g1 | 283 | 19.22 [15.02, 24.00] | 13.60 [9.66, 18.07] |
| matched_liberation | class_0.5em | g2 | 283 | 19.22 [15.02, 24.00] | 13.60 [9.66, 18.07] |
| matched_liberation | class_1em | g1 | 272 | 14.23 [9.89, 19.06] | 8.73 [5.09, 13.05] |
| matched_liberation | class_1em | g2 | 272 | 14.23 [9.89, 19.06] | 8.73 [5.09, 13.05] |
| matched_liberation | class_2em | g1 | 248 | 10.80 [6.95, 14.96] | 5.56 [2.76, 8.71] |
| matched_liberation | class_2em | g2 | 248 | 10.80 [6.95, 14.96] | 5.56 [2.76, 8.71] |
| matched_liberation | pymupdf | g1 | 364 | 41.81 [36.59, 47.21] | 36.26 [31.02, 41.57] |
| matched_liberation | pymupdf | g2 | 364 | 41.81 [36.59, 47.21] | 36.26 [31.02, 41.57] |

All compared cases above share the available far-mismatch font population for each policy. The full-population system/Base-14 tables and explicitly missing face cases are in b2_cross_metric_summary.csv; exact face hashes are in b2_metric_font_inventory.csv. No font was selected or fitted using recovery outcomes. Negative lift for a mismatched attacker is not proof that the output carries no information.

Source: b2_embedded_font_feasibility.csv; slots.csv.

| Primary inserted | Embedded font covers assigned name | Original-font renderings | Overflow | Other failures |
|---|---|---|---|---|
| 422 | 115 | 114 | 1 | 0 |

Source: b2_original_font_summary.csv; b2_original_font_status.csv.

| Original-font insertion; Liberation attacker | Outcome | Channel | n | Top-10 [CI] | Lift [CI] |
|---|---|---|---|---|---|
| class_0.5em | fixed | g1 | 81 | 20.39 [10.29, 31.61] | 14.98 [6.57, 25.56] |
| class_0.5em | fixed | g2 | 81 | 20.39 [10.29, 31.61] | 14.98 [6.57, 25.56] |
| class_0.5em | refused | g1 | 29 | 41.03 [21.89, 59.98] | 35.36 [16.01, 54.57] |
| class_0.5em | refused | g2 | 29 | 41.03 [21.89, 59.98] | 35.36 [16.01, 54.57] |
| class_0.5em | unmatched | g1 | 4 | 50.10 [50.10, 50.10] | 11.52 [11.52, 11.52] |
| class_0.5em | unmatched | g2 | 4 | 50.10 [50.10, 50.10] | 11.52 [11.52, 11.52] |
| class_1em | fixed | g1 | 77 | 14.56 [5.14, 25.25] | 8.73 [1.43, 18.62] |
| class_1em | fixed | g2 | 77 | 14.56 [5.14, 25.25] | 8.73 [1.43, 18.62] |
| class_1em | refused | g1 | 33 | 42.09 [25.38, 58.30] | 36.42 [20.08, 52.69] |
| class_1em | refused | g2 | 33 | 42.09 [25.38, 58.30] | 36.42 [20.08, 52.69] |
| class_1em | unmatched | g1 | 4 | 50.10 [50.10, 50.10] | 11.52 [11.52, 11.52] |
| class_1em | unmatched | g2 | 4 | 50.10 [50.10, 50.10] | 11.52 [11.52, 11.52] |
| class_2em | fixed | g1 | 74 | 12.34 [3.76, 21.83] | 6.17 [0.00, 13.72] |
| class_2em | fixed | g2 | 74 | 12.34 [3.76, 21.83] | 6.17 [0.00, 13.72] |
| class_2em | refused | g1 | 36 | 44.15 [27.33, 59.94] | 38.49 [22.96, 53.74] |
| class_2em | refused | g2 | 36 | 44.15 [27.33, 59.94] | 38.49 [22.96, 53.74] |
| class_2em | unmatched | g1 | 4 | 50.10 [50.10, 50.10] | 11.52 [11.52, 11.52] |
| class_2em | unmatched | g2 | 4 | 50.10 [50.10, 50.10] | 11.52 [11.52, 11.52] |
| pymupdf | tool_output | g1 | 114 | 40.76 [31.77, 50.40] | 35.22 [26.73, 44.74] |
| pymupdf | tool_output | g2 | 114 | 40.76 [31.77, 50.40] | 35.22 [26.73, 44.74] |

Coverage means the assigned synthetic name, not every dictionary glyph. The same assigned names are used, with overflow reported and no redraw; following words retain the original mapped-font insertion pipeline. Derivatives exist only in memory. Meaning for the paper: Arial/Times-like metric agreement and a far-mismatch failure mode must be distinguished from experiments inserting in original embedded fonts.

## B3 — re-justified inline contexts, exploratory

Source: b3_common_context_summary.csv.

| Policy, same eligible contexts | Attack source | Channel | n | Top-10 [CI] | Lift [CI] |
|---|---|---|---|---|---|
| class_0.5em | justified_template_box | g1 | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| class_0.5em | justified_template_next | g2 | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| class_0.5em | visible_gap_template | gap | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| class_1em | justified_template_box | g1 | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| class_1em | justified_template_next | g2 | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| class_1em | visible_gap_template | gap | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| class_2em | justified_template_box | g1 | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| class_2em | justified_template_next | g2 | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| class_2em | visible_gap_template | gap | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| pymupdf | justified_template_box | g1 | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| pymupdf | justified_template_next | g2 | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |
| pymupdf | visible_gap_template | gap | 19 | 31.58 [13.33, 47.62] | 21.05 [5.00, 38.89] |

The line endpoints are held fixed and free space is redistributed among interword gaps after inserting the assigned name. The visible-gap and justification-aware next-word attacks use known non-name advance totals as explicitly labelled matched-template stress information. They are not realistic hidden-word reconstruction claims. Inherited raw/offset/class attackers, fixed/refused/unmatched populations and both primary channels remain in b3_justified_summary.csv.

Source: b3_refuse_justified_alternative.csv.

| Class | Accepted-input refusals | Re-justified pipeline refusals | Refuse every proxy-justified line | Increase vs accepted pp | Increase vs re-justified pp |
|---|---|---|---|---|---|
| class_0.5em | 92 | 99 | 108 | 3.79 | 2.13 |
| class_1em | 105 | 114 | 120 | 3.55 | 1.42 |
| class_2em | 131 | 135 | 141 | 2.37 | 1.42 |

The refusal alternative is a slot-level hypothetical guard using the fixed geometric proxy; it does not establish that a deployed auditor can perfectly recognize justification. Meaning for the paper: visible spacing can remain a side channel, while a refusal guard trades coverage for protection; the small exploratory set cannot establish general effect sizes.

## C — clean export, salted records and chronology

Source: c_prereg_git_history.csv; c_provenance.json; prereg_amendment_hashes.json.

| Record | Value |
|---|---|
| Git-tracked protocol | False |
| Protocol Git-history rows | 0 |
| Before exploratory amendment SHA-256 | ba661964ac502e1566a9b1480046026fd203afc38fcef62f409c41f9310809a6 |
| After exploratory amendment SHA-256 | f852cf3d877c1e4d0b7f6c6271ba4f2e777f5b5ec69b53af613ba4651464c02f |
| Amendment recorded UTC | 2026-12-13T04:05:40.899221+00:00 |
| Original local seal UTC | 2026-12-12T14:53:42.787955+00:00 |
| First archive-open event UTC | 2026-12-12T15:22:03.217439+00:00 |

The Git-history table is empty, not fabricated. Local events record the old sealed protocol before archive access, but this is not independent Git or trusted timestamp proof. The exploratory amendment follows held-out acceptance and cannot turn Part B into confirmatory evidence. The exact public file manifest is public_files.csv; no raw PDFs, source text, embedded fonts, dictionary plaintext, salts, credentials, document members or unsalted document/name identifiers are included. per_slot_results.csv contains salted synthetic-name/document/slot identifiers and numeric outcomes, including a label on the invalid first rendering run. The private salt stays outside the export.

Public metric-table replay from the sanitized evidence: `python3 reproduce_tables.py --output-dir <scratch-directory>`. It runs no attacks and needs no salt or documents. Source-dependent extraction/experiments require the private local inputs and original environment; the entry points are review5_extract.py, review5_analysis.py, review5_sources.py, review5_explore.py, review5_safe_line.py, review5_bar_qa.py, review5_postprocess.py and review5_report.py. Run review5_bar_qa.py after review5_safe_line.py before publication; it filters cached outcomes after visual occlusion checks. Reusing existing per-context caches does not recalibrate. See public_files.csv for exact code/test/data paths and exclusions.

The pre-amendment protocol is exactly reconstructible as the prefix before the dated exploratory heading, with its recorded hash; the old accepted-run guard intentionally rejects the amended protocol. Rebuild historical derivatives only in a separate reconstruction with that historical snapshot, not by bypassing the guard in this checkout. Source-audit/history records are immutable replay inputs; the public table script recomputes derived metric tables and benchmark population summaries from sanitized evidence. No claim is made that raw document/font regeneration is self-contained without the original public corpora/software inputs.

The completed pre-cleanup privacy FAIL is retained in privacy_scan_precleanup_FAIL.txt. Its matches were generated bytecode and matrix-multiplication syntax, not contacts or document names. Generated caches were removed and operator spacing was changed without changing the Python AST; the exact frozen source and digest remain in evaluation_source_archive.json. The one-pass scanner uses the accepted inventory, detectors and scoped allowlist, with equivalence checks recorded in privacy_scan.txt; it fails on unreadable files. No new word exemptions were added. Sources: integrity.json; evaluation_source_archive.json; privacy_scan.txt.

## Execution, failures and validation

Sources: execution.json; tests.json; b1_repair_tests.json; integrity.json; privacy_scan.txt.

The original-font overflow is retained. The initial whole-line rendering was invalidated by collateral QA and replaced with a separately recorded guarded pass, with no attacker refit or name redraw. Diagnostic source fetches encountered a sandbox DNS failure and an unavailable source-archive URL; the exact public version tag was subsequently resolved. One Java controller method failed both decompiler structuring modes; its exact tagged source and inspected installed-library calls are retained instead. No scientific worker crashed or resumed in Review 5; accepted-run historical crash/retry uncertainty remains a limitation, not a verified retry-budget pass (results/thread1/execution_notes.json).

Source: execution.json.

| Execution record | Value |
|---|---|
| Recorded amendment UTC | 2026-12-13T04:05:40.899221+00:00 |
| Recorded integrity capture UTC | 2026-12-13T09:51:15.574676+00:00 |
| Measured wall minutes since amendment, including waits/continuation | 345.58 |
| Local CPU spend AUD | 0 |
| Scientific crashes / resumes | 0 / 0 |
| Invalid rendering passes retained | 1 |

Source: tests.json; b1_repair_tests.json; public_replay_validation.json; privacy_summary.json; privacy_scan.txt.

| Validation record | Value |
|---|---|
| synthetic unit cases / failures / errors | 7 / 0 / 0 |
| collateral-repair regression | True |
| public replay CSV files compared / passed | 60 / True |
| privacy scan passed | True |
| privacy files scanned | 166 |
| literal name / email / place hits | 0 / 0 / 0 |

### Numerical gate

Source: gate.json. Passed: True; exact box 6.65431120912241 bits; width only 5.281303013132832 bits.

### Privacy check

The final scan result is in privacy_scan.txt and privacy_summary.json; the original completed FAIL remains beside it in privacy_scan_precleanup_FAIL.txt.

Timing reports elapsed wall time from the recorded amendment; initial source-inspection time was not instrumented and is not invented. Stage log-to-output intervals can include later reaggregation, so they are labelled upper bounds and are not summed. No commit, push, stash, repository creation, main change or tag change was performed.

## Output files

Exact file paths and hashes are in output_files.csv; the clean-export selection is public_files.csv.

- `a1_all_cohort_geometry_summary.csv`
- `a1_engine_log_counts.csv`
- `a1_engine_source_evidence.csv`
- `a1_execution_path.csv`
- `a1_historical_reader_comparison.csv`
- `a1_model_evaluation.csv`
- `a1_model_per_slot.csv`
- `a1_models_frozen.json`
- `a1_offset_scatter.svg`
- `a1_padding_deltas.csv`
- `a1_runtime_identity.json`
- `a1_stirling_per_slot_geometry.csv`
- `a1_synthetic_option_transport_probe.csv`
- `a1_synthetic_padding_probe.csv`
- `a1_width_offset_summary.csv`
- `a2_cap_counts.csv`
- `a2_cap_metrics.csv`
- `a3_width_area_cost.csv`
- `a4_detection.csv`
- `a4_unmatched_fixed_rectangles.csv`
- `a4_unmatched_object_actions.csv`
- `a4_unmatched_object_counts.csv`
- `a5_assigned_contexts.csv`
- `a5_justified_counts.csv`
- `a6_common_t1t2_differences.csv`
- `a6_common_t1t2_rates.csv`
- `a6_field_paired.csv`
- `a6_field_paired_membership.csv`
- `a6_field_separate_fixed.csv`
- `a6_per_type_all_policies.csv`
- `a6_unequal_fixed_difference.csv`
- `a7_overlap_counts.csv`
- `a7_overlap_metrics.csv`
- `a8_all_insertion_failure_reasons.csv`
- `a8_consistency.csv`
- `a8_no_slot_documents.csv`
- `accepted_per_slot.csv`
- `b1_before_visual_whole_line_per_slot.csv`
- `b1_before_visual_whole_line_status.csv`
- `b1_before_visual_whole_line_summary.csv`
- `b1_collateral_qa.csv`
- `b1_collateral_qa_per_slot.csv`
- `b1_corrected_code_frozen.json`
- `b1_cost_and_safety.csv`
- `b1_nuisance_frozen.json`
- `b1_rendering_correction_protocol.json`
- `b1_repair_tests.json`
- `b1_safe_whole_line_per_slot.csv`
- `b1_safe_whole_line_status.csv`
- `b1_safe_whole_line_summary.csv`
- `b1_visual_qa.csv`
- `b1_visual_qa_protocol.json`
- `b1_whole_line_per_slot.csv`
- `b1_whole_line_status.csv`
- `b1_whole_line_summary.csv`
- `b2_cross_metric_common_summary.csv`
- `b2_cross_metric_per_slot.csv`
- `b2_cross_metric_summary.csv`
- `b2_embedded_font_feasibility.csv`
- `b2_metric_font_inventory.csv`
- `b2_original_font_per_slot.csv`
- `b2_original_font_status.csv`
- `b2_original_font_summary.csv`
- `b3_common_context_summary.csv`
- `b3_justified_per_slot.csv`
- `b3_justified_status.csv`
- `b3_justified_summary.csv`
- `b3_refuse_justified_alternative.csv`
- `benchmark_step_cells.csv`
- `c_prereg_git_history.csv`
- `c_provenance.json`
- `detections.csv`
- `evaluation_source_archive.json`
- `execution.json`
- `exploratory_code_frozen.json`
- `export_standardization.json`
- `gate.json`
- `geometry.csv`
- `integrity.json`
- `output_files.csv`
- `per_slot_results.csv`
- `prereg_amendment_hashes.json`
- `privacy_scan.txt`
- `privacy_scan_precleanup_FAIL.txt`
- `privacy_summary.json`
- `public_files.csv`
- `public_replay_validation.json`
- `report.md`
- `reproduce_tables.py`
- `review5_analysis.py`
- `review5_bar_qa.py`
- `review5_common.py`
- `review5_explore.py`
- `review5_extract.py`
- `review5_finish.py`
- `review5_postprocess.py`
- `review5_privacy.py`
- `review5_qa.py`
- `review5_report.py`
- `review5_safe_line.py`
- `review5_sources.py`
- `slots.csv`
- `source_quotes.csv`
- `test_review5.py`
- `test_review5_safe_line.py`
- `tests.json`
- `unmatched.csv`
