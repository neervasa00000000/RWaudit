# Review 7 — corrected artefact rerun and embedded metrics

## Contradictions and protocol qualifications

Source: hypotheses.csv; h4_components.csv.

| Hypothesis/component | Scope | Outcome |
|---|---|---|
| H1 | class_0.5em | supported |
| H3_class_effect | class_0.5em | not_supported |
| H1 | class_1em | supported |
| H3_class_effect | class_1em | not_supported |
| H1 | class_2em | supported |
| H3_class_effect | class_2em | not_supported |
| H3_class_difference | 2 em minus 1 em | supported |
| H2 | fixed field primary assigned T1/T2 and synthetic name-redraw regression | supported |
| H4 | all embedded end-to-end policy/channel cells | directionally_supported_all_cells |

Legacy main metrics reproduce exactly: **True**; all metrics including secondary bits: **False**. Differences are retained, not suppressed. The rerun wrapper uses a feasibility-conditioned prior normalizer for secondary bits, unlike the original bin attacker; these bits are not used for old-versus-fixed information claims. Sources: legacy_reproduction.json; legacy_discrepancies.csv.

The cited 38 is the all-cause assigned T1/T2 refusal count per class. The logged short-room count is 37; the remaining case is line overflow on an assigned T2 slot classified by the auditor as T3. The old post-hoc defect-adjusted figures are references, not bounds guaranteed to equal this rerun. Matched-metric and embedded-subset results remain distinct populations. Sources: hypotheses.csv; refusal_causes.csv; coverage.csv; old_vs_fixed_full.csv; embedded_population.json.

Detector annotations were deterministically regenerated from the same saved exact inputs using unchanged code, rather than loaded from a serialized prior detector cache. This literal reuse qualification is retained; all legacy recovery metrics still reproduce. Source: implementation_notes.json; legacy_reproduction.json.

The frozen harness initially imposed the production single-bar gate on the known multi-box no-relayout observational control, aborting a document task; this was corrected so the unchanged control is measured, not redefined as a repair. Source: implementation_notes.json; main_resume3_FAILURE_log.txt.

The original D4 correction addressed two branches but left an erroneous outcome/fit restriction. Its results are superseded by the verified Review 8 rebuild in the canonical refusal_aware CSVs. Outcome-feasibility exclusions on fixed slots are zero; separate original width-window misses are retained. Raw frozen scores and the superseded correction remain audit evidence, with prior versions available in Git commit 97cbcff. This remains a disclosed post-seal implementation rebuild, not a pristine preregistration. Sources: refusal_aware_rebuilt_provenance.json; canonical refusal_aware_per_slot.csv; Git commit 97cbcff.

The optional outside-bar checker and pure geometry lookups were accelerated after a local CPU profile and equivalence testing; frozen core files were not edited. Completed checkpoints were reused; interrupted in-flight document tasks restarted, and their exact partial-policy attempt count was not logged. Formatting/grouping code was written after the seal, while the scoring, font handling and numerical estimator were frozen beforehand. HarfBuzz inferred language rather than explicitly forcing the English language stated in the prose. Sources: runtime_acceleration.json; implementation_notes.json; prereg_hashes.json; execution.json.

All rates are labelled unweighted or natural-type-weighted. The natural weights retain the original assigned-type mix, renormalizing only where types are absent. Main metrics use original same-slot frequency-only baselines and document bootstrap intervals; original attack RNG seeds are retained, while bootstrap seed/resample count are in the protocol. No real text, names, fonts, PDFs or page images are exported; all PDF round trips occurred in temporary processing storage. The paper, main and tags remain unchanged. Sources: PREREG.md; prereg_hashes.json; replay.json; integrity.json.

## A1 — production room-origin repair

Source: old_source.json; current rwaudit/fix.py; current rwaudit/__main__.py.

| Version | File:line | Exact line |
|---|---|---|
| old | rwaudit/fix.py:138 | room = slot["column_right_pt"] - rect[0] |
| old | rwaudit/fix.py:140 | room = slot["slack_right_pt"] |
| old | rwaudit/fix.py:152 | target = float(room if field_flag else field_pt) |
| new | rwaudit/fix.py:139 | room = slot["column_right_pt"] - rect[0] |
| new | rwaudit/fix.py:141 | room = (slot["slack_right_pt"] if legacy_room_origin else (slot["next_x_pt"] if slot.get("next_x_pt") is not None else slot["column_right_pt"]) - rect[0]) |
| new | rwaudit/fix.py:154 | target = float(room if not legacy_room_origin or field_flag else field_pt) |
| new | rwaudit/fix.py:185 | details.append(_detail(slot,span,None,"needs_source_fix",False,room,c_em));details[-1]["reason"]="covered_visible_word" |
| new | rwaudit/__main__.py:97 | fix_p.add_argument("--legacy-room-origin", action="store_true", help="old box-end room; default OFF") |

Default OFF uses box-start room to the next visible same-line word, otherwise the existing rule beyond the old box or page-margin edge. The same value controls the class cap, fit refusal and complete field width. The field visible-word guard applies to auditor T1/T2; T3 re-layout and its existing overflow test remain unchanged. Explicit legacy ON also preserves finite legacy field limits. No detector, classifier, class size or tolerance was tuned. Meaning for the paper: the working-tree artefact now has a tested fixed default; keep the old implementation-defect results labelled legacy. Sources: rwaudit/fix.py; prereg_hashes.json; new_tests.json.

## A2 — regressions

Source: new_tests.json; old_tests.json; new_tests_log.txt; old_tests_log.txt.

| Suite | Executed | Passed | Room flag |
|---|---|---|---|
| new production default / development compatibility | 4 | True | mixed explicit compatibility and fixed defaults |
| historical assertions | 11 | True | True |

Source: field_independence_regression.json.

| Synthetic context | Names | Observed within-context range pt |
|---|---|---|
| T1 | 3 | 0.00000000 |
| T2 | 3 | 0.00000000 |

Historical finite-field assertions run in explicit legacy compatibility mode; independent regressions exercise the new default, fitting from box start, saved single-bar and synthetic-glyph removal. Saved development inputs validate legacy caps/actions before the seal; the complete held-out legacy comparison is below. Meaning for the paper: cite the default and compatibility suites separately. Sources: test_room.py; old_tests.json; legacy_reproduction.json.

## A3 — outside-the-bars verification

Source: verification.csv; main_checks.csv; main_outside.csv.

| Mode | Policy | Fixed slots | One bar / width pass | Residual-free / examined slots | Word-order failures | Outside-failed / files | Files with text / drawing / image changes |
|---|---|---|---|---|---|---|---|
| fixed | class_0.5em | 413 | 413 / 413 | 480 / 480 | 0 | 145 / 215 | 145 / 126 / 0 |
| fixed | class_1em | 400 | 400 / 400 | 480 / 480 | 0 | 143 / 215 | 143 / 121 / 0 |
| fixed | class_2em | 374 | 374 / 374 | 480 / 480 | 0 | 138 / 215 | 138 / 112 / 0 |
| fixed | field | 122 | 122 / 122 | 480 / 480 | 0 | 20 / 215 | 19 / 1 / 0 |
| fixed | class_0.5em_norel | 480 | 478 / 478 | 480 / 480 | 0 | 0 / 215 | 0 / 0 / 0 |
| legacy | class_0.5em | 363 | 363 / 363 | 480 / 480 | 0 | 140 / 215 | 140 / 126 / 0 |
| legacy | class_1em | 350 | 350 / 350 | 480 / 480 | 0 | 138 / 215 | 138 / 121 / 0 |
| legacy | class_2em | 324 | 324 / 324 | 480 / 480 | 0 | 133 / 215 | 133 / 112 / 0 |
| legacy | field | 112 | 112 / 112 | 480 / 480 | 0 | 20 / 215 | 20 / 0 / 0 |
| legacy | class_0.5em_norel | 480 | 478 / 478 | 480 / 480 | 0 | 0 / 215 | 0 / 0 / 0 |

The optional checker reports glyph identity/position/size, drawing objects and decoded image digests/bounds outside old and new planned bars. Text is normalized to glyph records to avoid false span-splitting differences; this is not full font-program or pixel equivalence. Entire objects intersecting a bar are excluded. Intentional T3 word movement therefore counts as an outside text change; the separate word-order test covers re-laid lines, not every untouched word. The no-relayout observational control can retain its known multi-box failures and is not certified as a protected repair; the strict single-bar gate applies to class and field repairs. All auditor plans, including unmatched real rectangles, define the exclusion area, so this diagnostic cannot certify that every planned object was a true redaction. Earlier unmatched-object collateral findings remain relevant. No diagnostic changes a refusal decision. Meaning for the paper: replace “verify has no outside check” with this explicit optional diagnostic and its limitations. Sources: rwaudit/verify.py; fast_verify.py; runtime_acceleration.json; results/review5/a4_unmatched_object_counts.csv.

## C — protocol fixed-versus-legacy rerun

Source: coverage.csv; all counts unweighted.

| Mode | Policy | Type | Fixed / refused / unmatched |
|---|---|---|---|
| legacy | class_0.5em | T1 | 38 / 18 / 0 |
| legacy | class_0.5em | T2 | 35 / 20 / 2 |
| legacy | class_0.5em | T3 | 251 / 54 / 4 |
| legacy | class_0.5em | all | 324 / 92 / 6 |
| legacy | class_1em | T1 | 38 / 18 / 0 |
| legacy | class_1em | T2 | 35 / 20 / 2 |
| legacy | class_1em | T3 | 238 / 67 / 4 |
| legacy | class_1em | all | 311 / 105 / 6 |
| legacy | class_2em | T1 | 38 / 18 / 0 |
| legacy | class_2em | T2 | 35 / 20 / 2 |
| legacy | class_2em | T3 | 212 / 93 / 4 |
| legacy | class_2em | all | 285 / 131 / 6 |
| legacy | field | T1 | 38 / 18 / 0 |
| legacy | field | T2 | 35 / 20 / 2 |
| legacy | field | T3 | 0 / 305 / 4 |
| legacy | field | all | 73 / 343 / 6 |
| legacy | class_0.5em_norel | T1 | 56 / 0 / 0 |
| legacy | class_0.5em_norel | T2 | 57 / 0 / 0 |
| legacy | class_0.5em_norel | T3 | 309 / 0 / 0 |
| legacy | class_0.5em_norel | all | 422 / 0 / 0 |
| fixed | class_0.5em | T1 | 56 / 0 / 0 |
| fixed | class_0.5em | T2 | 54 / 1 / 2 |
| fixed | class_0.5em | T3 | 252 / 53 / 4 |
| fixed | class_0.5em | all | 362 / 54 / 6 |
| fixed | class_1em | T1 | 56 / 0 / 0 |
| fixed | class_1em | T2 | 54 / 1 / 2 |
| fixed | class_1em | T3 | 239 / 66 / 4 |
| fixed | class_1em | all | 349 / 67 / 6 |
| fixed | class_2em | T1 | 56 / 0 / 0 |
| fixed | class_2em | T2 | 54 / 1 / 2 |
| fixed | class_2em | T3 | 213 / 92 / 4 |
| fixed | class_2em | all | 323 / 93 / 6 |
| fixed | field | T1 | 45 / 11 / 0 |
| fixed | field | T2 | 37 / 18 / 2 |
| fixed | field | T3 | 1 / 304 / 4 |
| fixed | field | all | 83 / 333 / 6 |
| fixed | class_0.5em_norel | T1 | 56 / 0 / 0 |
| fixed | class_0.5em_norel | T2 | 57 / 0 / 0 |
| fixed | class_0.5em_norel | T3 | 309 / 0 / 0 |
| fixed | class_0.5em_norel | all | 422 / 0 / 0 |

Field fixed-only populations require care: the corrected production run can include an assigned T3 slot classified by the auditor as T2, so its all-type weighted fixed-field row is not the same population as the earlier isolated T1/T2-only experiment. H2 is evaluated on assigned T1/T2 only. The rule priority and beyond-box rule selection also differ from the conservative exploratory Review 6 implementation; its reported coverage cannot be substituted for the production rerun. Sources: field_T1T2_fixed.csv; coverage.csv; results/review6/b2_corrected_status.csv; rwaudit/context.py; rwaudit/fix.py.

The full refusal-cause matrix for both cohorts and all policies is refusal_causes.csv; fixed-only and refused-slot main metrics are table3_fixed_and_refused.csv. The exact same inserted primary slots enter every end-to-end row; no slot was replaced. The no-relayout control retains its original rule. Meaning for the paper: replace future-work wording and Tables 3/4 with the measured rerun, keeping implementation and population labels. Sources: main_checks.csv; table3_fixed_and_refused.csv; table4_end_to_end.csv; refusal_causes.csv.

### Full old-versus-fixed table

Source: old_vs_fixed_full.csv; table4_end_to_end.csv; paired_differences.csv; reference values from user request.

| Policy | Channel | Weighting | Legacy top-10 % [CI] | Fixed top-10 % [CI] | Fixed−legacy pp [CI] | Fixed lift pp [CI] | Old post-hoc reference % |
|---|---|---|---|---|---|---|---|
| pymupdf | g1 | unweighted | 39.34 [34.55, 44.11] | 39.34 [34.55, 44.11] | 0.00 [0.00, 0.00] | 33.65 [28.78, 38.39] | NA |
| pymupdf | g1 | natural_type_weighted | 39.56 [34.73, 44.34] | 39.56 [34.73, 44.34] | 0.00 [0.00, 0.00] | 33.81 [29.03, 38.47] | NA |
| pymupdf | g2 | unweighted | 39.34 [34.55, 44.11] | 39.34 [34.55, 44.11] | 0.00 [0.00, 0.00] | 33.65 [28.78, 38.39] | NA |
| pymupdf | g2 | natural_type_weighted | 39.56 [34.73, 44.34] | 39.56 [34.73, 44.34] | 0.00 [0.00, 0.00] | 33.81 [29.03, 38.47] | NA |
| class_0.5em | g1 | unweighted | 24.64 [20.32, 29.06] | 21.09 [17.12, 25.18] | -3.55 [-5.98, -1.62] | 15.40 [11.55, 19.48] | 22.71 |
| class_0.5em | g1 | natural_type_weighted | 24.74 [20.47, 29.21] | 21.71 [17.77, 25.89] | -3.03 [-4.93, -1.42] | 15.96 [12.14, 19.97] | 22.71 |
| class_0.5em | g2 | unweighted | 24.64 [20.32, 29.06] | 21.09 [17.12, 25.18] | -3.55 [-5.98, -1.62] | 15.40 [11.55, 19.48] | 22.71 |
| class_0.5em | g2 | natural_type_weighted | 24.74 [20.47, 29.21] | 21.71 [17.77, 25.89] | -3.03 [-4.93, -1.42] | 15.96 [12.14, 19.97] | 22.71 |
| class_1em | g1 | unweighted | 21.80 [17.65, 26.34] | 18.01 [14.22, 22.22] | -3.79 [-6.24, -1.73] | 12.32 [8.92, 16.31] | 19.61 |
| class_1em | g1 | natural_type_weighted | 21.83 [17.68, 26.43] | 18.60 [14.78, 22.72] | -3.23 [-5.12, -1.55] | 12.85 [9.37, 16.62] | 19.61 |
| class_1em | g2 | unweighted | 21.80 [17.65, 26.34] | 18.01 [14.22, 22.22] | -3.79 [-6.24, -1.73] | 12.32 [8.92, 16.31] | 19.61 |
| class_1em | g2 | natural_type_weighted | 21.83 [17.68, 26.43] | 18.60 [14.78, 22.72] | -3.23 [-5.12, -1.55] | 12.85 [9.37, 16.62] | 19.61 |
| class_2em | g1 | unweighted | 22.27 [18.05, 26.93] | 18.72 [15.01, 22.91] | -3.55 [-5.98, -1.63] | 13.03 [9.74, 16.82] | 20.05 |
| class_2em | g1 | natural_type_weighted | 22.38 [18.16, 27.01] | 19.34 [15.56, 23.54] | -3.03 [-4.94, -1.37] | 13.59 [10.25, 17.34] | 20.05 |
| class_2em | g2 | unweighted | 22.27 [18.05, 26.93] | 18.72 [15.01, 22.91] | -3.55 [-5.98, -1.63] | 13.03 [9.74, 16.82] | 20.05 |
| class_2em | g2 | natural_type_weighted | 22.38 [18.16, 27.01] | 19.34 [15.56, 23.54] | -3.03 [-4.94, -1.37] | 13.59 [10.25, 17.34] | 20.05 |
| field | g1 | unweighted | 38.86 [34.04, 43.63] | 33.41 [28.84, 37.93] | -5.45 [-8.03, -3.08] | 27.73 [23.21, 32.18] | NA |
| field | g1 | natural_type_weighted | 39.15 [34.44, 43.91] | 34.49 [30.14, 38.93] | -4.66 [-6.83, -2.80] | 28.74 [24.34, 33.07] | NA |
| field | g2 | unweighted | 38.86 [34.04, 43.63] | 33.41 [28.84, 37.93] | -5.45 [-8.03, -3.08] | 27.73 [23.21, 32.18] | NA |
| field | g2 | natural_type_weighted | 39.15 [34.44, 43.91] | 34.49 [30.14, 38.93] | -4.66 [-6.83, -2.80] | 28.74 [24.34, 33.07] | NA |
| class_0.5em_norel | g1 | unweighted | 20.62 [16.94, 24.59] | 20.62 [16.94, 24.59] | 0.00 [0.00, 0.00] | 14.93 [11.33, 18.79] | NA |
| class_0.5em_norel | g1 | natural_type_weighted | 21.26 [17.43, 25.16] | 21.26 [17.43, 25.16] | 0.00 [0.00, 0.00] | 15.51 [11.93, 19.21] | NA |
| class_0.5em_norel | g2 | unweighted | 25.36 [21.14, 29.50] | 25.36 [21.14, 29.50] | 0.00 [0.00, 0.00] | 19.67 [15.54, 23.99] | NA |
| class_0.5em_norel | g2 | natural_type_weighted | 26.25 [22.11, 30.29] | 26.25 [22.11, 30.29] | 0.00 [0.00, 0.00] | 20.50 [16.59, 24.71] | NA |

Source: paired_differences.csv.

| Mode | Policy difference | G1 weighted pp [CI] |
|---|---|---|
| fixed | class_0.5em minus class_1em | 3.11 [1.26, 4.94] |
| fixed | class_0.5em minus pymupdf | -17.85 [-21.53, -14.00] |
| fixed | class_1em minus pymupdf | -20.96 [-24.99, -16.74] |
| fixed | class_2em minus class_1em | 0.74 [-1.55, 3.11] |
| fixed | class_2em minus pymupdf | -20.22 [-24.21, -16.51] |
| legacy | class_0.5em minus class_1em | 2.91 [1.06, 4.70] |
| legacy | class_0.5em minus pymupdf | -14.82 [-18.23, -11.41] |
| legacy | class_1em minus pymupdf | -17.73 [-21.65, -13.95] |
| legacy | class_2em minus class_1em | 0.54 [-1.70, 2.81] |
| legacy | class_2em minus pymupdf | -17.19 [-20.94, -13.64] |

Source: common_fixed_rates.csv; common_fixed_membership.csv.

| Set | Mode | Policy | n | Weighted G1 top-10 % [CI] | Lift pp [CI] |
|---|---|---|---|---|---|
| legacy_common_fixed | fixed | class_0.5em | 285 | 15.87 [11.63, 20.24] | 10.94 [7.20, 14.71] |
| new_common_fixed | fixed | class_0.5em | 323 | 15.11 [10.97, 19.34] | 10.08 [6.48, 13.91] |
| legacy_common_fixed | fixed | class_1em | 285 | 12.03 [7.99, 16.32] | 7.10 [3.92, 10.53] |
| new_common_fixed | fixed | class_1em | 323 | 11.59 [7.70, 15.78] | 6.56 [3.46, 9.99] |
| legacy_common_fixed | fixed | class_2em | 285 | 9.18 [5.85, 12.83] | 4.25 [1.96, 6.92] |
| new_common_fixed | fixed | class_2em | 323 | 9.06 [5.68, 12.69] | 4.03 [1.85, 6.56] |
| legacy_common_fixed | legacy | class_0.5em | 285 | 16.17 [11.86, 20.56] | 11.24 [7.45, 14.94] |
| new_common_fixed | legacy | class_0.5em | 323 | 18.23 [13.87, 22.78] | 13.20 [9.43, 17.26] |
| legacy_common_fixed | legacy | class_1em | 285 | 12.66 [8.52, 17.04] | 7.72 [4.43, 11.26] |
| new_common_fixed | legacy | class_1em | 323 | 14.92 [10.67, 19.30] | 9.89 [6.27, 13.71] |
| legacy_common_fixed | legacy | class_2em | 285 | 9.81 [6.24, 13.63] | 4.87 [2.46, 7.70] |
| new_common_fixed | legacy | class_2em | 323 | 12.18 [8.32, 16.16] | 7.15 [4.18, 10.41] |

Source: table6_field_rates.csv; paired context results in table6_field_pairs.csv.

| Mode | Cohort | Outcome | n | Unweighted T1 G1 top-10 % [CI] | Lift pp [CI] |
|---|---|---|---|---|---|
| fixed | primary | fixed | 45 | 4.44 [0.00, 11.90] | 0.00 [0.00, 0.00] |
| fixed | primary | refused | 11 | 45.45 [10.00, 76.92] | 45.45 [10.00, 76.92] |
| fixed | unfit_t1 | fixed | 39 | 7.69 [0.00, 20.00] | 0.00 [0.00, 0.00] |
| fixed | unfit_t1 | refused | 19 | 42.11 [17.65, 66.67] | 31.58 [11.11, 55.00] |
| legacy | primary | fixed | 38 | 36.84 [20.51, 55.01] | 31.58 [16.67, 48.65] |
| legacy | primary | refused | 18 | 33.33 [11.11, 57.89] | 33.33 [11.11, 57.89] |
| legacy | unfit_t1 | fixed | 39 | 35.90 [19.44, 51.28] | 25.64 [11.90, 40.54] |
| legacy | unfit_t1 | refused | 19 | 47.37 [23.81, 70.59] | 42.11 [20.00, 65.00] |

Source: per_pdf_refusals.csv; all PDF rates unweighted.

| Class | PDF population | n | Refusals mean / median | At least one refusal % | All selected slots refused % |
|---|---|---|---|---|---|
| class_0.5em | evaluated_primary_PDFs | 165 | 0.33 / 0.00 | 24.24 | 3.64 |
| class_0.5em | all_226_attempted_PDFs | 226 | 0.24 / 0.00 | 17.70 | 2.65 |
| class_1em | evaluated_primary_PDFs | 165 | 0.41 / 0.00 | 31.52 | 4.85 |
| class_1em | all_226_attempted_PDFs | 226 | 0.30 / 0.00 | 23.01 | 3.54 |
| class_2em | evaluated_primary_PDFs | 165 | 0.56 / 0.00 | 40.61 | 7.27 |
| class_2em | all_226_attempted_PDFs | 226 | 0.41 / 0.00 | 29.65 | 5.31 |

Source: cost.csv; unweighted fixed-slot costs.

| Policy | Fixed n | Width ratio mean / median | Extra area mean / median pt² |
|---|---|---|---|
| class_0.5em | 362 | 1.08 / 1.07 | 29.85 / 27.26 |
| class_1em | 349 | 1.16 / 1.13 | 59.95 / 53.88 |
| class_2em | 323 | 1.32 / 1.29 | 120.51 / 113.20 |
| field | 83 | 4.44 / 2.48 | 1252.79 / 556.82 |
| class_0.5em_norel | 422 | 1.06 / 1.04 | 20.80 / 15.34 |

## D1 — original embedded-font feasibility

Source: embedded_population.json.

| Stage | Count |
|---|---|
| assigned | 422 |
| font_feasible | 115 |
| rendered | 114 |
| kerning_data_rendered | 9 |
| legacy_room_origin | False |

Source: embedded_feasibility.csv; unweighted counts.

| Type | Mapped family | Status | n |
|---|---|---|---|
| T1 | Arial/Helvetica | missing_name_glyphs | 2 |
| T1 | Arial/Helvetica | no_embedded_program | 17 |
| T1 | Arial/Helvetica | rendered | 5 |
| T1 | Courier/Courier New | no_embedded_program | 3 |
| T1 | Courier/Courier New | rendered | 3 |
| T1 | Times/Times New Roman | missing_name_glyphs | 1 |
| T1 | Times/Times New Roman | no_embedded_program | 16 |
| T1 | Times/Times New Roman | rendered | 9 |
| T2 | Arial/Helvetica | missing_name_glyphs | 5 |
| T2 | Arial/Helvetica | no_embedded_program | 9 |
| T2 | Arial/Helvetica | rendered | 10 |
| T2 | Courier/Courier New | missing_name_glyphs | 3 |
| T2 | Courier/Courier New | no_embedded_program | 4 |
| T2 | Times/Times New Roman | missing_name_glyphs | 3 |
| T2 | Times/Times New Roman | no_embedded_program | 14 |
| T2 | Times/Times New Roman | rendered | 9 |
| T3 | Arial/Helvetica | missing_name_glyphs | 13 |
| T3 | Arial/Helvetica | no_embedded_program | 49 |
| T3 | Arial/Helvetica | rendered | 30 |
| T3 | Courier/Courier New | no_embedded_program | 18 |
| T3 | Courier/Courier New | rendered | 4 |
| T3 | Times/Times New Roman | missing_name_glyphs | 9 |
| T3 | Times/Times New Roman | no_embedded_program | 141 |
| T3 | Times/Times New Roman | original_name_line_overflow | 1 |
| T3 | Times/Times New Roman | rendered | 44 |

Only the assigned name is tested for subset coverage; no name or font is substituted. Native HarfBuzz shapes SFNT fonts with kerning on and ligature substitutions off, while non-SFNT programs without kern/GPOS use intrinsic additive metrics. Every accepted rendering has actual extracted glyph origins checked against the shaped origins. The following-word insertion pipeline retains mapped faces and its original spacing. These are isolated source-context reconstructions, not replacements of main-track insertions. Meaning for the paper: replace the earlier feasibility-only/post-hoc check with this protocol run, while retaining feasibility and reconstruction selection limits. Sources: embedded.py; embedded_statuses.csv; prereg_hashes.json; implementation_notes.json.

## D2 — cross-metric attacks

Source: embedded_end_to_end.csv; fixed-only rows and all main metrics in embedded_rates.csv.

| Policy | Metrics | Channel | n | Weighted top-10 % [CI] | Lift pp [CI] |
|---|---|---|---|---|---|
| class_0.5em | base14 | g1 | 114 | 24.02 [15.45, 33.20] | 18.48 [10.60, 27.17] |
| class_0.5em | embedded_kern | g1 | 114 | 30.01 [20.58, 39.78] | 24.47 [15.53, 33.82] |
| class_0.5em | liberation | g1 | 114 | 24.70 [15.86, 33.94] | 19.16 [11.00, 27.88] |
| class_0.5em | base14 | g2 | 114 | 24.02 [15.45, 33.20] | 18.48 [10.60, 27.17] |
| class_0.5em | embedded_kern | g2 | 114 | 30.01 [20.58, 39.78] | 24.47 [15.53, 33.82] |
| class_0.5em | liberation | g2 | 114 | 24.70 [15.86, 33.94] | 19.16 [11.00, 27.88] |
| class_1em | base14 | g1 | 114 | 22.04 [13.64, 31.26] | 16.50 [8.95, 25.41] |
| class_1em | embedded_kern | g1 | 114 | 26.06 [16.90, 36.17] | 20.51 [12.26, 30.31] |
| class_1em | liberation | g1 | 114 | 22.04 [13.64, 31.26] | 16.50 [8.95, 25.41] |
| class_1em | base14 | g2 | 114 | 22.04 [13.64, 31.26] | 16.50 [8.95, 25.41] |
| class_1em | embedded_kern | g2 | 114 | 26.06 [16.90, 36.17] | 20.51 [12.26, 30.31] |
| class_1em | liberation | g2 | 114 | 22.04 [13.64, 31.26] | 16.50 [8.95, 25.41] |
| class_2em | base14 | g1 | 114 | 22.04 [14.07, 30.45] | 16.50 [9.28, 24.38] |
| class_2em | embedded_kern | g1 | 114 | 26.06 [17.51, 35.25] | 20.51 [12.77, 29.61] |
| class_2em | liberation | g1 | 114 | 22.04 [14.07, 30.45] | 16.50 [9.28, 24.38] |
| class_2em | base14 | g2 | 114 | 22.04 [14.07, 30.45] | 16.50 [9.28, 24.38] |
| class_2em | embedded_kern | g2 | 114 | 26.06 [17.51, 35.25] | 20.51 [12.77, 29.61] |
| class_2em | liberation | g2 | 114 | 22.04 [14.07, 30.45] | 16.50 [9.28, 24.38] |
| field | base14 | g1 | 114 | 36.77 [27.95, 45.75] | 31.23 [22.67, 40.33] |
| field | embedded_kern | g1 | 114 | 40.42 [31.10, 49.81] | 34.88 [25.66, 44.26] |
| field | liberation | g1 | 114 | 36.77 [27.95, 45.75] | 31.23 [22.67, 40.33] |
| field | base14 | g2 | 114 | 36.77 [27.95, 45.75] | 31.23 [22.67, 40.33] |
| field | embedded_kern | g2 | 114 | 40.42 [31.10, 49.81] | 34.88 [25.66, 44.26] |
| field | liberation | g2 | 114 | 36.77 [27.95, 45.75] | 31.23 [22.67, 40.33] |
| pymupdf | base14 | g1 | 114 | 40.08 [30.76, 49.54] | 34.54 [25.97, 43.87] |
| pymupdf | embedded_kern | g1 | 114 | 43.73 [34.22, 53.40] | 38.18 [28.96, 47.37] |
| pymupdf | liberation | g1 | 114 | 40.08 [30.76, 49.54] | 34.54 [25.97, 43.87] |
| pymupdf | base14 | g2 | 114 | 40.08 [30.76, 49.54] | 34.54 [25.97, 43.87] |
| pymupdf | embedded_kern | g2 | 114 | 43.73 [34.22, 53.40] | 38.18 [28.96, 47.37] |
| pymupdf | liberation | g2 | 114 | 40.08 [30.76, 49.54] | 34.54 [25.97, 43.87] |

Source: matched_same_slots.csv.

| Policy | Channel | Matched main, same subset top-10 % [CI] |
|---|---|---|
| class_0.5em | g1 | 24.70 [15.86, 33.94] |
| class_0.5em | g2 | 24.70 [15.86, 33.94] |
| class_1em | g1 | 22.04 [13.64, 31.26] |
| class_1em | g2 | 22.04 [13.64, 31.26] |
| class_2em | g1 | 22.04 [14.07, 30.45] |
| class_2em | g2 | 22.04 [14.07, 30.45] |
| field | g1 | 36.10 [27.23, 44.88] |
| field | g2 | 36.10 [27.23, 44.88] |
| pymupdf | g1 | 40.76 [31.77, 50.40] |
| pymupdf | g2 | 40.76 [31.77, 50.40] |

Source: embedded_metric_differences.csv; natural-type-weighted paired document bootstrap.

| Policy | Channel | Paired embedded−Liberation pp [CI] | Paired Base14−Liberation pp [CI] |
|---|---|---|---|
| pymupdf | g1 | 3.65 [0.68, 7.59] | 0.00 [0.00, 0.00] |
| pymupdf | g2 | 3.65 [0.68, 7.59] | 0.00 [0.00, 0.00] |
| class_0.5em | g1 | 5.31 [1.68, 9.97] | -0.68 [-2.31, 0.00] |
| class_0.5em | g2 | 5.31 [1.68, 9.97] | -0.68 [-2.31, 0.00] |
| class_1em | g1 | 4.01 [0.89, 7.78] | 0.00 [0.00, 0.00] |
| class_1em | g2 | 4.01 [0.89, 7.78] | 0.00 [0.00, 0.00] |
| class_2em | g1 | 4.01 [0.89, 7.78] | 0.00 [0.00, 0.00] |
| class_2em | g2 | 4.01 [0.89, 7.78] | 0.00 [0.00, 0.00] |
| field | g1 | 3.65 [0.64, 7.82] | 0.00 [0.00, 0.00] |
| field | g2 | 3.65 [0.64, 7.82] | 0.00 [0.00, 0.00] |

H4 direction/margin support refers to the observed point estimates; paired intervals are shown separately and can include zero. This is neither a proof of a universal upper bound nor evidence covering fonts that could not be inserted. Family-specific metric differences and intervals are in embedded_metric_family_differences.csv and h4_family_components.csv. Sources: h4_components.csv; embedded_population.json.

Original same-slot baselines and eligibility are held fixed across metric sets. The true embedded predictor may additionally reveal subset glyph support through finite widths; its status as the highest-performing attacker is tested, not guaranteed by definition. The feasible/rendered subset cannot identify a population-wide real-font effect, and changed insertion geometry is part of this experiment. Meaning for the paper: keep the original main rows labelled matched-metric and use these same-slot/subset comparisons for mismatch claims. Sources: h4_components.csv; embedded_rates.csv; embedded_statuses.csv.

## D3 — observation-window sensitivity

Source: window_curve.csv; cells are type-weighted top-10 % / lift pp, with all CIs and G2 in CSV.

| Track | Metrics | Policy | ±0.1 | ±0.25 (primary) | ±0.5 | ±1.0 |
|---|---|---|---|---|---|---|
| main | liberation | pymupdf | 39.56 / 33.81 | 39.56 / 33.81 | 38.00 / 32.25 | 27.69 / 21.94 |
| main | liberation | class_0.5em | 21.71 / 15.96 | 21.71 / 15.96 | 21.46 / 15.71 | 18.51 / 12.76 |
| main | liberation | class_1em | 18.60 / 12.85 | 18.60 / 12.85 | 18.35 / 12.60 | 15.16 / 9.41 |
| main | liberation | class_2em | 19.34 / 13.59 | 19.34 / 13.59 | 19.10 / 13.34 | 15.40 / 9.65 |
| embedded | liberation | pymupdf | 40.08 / 34.54 | 40.08 / 34.54 | 37.82 / 32.28 | 24.99 / 19.44 |
| embedded | liberation | class_0.5em | 24.70 / 19.16 | 24.70 / 19.16 | 23.71 / 18.17 | 19.76 / 14.21 |
| embedded | liberation | class_1em | 22.04 / 16.50 | 22.04 / 16.50 | 21.06 / 15.51 | 16.11 / 10.57 |
| embedded | liberation | class_2em | 22.04 / 16.50 | 22.04 / 16.50 | 21.06 / 15.51 | 16.11 / 10.57 |
| embedded | base14 | pymupdf | 40.08 / 34.54 | 40.08 / 34.54 | 37.82 / 32.28 | 24.99 / 19.44 |
| embedded | base14 | class_0.5em | 24.02 / 18.48 | 24.02 / 18.48 | 23.03 / 17.49 | 19.08 / 13.54 |
| embedded | base14 | class_1em | 22.04 / 16.50 | 22.04 / 16.50 | 21.06 / 15.51 | 16.11 / 10.57 |
| embedded | base14 | class_2em | 22.04 / 16.50 | 22.04 / 16.50 | 21.06 / 15.51 | 16.11 / 10.57 |
| embedded | embedded_kern | pymupdf | 44.71 / 39.17 | 43.73 / 38.18 | 41.46 / 35.92 | 27.64 / 22.10 |
| embedded | embedded_kern | class_0.5em | 30.01 / 24.47 | 30.01 / 24.47 | 29.02 / 23.48 | 24.08 / 18.54 |
| embedded | embedded_kern | class_1em | 26.06 / 20.51 | 26.06 / 20.51 | 25.07 / 19.53 | 19.13 / 13.59 |
| embedded | embedded_kern | class_2em | 26.06 / 20.51 | 26.06 / 20.51 | 25.07 / 19.53 | 19.13 / 13.59 |

The primary window is marked in the middle of the measured curve; it was not selected for the strongest result. Increasing a window can improve truth coverage while admitting higher-prior alternatives, so top-10 need not be monotone. Meaning for the paper: qualify reported recovery by the specified observation window. Sources: window_curve.csv; prereg_hashes.json.

## D4 — refusal-conditioned attacker (canonical Review 8 rebuild)

The canonical files now use the existing verified Review 8 tool-outcome rebuild. The prior weighted G1 rates 16.22%, 13.61% and 14.35% are superseded. Previous versions are available in Git commit 97cbcff; the redundant archive was removed from the current checkout at the user’s request. Source: refusal_aware_rebuilt_provenance.json; Git commit 97cbcff.

The active regeneration entry point is `python results/review7/refusal_aware_rebuilt.py --out <new-directory>`. It regenerates the four canonical CSVs from the existing public Review 8 per-slot records and outcome evidence. The optional `--rescore` executes the byte-identical archived original rebuilt scorer and requires its original private inputs; it was not run for this promotion. `refusal_correction.py` is a compatibility entry point for the current generator. Its original implementation is in Git commit 97cbcff; the original JSON/audit metadata remain historical research records. Raw refusal_aware rows in main_scores.csv, the plain scores, repair outputs and Tables 2–4 are unchanged. Sources: refusal_aware_rebuilt.py; refusal_aware_rebuilt_source.py; ../../results/d4_rebuild_release/preflight.json.

Scope: **G1 only**, the 422 primary synthetic slots, window ±0.25 pt. No new G2 rebuild is claimed; superseded canonical G2 records remain in Git commit 97cbcff. The outcome rule uses detected type, the tool’s room/class rounding/cap/overflow rules, and its visible-word selection. The erroneous extra T3 insertion-fit restriction is removed. No-anchor/enclosing-path ambiguity is a candidate-independent nuisance; other-anchor overlap uses the candidate geometry. Refused and unmatched slots retain their exact observations. This is an implementation rebuild after the original seal, not a newly preregistered result. Sources: refusal_aware_rebuilt_source.py; ../review8_fixes/d4_status.json.

### Outcome-feasibility acceptance and separate width-window misses

| Class | Fixed slots | Outcome check excludes true name | Tool-outcome infeasible | Original width-window misses retained |
|---|---:|---:|---:|---:|
| class_0.5em | 362 | 0 | 0 | 22 |
| class_1em | 349 | 0 | 0 | 14 |
| class_2em | 323 | 0 | 0 | 2 |

Source: canonical refusal_aware_per_slot.csv, fields outcome_excludes_true and truth_tool_feasible. The outcome-feasibility counts are zero; the final in_window field still records the original width-likelihood misses. Those misses are not forced into the candidate set. The predicted/observed class differences for the retained window misses are documented in ../review8_fixes/d4_window_misses.csv.

### Fixed, refused and unmatched outcomes

| Class | Outcome | n | Natural-mix weighted G1 top-10 % [95% CI] | Lift pp [95% CI] |
|---|---|---:|---|---|
| class_0.5em | fixed | 362 | 16.46 [12.73, 20.54] | 11.13 [7.71, 14.84] |
| class_0.5em | refused | 54 | 47.71 [36.19, 59.37] | 41.13 [30.12, 53.08] |
| class_0.5em | unmatched | 6 | 50.00 [43.60, 56.40] | 28.20 [0.00, 56.40] |
| class_1em | fixed | 349 | 12.10 [8.45, 16.16] | 6.86 [3.96, 10.23] |
| class_1em | refused | 67 | 44.92 [35.15, 54.66] | 38.31 [28.63, 48.14] |
| class_1em | unmatched | 6 | 50.00 [43.60, 56.40] | 28.20 [0.00, 56.40] |
| class_2em | fixed | 323 | 9.42 [5.92, 13.04] | 4.40 [2.15, 6.97] |
| class_2em | refused | 93 | 45.49 [36.69, 54.38] | 38.86 [29.73, 48.52] |
| class_2em | unmatched | 6 | 50.00 [43.60, 56.40] | 28.20 [0.00, 56.40] |

Source: canonical refusal_aware_by_outcome.csv. Weights renormalize over the available types for outcome subsets, as in the unchanged public estimator.

### End-to-end canonical results

| Class | Channel | n | Natural-mix weighted top-10 % [95% CI] | Lift pp [95% CI] | Paired gain over plain pp [95% CI] |
|---|---|---:|---|---|---|
| class_0.5em | g1 | 422 | 21.71 [17.77, 25.89] | 15.96 [12.14, 19.97] | 0.00 [0.00, 0.00] |
| class_1em | g1 | 422 | 18.85 [14.99, 22.90] | 13.10 [9.60, 16.86] | 0.25 [0.00, 0.78] |
| class_2em | g1 | 422 | 19.59 [15.81, 23.76] | 13.84 [10.46, 17.56] | 0.25 [0.00, 0.79] |

Sources: canonical refusal_aware_end_to_end.csv; refusal_aware_gain.csv. Intervals use the unchanged document bootstrap (2,000 resamples; seed 20261213); natural weights are T1=59/512, T2=58/512, T3=395/512. The rebuilt rate equals the plain G1 rate at 0.5 em and exceeds it at 1 and 2 em. This favourable outcome-knowledge stress test does not establish that an off-grid box uniquely identifies refusal. No paper file was changed. Sources: ../review8_fixes/d4_comparison.csv; ../../tests/statistics.py.

## E — consistency, privacy, provenance and execution

### Replay and numerical gate

Source: replay.json; replay_log.txt.

| Check | Outcome |
|---|---|
| Public metric table replay | True |
| Count/type identities | True |
| Reference width-only bits | 5.281303013132832 |
| Reference exact-box bits | 6.65431120912241 |

### Privacy scan

Source: privacy_summary.json; privacy_scan.txt.

| Privacy check | Value |
|---|---|
| passed | True |
| files_scanned | 759 |
| name_hits | 0 |
| email_hits | 0 |
| place_hits | 0 |
| detector_equivalence_cases | 21 |
| scoped_entries | 4 |
| distinct_reviewed_words | 3 |
| new_exempt_words | 0 |
| legacy_room_origin | both modes |

The same Review 5/6 detector semantics and reviewed scopes are used. No new exempt word is introduced. Machine-local absolute paths in failure logs are sanitized; native warnings remain. Page/PDF/font buffers were temporary only and are outside the public selection. Sources: privacy_scope.json; privacy_scan.txt; execution.json.

### Seal, OSF and repository constraints

Source: prereg_hashes.json; HASH_READY.md; integrity.json.

| Record | Value |
|---|---|
| Before SHA-256 | 4ed43dedea5a9de47efc4b16931d2197a36bfb9a4c3c5a9a5894ffd642ce10b5 |
| After SHA-256 | 36b4239b15efdd6cb08076e709dfc8ccee94a599e3893ea1d1b87dc42071a622 |
| Sealed UTC | 2026-12-13T13:39:49.159412+00:00 |
| OSF identifier | Not registered; author-only optional action |
| Frozen core hash verification | True |

Optional updated registration instructions are in osf_registration_steps.md. A later registration must not be described as an external timestamp before this run. No paper was edited; the marker mapping follows the review request, since no ASI manuscript path was supplied. Sources: osf_registration_steps.md; integrity.json.

### Time, spend and failures

Source: execution.json; implementation_notes.json; runtime_acceleration.json.

| Execution record | Value |
|---|---|
| started_utc | 2026-12-13T13:17:53.016930+00:00 |
| recorded_utc | 2026-12-14T02:27:46.234549+00:00 |
| elapsed_wall_minutes | 789.8869603166667 |
| time_scope | elapsed includes overnight gap, user approvals and possible Mac sleep; CPU time not instrumented |
| spend_aud | 0 |
| local_cpu_only | True |
| gpu | False |
| external_network | False |
| local_stirling_only_for_synthetic_tests | True |
| preseal_import_failures | 2 |
| preseal_sandbox_localhost_failure | True |
| original_sandbox_failed_suite_log | overwritten during the approved rerun; failure disclosed from tool result, not fabricated as a retained log |
| spontaneous_worker_crashes | 0 |
| postprocessing_validation_race_failures | 1 |
| postprocessing_export_path_failures | 1 |
| intentional_supervisor_interruptions | 6 |
| checkpoint_resume_rounds | 3 |
| inflight_partial_policy_retry_counts | not logged; at most four worker document tasks in flight at each stop; completed checkpoint tasks never repeated |
| completed_main_document_cohort_groups | 215 |
| completed_embedded_document_groups | 165 |
| diagnostic_unscored_repair_probe | one completed legacy 0.5 em clone, no attacker evaluation; timing in repair_probe.json |
| native_profile_warnings | preserved in logs; not treated as measured outcome failures unless verification failed |
| legacy_room_origin | both modes |

## Every output file and SHA-256

The current SHA256SUMS is authoritative for the canonical rebuild, its new source/provenance files, without redundant history copies. The retained inventory below predates this promotion; the four replaced D4 entries have been updated. The original inventory is available in the report at Git commit 97cbcff.


Checksums cover all output files, including this report, in SHA256SUMS. A checksum index cannot contain its own checksum without a self-reference; it is the sole self-index exception. This report’s own digest is recorded there rather than recursively embedded below. file_metadata.json records room-flag scope for every file.

Source: file_metadata.json; SHA256SUMS.

| Output file | SHA-256 |
|---|---|
| HASH_READY.md | 43cd6ad80dc742368287900252ddf9d8c4750113f5d6d1765f82c8dc1332eed5 |
| README.md | 58ee3c111cd383382f01b01f1942c040853858340d9a8114677b528be478b1cc |
| SHA256SUMS | self-index exception |
| analyze.py | a12695df6e69447ccc67f2bda7942eb1ceda3dcbc99d0c64222c9cfaeef82c41 |
| cache/014c8cfb631d3891bab8b73ac67ef97cf4c245e8b91682fac17176fc3ef043c3.json | c21234abf6a6ccca3af7ab051aa689a4fc5d6e65bfce3bcafd2f5edfa9246f39 |
| cache/01627d3b107000738fe13841159084ddcec21ccb051ab54e41fabb3ff1d28b04.json | 696ade8a3287ce8b886cc54c09a82cba953f153fed3ce19432ad233c70cbcda3 |
| cache/01ada0f1d2f57abf67b0e47ef033d1a5b096a0dbf7358bb413d48e64d1d53b48.json | fdda6722285a9547387371040ba94785fe9281e2029a604d7300bcca9cdfa93c |
| cache/02276459c2538e26fce9ca01498bf1b288cfa258e5cd1f183850bd8e18a0b05a.json | c621b5029f917d008389096e72e88fc48d7a57a9e8b234f7e4f25b2dca81a101 |
| cache/0234a8b67b7d86ef39a87c75d4d0f85320392e17e60cacbec9103d6a75426767.json | 00e5eff6eacb40dd57390d32a169c71065cbffa2ca9031186207a4228c7ff77a |
| cache/025f979e2f3c17c3a2178b9abf0415a927ba6bc9b0464f627185d5224fde141a.json | 60733f3ff48f4af98242574f8fd5971a73964f0d98ceb05cbc54a524c2b60b2f |
| cache/033120413933122abca80ce2e71e461a4209ea9ad5c3fba96f5dc068811a168f.json | 3b7b06672851f64363366183646c5fa8092cb5ddfaa3fcffe4d0172c4bdc6f8d |
| cache/0363e8b184cc881e920803bcf4a548c1598c0e0143b593ab1f2c71f9d798e1ca.json | 2cdfb2d37b3d9dbc6f684e04b6456b09aa580e28cc3e8f6adb3015eae2a854f0 |
| cache/03b56610f27bce136b8b5924f1faf23c1066f01771b1a92f21f04600ee49a75d.json | 3b7446b83cc8dbbddac78c1487232b9e442a74dc6a5cad7419d6ddb2f9fd3697 |
| cache/04c5d15ad4f348621eddd1806afc8881428773621aa12565b806517921ee485e.json | e381fde406aca3b65f7b56177cae0c763bd25af41da9a4c798d16783c511804c |
| cache/04e2ade8a196ac3a787dc91ba1ce01af128d31161dc27db30df33e280a396939.json | 2669121dcc3089107283a528d4f3c8b616710e2ea217bd28ee51bb3a5dc77902 |
| cache/062ef71e800d3a39c1d189441070256483cd55a68020792e6bacb3a834a47d1a.json | 8d820c5e169b857beff949cdb6a5e812cd448efa03c76f7b32080ccc6b318aec |
| cache/06c7e74422e2e1ecb9e1a270c41a6a3f6255cf6c520a1ead9dd6246300ce5cc3.json | bc367e9b170b9a4c40148c2f09c16bc2e5ca7163e7d32d060c40483709761138 |
| cache/07b736c377b6d5781b27916c1448829b88f70fd0b444c2d3fe5afca3769e0c62.json | c73a84e620dec68e98412b5dca324c0238e4a3ff243300693ee76116393f9c8e |
| cache/086152b25b34b19cc0ac19d3cb11bc46190b4e65f3ab9d99c7f72d0b35d3acff.json | 26cc7c4150abbe9753ef6e7b30b0f2395f7ac6f8b784f3374bffc414371e7aae |
| cache/089fb260290160d4678124727bf9ccc0497e9472280d6a6d68743cd92ff935b2.json | 4c2ec8fe87a31ffb1ee5a5c13f6a81055a6d76af766179c380b8158f11b66f38 |
| cache/08c021936bf9eafd098747c8ac63f49f6c5a7eab22723a8d0cfd4b8024fd2742.json | a740b0b925750c24fa4b5ac3b0d7c39842c7b43102aec2ef77327dc82d3700f3 |
| cache/095a9b4b3d0e5bc0b66176d72be4637b27a0ffcfd87ec8487ac04eedf0179af9.json | d6d96758e23c290cf87ed389d900e711e35fe9ed3fde04f17a794a75d5adde50 |
| cache/09add3bdf9e7b8b28651de3a863e614bd4e23835b5f080104576a49c8cd45506.json | 6a4db31fb3be6a9569c2b39ad4dde54359878f3ba586c2c2771f612552be1d2e |
| cache/0aba0c4c8479b78655f8e512d00fd59a121a6fe3116c8296ab7a6aad5754a683.json | 6f03af31532251a6f3f629f737a09f2f14adb36d9e3a9375659ec3031739785e |
| cache/0c60479842b96558e9d4fd47df1a897073dd5180f0d0827279c99b39d519e4de.json | 9cdb32130a6492f9f443f25c00ebd8f12fe0c0c2c1dc91854ee39aea16a23cc7 |
| cache/0c91458b2e8c775ac1774d32c57e9a71b413dc25343316dce12c586090b04413.json | 25e693bf6488785afc488b2eb384fcd22154dcb4b9849a7a2c44806bc709474f |
| cache/0d8828a22f318c2f325fea29e6557d499293f2a46f0e7df56b67e61341363ac8.json | 515f7a80c8df51c832fe6374aa09953136054beac8044a5ccda70200b1d5c7c8 |
| cache/0dcf812e09514313609387b42e7df5516da482707ec20316aadc12b748d333e3.json | ced1e35666fcbed0203e502da6addb2db4b5639af00ae992f9bc90b65fed1032 |
| cache/0df6d9274ef2612e6f3a0d291906f554ed8f2b4f7f36deedbdec8fbaa570bf0c.json | 2384b4d177e26d441e9d0e800c90d9b69af4a783191f81c147bf5d36d840dd34 |
| cache/0eec5632c9933455adb7e0ae180a885969cc4c0ae5262d72c72b08690447a7a2.json | efa50c1be1192d8914e08f9b3b55acf1560a2bb31e600b920f8b96e2cdf3ce10 |
| cache/0f532745448ebc4343923ae32323f37c2d85c974333000241016e272f9451d17.json | d499b5c716cddf8f34e62c4d8d361aed284d67b434cfaab7a9db3b6479fbff27 |
| cache/10033ccefd7dc5f38edae8cb9b1ea2a7de800cbf0f2f4296e7255c786f9d2f3f.json | 308371964105d229543f9cb12fa0339da206c717766f06387e924a56948ddf36 |
| cache/1028af6ec836dc21b5f3ebe969a707b14597cdb22b427c330811135881348012.json | a6bfd74b3ada1b6eab313407a5d3cb6eedbab04db7476f2c8a6364c2635ec1f4 |
| cache/102e95828634b9e24f1aaf97345e375133f3f0694e970eb6bd040badb52f5ee6.json | dd8f93f988cf9b962c58406a789259597d5207f65ebbb8af9f9427972537d9c7 |
| cache/107f45c514fec8518adbd27e2b6ebd66dd8ba77f5a99554c81acbc9b19ea4ac9.json | d50084abbb84c74f35e39d5bd9ae314a97bb0e88207335c648f100a44b894fa2 |
| cache/10c073c1234819c942e5743b7d76c390a14ad74aecf69de805acef3e3f36d76c.json | 42ced35849fcfaa07af469767c6103fb12eb8521f569ad71ca69f33e90babfa0 |
| cache/118e7457d8966250da5a3618f6ad3e7efae50e810b4a23bde07e1f034b4e335c.json | f03d72704206224e18ec58ddf5fa933515bcbd1b6c32437ea35f99aabb321c28 |
| cache/12a7fae61d5b85cb7bb4080da25617368bdd61f573ec9059ecf4d0b2fbd4137f.json | 01c1c96648841f3478bca1ad72d1460b6e8dfd82eee5dd67a086e1d691ee2b77 |
| cache/12a864aca703a35126121453850536f3c576f9344a99dce1ecea0bdd276f52a1.json | 853451475838691ac1bb534c22e01c835f402aa53d4b363d532fadc4cc9df110 |
| cache/13a39e28ed6f79af8e4ddc1c3511433ce0e5d4e23d250be278aacd65d52e34a1.json | 345fea8dfbc47318e0dfd262e4e5c1a600e1eddf7ec6d9f1fb34287f3769e4d1 |
| cache/16718de294329cf02ba98cc0abb5be38e84530bc4e161be3012a356b6d8b039c.json | e192b665627152b7673404b9d9ec99af46e5d85ef02fc0e181725be09cc58c82 |
| cache/1740fc16962d401d1a78a6a0f9281507823f3d11babb4d04278d201c131d077b.json | a20de80886cae3dac31e4f849a154a79096bea737acca23345f6aa0a94c6ba82 |
| cache/174936d94c45ec74a02bdae945722b2799487697bfa5dc394059df1637031549.json | d5cb2a3bc9e8ef8e0c637fc69a3458916258ad71ba58479c1fbc56843574e0ce |
| cache/17fde9f306abd886149f66f9f38a43b6d5805fd23a54c7e17549bb864e3aef5f.json | 96b63a93def900d7342cad7e1ed756f3848676215fb8d2970dd133a3baf11387 |
| cache/184c32b19692c53cff9eeda9df19e428d893526d8bba91e088db030aaea72b4b.json | 89424f6a68f0de1de0fcd3a76ca2925048ee4ba770553602f20a796f7f999431 |
| cache/1a1ccb8faa9d4d6bba7ee0e7b9a52d26c3439c644a545f21463a1a969e146dd5.json | fbd95b5b2429b381c2d5444ac1bb293c51722060bca174a0254f1044a4ae1627 |
| cache/1a495bc0cfcf46c01f3f32418648579c36cc0890cfbe513c67c93294ad43d606.json | 6b97c25903d26e3ced231d065270682791941f561539ee2d812b737ab2903ee6 |
| cache/1b44c911cf79f0c6bdf94d210b4030078e3bcd63649dc717f4094360e31d9c0e.json | b6a6a415eca7c67c0f7b254ff95a81e55fbab456b007307b821c572da646c1ce |
| cache/1b73048bb0bdc858ea171119396a1f6cf6ad6bf6406e24aef2e6e4b3d047ab29.json | 7bcdb9a1dfb5e212a664e5751e7ed2b749db229345f72025275125f952f38d7c |
| cache/1bc8b9604cfeac65793ddc2a84d5c58451afb49d6c198a50e9ac71817f380ccb.json | 1c29126f3a5c9057143de7c1b94c4f5403ea97e0630284369b83b6c32ce8fff5 |
| cache/1c1c733a6390d1a2d99b93c84b866d0163da98d912c30e468afc112d430da6cd.json | b693a5fda7ec0c0d284f92f6f965ad57d90c88817cad9bedbb1128f53de326e2 |
| cache/1cf82b9724c799c3377188541385f50b615e2f7fdae5652826d4caff103d28da.json | 4ddf8a9b53c30783eb30471697731bddaf6c0222a5963a05d412111f39b2e84f |
| cache/1e0e321a1fa7197de137864a4c55441fdbf30cb0901ddf34b509e6a674a08056.json | e8196457fcdfb4c85e6d1d6aa138230c991324c110cf6c6125588679a4daeb79 |
| cache/1e6019700b69cceb10b98e39d746baaa626fa75d5418f1e3022c556c993855e3.json | cd5cdddd1bc165db698353fc65a62e3477369c29100f1978f7b608cee3e5a1cf |
| cache/1e62afd8e6cae514f51c302a7fd4700c3696c8388e133a350c85764d0db811c1.json | 4ee17b079a1f4410e8d5b24dda573f8b1738a82f75dff6a2fcb720f18de83147 |
| cache/1e9a79a71c2af62b08698c77f0bf4668907b091267695b3d12b262307759f41c.json | da7bd5f0a9cc679206f714feac8fd5a2c390e30bd633e4ad9eba876a3a60d438 |
| cache/1f3010617b3d1c9c0d71a4e9916bd6903602cfdfec45392bdfacd7d403c06f3c.json | 069da30796909cb978c9f4ac2464f0685002e31b9fc2a25864a56127373cab75 |
| cache/1f93433b5ec03af55802f541b13355000c08608e51a4235f1ab9e2b94e7b965d.json | e797f9632b943f93e42bf6c3598e60fd2a6dca07965742be491fd3112c2d51b5 |
| cache/1fe8d70cbf9916920d3b24298745a9ecf0370b15c082efc45abf17f4f9af7e5a.json | d4cf8a5a5e52175de5d1a7902e4acbefbe8db731d6bc0b84067980f211c8cd71 |
| cache/20133f02416c335d1aca8b2fc715a293d22e1ecd3be44e2f24c9f229be512066.json | c7422890635fc87998b56f162dbb82ae3b0fb74f21577ac3126e10328fbe196d |
| cache/207b0812a3c0f12324213d858f68f0eb6b2b93c751e8b24c63b3c55beee49a4d.json | 1b58eedf752ec43a03695811ba3fc1e576426bb38e51e551d5fc991f827e9de5 |
| cache/216cea842700b5504e8565aec3a4004bebfdd3f2b7c064c838e5a8dc8e00e13c.json | 65e684126ad5a6653b31a2b63b8650c2ee728f483a464db6e48db75fffda22d0 |
| cache/21b76e97ebe743e87d641b75e79cee8dd47a3a84ff26e8157d7f0d72638b4524.json | 4d75e12d0ee24af8d841cab660f721f5ea19eb567e987c1e5170c57bbe522771 |
| cache/23c9f80df964fd33b8a750fe136ed6551390da539873127a44d2ccc93b0d357d.json | a9eba2e88796c9ff0549bd827c9ba6f1bc38cae231891bfa87ef35eb14891be0 |
| cache/23ebb7ee7e6207afbcc2245cfa3111df7a281fb307937e4a29b528e419363d62.json | 776617c67cd9ef10c30382273b82e63aa7b98348172fe111b70084b73f954659 |
| cache/242a5aa7bbe1d1c27dc5fdeca26267b27c309aa2b2ba320e9babd5208383faa5.json | 2acfed8f1ec5f0ded12cebe45f55e273f6b2f64eff1fed21835e7279473df4bc |
| cache/2479c7ea8d12bcd92723f662a471d9ef94c4bc59f2520ec005d30324e9eaaabf.json | 40e83a9a3dba104f6d75a51a550cedad37151920fa2cc8a988de95268f9ddb92 |
| cache/24934f0508e4030bdf59785a68836a35259b130afa2f118d220e539b4393a79e.json | 050813bb3a48f062634118fa5715ac84f3fab9494281d23770132a0a2602e579 |
| cache/270413610306e05f18998ba7c45f6a455ad564a25caae6fd458f697073793db4.json | a46fdde6714ce853221a36a6fe1c053ab7edbf8192c13c8fd7f427cd81b36f10 |
| cache/274cd06f17968767d94cf7f2ff43fc0b5e358bd5458de0e9990a29970f63d060.json | 413cdc326d15ba40eb2b7c35fd29150614288df09f4f4d42778fb1cee03d751c |
| cache/286b9cd8b09dc773f01cbd8bcb888e2f78090192b15670f4b3f64a3ec0b1ce45.json | 3fec6c6ae8ae13e103512b506fe85251eaf7e87e2955fbbe5067ecc7a9868b65 |
| cache/29670e3385918ab4a8955f65a40bfc6e36e77bbbbe902576b24214eb6c4a9433.json | 7dc629a325494f6a5a529d748660438042e646293150310447230584dce0e141 |
| cache/2a9d2c48769e06d4317bc8afe20ce3a8c887b1f894c506aa96582642d363b708.json | e66d14c23ffb0c6565692cb173d0c08195e785c7bd5be2634197fe0938fe0667 |
| cache/2b2c37bfb2a177aa47fdded38d1cf5337e3d8b4efdaad73aa0b8fe5c37d99d8d.json | 8a26ad70e5d44a910c1961c74ddc7193aa4068bf7dc817a80a562b064f717841 |
| cache/2c4a41493cec78d4280fd831b77d83d9fe7b700605b0e96d32f5e28cc4772dc1.json | 3a32c5d282b9c5ee6a28e9869803a9ecabadff6b11f616edb9eabbb150bd872a |
| cache/2f4ae48c8a54283cb2b232328d7d0814122c5c26c1ede7cef7a9c4fb769b53a6.json | b68dc1ebc111e2d467210458de5b6bb5a63036b2421dc3063523704380dbba69 |
| cache/3086a32dd8c5cc8b144942b8c12b1903e39fb1002fe0833df9ccb6ca1c1be801.json | 09444a9c9855943cfc5d6b39be5aeac3ba9352afbf0d19771ceea4764c07aaa8 |
| cache/30dbce3f19d9ad5fc4bdbff3d3dcd2f432992b71172930ffa4048893746602fe.json | c40e9132c86796794e14bf5838b0c6170a0da890379d8efe25527bd3dbed5bf1 |
| cache/314f5206e986c45bd11756c65b577e43b87531c091d579a391a8819c6d183842.json | 89528f27d7282d611672d1d998dc55131fb593e5078e460422d0d8e594f338a6 |
| cache/32343f2ce8bef63553235a8420c3bc3c0126c831378afc200375149b6b2e2b27.json | fba00390deb87dfee3f1f5560fa811abfd76a5d9492b1b5bd9a57eb316db830c |
| cache/324c9661a743819c615121cf5302e9b850e1fe62c1eec4b54268912c559d7320.json | 5be4b97874637e45a030a8ad2bb4eba63bb7ffe44939ad31298ee7118c353471 |
| cache/3270e4da413b632ae1461db768312e624072a274193ded7df5eb1d806722817f.json | 9b8a70057621ba2f7e07cf826d5c3a299038e56cb25dffb29ffb056da8486058 |
| cache/32e38177180c3a6b3897a117102a5916f8cc6c632f08d63c37a142f634a27c62.json | c057a36d215a771ac68fa35e0a9a147aeb0045d24a556b65d4de09b4c6d6e526 |
| cache/340798406748f88a5386b713b13572dca64842a23d9a442bd49109b7d67c6258.json | 160bc31e2f3f9555dbc7f5196c49196246baeb636aeeb0a8f26598f126945e59 |
| cache/344b5ac76a2b3d359271afa52e0b96f8fcc5301c25cd11a45ca8660f3dd96683.json | 5c61b6fb6001af92902656daa00561b56742b8826431735e4c8a61942f899934 |
| cache/3471d01f8e007f0598c77c28bad1eacf799a494bec548e242abd5bb8727f61de.json | 3393c944d94d7f1138808e8642b9f4493ae5528b1822a7463b5a3929ebe13f2d |
| cache/357d607cb8fde4189929993bdb9c895d1778dccc3492be2e2943d8646c3fae22.json | 31243a49ba0a43a299bbeb3f4d007764bfb93dde1caaadd50a1dd34096f0fbed |
| cache/361c8509efa56413359991eb3622317cbf8dc660e8522583df0d0e9106c4b1ad.json | 53697db703773e8b648ba36ec6d3aaf43d5766169e85d108008289320cabf93b |
| cache/36cc350a61c6e8ced6743c11982a3b67e5e76f069c2366aa7ea877f6995a4f00.json | aa0be8955c3736a48ba4f4866e2965fe14588c7163ed8d336a61d512f8229096 |
| cache/36ea7d41cd5fa4f2ad8039ba44ef561b1be714d16bb105309e39658ae0dc98f2.json | 1bc6821c28c77a9e70f5ae334677b02a9ad74d9b76ea5cf80dcee232a2ad090d |
| cache/3924c619fc6317811b38e889f7283b7fafdf472cdcb7370b79a091c700505980.json | 5859e4d64e3ab135988ec1441f470d4cc24a865eb8efaa44314dcbe6975b0677 |
| cache/394e2b12d99b6f0060057ee80597292b334be4e4f661f3d7083335e8c7da128f.json | c33eda8e5838c8ca9f523643b1b9a3b0a760ea3cb08e0b85e2b7ada94cb4bca3 |
| cache/3993d1e99512c07c409d57beb70713abb46fb60f6de548643b8075a6a2776100.json | 1b99c983f118f8e04054042fdd55cde3f8f670c4df96b93d4e12c9c9a6fbf65e |
| cache/3bf6960659785950ffcbf3a2e2e77e1d9ce95e4735accc97a9191b9091f720e8.json | e619145fa45e4b266fd4f7ed299ad96e076c5741e06a3830f202365be3cc4d60 |
| cache/3c312f26c27918248584870f066fbae0a41791bb96c2d20800ebfcd7d45dfa7c.json | 5003ad3c8f53bd9f234da96084e2ef7316280331d170ac3e9ffb6b0e5d7e8ab8 |
| cache/3c642f5496218f2d86c93edfbc3fdd0a1d4c80fcfa628d51f3a50c8d0b475a56.json | b9b43d753e3286bb5dbd6710a3dedc63773c88b42254436bf2a098704eb794bb |
| cache/3cd179f4d035e1c9355dd0e28959ebd567cf6e40a26c0edec8e73a853f5db91e.json | 54343be2cefa6ebb404bf6d2b9bbc421b91d047bac71b3a3dcf4f20f739db5ee |
| cache/3d0678078fb416ddb4e362236b53d4834e06e5c9fb2d55550c9a3d52ce12f9f0.json | 9b5aca74a8f6ff0406ad8c601ec4d3aff12bae092926d45b239a426d37bf9281 |
| cache/3d65108c544fc364f2b1e3a347059ed94b7bf5cd79d62f92477dc3d53aa50080.json | c710a3910e9237091aa9501b30a85d2459679fe07a1d4029c28fdf5ff2f4e4cf |
| cache/3dabbe97e3c36b8b346c77dfeeee0524924458137cdf822674682cd667a45b67.json | 27432887e5ebddff5d31d9b431c8d4c9ce7ad9e2c7d3e582fb70a317f40ad674 |
| cache/3efded011817fc2d0877dc2aec47bfff21ba2b54bc7d6073ecbb84f3a37bc801.json | 90ed799bdae71ebe1de35b8117a63929373b5281df18a5ec57207fa44262d4d1 |
| cache/3f0286f23479602b0e7b155dcd518d8421826d483a9f6b58105f731520407b7c.json | d0a1807bde9a7c5bd028c7ed5a26302f28d301ad740d74554988921214583dcf |
| cache/3fbcd13e768a75b9a48a9d3176e8ff5a751f9d3a1d96e488d488f1e6218c2a7c.json | a03064bbe52482c18a76a83b7b2c92ce533bef6a35b0716aa66fa93386963210 |
| cache/418dd45d3123f0b36ced2e0d1a792b09b4566e6ab9e2194f2d9552abc9b6512e.json | f0aa5afa5fa46d2901a7d353d676fdc321658e4cc4e537761c112647d981717c |
| cache/4267dae2b7deced313267c99bac6e65413dbc1e7b1e93ef22815505a639ae36e.json | 60beeb37d396a527b6ef22028a27c544b01f2746781106834c40db815492a4f7 |
| cache/4285be431532d88cd6d1d8f593e78c2419539abaa54889aacc337e0df37c7881.json | 440bf51552452f71603957e93cc5ed9477f3e273f50bbd16739103110e56f67a |
| cache/43f5d15eada31777b329f2079e1ebaecd7173a1b869d2e845c1cb27af4a35b28.json | 6d1ab1e46e04970a52e580c988f80715566da0d311475d20c04bff3c51104650 |
| cache/447aba66316ea416f7f1a45d4c7768c466dce39781687c6205713ef4fbb4dd6d.json | 5fef2574198a76a632588c6bbbf3f4ef5e53649ced044260b689a720674a2587 |
| cache/44b3bd3210c4e02b0c74e40aaf059f369da28b4abf61ce90137d18ba0ae58265.json | 0d07c0d462dc21b92126c008fd49440f453a67c288b483b5b38cd29f0c4e3837 |
| cache/45a161922b550f413116127af8071b3121d5c697526d8fb85b3f2ab43c1e1fdc.json | b4cfbeb03afd683d863bff7d1d6688f1d4b91f66909effa961b076a1b9d08e8e |
| cache/46eca45e7df10e9612a5695e083c9287db14edca1cb8061e26f77b6ad802702c.json | 9a0ac7d568dd423d840b773195725d468d865f20937678ebb416a48b32b1c746 |
| cache/48aa4d34fa4eed5f84f400f3804dd8b6db56bf2eaccccc0b437fda3f9014844e.json | d2846471a263cff00c23f6c0b6fc641bc97fccf7c842ddd6c49f8fd9fdf37674 |
| cache/48ed96a0ffe0bcba101a0de4da87aec3ab80c77cecc053e7774378c263857eff.json | 2663702fc665aba9fbd507ba96a392d50699fc61629bc977dd023d2f64b68341 |
| cache/490585fe29267a41421be712125c343f2c0b78fd2340080787e8ee6c83d1b766.json | 76de4546176475942e43162bcfbf9b54c6d4d19b10f734499af473e86dfdb36f |
| cache/4a1374b944ad9a0ee1548b9f78769eea39c95eb4e53f57ac2fcc969ebcfb8725.json | c8188a77f11e2be96c098afa6fb661cd87525e5c69229d5ed993e8b132c61fd9 |
| cache/4a51e4e8be7b0f331c354c8a595f3e2fcc661829e86d868d917917ad90da1d53.json | 10b819508be65e16ac5dea3bdf9fe52afd24c8380216d26347da66e428ea2b83 |
| cache/4af76fdf3305ac68190ff5df8b1229d84d8a179bb5afa8c0e7eb5d900171ea26.json | 87ff1073f6f6938d118d0703d4458fe29f6a11682e1188f4fd1963c0be28e437 |
| cache/4be6a83ae644e6c9035e231c9b1a5b19b1c7ee8289da77f93a8058c0bd186de9.json | 3fba5081558d546b638cfcf2213c4d2e076b021a43da8c74e2159e77ba05eaf9 |
| cache/4c5e093a6b618ed23b001e06311471c93e7c17dd54d6ade748514665a4234cfc.json | f3f0821aeb30ff2d5bfec2c727f2c5cb1fc56155d74c7fd019518c04bde61beb |
| cache/4d14f388752647f3d145616744091a5057ff3b326a2e520052954d93a2db8fef.json | f4f2fd36ae67f2de593ed8391357e446d731add29c879606b1d370edf8ca86a4 |
| cache/4d1ce8b1c17e1161734625f832d994956b2d255d85a8ee74ef7342061933b0c1.json | 3da42c7af5792e504a77a3c0e08cbac5c97941c0960a514a0079383a45351b59 |
| cache/4ddb18c591e66d3f9cdcd5368a26f3b0916493ff2d8edae8beccc7b59c83bc6a.json | 0930bf335df7a0b3f9a90f149e355f3dea200442f72f70f4f8f268b9e8b190de |
| cache/4fe82c3fcf648a96b394abf5b4dc09da86cc103aa400237034ee5a98b3a9aa68.json | c587a59a517376da06e34f3fce38f5654ac8b165b66efa825b56c50d249b427a |
| cache/50009fded9328946ef27e7e69473f1f97d2e777970b8170bea0c4820b3b7e017.json | 34bcd5395088f0f2399f29aacd4f77bb4a92c902c0d0f14d4b2ef45994ee92e7 |
| cache/5004aecd6daa1490cb43ae56ba15622b15c7574a042164136373155fd53963f1.json | 522c91572a2c908a0719a7d74db0e3f3ddf8a235fdf58dc266aea96054902a48 |
| cache/53e3c03605d2a69d215f5d29c40a6bab12712ad696bda98274c30fafb3cf4642.json | 2bc36d47b1f8d88b0f4d27e114a876a455d8de64d5a580b362b02930d9a63ec2 |
| cache/546385334c96b9a11d12ed04baa83e8e2786c0e355c883406bc2194de530a27d.json | 98e724dbb50de103c4133ecbe56df7a946c72fe45ee6d07f8fa640aa0f106dc7 |
| cache/55c42b8dca429ff1e3eeee7f23e27c26d3a600a8a4cfd44ffdcaa54521da2666.json | a6f7b795242819c9ee9a292c64d07874f7fa207901402997c8c52b24e78a5489 |
| cache/560e8f152e23656c7fa4536f7f15c37e920491a0a783b1b54796f042a65f467c.json | db715695087f47cb8215f93b39b54411d88863b97449acf31611d9a5d364b3df |
| cache/57018a39c6337ae46c5575e3ad57053b3ccb5eef055e4a9954569a0fb51c7de7.json | 7eea41e4f247a58b5a0ddba5d46772a399d889bbf8ec62332f6a02c43df4ea19 |
| cache/57d532b85152c86df09717cc3680f47c7f4800116357e83012ba57665f07b388.json | df418144a44bea197be6bca157ed5bf18dfe3c3288f8b51e1d7ef10d105ae4f6 |
| cache/58820b5fe3f8ab2275fc92c4ffd6c7bc50be0fc39e0d6d32536d21c0320d7555.json | 4edc11a8e21d231574368b769fa56475cc85d76b8672ce150c70c6f2121f6f69 |
| cache/5a23f7e9abbea5cb6eba36d0ace4fb41d63cde56c141b6d78ede5ae50fac84a1.json | f77af7afa21fef3ae70e8b2fa0e78cd8df500bb4265b2f506b09eb2819b62cd1 |
| cache/5a4eeab94aade94de95f99b0c45e2a4e5560502e285c1162db6c4b3023e6f5ac.json | 57835641c79596976dad34355595add6c52ccd1e057c4f14a04b27d5441a40f5 |
| cache/5a553d69429e6893683f848d3f09ba64844e47710fde61c1e605a936d5ca3116.json | 534e7b03f75b15e8baf6aad176123c7b5467b79bb739ffa4e9fe55aa7c244bed |
| cache/5badc81286df9e8f0cdfc327cbc3328ae908a725dfd230ad91cdca4aa92f6250.json | fe3249ec1baf435ace509cb72c363e2de68b6d5a000f45a0085be0aa7f4a690e |
| cache/5ce28e803c622fbb9ad505acaebbc477c6fe2e6cac5f9c4d0cb5e2cf3a74e30d.json | f597e838c34f5f5c0525acfbc4f5c4f86531e9ae7b5e6fc0755f3603fa50861e |
| cache/5d418f65f7dbd9fea53236325c2304b5039eb2edc03c240af6451e1cb6514146.json | f903a5a99e6c0f1accb8f4b293f4f49aa8aef5344be09784b16119c004e98086 |
| cache/5e1e793bcac3c8f28da68e57ec7577b8820378db8f20cf71e6bc7c6e4851ffd7.json | 16dc90804debdd73c7decdd3703bf7b73ab07a2ca3b61d81c68d7199debe5cf2 |
| cache/5f0eb9219e38bd4e52c2e398855d55c4cde061f6964d7aec3f5c217d0b4cd625.json | 248c46108be6a40c0377ea76db3cf9153d0a9ea12530b3d1608650bc439e7f65 |
| cache/600c7e8f14b87dc664de99da7868065ec82d93b3846e5a0c0fec5d8b0f8479c5.json | b9e6fdfcdaa7127d1d7fa986fdd9725a9bf158700a5855bd546a4549badec381 |
| cache/6026e24bfff024b677c039a69953d790061f01fca3f6297607d27a8c41e292e2.json | e95b868b7f806e5fbb0f8cd798188b9311082fd2320b3485bf3f25facb2b6551 |
| cache/61a3b6032c5374d5a326670797a0747fe153af653e8af488e1327fee768accf6.json | c8254ab76e60b792957bbc2cc0fd4f48c01ddd9f02bae7a17bf04dd46051a8a0 |
| cache/621f2e0fe3b1da6a6780b2f843b28c6cafa2850cfb9147eec9b34a39c8a162a5.json | 77e3507608142a7760878c45eb72ae73f0458053ccf568d96510fba05d254ce8 |
| cache/62d7f4fbbcd51e5107b658ed749020b6e78eb5c823e9e41b87596c6f5e5ea37b.json | 5bbe88939bcffcb164f9b40e5a588ade89d7532af8592c445378bf6734a60a9d |
| cache/642dd8750c8359b37df8f47494b5ecd9b23a1b0cdf5ded987925444453d30ca5.json | 4e90be6654b6e79c9eddbf28a1df3bd73ca79c987183fadfa04d9481579f5e03 |
| cache/65f7870d9c1065019b7d590ec2abda4ac387baa5d46f5e3c4c5e917ed97c2c14.json | bbc77b733f754d8f8c057382100ae50e440510f4c9125254cd67cb760b1ff48e |
| cache/660a0627dc0c3f8ce1ee8b6295944cf6bcbdd3a102ae32a433330b830f1481bd.json | a2c330424329f17168d2c58953565973adfb26672ab8bbabecba32733979750c |
| cache/66101af2a07e1c4caf4ccb48b1c2cdab7dc5536166d5338bf43d37f9d85fbf04.json | 5e4e0b904290a89889ba3b66925ba4dd9b51fedb7b2e11c43d0cff30270326d0 |
| cache/6666c4896048727515002c335234cc8aa4b70e6c6c5993461957d21bd0097938.json | 2142c6004557b00b25c7ca248271eb4c741cb10815e7059053538df67ddff669 |
| cache/67844e54c696f3703d55390dce35daa228b2656321561a16c11ed3a06c218731.json | 395935ed8f78dfd64e75752b5c8817d3b6357f2a33b6eb5f3c2996a50f1c3921 |
| cache/68877a03c1f2d7991f1839c15cc6cbb0bc2eb27aa7cdc5c2cd558e88356f811d.json | 76165fa93fe67c75fb1888cce320f1f1ac7011f200167128e7615a2179158a93 |
| cache/68a02a7ad8ab8e20008c538dfae209bef5ef20234301c4fb757e4ccf6e867d51.json | e03a7d3450dda65320e8bc67b76b656c0f5fd7c40412590dd34b93f0e1ed75d1 |
| cache/68f641bd113852f3d77138f2815875cc6da12f41501dda502be2bb7cb8490ab7.json | c1ee8afb5482f3229c8288dc467820c52867bf50989e836e423b69b9b85a4e92 |
| cache/6b314d4f2e27a7d8838da107e99a6474fe90128032785b37cbce71140cd4d23c.json | fdf9dc48987dca4fb84751892a22ebd8a0e5952b7a56654cb1e07524a2c08371 |
| cache/6c0c114a722658c623751d52bd1c406c3a4255d6adf6fee6c856defac36bf823.json | 4edf22ca82b2b83e26090b8d3932615289321f7d23cc578c19d6b72adfc34682 |
| cache/6c37fd8ac4d6036a4df9d1ab8e12c146ac3134c9d1ad31cf92b1ecf2d73a3a29.json | f00b3122932bb3569ba34a71232987cea8c8e0fd9ff6ae3f89cc7647d8f5e342 |
| cache/6c92d4bd93797c54cfb5c6db4af57cc044a75553f470ed687baf0869d2b1d11d.json | 30e31fc1b6686ddd21d7f7ff2adbffe8e836803ebd6d6482fba3d6acac7480d2 |
| cache/6c9d67e0c15123f3978a4374e50e5b92ecf911b93ce9059bc6b53e8f8a84030d.json | 9e846e09274ca8f22c9cc4f6361c909627599ef1ff79dad9c812f0a850268dd6 |
| cache/6ce8bdfedf8d1bcce81baafa85a1e58b7be04d6f3ab61137de9a8504e148bc4d.json | 6b8705abbd14045777b4874dd523381bcebdb76c01dfa1696d67049379944687 |
| cache/6d5574c5933d079f37e5ec9a26546c45cbbcff5b4d889e911492034bfa7e2efc.json | 7903336d9b42adaa39270f0a99b686262206306de09e3d71135dab7b7ac933fa |
| cache/6dc07cd9aa80b61e2dbfa475dc55d9f17f3622e99f14c9062849517dae8bcd42.json | 51c6f76494841c7dfc741a163dd4c0c0874f6e2ac9140e370bcc1d1e2d8acd11 |
| cache/6e018edfe6806415d4ab927ae10d6d3fcc892092b2de6cfefadd0a1f88cb006f.json | 5380e8d0df7efc8df6d6a0b070e9f1b39ce4dea796d07a3019fece2a0168e976 |
| cache/6eed5d20b3a61f95c296d5beabeee09c239a3abaa697f7850893cd64dd337f6c.json | 9f028cd1dabdc30a75bd212d3d155ee34b2764306159474a7c072e67284aee24 |
| cache/6ef3ddb62a8befc395ed09930d0d14325a2337ccef36e9ccbfc9021dc5f4f6c5.json | 1d5538d1264e36cc6d47efc97ab33ffecc51f0b653913528b3806fe80be64ecd |
| cache/6f40a21b41e9929c29447e5e127e6a86bab00317e550250d3624c763c68f13a0.json | 2ad473dae3a12d97033cada86d8ab3e4095119c1724a298b015e726c507d48ad |
| cache/6f5d26705662db5f5fc91cd2e5f5ecec11bc7acc83dfc643d55318206d104cc8.json | a4155b56b022c35fa35a19920b2f615c5fe5fd2a33d5b25177de7b9fedba5a5e |
| cache/7089b68a0210c4ec7a84df5c3c96980b669d20b4c633c90df58517e6bcbe4fa5.json | 508fc7424b163e7bec276bc2b85af123482edccb02c94d3247a93744bccd1161 |
| cache/72a0cd4cf7fda250241e52c258e9466244416a1ff17b9b67cf7c592801fee821.json | c87c8562f4de9ba074a40d1fd4738fc07428f97dcbc716ff554db01ddff46b99 |
| cache/72e0558b58ccadc6f98b9c5997b796226e563c4ac0e695c7d1a4e9bbccf7236f.json | 37e20cb4d0382c1ef3cbc500a4c7618575487d319189fa24b432ef35ff122b7e |
| cache/733eb75c6ae86e044d659c2e2a70508022ca09e405107bbbb6722af60cab347a.json | 48116046c6eb58230b63f74e82b242def95081dd8059bc9ccadfd31cbb0a725d |
| cache/73520b8ebfa98e435805d5cf0c946393be01bf265b9ed8ef5e913eb3905c9291.json | 16333748c7c0cf025c3933a45a10c4f4073ef68efa2f5e1158c4d5c4841060a4 |
| cache/743a9c094d56bccea5e71048edd2ab148b697a5216d682f7421d62cb68f94ac9.json | f96d9648eb6b8d6a79a7b41256b67d5d41f7e1b50842f04014a3114495384023 |
| cache/7518d45261c86e3a5d2be13588032aca26fc99988e633ef2c95cc10ddb3c6997.json | 2ec5f00786f08fe2b5a0401d701e1971d924f5815c536afe21e7c5698f648642 |
| cache/759f384b32bc5dda1de3a5a2a93ef0a3edafdacb186593d98f4ac5f6d8f83d1d.json | dd880206eea294c1e12154c37dfdff8b9a21807cd491de2c73342631144a1cf2 |
| cache/75b761df04b2cbffd1fe9b58f52b1e2772dc6947dbd4b9906d9847867eae0a4a.json | 5c369ae00aaf731cb883e74721b0f80521a62ce1cd14bf2e2a3b4c30c51bb13e |
| cache/7622004ea6181b11f6f70d916ef6840b266074f49f84a379aef20e0ae8ef6215.json | fc960535c752a6dfc3feb7f3900d1531255428a3f8033314c8d62b68fcc78c46 |
| cache/771b0bc6afd0656480f598cd157a72152d7c08d8d619ab5ffe2a60d2c752f8fd.json | 4caf8ae7c885b7f7c29d17edaf4c97d79d3be64d09e95834ed622b333632b59f |
| cache/7884867596cb9eb422b1c56ce9b885d38628edf0c134165928d448a2deaa8a55.json | 9fa73d411d9575c2d1c194ab6c0c8d886ea3c0d24f032bca5c81268e18c30c27 |
| cache/78f9564a6e3c3e98edff61e226d9af064eb31e75865e0e2a787be6dd95bc5436.json | 0a4c0f7b5899817262eacf92fe41489c3765fe6dbc4e8ab322abd244e56e48e6 |
| cache/790fd5903cf36f32a5930239c61f5ab1c2dc1af6ad19347e48f7efd4039aed6a.json | 1f098e715df607c1103f850dbe09a5c438a6c9f1a633705bd9e26b0a1af43102 |
| cache/797be8876fd624a77861fb82ef9e484cd1605132eab72418948e49b6a371c9d9.json | da6ca45bbdb7a9bc6e5f4c14f57d1a2730f9154a6d59f5d26663dcbeb5bb2d4f |
| cache/7a591bf2098c177f27cad7b97117e41765005760be1bea2baaa4d3983687f997.json | 57b00327f2fb7de5567edb293e347100b54878b07b37cb74e9b96f484036731d |
| cache/7c9d4f78a4dc0cf2cc5943e4d673d2dc03ce9690173f892d23bb6d242c00b57f.json | a8647001c3363b0d4254b728cea267d1efbb58455ba1ff31c571819c42baf8fb |
| cache/7cb180c183bdad864cc7440a77d9bb19ceb2c44e3d6e70b674ee000aa99b3b74.json | 7fef318212e625f311ee71fd24491a4272b6611ebec2afce52321ffd4c025130 |
| cache/7cf86c7959b0ac572de331ef20d4acf4e19848903bba78346615a80c1587575d.json | 3dbdc606e1b9bcb5ebc46271ead3351381b6dcdd1a3f6f4561738dda76c5bbfc |
| cache/7dd632de19f402a8887e9313675fd0da2b284c3fe6b2abd83b9e4d622ff86424.json | e6962a3d7ac20f4c229c19539240cb68addc713ac07319ef40f11ad87f719a35 |
| cache/7de84b7d25a0919572bf15a1091820b209512d699403865cfcafb1171a914e93.json | 35b7225a15d999e15a959127a595315f6eb8f8bd5a7797b441f0f20c085f4e78 |
| cache/7dfed31e08c8bc66a8ecb75b401dcaadc61e7f1e088c986507e0274964e38c70.json | 9f7b3ce237b631be313bf1c3ece5f97654dc79d4b93385bb233193771e6e54b2 |
| cache/7e855a5520836a12664c5b70a5c76721b18fac8ad4316cc3ee4a9fdeb26fab6b.json | a12aea051cb030b54f466bd57a3571b3011f9b70f592ef031b6e2e3d8e07399a |
| cache/7f823f1f986f1bccc0855fc40009c1aebe9c21a5a162286861fdc8fc76f47f07.json | 3cfba25376dc468177d44a98f2baddb1042b7c1bc7006d9def94f7e92f44622e |
| cache/805c7e18c13516fc1ecf0f540966338b95b2e259cfb6787179834718c550fc9f.json | 2fcc0e4037b7c0564c3a4e67ba04c16635dc8c8c75867a010c71b73bec00993b |
| cache/80bc01d1bbbb47b81052bdee0894f83f7a11454db7b3326264da2b9caffee01c.json | 3153cb278695ed5d82e2065118ade71bf9c62686aad87ce40b7c269eacb708a5 |
| cache/838a6f5c9f10d687c4c020b11b42a072483842ad9571a2e67da7f07e390110b1.json | bb1fb0adbf5b163fcaba1fd2c83fcbba1dc6c15eb59f668931c37fd309e159ee |
| cache/83b0551530129f8438827eac6b3105a3df4943223d778611acfc493fb39cb276.json | ca2714cf27cd50d0ea7d540b2dd7409366f900be2f99efc2ea6a0a7d71aa4e70 |
| cache/84285aa1837e5fa67fe2c7c2d199c41349273f640f1811cae121d5d6f48f710c.json | 57f8741a2520f94f0279ad16d8c4239787827583de4ba5a8f2ba037eff719b12 |
| cache/84b6aec8d33545928b5d8aa475a87f6e64538cdad0c35bab4368d701472e790d.json | 5e8271ef257e38f25e9cecca0ab8e9e699e02f4463e6dbdacd6a2cbc9035430e |
| cache/84cf68e1d237009ca79b96744a2e677b79ed2335273cc73caa44c8d1792c7004.json | 43240e1edc241a5c52ff5b942881ac4dece28c08345fd460748628367cd0abba |
| cache/8563e51c3f87ff3c1ba37d2cead1fa1368d4014179382672fe66849dcdaaa25d.json | d32163b5212074916bb09090deced8990ee3378c98239ef5d482e3b7556ac65f |
| cache/8570d5b1e241c658a50ffe78480021c6521a22b178cbabe2dd71f8fbd3a804e1.json | 4d72e7a1ef028ba03dcbdb56982e9fa11dd94ac8ab8664c82a7f295052452785 |
| cache/85b78f0e1f0ff33ce66ce04b4d8cb4f21b01ab32b629f7f9659dac1bd9a1b2a4.json | cf00bcc3c00f35c5cf1b0193afe98cb7c91762ed095ac25eb5a27ee96f521e89 |
| cache/85f4e91faeb46915e262756a3bea75f2a0c30422c4a0ea52a082d40dc5231f40.json | 036a84b2f6ba43c533f8b34aff8e9b4d9145d532dd171762fcaa71869c94520d |
| cache/8731ae08e81fbb21c03586e4e4914dcf68f22dae4d1d108aa67c78a71b221169.json | d5a4a82734fb27afebec837edb8c8986213e09e002918836cd5521b180ea0027 |
| cache/8814f1f2e342d0e1a7dbb65aa8782c52ad7c1b61979620a56bcb93a240314552.json | 206f8752adb39a498774bdf4bcd0ad85d67a1e974741dab90fa7e215e105e26f |
| cache/88395adf8329aac1f72f009b55b7af21e6c51f6e57f58ccd9ed4f73ecbfe50c8.json | 34ddad851b64e9f9018acb8a18b03e0e882b82d3a15d5169279da7f192e5be49 |
| cache/8a01f1694017e58a5de594adc6d4181b9f7944db5c3e92a2cae5377ccca36d2e.json | a8b5b7a6b552b63775617096b47f4dc2bdbbe3a3228c6d655ef1e6c14c21216e |
| cache/8a021880b4a61e6df67c6c28a2ebfaa19a4034cf85309ab233c27690c3680982.json | 22ae2eee1cc0c06c298648a15b1ee2e7c414eb9c656df29394b13e5f5a20f97e |
| cache/8a03cf14ae6c5b34c0dd2ac07a20eb7435cd25a8047761dded9051696ca92f27.json | 51dec295cd68100a64f71fc59685d0ea728dfb5905d0ef516c8d332bee4f45d0 |
| cache/8a940219c66d0302f85fbef4b6889e53bcef149f0da432b2b0a0e59f453ef9a1.json | 9f7f7953874cc5c0144384629041fdbcc09da4ada9c0be3fe2727498854c1357 |
| cache/8ad0179b1823c46d563d3e8d54e52d5f9c4f965848878fcb6f660107fcfec35d.json | 82cbeafdf8fd21b027280ae7589a0f63229ef4b7a93d974510446b6cb0b9d274 |
| cache/8ae1c7c868cdeb8c01dc0811edb06cf8c1f63904a4a70f4076bb7ec093648bd5.json | 8f398fa0bdfdcc9c4e017c8b5a42e8df020b81ff9665815e18791795173ac234 |
| cache/8b06107d535c76ccf625458bd86aada73c68c9f2bcbd5dd69e7e79465cea6581.json | 2c984c98a6f041a343ab693889a84e6fe7aa418c908a0232deeb02b171d5c9f9 |
| cache/8de412edcd31d152e49c747563671e8e2a424c58f1b51e82d7e7eadd080b7931.json | f1a06888155799748d2391393efd8dd1273e3328c093bf780405875891230d34 |
| cache/8e3692732b49eef0f6f8326e93224b1792f3bb070b16076ec32afecc9cb13178.json | 8eb4ccca2f1b377889b7af7a1bdd6b58dd3b34647aaa59b6c967770c9de4e326 |
| cache/8f480d9eadf5c968b5c2ad427c1e405e880f66a3e33a73ad54553c730a318c1a.json | ba319b83fdf8f32bf1293f95e91f69fed9335860aa79913dc4117f1555bb43f9 |
| cache/8f8918586084d20e7cd3c6fee3346b96add5b9b2fe6fc9d60c720d849f8a473f.json | fc8cb960e94a2bbe78a20ddc2bf135d10916074d820f0e920d10d14e124d4ba2 |
| cache/904279000839ad8ba33e89c7fde0b24224d1d506e548072345a5e663fe91457c.json | c4bdec18858eb8aa870d0e1b1be251ca7edc0a52e9df8b521bbd75177c626e0c |
| cache/90aa57a2dbbf5505e7a62699eda52bcc4f25d10d994ef9c428096d1bf675bf67.json | fd2c43fe5720fd060e7c736ff8e19f6569834a65f94ec7c63d6e2543e600f961 |
| cache/90b7a489b5cb267038b221f6db64a251fb7cfa6a6d091e0806659b090dc3a7cf.json | caf1a24d2850fef9d61611d6d80807f6f0245cda97ec4b65ecc68adac0d59beb |
| cache/913e6f6c94ad61d8bb1477b918f5e11bff7d720f52d5e53856b3c1d7ecbc7ce9.json | 4edf1403f16c88898712e401df1996785edc2d9f946a75670e539f55d4494459 |
| cache/929ee0755f7b722e2eca711b1677c15a1711955739807e050655248aa1d55f1b.json | 7d17f367226e788ff79f3114aa52f5eaa636811c9529e898a755369b2b60068f |
| cache/930de82009d8c805eb98c2722ebce4bc2fb4554e2dc0ca4a0b154714faaf5bfa.json | 4def1cbe850361aef03d19dc778825562ff34038815bedfd8de39341fa5b5a6b |
| cache/9349d13651bef24fe80aa50baddf396a05ee319946515879b5988cb1d8e7736b.json | c79c685ba3bf13a72a158c853fde62709f3633b945ec6495c9ba0c4a3918eda0 |
| cache/938bd31fe72c4a30bb593e08397d238fc9d13f1db3278b80e327258c7d7bac58.json | 48342af38c3540c3ecec43669d27916c26df2cc5db42d64d52e50adf56acd473 |
| cache/945d7a5eaacda337cf2d3cc513ee5d59efff84b7549f7e7a39b413d37d018cd2.json | 9e39441556ffb7d20cbe0945d7bbdb5bb3c5a8ea855cd97a4f91591cdbae3b1b |
| cache/96061ef083023e73d8607bc576c57b89bd363da2e32d8db2f187da6b7142364a.json | 3aae7da167235f6b63cc25769c01f4cdaaae83416a5b8012fef3dddcf9fe065b |
| cache/96a0f3395bf5b6bf0d99038828adfc0b985359de5a0a3a531750ad6dbb1f8a23.json | d1903c35a8df18777927dbde9fb85a636341ff728cb4adc075a6689275b0ab71 |
| cache/989ff2218694204f4f14cf464158a9b3ab56403a5319cca856eddcaae0c167bf.json | 19cea98f9121b2683e891dc6a4835fff163eb44f213c5c066baa35199a18f6a7 |
| cache/9925b7017521e43084e158904a2fc6088d1b098a5f3645dad3362f2c7469bef0.json | 5a17512233d7f52f6371aad1ae689396c210de74af2b5666b8f5b92e787e449f |
| cache/99901a656c2cc9b022b151d8a9dec630c49b9209a52d7bfdfee6cfe8c78ddb44.json | 738511ebdbef587df3c0d4c2db2a62046c1372434f7b42e8eedc0d3ff232a2d9 |
| cache/99c5e4d7e8310224b770d3e1e3d8bc8bf8e6447079eb28c81ba6bf24c2fdfac6.json | 5ed7cbc92f8b7c34d3cf15e20149dec2b21b1fbcc760182c2dc227ae31f09317 |
| cache/9ad0fb8e006ca7074c3662300900b6237a7c16cbd2fbddb5f895404bfa02863a.json | 46ed2c958975fe98df533987f3d89ffae23253ea3be7a1632a431301e8ff77d6 |
| cache/9adad83abc00d98fa54c7a910c9f15eb4629b7605517b9c451bd9bb6d8f9538b.json | 77570753e6b7bbc51bf96bfb8b3cf44cdf98465c130a5113452f738f52dd2541 |
| cache/9ce5eeefe4d56ba9b12139cddae117b1e457f42c7a00e6c8862453936891cb76.json | e1604626c9d4715e936f879b9a24979c7b8a2dcfc910e5e87af16fbe98d63dd6 |
| cache/9d105e5e4323915fa732f5dfe84679129124c111bfbfeccad9850feada0bfc7f.json | c34f86ed5f59435d680e3f53cbc5016d22ded2e1b520946dec1fef6db50dc6f3 |
| cache/9d1297aaf521f3e5d48e49e7c1ac6a772fb6c2e41ff93d48387443af30a3ab0d.json | c0fab79d1a5e22d0a157f102fe9960945b06a4a6730fee19772753ebcff3fd0f |
| cache/9d80f97251a96322decdb181d718314b5490d8625311770526988546525ccf04.json | 1e626823318292b3025630542cbce28e8f3f6b0e69546fdf675916ed8a8d52b0 |
| cache/9d912135f73b4a2781d34a4e6627ee47b52d3c6775399e87f0e75c5da08d0cb6.json | 971e2b9b5bfd4e5de48ad16713a89a3080f7b3dfd81dda933aad42011f51cd50 |
| cache/9de3a7b5271b62ae60eaf6cf56eb1a506f96538585cc0955b0a92d55f57ef64a.json | 4e0b6a7deaba2cf36d19e2ce37f68640dc031071485d25a148e2913f1364ac41 |
| cache/9e0bb4db576603ab04f41fe4fc523dc505640574c036dcaa89da264a1bd75d3f.json | 605bcd5c9fd4e5df8b069ce5da71b5c00cd4f52e58c86fccf55c081aabffc4ac |
| cache/9e1fcd22ec6183429ddec9c37dbca3c6252fe38e8868a94dff97c41ea1a1e761.json | f23ad178f09beeb0b5fb86ebee1876ddbaeb656c449e84701ce09208e7b59a0b |
| cache/9e539306fd8a2e746d8caa65ed0b83206180c9fbfec94e5e8cf93082ae377838.json | 47dc51bda69578d1a96033401bc4b1aa2b12dcc3bf7b7150c8b6d9cdc548d6d5 |
| cache/9f42d3e811a2b6aa8377922bfbcd606d30fe484e374f37a87b5b911ebffc8c1b.json | 5331ea4f787abe53eca18b59f1ac5fe4147149073fc8015924a766f5639ac2b8 |
| cache/9fa5c6cc421c1bd792f3935bc3dee5d41057363789c81419d825fdfcdb6246ac.json | dbee03a20f196a47bc5ade373d4379d55717bd1d2253e74c1ca4ff86e4cc552f |
| cache/a003471ea6a505eb54881ec414d981fe6cb59bef2e8e7a1b51a48674772e8d50.json | 86d910f8f6e2a63c29e321610e9277cacef3cb51fd6d6ce1adc8be15a4ebeb59 |
| cache/a03f77a33e81c44d48abef2a43a546610a0430e330f6af769cd78010e6ac1827.json | 03db69669cb1e54a06a416970a1bb79b56d0f968740915e1eef85ff9e779b8c0 |
| cache/a07f95a30d019a5c8e5c35b8c2600ec2a016c7c1d5fe00a81880b62e062d1b13.json | c8d5f2b5ed90d30a23c358dc878998c529c702ad61613c0d9e77d78c72884bb5 |
| cache/a20c51bcc3d5a40411c6ff143c0ee5e6b73e19dbbdd8d78e3363071273ba56f8.json | eae55cfaa7a1f737964b5e6373d5155da013ce486d3bd1ae540d122a73662126 |
| cache/a22ef0092d6fab7a309916777b39f1629d7cbb627e0c309983e5da229de764ed.json | 8c890cfeb6b2bd5c0714380bb7c8ddf39b504de2f370586850f5e3e21b0a6c98 |
| cache/a2f81d7dd59e679ff0afbd2c8dd0d16d8c0ebf0eb6b127ee4e20b6ccfcf33224.json | 7737fa6a397d07421dbb010c0e4c675bd8ec8cc06bb25d203b1787b74e50d58c |
| cache/a3ba8aea55118270303ff5ffe761c3316f3e695d571e5d84c6209019a5a5602a.json | c7e2df2b9374a657b39bb5b8ac23eef7af2807a4accf91280273631907e21ea4 |
| cache/a724ab26a285cbb45e0e72d4650d892640f40ca41c2878b7bea887dc1cf61141.json | fd7fc52b9fdf0f115c4da1c20bdd8fcd11c30f1972bd8ead2b9fc800b96f92a1 |
| cache/a942fb0f6c66cff17ae36348a78e0a391324d91f595d20c7e7a54b996a4787cb.json | e158cd69903733a36385d958cbbd55846caa42c7cd01a82b7c528b83bf959511 |
| cache/aa181ce389ed7d13472f56d7bd0f97e167e8d590ede6f04855145e62550a5a60.json | 46a91c8f6bbcae650ec48cdd7750605c7a118a43229bf6799edcb47b3a6b40d1 |
| cache/aa20880d6b2720b784bbf5a96b4b70f0e70d290abd4471222c474d686ddc3f7e.json | cc835fa553b5834ef53fda47346d7dedaf52fa9d60c233e7eb3385a9e9213005 |
| cache/aa390ebc412ae21bf15af61bf30ceaabdf14f00299937ababa469f93943dc4fd.json | 63f584fa26bfcce06d3cf54ed6cad73f56d9f8993da3abfd67a1a76dd9e06493 |
| cache/aac45ded49b5bef4ffa0350262a8e1bb86fe31264c7569471f0c3b2e920f5276.json | 465725839dbfc80360e5514d7763d89193790d08513dc9b99a19ddc5e98f503b |
| cache/ab0a46078d90ac24a6519f5061e31f2cff385e06a201f9ca45003eb94bce84f3.json | 1a630b529246a90a0ff4d8d4b68fe0e1bf9bfcc723520168adb4fff9e2e8a9b7 |
| cache/abb4438c2103a0f9fa87f631e0771146d9e782c71e5ad9ff22d8f776ad3d484e.json | 0360cf80f4bcc0ea71dbbace3c0d8dfe693308c394076408bd72ddd80ae1b413 |
| cache/abd9738a6e47d3c0a7cf062ed334fc36691ef8f62f46ded012f88d33c5f35c28.json | 7945ded49960532dbdd6c43b0189445812539fbbc67e8e58a9bfeb692b350d50 |
| cache/ac33db4c3a20bad7328160e33b6a52695d92e34a33e9c420b795ee9b1050634c.json | 30a3e0bea8b81169d57015ffdabb3689b397e77933747577ec54aa90ea595f04 |
| cache/ac84f68a1b7d7db5db06648bc11a35bf4933b05450091e702da706b5abdcefe6.json | c3146b40030da770d477c26ab611269eccbab4a4d35767eedee3cbc9dd0f5dad |
| cache/acca015df4fee123016136b2f71b09b7dc43c09af19bbad9bd53b03c78e1f6c3.json | 93a14d47f3af545b6ed42a8f87439c6321d4f9b3ef4d5be434117c620eec91e2 |
| cache/ad42ec65adab18337c4629690b854348f665eb74d9a2b56de6a1829889fac09b.json | a1a44fda80fb1b51ca6ff842670a6728c8a791ac81893842ef7276559a6d38c9 |
| cache/adcb48b491fda1bdf96bcae0b1330c5db9e46891e9863a29c35ed2b0a1e214e1.json | 6268f5e3b660f089541e6c120e000648519a8bf615e46f26311738b9ff9e4170 |
| cache/adedf28c5e84da1167f49d6da804b3f7004125284c140329da77e0f7f53dd385.json | ae70f8a58b7e6760bea201f5a8166028f78dbb2c5f1a44f888987e32da7e381b |
| cache/ae926fbed094b5b3ddc48d43c00cefa89ec1fe53646d53a71fb79af8b3b50dfd.json | fa8b4ec2c6fc6a9f99b33a35eb301bc77dc355dd7549075e95c10183f5042178 |
| cache/af079011ffdd2c5d8c7b225e1b543f5040e88438f2edc8fa3793ce3039011269.json | d6852770872a7768786bfb50c7600e117720a1914933ced79b5a548b557bf288 |
| cache/af99227f6c550494622db3ec428802f053e6cf33a9d80c69dfe9b51dc3ded46f.json | 8910ec5911eb4c1bf4c87bba5d9977e87ee40eb07fa4d206003adbc7a8700409 |
| cache/af9bd2581ae4ff9b987c34b115f0e248628d3f4d4fe16f4aa944700e781f8e57.json | 720d62fa36a82dd08516802f1947e12314658894ad136a73a3de550aba5f7915 |
| cache/afe368aea2ba7881a993ffb8ef6760b61ec2ec669259dd4a4637faef58e19b5e.json | 96a243b3c28a8ce173743b999517156c47d49a8d76ca7ba4789a84b49c3ae42c |
| cache/aff5171b5a9ce06f868ae36be194a23699603318d273b40ce5a32eef9212735c.json | 5ee592a1a232b55df9221c3d37dd0f7b90cbd152ab0e6b7285f65e90321099ba |
| cache/b039c1329928337c5447b83677377d3d2d7c9e65913d25812d7ddd9a0436dc81.json | 902e2e771baf475b40053e4513b9bf0f830199d64a52c1f3d76a95279580cfba |
| cache/b041998d7c270c775b2cbfd12d1070346ea3066181734b8f4c0395c77e4afae2.json | f4eb7363574f34da7867c5d661e9dd6c6c2eab1d958d8e7637323c2f2b788fb2 |
| cache/b110628a1484473f0b230fa4ee7a4a35619aeacda652961fad4e6facb8813078.json | 24f768ccac3fb9074c6aafd7f8575e5038651dbefa8171a111e79166e38d1399 |
| cache/b1d8e57ed535536227ac560583765dcd401660b089fe9123ce7ea358a220cbc4.json | 105fa1d5057c121b867ea6e1848f523d4c8a340119a42080172b9b13b4c06a73 |
| cache/b26629abc19cf623f1e9b0199305973d5d448e3ec86d5fda064b84d526c45b83.json | 45b1c3a16ffe7ba15fc064c3489c2c7b5260982ca56e61f5ff202835f60f13e3 |
| cache/b27a2ccebb3d4c5f779db79abf550a70033bac20ed02c8c5a2ce06b6b3c67529.json | a48c4c0175d60621659dd999b7b832f772bb83aab3b371efd49bb123e14ef78e |
| cache/b291a00ca69d5c65d34385bb11e9334b27f5c91333f4fd6408d38bccd381df5d.json | 58dfd551347ca817a6dec746b7295d57b4831eb8164405651adca7c7c2ad1dfc |
| cache/b2e5d052497d3af4e2f943172f9664c6151c447a897db5a4d19dfe0feef99d86.json | db429521044efab5c3376b6fdf1ef33642bb5a3b6d0be7a36289c251a5a2b2b8 |
| cache/b4820dd3663c97df990dfcfe5278e160407320cf5fb099fc485cf2c83d1e0f40.json | 6ea6f7e95e49c905793853d142dfc48872e56fed01accb3dc0836a30c0aaf073 |
| cache/b509c7fdd2a0197487ce63641e5322ab68e1265ca87ce3d234b62452bed9d9bf.json | 127d21eb7e64277fb0119c9e5ec67e43f9b2477c21f548ee39ff2acdfef524b9 |
| cache/b58d78425ed5026652cb3508ac5f6402cc94a28a9c5dae5a1b4ff0fa08f19666.json | 746e6641abd84d0262bbd0aa930eaec53f0c26054866cc815a93d4288accb88c |
| cache/b5b4f084d1a1b17532d6508d2342ce683bb68624f6c18f999c4160415064d793.json | cf90f8c15fb0e96757c06e42c5003d6d1d7f6eedbb50b3dd305733ba61b9bc03 |
| cache/b616dcfd3714715bc086f6a858e612331df61ce5c268d5b3654dbb4b7644ba94.json | 4b69103c9c47cfff4239b79862156e0f8c676fda667d8afc97fe18b19514f61a |
| cache/b6285e0fb703c3936a363f164e0d4002f465a3b0ce9e026d9ab9950e64b4bcf1.json | 79638f5a77d1f34f43cdabe3c77160eab67bd6ecc298deca674b456fc25f2818 |
| cache/ba2360012ef3dca833168eab17cea87dac21120e051533755b9491e2c637bf8f.json | 8a0d8108373bdc425e496d714d30e37a904802520c48f2f6c04a6f0c0172a92e |
| cache/ba5180bd099f5ae191f854990fc32e2792a1a0e9a393c0f39b9dd735597ff189.json | 6803d88c59d570edbada4ad92d0a2d9b24692cba760b79ba81c96d0778471561 |
| cache/bc7d2ba9384ead8f3e0ff36fd8211fd1fd07e1da83473d21c04a640b33e3d3f1.json | ca638a3e3b409b3a2d64a3caa48ce13b7fe60988c04b955d0abd533235ff523e |
| cache/be62f550cf550aa8ee8959fed0b403ba24aea01527f56a0deb5e0d4b8bf7f976.json | 8c404593b1bded33e0b5742f279eadcda6ac6a96390e24053bdd24ca4d0e4901 |
| cache/be7dc21de05041269d435395aacc53e81e4784b8d13377a9f31413394de14089.json | 3da6cbc861b69c904c6bff008b650758d6e7cbaea46fd222601e420855f6a732 |
| cache/be90468a3e9081af10aabb3da4570e4a95a6772fff561147fdba7ccf37b7368d.json | 575221022cef71dcc104b07862cb7567a406896b1320682ea075a58059b04df2 |
| cache/bea23ab31cd9e62362553a779acf9b660a7150a24c88b7ea2cf59d996ff6d43c.json | d71d5aed7bb1e1c22f688ef9a13cdf1bd38c75a030a681e5065f168b74a31a4c |
| cache/bf64e44830d1f1b556dae2d6e360a589fb13d4ecfd994e7ed6049df3b7cae4fc.json | dd1cf3a86214080774027f785f45056bc7c3547bd0170ff8551c180d868116bb |
| cache/c03382011708183816268dd75fcfc5a72489a3b687503cd58cfcac2bedbdca34.json | 271926ef4f7a18afbd0d352d54ee43eda9d51889a43c71126bd18dd17a03820c |
| cache/c1cc889d1dec445149b124203cf18199c22d23529c5f628f4979229c36340edf.json | 5c046eefab5ced4a19323b6f7bc1b04c64af4bda7c0f5c7df054c1bc5ccafba1 |
| cache/c20ac3f374d351c970aaff964766244347593b26f71359c1954398bbc37ef6c1.json | 585c6d2c23a079ead4afed46b21d9b24a8b924ce2351ff1704aa6c2f588d9c3d |
| cache/c24c8b3d6191dfb08e8587f214b74b18e2adcc00d45091452149334b2e919980.json | 4f0435d918702fe5460d3efb4a7616aa73248857542b65891f6edb27c9b6a566 |
| cache/c43967ef21681bf94906062230627d4db17eb7684ec4d35451ff5307fa723033.json | 06e1cc5c3f65fdd249f2863cdc8da0d3c5d1e62cf1b42cb35cce32728cce0a58 |
| cache/c47aa3344a14f9c80c701142f305f1390674da87fe81038040ea404f3c6146bc.json | d5f7a7f2a5df68fc839840cc6821fe2639fefaa06ecedd60b6241e8d9516d25b |
| cache/c5dde96f855be77daaefc20e62dddac87c5e73c9c3ba89f15916638febc6fb90.json | 58104a2fb0407cbf816ade683cf5ba6c83404bafff40ca7b9b7fdc01888aeb12 |
| cache/c6886d18726503c6ccd797f0db00fcf0da192fef38dac51197d79568feb8e37a.json | a372e95d993c1f95185780d8487296babbf139d3d55bd2090518a63900624ad9 |
| cache/c75daac605ffdd2d22ec1aa7a5c91fa68faaba46d9599fa7eaace527854c8a33.json | 35cf5cde79b0e2f7dff0fe72b7111b154ec418b896f307ddf4fcebe67daf2fb5 |
| cache/c840358797304dd2e4ee24c90d043179775fe7278f593da3f155e67698c7d7c7.json | 85a8237af98354e3e80258c9d1211c63b066ba3830176a0287ddd3cb4925c9f8 |
| cache/c9b4884cc0f903805ccc009df1e593a79e3ce9829f856788acda1278a3b627d8.json | b082926f7a258234ee6142614ab59a246ccdde2a83d98f538aa2543919fddef7 |
| cache/cb8a6195e5f8fa1922cb5f75a37c9d08b05fe3d2d97bda4ce8611be319f05c72.json | 0f84be222230d0ffb647b5b1998adc1013922597b3051b6b5d5aa333bfa5c1c6 |
| cache/cb9f40b1cda1367080aac9fb8410d4c5e8f01b5ad0c200eb8d1d68e35eb3b11a.json | 5aa77ebc969cc4b7cdbb5992078ded58086fe7f33b6c4639d54e4d7ccee777aa |
| cache/cbc98866c5dd29ded7d676f185d57f82d979d7974be161ac20b9c200db164ec5.json | 75baa4b97a4f857e0f143687a5df6aff8d104c823ff4a36e9c7a89a71f2ae38e |
| cache/cbf0b4357a99bd799a0f294a2da2bbf730e4cd1ccfcb5671a55899074243627f.json | 339bea787a6cbf5ef2b5838f8f80d84583244a179d2823ffb4717436364e9b7f |
| cache/cc84abd67cd20a5cc91494b02ee8426935d938eb45d36dfbc4b82b4ead93cbb7.json | b1bd8bbde7242b80d7ffb447369ef52d830f1aa2f79670d3e3380aa303b1c494 |
| cache/cd4bbfc6a23d9216d87b63a2f06b5e581d5a69b042babc21efad2353d58485eb.json | b867f18a159c81016fa41a1aeaea37bcbc593ff14401ebfa6fcb0098f038df9b |
| cache/ce30f1ad5518ad2ae46974841dd125f6f7263c1758455bbb967b48c815386a56.json | 9f7a92368498c1c491c412099e038952c3c141014b58f1cc9b146e3512cf5e06 |
| cache/ce3a877143be3f510656a30264b808387cb2f7659487081c62775ed9dd0c512f.json | 614908495a9f52d58ae756946f11595bf788e2b0878f8fcd4de81a3d6b53db9b |
| cache/cec23144c9fcb950e72cd419030286f641397ece26f3f5cb9e37efbf1b4ee696.json | 91e8afcf6c0a2bbbb64da1b6214d1122d5e36c9984b8a1648ec48b2867d29e89 |
| cache/d14ac93acbc316a756689d59390dd797e6bcc51a23a805bf02a368418def856c.json | 786e8d3fe71ecca44a1e1e3a89f29545c6b2afaced154c30f0429b07399a8eb2 |
| cache/d18aeff3d360441df4fb73ed51bd7d126625625696402540b56cdf64874588b9.json | a151c08dbf3c089d1757bf266ad48baffc8d95793089666e5066342cd03f4f6e |
| cache/d286e362757c5b36e4e009549f74dfd57e125c7fd51017c4d836aec17642c68a.json | a91c99c256b55119d938c396d58a70eac77e5ef7b111d2d983e837dc7cbcc5dc |
| cache/d408a011a7361c0aeec8d9f37eaabbe51e33c40b07ccf17f1f4e309146f2d579.json | d238cc1808daf951e1a6e55b0b8ea50943ffb9116072a9b3104dab645c2095f3 |
| cache/d4bb3796001d9648b4aa22a0922a4136edb56394e95d6f7645af9d635238412e.json | 690b2450f34592ba01dc1c7ec86564288c444869e15fbe7718060aca4d03f5a3 |
| cache/d4cf631a845d025a484bf28d4b449355cf435997b6f850e4a5c5aece21eb2f1d.json | d133e6075ffd76cd8f0e0b9a8acae4524840acb3c5ef1276800f04a5d7ac3bdc |
| cache/d650c3d57d43a9b60bce037bd66f32620d4872bc91172fcd5e5c15fc0f74fab7.json | 8cf519e898e275d89bd55d3a8c033e1ff95bb3154b8e7393fe34440f137f4ffa |
| cache/d6be8db47cd645469ac2975fd9e75df5b0740af28a0ab134b3f3950be3288bb6.json | 8a92e2235bb9eb88b767ac44e7c590356337046cfe4cf2ea18e3163a89cbc825 |
| cache/d78f0ab528d12942eb877a2a5bf7ba761ade87686a5f56a29f0772147231ef39.json | 8b6e7ec9bfe791edb488e48b86f78aee7a237ea1597dc8a571f02e5482a9531a |
| cache/d799be1c6c9b2b8b6368edaa0f9c184935b17a8c5f303e2374494ae48552acc9.json | 91fa4977f09d8885954d4873a4b9265d4931c794e76f6c95a072e794e6cc5e03 |
| cache/d87132650be681e7478aa86dc21a0e21541df3be6be1b07f48a60992bb2ad818.json | 2f8d3679552a01e4564ae8365d34fc0d2e304fb802acbb94445b0344dd3fdbc4 |
| cache/d8b490d8d2c7c48e23e84c5dbde0e089d5fd9f20109f271aae32846630743f5f.json | 53ab58d10c3c1dceacfb170bd4b3fcf6668e4efe286d08b0d7402559a539ff89 |
| cache/d8ed173c4afcf0231140cfe76849b7a171960cf672ce00cd56f63995cca5e378.json | 7feacb50051e6e9805b88c99bca26cd6561fdd3494a9d43703f723b1d22b7227 |
| cache/da7d3f67eb71c9c48df4d64ef476b6fa386927f3eeb6546d696b5e2add88b426.json | e63273532eae3206e43352e5d6f8cde9c2de768deb06d85e4138de25ed0a6a3c |
| cache/da8bc912a673a837e0e18cf23cbd83257e6cc42fe8f2ab5c018ae4d4ad3d1c7c.json | f9b5bebef5e056141656907157710da31dc9e33b8b01207bafcf14e185f1e37e |
| cache/dab8957113af4c1fd0e83535ef372bb2de54c0b94a53c12e3632519b6dbfbe05.json | d6c6bc36cd273615c3717806b4b98e2ab122d2b9f12192aadff02518e0da048f |
| cache/db2e4c52d2221873d2cec340637a3eaeb118b75dc214acd3d93f5749934e30e1.json | 104c4e8e28018fe912f92eb82d4f67feea6698d1622c113ecdf394d0bd550355 |
| cache/db4c1ce37e67804818279fd327671263b970809ba995019b7a37d0e8b1f671f3.json | 47b4a81c7109525c856ca9aa44c0bf957541b59f7c354ee364b67165e46c7183 |
| cache/dbdcbb07a21cff4632c62ea641c3307f5fef0201bdc1ee3859fcd207c886b678.json | d4b7507ad36c4a4db5365661bfce068c366d91780b96718cf0d93db7e6c7b9a0 |
| cache/dc6f8f011bd973dc7b870f457b57069d4716f95c0993ffa6687737688dd66013.json | b020b6ee09263c839c04d79e2f181184da2d5e435fb20dc4b66fc56bafa9d85b |
| cache/de27ba3deaddb551b90e4577f6a6f75cfd71b4d322e7579b2389ebd0b6d10c60.json | 646e1ad3dfae7133ea46d7c72f71298ee80ccec3c8d92b092e26d15dd4bf88e6 |
| cache/dea5c7c926035711626a367434dfd865011851e9550873051b89ce18bbcb6524.json | 80f5dfdeca950d9b9f5858e2be7e52728baaf628a314cd55ea7583c9ed1bdadf |
| cache/df90a68c710c28cc00dc2be2e7da367cd92ece9807233045acab5735712d1712.json | f3109d327e1205ede61b9838f06d8a1cda68330e4a1dd2496ca9daf3cf09f0eb |
| cache/e0b3fc07951343b40ca762c7c1cd8ed9a9ed091ddc2263cae103df8a2b9cdab6.json | 0e3d85b38c7bcbeec21f6163e5a45bb1c4905a77178b9adbbf90c07d712cdfd6 |
| cache/e0e4f8957c86389f9285f62d8dd576fc0e1eb31411e5118276e74f416d9240d3.json | d908ab5a694a23b39646cd806c8266fb881032d86034d36126e9a7988a8e85a3 |
| cache/e18ef45674ae3abd85ed5bc91d4cb21aaa0b517f6a5b348c84de825abda99fe8.json | 4493d09adcc9a3ee8386af5ffa4e6f35671379d73ba9ce37562be9789201c34d |
| cache/e1e6afaabc0095d2fe2eb20def1218e3abd76264395ab1b810b34fcd6b798f30.json | fda597abf325d55ff0fd26ae11f1e0d60bf048e1879cec6ca531ed58b0e8db10 |
| cache/e274a019d49ee7cc7934602f6e26d586b6c4aa7cca73820c050a26c7b14a82cd.json | e5f07f86f50ab3f8c611cb62c03cc52687e1f06cd4d12c1c3b544253202c3073 |
| cache/e2e3c41fef1d1f0743b1e9bc0bbf638af0b4e5daf8850180a3d50a16201dab65.json | 011b47180287041aaf980b55a6e0756d99e4c064f8a29ba6215e7ce364ee227a |
| cache/e2ecab102e4ce19a254905535fc7093e27c3761931478f16480b077fc8edf943.json | ec244f3c83c4bfc47024eb7fd59b298a8f690fe7be455a841264a017f8cbab75 |
| cache/e417de7c227431997a75967d60e4140f2b802466f04ac1081de188cdfef9c665.json | cf47d97f57d65d9fa67ec4a5f45d5dbd79e8d221e1c65fe272e0b69a13400c2e |
| cache/e4fac28a6c593208541dbb28fc60b0ddf9d28965abd62fc94c60bb5f81153d07.json | 20b729a75d8a278411d613b826211bffd240c60be7a96f37e1f2734479eaa5ce |
| cache/e54fb978c1536da3b7cea9e3135865416a27920724338ca01d6860262a4e9651.json | d71cef6d514e464626979d029302ec1d18594868097d23ae53bbe6ab53cfc9a0 |
| cache/e65029835c680fc8f0f6d32576f82509aa9b94aad9026e1d91addb490aacb6d4.json | 97a71a2d5b2656393df6b493d8fc9ddde6625dd88ab330c9d65deca8b56174fe |
| cache/e70ad16ec784cc402197f2ce41dc129c4a716127f8d9ab62afb5329ddacb088c.json | a22af128499830082b998f35070a6a390a8295a4d6a0197c0e91dcefe4f7e485 |
| cache/e795064529e993f38d023ab8c9a41464d4837c4c25b809a640df0de45167db92.json | 675e8f45e7aa1aba63db73cd0709705dc3dc28763231074ec21da8572aa5945f |
| cache/e83d088f6e81c29a5e17a1fe09b138f45b29c139502d595a8037dba7e2d75c27.json | b7ff68b04a881a983ef8c0783f590a11598b2c3d1f06e87b02e8a249c22c0ce4 |
| cache/e8e9ad3717d1dae9b56739950ec09122c1417ed185eee2642a5e8085caaefde4.json | e1a7a7b78781fcd0e4dc4f934abe7a7d6394d1555b86592414ca2e5766a066b9 |
| cache/e984c374a351e8ff8093fdf8a2fee5897017ad5a03732b21c86ee78f71ae6074.json | d038b8b477043f5f3c4634c2b95fb6f732762116421ad9cc3fd918ac29c685c9 |
| cache/e9b68e70f199c4be1f31a0752ef3f77f6d23dd65ff8494c9bb2b341bfb6c1d01.json | 37140e65bbc1670daab8b77f880dfb4ff230b5fd29a374e5526f38de8afe1be5 |
| cache/ea154f4ba08ec0701573e049c5634a7ec190095aa186dd9a044dd56725c3ac4f.json | 983d24acdab787349830bdf8071cde160675eb9bbcd4dc6155170d3bb513e547 |
| cache/ea657130f90b87a9f3f4bbc2e2afdff19e1b36330374ad6f25a978f79de9019c.json | 74d6566c0cda1cdd59f5adad2bdc2eabaa51e40d46fd4e9736b84c5dd61d0a0d |
| cache/ea8d801f0e71ae6c3ceeb6fdc4d3bb052190126fae25895d5f542d72a1434c99.json | 717252a0277f82ae2c117792210f9f6b787d821bf9407c61e6ce2eba92b547ac |
| cache/eb9627c80f044928195bcfd9777abd225a8a59acd6187e1db195ec539873302a.json | ed2716db4452bac206548cda5c62c12e8598399b8111cd6ba6e0fcecfaee92f1 |
| cache/ebdba9a2f9600f312b1dfe7e9b7d96a1be8173a18d698afd89efb01af3be7465.json | fff71dc768d9bb0a672147911d3f10784c02f4eb09222140a40d0ad8912c5e41 |
| cache/ecaf14e5aa0f5c44ed412522263398a3776d5b5ae6dfcd0ca5c44e787196895d.json | ef753e9a569b117d36639568496ab529f70e4cfdd8d639eb4318ab59f276b081 |
| cache/ed00e23ca24d02a8ce05dc270b8cdf89356c67586aa61202171d0dcb4ae86cd1.json | 032879d42f8801c3a2161db1e37a716fadd9f6519d826f76e370be6897a967b8 |
| cache/ed471993c47f3ab0912241ae764cbc5364bd994246c8aa5afdcc4de859c7ce53.json | c5bdc993bc042171f85332dbfa1a247d001f7b7b46092fe0f5f361142c0ca7fb |
| cache/ed6be234b91ca72386046ccfcbc5037cc9ba658318784ce570e0ca5b42ae4d5f.json | 4997e74813e52fae160a5ef4b8b565f7f152ec50d0005f0c7c20893eda73299f |
| cache/edc174cc85c93c8097dddb74a449d494900fd441bb945ce63562b1f0423bfdf2.json | d749fe2811a400d837558b1e3f518cca678cbaaee4dc7ec37a3a47a4e5dae249 |
| cache/eea8bc14f81ca64cbe6dbd1d6fce58823a662a3f4e5a36204828eec253c05fb3.json | e63c0467458421d08b304db990582a3011d7492014b5771dfc030b725fc7dfda |
| cache/ef0216d9faa604d1dde39a4b120b9bee0c7a6262750239cbda4fce24a0b7c50f.json | d4f29ffff78049713e4617b572ed464d64af826b8eb1b43911eab7e002b0f62e |
| cache/f0df48bff0671b3534dd572f942966d0155e6a34d77c995c520251c2e6586ccd.json | 683bacfd084cf7009f9a7c63d8f37521fda0accbffbb52070d1e526eebe27e13 |
| cache/f122956525c797324888daa7bac11df302d73bf7b823d09a9fdc40e86a320c67.json | 257bf5808e6a78a19a24fafa159b553e7425e90b7ca5c54c9d73ac29db7945c0 |
| cache/f13ce64b217c8f9ef682c909ea2c9b60057b02a09992128b126a02c55ddbb7a6.json | 51257150553885e321d3b00dabcf460b485bd1b3c4281b4d1bb205bdee87432f |
| cache/f5671f664dddf4b5deb45aa6bbca15733b70ef6f3eebd7b1e1eeae01a4e9139d.json | c9f6f303cb64b29ddfe7522d9ab010adc883a13fd30426f9701510f029bfe485 |
| cache/f60bb51b49d912dc1d9111ab65217382a4f581620f950bcc045af60966175baf.json | 3b372168a357c14b03b721cba5356c094b8fb0949c0227bcab9dd928da80fa33 |
| cache/f7230dc9ad8bebf5fd1c3d6afc10ea93066cc6b7e19d4be9368d49c1c0633768.json | 368cb4bfe9727d4b48e63aa45574c663c4650ec18aaf2e223140cbf6e56ed203 |
| cache/f7a761060c24bcc0c196de09b506e61c55c3a64c79e36552adb30eb0fd4dc30d.json | 6bce8cc1022da6f848c0ab3f7e648880728b6bffaf84c35473161f87302e916c |
| cache/f850852737710a7f706d9b2f4eb110eae57ca6d0ccbfd35f82d0abe27c642145.json | c71fce2fb08937b37567255952f460216c3c82c271218b797a7e52ebc9139ca8 |
| cache/f8d5d49292d38c5ab3499a581a46530d8b296bd341bd43b3db32fa3c4b71ab1c.json | 4e36874f3b1b5f9f78e71fd93ce22997e3232d04ddba154633eecc347bca553e |
| cache/f8d9acb0f42386af9af3414a9d99ed5177b851e8d19a98e6eda3eee8eb0ef3a4.json | 85cf7c79119edb2eed637f8149b92bf44cf8de5dbfdaa34dd9b18536edb13445 |
| cache/f933ed041ecc4b2daf883a218170d3dd7284fc9cd48e47761b4f387010fca8c6.json | e528fedca8c6c9874adb3f576afb0a01306426ae01756b9202a4337fb5102931 |
| cache/fa2c04955e6b39a953e0a407c5c2c9961d2fd4f20f3701448f77dfb5e28a5424.json | f8c46df524e56a6831660e8ca5adfaa741bdd93f5126a6c975fba3850fff7052 |
| cache/fa70a7e8d7b8d04971dc9a6b5b63f8457b4a113bf8607cf7b8fd166e5c8b8175.json | 3a6439c6e845c18236116126e62d61f010e636f57f8e3169ba84cda10e60955d |
| cache/fb7e81a86aea1030a9f546d16bb114e3da594f7d00a9b6542cd57e6c1f67ce13.json | 9766e4e1f04abc8c3512f728617026fdf60580b75f43628e468acf8040a93d81 |
| cache/fbaf81a578c1d561fdbe3d304c46b5e5c49281dfd2ac31fb7807611248af192c.json | 669f5ab3e7f5f73fd0573a9e5de39f9c34b2aa4702f0a9cfcd92b12d56ff6e04 |
| cache/fceab7211ee2341efa9dd8a73b81abc2e4e6eedb017d9bd98760e90606cab7b2.json | 523f91699e263e56f3191c88e3f6eb1e3a31ed6e4282aa04da046fac3fd78c4d |
| cache/fd106b5101ca05370a7a85d4aab7a52932a2d6963bf4a2784579ee8f240673c8.json | 3095997ffcdcd8868fe0b3e67a02664c9581dcc6b991fd295c66893b18b02d28 |
| cache/fd881c509fc0279534b38839886ec725a7962816865fdab1756fa8f1a711a418.json | 1a4bfed8e303a244937b4a09e58fd7f368670c2e7d4bee8661dc14d9771644a9 |
| common_fixed_membership.csv | aba2a56679703eba6c93e1663b1d81763fea6520e3057dfcc69e31b5bdc0747b |
| common_fixed_rates.csv | 411bb8140136189a25cd28be89687627ccea24f5d1de7ea862bb80a577e31f39 |
| compare_metrics.py | 0e17010bbce955061d4b0d22539bb0f567b73e19acbe709d8dbb9511e0dd982f |
| compare_metrics_log.txt | ccc4e3099f3829d379f7ec26549b95da2e2965eb304fa75343e5dabfdbd9442a |
| conclude.py | ef07e2924f433caea25f104715602c2841674c35fb5b0a054a974c39461ab3d0 |
| cost.csv | 0639393b5c0b80846ba8717fa576508ccad243427e9081b06d3524ae9f031cc8 |
| coverage.csv | f19637e7f16301865441afdd8fd64a3c5d6daea255d778d043ecee3721a677e2 |
| embedded.py | f5478b432857d57d52f214115b753c4054f805929616857672fa31453ca62bcb |
| embedded_before_resume_log.txt | 3686815de23312b13fefb9835507da29c0a048f6ec4c5494522b34794d3642eb |
| embedded_checks.csv | cf53e63e910b8790e5de265bc663a306656886c9e12d76cea1e77a9ff0e9cb08 |
| embedded_end_to_end.csv | fdcca3819c16f38b951c252bf9236f5b66a19c0fdc0005c9e7d0cf5ecb84e980 |
| embedded_execution.json | e21cff90c8d14d4a253c9955127fd2d25ba49c4da55b1c14e8b19aa5a8470a96 |
| embedded_family_rates.csv | e438308921da2ba84f5d7ca92e2152eabf73d9cd1a0582262dde5cc1d6059c1f |
| embedded_feasibility.csv | 455b993e2240304c6a0793a17f4d243d3466934e1295673257c74f7bf5e69d46 |
| embedded_log.txt | e0a82a96fdfea742416dd0de93e136f084c56f1d02f62a81364109297d516062 |
| embedded_metric_difference_per_slot.csv | 497692b8a9623cb695d5231b3bf9375a971ccb8048d75cdad6e9e00918ba646a |
| embedded_metric_differences.csv | e6e6064e3217b287a03cc2058e5dce22017aea0b53f875ce10b95e0357a7ca85 |
| embedded_metric_family_differences.csv | 351294b8f0b00c1426aaed5c8ca1ff20387af16a1b25205a40033846d8db63a5 |
| embedded_outside.csv | 4fec9c52ea76ef0e2b29c7a4d69272091e220259074fbb388420064be36cacef |
| embedded_population.json | b551cf3f9c2e7101454988a67313fb847c10036c0064496161e387d1eb2af448 |
| embedded_rates.csv | 9e035ac6895005edc56d67feeece05101445581608b5e7da2fb467797cc7671b |
| embedded_resume1_log.txt | f5763d6eb5e54bf733b315a737eb78a6bb64f08f22168039f7835c0fd92e07fe |
| embedded_resume2_log.txt | 8228d6c2b6aca1e9c78f7ed0a49446624de22f3d6d496ac59ddf5dcddcadd9f5 |
| embedded_scores.csv | a5068a94f274238f4286be7dacbe7342177c06b0c30c93803cfe11e3e383e2ea |
| embedded_statuses.csv | 5ff291fdbd1ac3d21fa07481946e83b63aba274b50a140678a0d6b9528c47900 |
| end_to_end_per_slot.csv | b9e274208aed3226770822b91f942363088071487320967f16edbababa075c6d |
| environment.json | 58c173ebcab73a6759dfd10671c8710ef0105946b927173ce74c6f3f3bdbf44d |
| execution.json | eb20b6d57d28e148e9aaf6c857a95a0ba258587603881ae180c94d7b90e4bf84 |
| fast_rules.py | 655848445383b0d67a325ade9503e3baa01a6bdd365aebf4080c2224ea32a4b5 |
| fast_verify.py | eb9daa5e1723de295ae1a854ead6df1f3c13f9f9ff324abf3f676e829afc560a |
| field_T1T2_fixed.csv | e470d0d1aa6fb762433693b962747e3462bd754a7d8498a9d56076d43a2a7825 |
| field_independence_regression.json | ab0f80deb160e5cea23b08e1b20115612e35a3efa79b127d8d9104a3dbb49356 |
| file_metadata.json | 2016737b2d70a7e271534aa204d3d544f2907894853f61f10f24e4583251ffa1 |
| finish.py | 4f247c105bd6660e7faa4a3decb55e14ffb3c6984fd988e35551de952baa4c02 |
| h4_components.csv | c4402ce925c23829e3c9bfb8bc76f316b4da737af0cd43c64c360e3e4622a80f |
| h4_family_components.csv | 1ba01f1254f406debd3b54ed19b82f829f9ff8213346109ee7c0111dd3669e67 |
| hypotheses.csv | 9601e06fcae0116092758d7fc37b78dc512dcb34ff5942933484001a8752d749 |
| implementation_notes.json | 26e2108543a5fa56161f5e6b4dd5d6d0d3db478182740393edd27d81604261a5 |
| initial.json | d137ff613fadaf276c6f30d5393193593cdcb6074e1181a19fe5e3040ca92fd8 |
| input_provenance.csv | 4c703ed142aef4fca1c4a58d5334f4c32b0cbf4d9d2cc5d1470d62124c68fd75 |
| integrity.json | ba925bfce0326260bd329e28cde0d9fd16bbf79d7d0526c40ffd167dd4e312bf |
| legacy_discrepancies.csv | c108914a2c6e8de7e88a009ea1c776cffb2b5ae66dd5bb0b5f645c6bb12ad15d |
| legacy_partial_reproduction.json | 8c5b49be0912c995d5df7a3fcd7143664c089226cec480ca80e998a6670d77d8 |
| legacy_reproduction.json | 6b6654e9ea6308e544e90cfaad7827a20a1ba6f6ea8b41a11e46a76b2cd5a7df |
| main_before_resume_log.txt | fdb53deb207201401e286aba14d684684f3f0e1214c1b63f0af3cf9d5d906e8d |
| main_checks.csv | 586fa61a607cb589e4df755a3c0460496110b629ac9b6614fe5c1f5b1336192b |
| main_execution.json | 8a5bf2493c72f9dac848d345c13d8c20a67f17f531b1f251170b31c5ad142264 |
| main_failures.csv | 7eb70257593da06f682a3ddda54a9d260d4fc514f645237f5ca74b08f8da61a6 |
| main_log.txt | 0b3e1a18aae44708e064979e1b175ed396c801f30cf77c0c12c50624c77427c5 |
| main_outside.csv | bd7c8cea132bde5268a1ff6eba9cb4392eed661f06e56046b08a61f340058c97 |
| main_resume1_log.txt | 12385f6fd0f651b2dbe3d6579f24cc0fe743538cb176175ab5eac1c101a84a07 |
| main_resume2_log.txt | ccfaba49f56fce1b6e284d89a2bdac477f2a6ed4e8ca6058e604876fb2986e67 |
| main_resume3_FAILURE_log.txt | d038632fe99b8ac67fbf87e2f2a5988de4457c5c4c9b743878e331512ab82b08 |
| main_saved_files.csv | b6c4da76786342ae75159301c05060f41f104b7a469c1ad2aff575e2a47ae71c |
| main_scores.csv | 38fcf9904ff48858103618fee20bd46a9b7b1fc6adaa0fb8240f21460ac8bd5f |
| matched_same_slots.csv | 6c1d0c425db9d194babbfeb51fd10429e9f348e56047aecadbd1f65580629854 |
| new_tests.json | e8a8d7d251d8c5ec2de2f68c20a295dc9fe8dab1276048939a4fb57fbe49524a |
| new_tests_log.txt | 77b71f05c751d84a38c38af3151c3794efbefc5f67db2c7347569ee9322dae62 |
| new_tests_log_import_FAIL.txt | c5e5d542dd8c630785987893473b4adad2e56e85fcab940aa8236e6d1179d693 |
| old_source.json | 717711bcc1f6f0ffa69db5192c1938405e32aaaf5daf8424f8e41c90168d1571 |
| old_tests.json | 73cb327e654a7ce9930099306b269300015545319d7232d098e1200749594c60 |
| old_tests_log.txt | 2f190259ab4625c463fba1a0402a4da9185ff9186f10a1de9caf572e27a69cbe |
| old_tests_log_import_FAIL.txt | ce5712f239d0e4742a4e88ac48789744044637ef1e66e0af0afd44ebdcd86435 |
| old_vs_fixed_full.csv | 695aa97a3a979925ceb90a2ec803f5baee18b1f586c92db1340bb10d3162eb63 |
| osf_registration_steps.md | 46d66e4980af12c4963e543c7bd077fc6ea81a8afd245b15c14e014c42bb39ae |
| paired_difference_per_slot.csv | 99606a1492eb6b726cfe0f4206e2709246e94e5f16a2197c0174e04f4f0391b7 |
| paired_differences.csv | b7ad5c95cc9b5ff973cb5629c307c28d10fa14231f23e2ebb8a2e72911efd0d8 |
| per_pdf_refusals.csv | b55ce86e5cc61544a80fdf796aeff91cbd52aea325da6d6aecb8dd2774c32da9 |
| pipeline.py | 9af55283e277a17863fd6ca78ce4c3edb77cecff972e6c33c114461587f0cf48 |
| pipeline_log.txt | 97327c350179cf64670faddf14004bfc671107e4923fa3beb2d83f20f59a4c7e |
| prereg_hashes.json | f0dbcec6258f4257c5b85611a2c88d23a05317d00e048f560051bf878400a385 |
| privacy.py | a4efed504f98e34c182b32915f11d5e725fe8a9dcd282cc2e5a55b8158039178 |
| privacy_preflight.txt | 60bd1d6b87e9d6389697c2d8bb047f548076c954600b127375cd05f55b697d23 |
| privacy_scan.txt | 534a58a9dc5af939c21418eae3e31c373d6292090533b496707b17080214f8e1 |
| privacy_scope.json | 0942828e1136fb36d5a37382384d8dbc468474ec8b48f96d6235399b5826f410 |
| privacy_summary.json | 8017ec69979903a81d4d77bcbe272d69e06ef2ae27e600f0d1700947a7d675f6 |
| r7_common.py | 50b0b9b4f5ca3af516f5f874bd16fb8f69ca25d89e48837dcee809b4796d94b2 |
| reference_gate_preflight.json | d28eee05784ffbe56d5a923e508aefe7b905857f13fd8b82fac36cd4de36e632 |
| refusal_aware_by_outcome.csv | ffd8ba93021c725c80f3881cbecdf3f1580c457ce850b554f4add24fbf02c9b4 |
| refusal_aware_end_to_end.csv | 8fc2c61d56efaa5360c5cc74160308440b8f225312a0b71b1d5c8e561ad0da28 |
| refusal_aware_gain.csv | 758816fca488276fd0083ffb4fd1eda1d6081cf0faed4e19f27e84a9a29c2a6a |
| refusal_aware_per_slot.csv | 26cded0f2537d912f3600e1ec219267c6f6b8a47992232de6ca46aaf7388052d |
| refusal_causes.csv | a4bb2b117e2462e65165833020b8f4045d0ede5745e4810cb32c8884713cb4ce |
| refusal_correction.json | 95b60f92b65e82b708a5c009225b86cadf17c584cb6852bd9eb2d9b102f82590 |
| refusal_correction.py | 421fd27f72203bb9324008935273174113f43f7f6919580d2e252630a423c3f6 |
| refusal_correction_audit.csv | b5956e47abf80eb1776762f92d00cd0844fb6111cb6930e87cdbc1dfe123aa71 |
| refusal_correction_log.txt | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| repair_probe.json | 76542609eaa0af0e7515b94cd0bd5aaf80889f8a36907b1b789befc128160f35 |
| repair_probe_log.txt | 9c1f7b1f81dabbcef661929ab8c71a450b06c28265d23264c16051ac1ca8352d |
| replay.json | 786f74d20410d5cb3d0aaa0e8bf91e80f537c3212f33b529c09e75b7b8bc5145 |
| replay.py | 9759e219701fda3e16ee2ab430d95288b6155ab46773552c8cbddbe645dba797 |
| replay_log.txt | 9410716d1e98e3be357e721020c4d5a9b33669e8bd6862984da4e124f275db8a |
| report.md | see SHA256SUMS |
| resume_fast.py | 75fe3ef1fdd67376e7608852392581c644bc6805b70ccd17c21e9d4c3893d332 |
| resume_verified.py | 414b69f7b83ae8de40936c8b6d82dc7a899a419b08c8e116a3776fcb32c24638 |
| run.py | 0bfe1baa8cdb101ec30dccbe51dd949be5ccdffed58516315246d95a0e2e7f0d |
| run_old_tests.py | cd38a2e82bd3f4e90f89567c8857f6a6d7c12b7a16ed364a3b85e577f00aa22b |
| runtime_acceleration.json | f0432baf0651a27383ea4ba3623b0daf8d57ebbb2fd71f1848952b1a1576c5d3 |
| runtime_rules_v1.json | 0f50c51df577137cc1f80fd2dc08e15604e3e7b38953b63ecc02512937874759 |
| runtime_wrapper_v1.json | 0b2eabf28db942527fc0b50ba442d96325318feab5defb091762ef89d98b9e28 |
| rw_partA_stirling.csv | 397deabd78fd3a303f6e55c691271a2ce04af24fe726ed6d91224a78d8525299 |
| rw_partA_tests.csv | a14bb81b23eba78bef048c649cc39fcf0d9a4d5e094d0bdae13e109059fc4354 |
| safe_run.py | 77fa559d7a936054e3705e8975ec2aaf9cfe641cf58a8515b949909b69d98d4a |
| score.py | d4b9ec3eb536cb806aeacf9848c6525f94ed720be084119effc2d6094426401a |
| shaping_preflight.json | b4f5888ee601b71a4e556c0f85b18ad2228d52ea95a7f0d93321dcd94530d0cc |
| stirling_width_source.json | ef1fef9ddd7bb9dad9d8bd5710d6544d62a1b4f55b404d0469d39a051609f7d2 |
| table3_fixed_and_refused.csv | ca64ed446e92ab320191be874b6bbd63fbd6c1157ffa4881c82bd437a455b72b |
| table4_end_to_end.csv | 7b2b48463290638f8301dda91e6011f9bc25310337ee0f2f1543885cc3e272ac |
| table6_field_pairs.csv | 9937b62794ea864d47e19e0288998a6a4d01b5eb1cb5832bd70f145a71849ce1 |
| table6_field_rates.csv | 227cd032e611bb21078dbff3eaec9b7c7afec1e7749986879a909cb2b8b1d385 |
| test_room.py | 413095252196443fccf4d902af4c4e72a2e355c98f4eb6ef882af1624ed386ee |
| verification.csv | 786d0cead430179c8882fd210e5630794274c7a0f90cc18bb9070cf30bd30f5a |
| window_curve.csv | 09e14517f89d3f73079344d2b1ca48d19c69bb2168952106f904b17c6ef2ebab |

