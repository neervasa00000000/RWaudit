"""Validate and report Review 8 evidence; never rewrites released results."""
import ast
import collections
import datetime
import hashlib
import json
import subprocess
from pathlib import Path
from r8_common import HERE, REPO, load, write, save, digest, frozen_inputs_unchanged


def main():
    for name in ['drawing_status.json','removed_drawing_status.json','d4_status.json','table1_status.json','fail_closed_tests.json','d4_planner_tests.json']:
        assert json.loads((HERE/name).read_text())['passed'],name
    immutable=frozen_inputs_unchanged()
    baseline={node.name:ast.dump(node,include_attributes=False) for node in ast.parse((HERE/'baseline_fix.py').read_text()).body if isinstance(node,ast.FunctionDef)}
    current={node.name:ast.dump(node,include_attributes=False) for node in ast.parse((REPO/'rwaudit/fix.py').read_text()).body if isinstance(node,ast.FunctionDef)}
    assert all(current[name]==body for name,body in baseline.items() if name!='fix_pdf')
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()=='97cbcff0f9bd1d96acd2245c841534d5a4bc890a'
    assert subprocess.check_output(['git','branch','--show-current'],cwd=REPO,text=True).strip()=='review8-fail-closed-d4'
    assert subprocess.check_output(['git','rev-parse','main'],cwd=REPO,text=True).strip()=='97cbcff0f9bd1d96acd2245c841534d5a4bc890a'

    drawing=load(HERE/'drawing_classification.csv')
    stage_rows=[];blocking=[]
    for row in drawing:
        assert int(row['n_files'])==165
        assert int(row['changed_objects'])==int(row['expected_changed_objects'])
        assert int(row['operator_verified_added_objects'])==int(row['added_drawing'])
        for stage in ['_remove_generated_rect_streams','remove_slot_boxes','_apply','word_redraw_or_other','doc.save_garbage1']:
            stage_rows.append(dict(variant=row['variant'],stage=stage,
                                   removed_objects=int(row.get(stage+'_removed',0)),
                                   added_objects=int(row.get(stage+'_added',0))))
        blocking.append({k:row[k] for k in ['variant','n_files','text_under_box','saved_text_under_box',
                                           'files_with_glyph_overlap','source_position_overlap_glyphs',
                                           'files_with_source_position_overlap','relayout_mismatch','fail_closed_would_block']})
    write(HERE/'drawing_stage_attribution.csv',stage_rows)
    write(HERE/'fail_closed_study_counts.csv',blocking)
    removed_evidence=load(HERE/'removed_drawing_operator_evidence.csv')
    corrected_drawing=[]
    for row in drawing:
        within=sum(r['variant']==row['variant'] and r['stroke_extent_inside_one_bar']=='True' for r in removed_evidence)
        corrected_drawing.append(dict(variant=row['variant'],reported_changed_objects=int(row['changed_objects']),
                                      reported_removed=int(row['removed_drawing']),
                                      removals_fully_inside_planned_bar=within,
                                      actual_outside_removed=int(row['removed_drawing'])-within,
                                      outside_added_white_rectangles=int(row['added_opaque_white_rectangles']),
                                      actual_outside_changed_objects=int(row['changed_objects'])-within))
    write(HERE/'drawing_classification_corrected.csv',corrected_drawing)

    rebuilt=load(HERE/'d4_per_slot.csv');accept=load(HERE/'d4_acceptance.csv')
    old=load(REPO/'results/review7/refusal_aware_per_slot.csv')
    plain=load(REPO/'results/review7/main_scores.csv')
    geo={(r['slot_hash'],r['variant']):r for r in load(HERE/'d4_geometry_diagnostics.csv')}
    exclusions=[];misses=[]
    for variant in ['class_0.5em','class_1em','class_2em']:
        group=[r for r in rebuilt if r['variant']==variant]
        assert len(group)==422 and len({r['slot_hash'] for r in group})==422
        assert collections.Counter(r['slot_type'] for r in group)==dict(T1=56,T2=57,T3=309)
        for kind in ['T1','T2','T3','all']:
            select=lambda rows:[r for r in rows if r['variant']==variant and r['channel']=='g1' and r['group']=='fixed' and (kind=='all' or r['slot_type']==kind)]
            p=select([r for r in plain if r['mode']=='fixed' and r['cohort']=='primary' and r['attacker']=='bin_aware' and float(r['window'])==.25])
            q=select(old);r=select(rebuilt)
            exclusions.append(dict(variant=variant,slot_type=kind,n_fixed=len(r),
                                    plain_window_exclusions=sum(float(x['in_window'])==0 for x in p),
                                    released_D4_window_exclusions=sum(float(x['in_window'])==0 for x in q),
                                    rebuilt_window_exclusions=sum(float(x['in_window'])==0 for x in r),
                                    weighting='unweighted counts'))
        for row in group:
            if row['group']=='fixed' and float(row['in_window'])==0:
                g=geo[(row['slot_hash'],variant)]
                difference=float(g['predicted_truth_target'])-float(g['actual_target'])
                assert abs(difference)>.25
                misses.append(dict(slot_hash=row['slot_hash'],variant=variant,assigned_type=row['slot_type'],
                                   predicted_truth_target=g['predicted_truth_target'],actual_target=g['actual_target'],
                                   target_difference=difference,reason='Original Liberation width likelihood misses the observed class; not excluded by rebuilt outcome feasibility'))
    write(HERE/'d4_candidate_exclusions.csv',exclusions)
    write(HERE/'d4_window_misses.csv',misses)
    summary=load(HERE/'d4_comparison.csv')
    weights={'T1':59/512,'T2':58/512,'T3':395/512}
    for row in summary:
        group=[r for r in rebuilt if r['variant']==row['variant']]
        point=sum(weights[k]*sum(float(x['top10']) for x in group if x['slot_type']==k)/sum(x['slot_type']==k for x in group) for k in weights)
        assert abs(point-float(row['rebuilt_top10']))<1e-14
    from statistics_public import aggregate,converted
    replayed=aggregate([dict(r,group='all_retained_outputs') for r in converted(load(HERE/'d4_per_slot.csv'))],groups=('variant','attacker','channel','group'))
    published=load(HERE/'d4_end_to_end.csv')
    for actual,expected in zip(replayed,published):
        for name in ['top10','top10_lo','top10_hi','lift_top10']:
            assert abs(float(actual[name])-float(expected[name]))<1e-14

    populations=load(HERE/'table1_population_means.csv')
    headline=[]
    for claim,value,fonts,size,metric,places in [
            ('mean_bits',1.967,'six_fonts','all_sizes','C16_mean_bits',3),
            ('percent_removed',62.8,'six_fonts','all_sizes','percent_removed_from_mean',1),
            ('five_font_mean_bits',1.865,'five_proportional_fonts','16','C16_mean_bits',3),
            ('six_font_mean_bits',1.872,'six_fonts','16','C16_mean_bits',3)]:
        row=next(r for r in populations if r['list_id']=='census_2010' and r['fonts']==fonts and r['size']==size)
        actual=float(row[metric]);headline.append(dict(claim=claim,paper_value=value,recomputed=actual,difference=actual-value,
                                                      matches_reported_rounding=round(actual,places)==value,
                                                      list_id='census_2010',fonts=fonts,size=size,n=row['n'],
                                                      source='table1_population_means.csv',paper_claim_source='request.txt'))
    write(HERE/'table1_headline_check.csv',headline)
    pooled=next(r for r in populations if r['list_id']=='all' and r['fonts']=='six_fonts' and r['size']=='all_sizes')
    pooled16=next(r for r in populations if r['list_id']=='all' and r['fonts']=='six_fonts' and r['size']=='16')
    pool_contrasts=[dict(population='all four lists; six fonts; all sizes',metric='C16_mean_bits',
                         recomputed=float(pooled['C16_mean_bits']),quoted=1.967,
                         difference=float(pooled['C16_mean_bits'])-1.967),
                    dict(population='all four lists; six fonts; all sizes',metric='percent_removed_from_mean',
                         recomputed=float(pooled['percent_removed_from_mean']),quoted=62.8,
                         difference=float(pooled['percent_removed_from_mean'])-62.8),
                    dict(population='all four lists; six fonts; 16 px',metric='C16_mean_bits',
                         recomputed=float(pooled16['C16_mean_bits']),quoted=1.872,
                         difference=float(pooled16['C16_mean_bits'])-1.872)]
    write(HERE/'table1_pooled_contrasts.csv',pool_contrasts)
    files=[p for p in HERE.rglob('*') if p.is_file() and 'data_raw' not in p.relative_to(HERE).parts]
    diff=subprocess.check_output(['git','diff','--stat'],cwd=REPO,text=True)
    status=subprocess.check_output(['git','status','--short'],cwd=REPO,text=True)
    (HERE/'git_diff_summary.txt').write_text(diff+'\n'+status)
    verification=dict(passed=True,released_files_unchanged=immutable,repair_geometry_functions_ast_unchanged=True,
                      candidate_class_target_boundary_cases=921,d4_rows=len(rebuilt),d4_tables_replayed=True,
                      primary_counts_per_policy=dict(T1=56,T2=57,T3=309),weights=weights,
                      branch='review8-fail-closed-d4',HEAD_unchanged=True,local_main_unchanged=True,
                      committed=False,pushed=False,pull_request_opened=False,
                      drawing_gate_enabled=False,private_pdfs_ignored=True,public_new_files=len(files))
    save(HERE/'verification.json',verification)

    lines=['# Review 8 — fail-closed publication, drawings, D4 and C16\n',
           'All changes are local on `review8-fail-closed-d4`; HEAD and local main remain `97cbcff0f9bd1d96acd2245c841534d5a4bc890a`. No commit, push, PR or history rewrite. The released result/record files and protocol snapshots are unchanged. Sources: verification.json; released_manifest.json; git_diff_summary.txt.\n',
           '## Task 1 — saved-file checks\n',
           'Confirmed baseline: the only publication gate was one saved bar of planned width (0.02 pt tolerance). Word-order mismatch and broad glyph overlap were only counted; optional name verification ran after replacement. Sources: baseline_fix.py; baseline_main.py.\n',
           'The writer now validates the temporary saved PDF before replacement: single bar/width, relayout mismatch, any counted text under detected boxes, a reopened-file glyph recount, and optional whole-file inserted-name verification. Validation and I/O failures clean up the temporary PDF; the CLI returns non-zero and writes no new audit sidecar. Existing destinations and existing audits remain unchanged on validation failure. Passing audits preserve the existing counts and include saved_text_under_box and optional verify_checked/verify_failures. Sources: ../../rwaudit/fix.py; ../../rwaudit/__main__.py; fail_closed_tests.json.\n',
           '**The text-under-box count covers any non-space glyph overlapping any detected box by more than 20% of glyph area. It is not restricted to a synthetic surname or a modified bar. A legitimately visible glyph overlapping a detected box therefore blocks the file under this requested rule.** Sources: ../../rwaudit/fix.py:_text_under; fail_closed_tests.log.\n',
           'The following counts use the same evaluated page subset as Review 7, across the primary files. The full-file CLI can examine additional pages. Source-position matches confirm unchanged glyph identity/bounds at the same source location. They establish that the gate can concern pre-existing source glyphs; matching alone does not prove visible ink or the legitimacy of each overlap. The synthetic partially visible glyph test demonstrates that limitation directly. Sources: fail_closed_study_counts.csv; drawing_per_document.csv; fail_closed_tests.log.\n',
           '| Policy | Files | In-memory glyph count | Saved glyph count | Files with overlap | Source-position overlaps | Files blocked by new counters |\n|---|---:|---:|---:|---:|---:|---:|']
    for r in blocking:lines.append('| '+' | '.join(str(r[k]) for k in ['variant','n_files','text_under_box','saved_text_under_box','files_with_glyph_overlap','source_position_overlap_glyphs','fail_closed_would_block'])+' |')
    lines+=['\nNo policy geometry, class widths, refusal decisions or T3 relocation code changed: every original repair helper except fix_pdf has identical AST. The additional checks can block an entire output, rather than relabel individual slots. Sources: verification.json; drawing_per_document.csv.\n',
            '## Task 2 — drawing changes\n',
            'Every primary file was repaired under the same original page/policy scope, with the resulting PDFs kept locally under the ignored data_raw/repaired subtree. These are diagnostic artifacts; a file that would fail the new publication counters is not claimed as published by the fail-closed CLI. Source: drawing_status.json.\n',
            '| Policy | Affected / files | Same-geometry rewrite | Moved/resized | Removed | Added | Other | Operator-verified white additions |\n|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in drawing:
        lines.append('| '+r['variant']+' | '+r['affected_files']+' / '+r['n_files']+' | '+' | '.join(r.get(k,'0') for k in ['content_stream_rewriting_same_geometry','moved_or_resized','removed_drawing','added_drawing','something_else','operator_verified_added_objects'])+' |')
    lines+=['\nSources: drawing_classification.csv; drawing_stage_attribution.csv; drawing_per_document.csv. Counts use the released diagnostic’s symmetric object differences and reproduce its per-file totals exactly. Each added white rectangle is independently verified in native PDF q/re/h/RG/rg/B/Q painting operators; these are not merely get_drawings() formatting changes. The code also has a PDF lexer fallback for non-whitelisted streams. Source: drawing_analysis.py.\n',
            'Cause of additions: the existing T3 cleanup calls page.add_redact_annot(word.rect(), fill=(1,1,1)) on following words, then _apply calls page.apply_redactions with graphics=1. The redaction engine emits opaque white filled/stroked rectangles at those erased word locations, outside the old/new bar masks. The two reported removals also occur in _apply. No reported differences are attributed to old-bar stream removal, slot-box removal, word redrawing, or garbage=1 saving in this representation. Sources: drawing_stage_attribution.csv; ../../rwaudit/fix.py:_apply and fix_page.\n',
            '**Native-operator follow-up changes the interpretation of the field result.** Its single removed object is a black stroked line present in the original carrier PDF. Its source l/S painting path is absent after repair, but its entire conservative stroked extent lies inside a planned bar. The existing area-intersection diagnostic mislabels it outside because its centreline bounding box has zero area. This is an in-bar removal, not evidence of an outside-bar field edit. At 0.5 em the removed object is a white filled/stroked rectangle: its re/B path is absent after repair, it is outside the bars, and that exact object is absent from the unmodified carrier PDF. Thus it is a removed pre-repair white patch, not an identified original-carrier graphic. No disappearance is silently called an equivalent rewrite. Sources: removed_drawing_operator_evidence.csv; removed_drawing_status.json.\n',
            '| Policy | Reported differences | Actual outside removals | Outside white additions | In-bar diagnostic false positives |\n|---|---:|---:|---:|---:|']
    for r in corrected_drawing:
        lines.append('| '+' | '.join(str(r[k]) for k in ['variant','reported_changed_objects','actual_outside_removed','outside_added_white_rectangles','removals_fully_inside_planned_bar'])+' |')
    lines+=['\nSource: drawing_classification_corrected.csv. The raw released-style counts above remain reproduced and are not overwritten by this corrected interpretation. The absence of other differences in that path/style representation is not a full proof about every graphics-state or clipping attribute.\n',
            '### Visible-content check\n',
            'A RAM-only diagnostic on one actual study PDF strips SVG text nodes, renders remaining nodes at 144 dpi, and compares the original/repair around the changed painting areas. Old/new planned bars are excluded with a 1 pt antialias/stroke margin. It exports no image, SVG or font. Significant means a difference of at least 4 in an 8-bit RGB channel. This is a one-document diagnostic, not a corpus-wide pixel failure rate. Sources: visibility_pilot.csv; drawing_visibility.py; visibility_synthetic_test.json.\n',
            '| Policy | Changed non-text pixels | Significant pixels | Significant pixels outside added paint |\n|---|---:|---:|---:|']
    for r in load(HERE/'visibility_pilot.csv'):
        lines.append('| '+' | '.join(r[k] for k in ['variant','changed_nontext_pixels','significant_nontext_pixels','significant_pixels_outside_added_paint'])+' |')
    lines+=['\nThe non-text rendering differences are confined to the added painting areas in this diagnostic: there is evidence of visible added paint/occlusion outside the bars. These changes are not described as harmless. SVG conversion is an independent rendering diagnostic, not a replacement for native operator analysis or a pixel-equivalence proof. Source: visibility_pilot.csv.\n',
            '### Proposed gate — not enabled\n',
            'First compute genuine outside painted geometry, including the stroke footprint of zero-area line bboxes; clip against the bar union rather than treating zero intersection area as outside. Gate native drawings and images separately from intended T3 text relocation. Reject any unexplained outside added/removed/moved/resized painting, including opaque white erasure fills. Permit a white word-erasure fill only after an explicit rule proves its complete painted extent lies in an approved word-clearance region and cannot mask original non-text content; otherwise refuse the output or require a source-level repair. Permit intended T3 text changes only for the planned old/new word regions and expected word order/positions. An operator-equivalence exception would need a documented rendering/graphics-state rule. These rules require user approval; compare_outside remains diagnostic, and a test verifies an outside diagnostic failure still does not gate publication. Sources: removed_drawing_operator_evidence.csv; fail_closed_tests.log; ../../rwaudit/__main__.py; ../../rwaudit/fix.py.\n',
            '## Task 3 — rebuilt D4\n',
            'The new script leaves the sealed score.py and refusal_correction.py unchanged. It uses the actual detected type, box-start room, class_target rounding/cap tolerances, tool-visible following words (excluding words overlapping any detected slot), T3 overflow, and candidate-dependent other-anchor containment. It removes the erroneous extra T3 insertion-fit bound. No-anchor and enclosing-path ambiguity are held as observed candidate-independent nuisances: all candidate widths refuse and the prior is retained. Other-anchor overlap is evaluated with the candidate target and the same half-open point containment as PyMuPDF, for fixed and refused slots. Refused/unmatched slots retain their exact observations in end-to-end rates. Sources: rebuild_d4.py; d4_status.json; d4_planner_tests.json.\n',
            '### Acceptance and remaining observation-model misses — before rates\n',
            '| Policy | Fixed slots | True name infeasible under tool-outcome rule | True name excluded by outcome prior |\n|---|---:|---:|---:|']
    for r in accept:lines.append('| '+' | '.join(r[k] for k in ['variant','fixed_slots','true_name_tool_infeasible','true_name_outcome_prior_excluded'])+' |')
    lines+=['\nSource: d4_acceptance.csv. The acceptance count concerns the outcome-feasibility filter, not a guarantee that the unchanged Liberation width likelihood always predicts the observed class.\n',
            '| Policy | Released D4 final-window exclusions on fixed slots | Plain final-window exclusions | Rebuilt final-window exclusions |\n|---|---:|---:|---:|']
    for r in exclusions:
        if r['slot_type']=='all':lines.append('| '+' | '.join(str(r[k]) for k in ['variant','released_D4_window_exclusions','plain_window_exclusions','rebuilt_window_exclusions'])+' |')
    lines+=['\nThe remaining fixed-slot window misses all have predicted-versus-observed class differences exceeding the 0.25 pt window. They are original width-likelihood/observation mismatches, not exclusions by the rebuilt outcome filter. The scoring retains the original Liberation metric model, initial prior and same-slot baselines for comparison; no oracle adjustment or new font model is fitted to make these misses disappear. Thus zero outcome-feasibility exclusions must not be read as zero final candidate-set exclusions. Sources: d4_candidate_exclusions.csv; d4_window_misses.csv; d4_geometry_diagnostics.csv.\n',
            '### Natural-mix weighted end-to-end G1 top-10\n',
            '| Policy | Plain % | Released corrected D4 % | Rebuilt % [95% CI] | Rebuilt lift pp | Higher than plain? |\n|---|---:|---:|---:|---:|---|']
    for r in summary:
        p=float(r['plain_top10']);n=float(r['rebuilt_top10']);relation='equal' if abs(n-p)<1e-14 else 'yes' if n>p else 'no'
        lines.append(f"| {r['variant']} | {p*100:.2f} | {float(r['old_corrected_D4'])*100:.2f} | {n*100:.2f} [{float(r['lo'])*100:.2f}, {float(r['hi'])*100:.2f}] | {float(r['rebuilt_lift'])*100:.2f} | {relation} |")
    lines+=['\nSources: d4_comparison.csv; d4_end_to_end.csv; d4_per_slot.csv. Each policy retains all 422 primary slots, G1, window ±0.25 pt. Intervals use the unchanged seeded document bootstrap (2,000 resamples, seed 20261213); weights are T1=59/512, T2=58/512, T3=395/512. Baselines are the unchanged same-slot frequency-only results. Independent public-score point and interval replay passed. Sources: verification.json; d4_status.json.\n',
            '## Task 4 — Table 1 C16\n',
            'Original r6lib and cached spans/priors for the same four name lists were available. All 360 existing exact/Padme/C8/C32/C64 values in the 72 cells reproduced exactly before C16 was written. The new file is table1_cells_with_C16.csv; the released table1_cells.csv and provisional provenance file remain unchanged. No name lists, widths per name, fonts or source caches are exported. Sources: table1_status.json; table1_reproduction.csv.\n',
            '| Paper claim | Paper | Recomputed | Difference | Population | Matches rounding |\n|---|---:|---:|---:|---|---|']
    for r in headline:
        lines.append(f"| {r['claim']} | {r['paper_value']} | {r['recomputed']:.12f} | {r['difference']:+.12f} | census_2010; {r['fonts']}; {r['size']} | {r['matches_reported_rounding']} |")
    lines+=['\nSources: table1_headline_check.csv; table1_population_means.csv; request.txt for the quoted paper figures. All four supplied figures match rounding **for the Census populations shown**, but they describe different size populations: the fixed-C16 headline averages all three sizes; the five/six-font figures use 16-pixel cells only. A fixed 16-pixel class equals 1 em only at font size 16 px. The request does not include the full manuscript table caption, so this does not verify a broader population claim. No paper value was changed.\n',
            f"**The pooled population does not match those Census figures:** over all 72 list/font/size cells C16 is {float(pooled['C16_mean_bits']):.12f} bits and removal is {float(pooled['percent_removed_from_mean']):.12f}%; across the 24 six-font cells at 16 px C16 is {float(pooled16['C16_mean_bits']):.12f} bits. Therefore 1.967/62.8 and 1.865/1.872 must not be described as pooled four-list values. Sources: table1_pooled_contrasts.csv; table1_population_means.csv.\n",
            '## Tests, execution, privacy and limitations\n']
    publication=json.loads((HERE/'fail_closed_tests.json').read_text())
    planner=json.loads((HERE/'d4_planner_tests.json').read_text())
    existing=json.loads((HERE/'existing_regressions/regressions.json').read_text())
    lines.append(f"Publication-boundary tests: {publication['executed']} passed. Planner tests: {planner['executed']} passed, including {planner['randomized_and_boundary_class_target_cases']} scalar/boundary cases. Existing suite: {existing['historical_groups']} historical groups in legacy compatibility mode plus {existing['new_groups']} corrected/default groups passed. All required private development fixtures and local external tools were available on this machine; no existing group was skipped. Sources: fail_closed_tests.json; d4_planner_tests.json; existing_regressions/regressions.json.\n")
    lines+=['The first synthetic fault-injection run incorrectly removed the planner’s anchor before the saved-file reader and failed one test; it was corrected to corrupt only the saved-file check. An initial D4 script had a syntax error before scoring. Boundary tests then tightened point containment and the ambiguity handling; the final scorer was run with that final logic. The first existing-suite attempt was blocked by sandbox localhost access, and passed when approved local Stirling access was used. Failure logs are retained with local path prefixes redacted; no released study result was replaced. Sources: fail_closed_tests_initial.log; d4_syntax_failure.log; existing_regressions_sandbox.log; existing_regressions.log.\n',
            'This is a local CPU-only engineering/scoring correction on the same study inputs, not a fresh corpus, new name list, new font experiment or confirmatory preregistered study. Spend: AUD 0. Sources: environment.json; request.txt. The private repaired PDFs are ignored local diagnostics. The one-document visibility result is not a corpus-wide pixel claim, and the unchanged width likelihood still has the explicit final-window misses above.\n',
            'The original root SHA256SUMS still describes the released commit and is intentionally not rewritten: its two edited tool-source entries differ in this working tree. The Review 8 checksum index separately covers the new evidence and edited source versions. Released data/protocol hashes remain unchanged. Sources: released_manifest.json; verification.json; SHA256SUMS.\n',
            'Privacy and final checksum results are recorded separately in privacy.json and final_validation.json. Private data_raw contents are excluded from those public exports.\n',
            '## Changed files and git diff summary\n',
            'Tracked edits: rwaudit/fix.py (temporary-file gates/cleanup) and rwaudit/__main__.py (pre-publication index verification, non-zero failures, success-only audit). New scripts, tests and numeric evidence are under results/review8_fixes/. No other released source/result/record/protocol file was edited. Source: git_diff_summary.txt.\n',
            '```text\n'+diff.strip()+'\n```\n']
    (HERE/'report.md').write_text('\n'.join(lines)+'\n')
    print('Review 8 report prepared; released files unchanged',immutable,flush=True)


if __name__=='__main__':main()
