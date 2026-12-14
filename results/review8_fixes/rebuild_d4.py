"""New G1 D4 replay using the actual planner's visible words and width rules.

No sealed scorer or released result is edited. Saved exact inputs are read only.
"""
import collections
import math
import sys
import numpy as np
import fitz
from r8_common import HERE, REPO, require_private, load, write, save


def planner_arrays(spans, slot, visible, annotations, page):
    from rwaudit.fix import class_target
    from rwaudit.observe import anchor_boxes
    rect = fitz.Rect(slot['rect'])
    room = (slot['column_right_pt'] if slot['slot_type']=='T3'
            else slot.get('next_x_pt') if slot.get('next_x_pt') is not None
            else slot['column_right_pt']) - rect.x0
    right = sorted([w for w in visible if abs(w.baseline-slot['baseline']) <= .3*slot['_line_height']
                    and w.x0 >= rect.x1-.4], key=lambda w:w.x0)
    own = anchor_boxes(page, rect)
    invariant_ambiguity = ('no_rectangle_at_anchor' if not own else
                          'enclosing_rectangle' if any(not (rect+(-.05,-.05,.05,.05)).contains(fitz.Rect(hit['rect'])) for hit in own) else '')
    other = []
    for candidate in annotations:
        if candidate is slot:
            continue
        anchor = fitz.Rect(candidate['rect'])
        if anchor_boxes(page, anchor):
            other.append(anchor)
    outputs = {}
    for step in [.5,1.,2.]:
        width = step * slot['font_size']
        rounded = np.ceil(spans/width-1e-9)*width
        targets = np.where(room < rounded-1e-6, room, rounded)
        fixed = np.isfinite(spans) & (room+.2 >= spans)
        if slot['slot_type']=='T3' and right:
            fixed &= right[-1].x1 + targets - spans <= slot['column_right_pt']+.5
        # No-anchor/enclosing-path ambiguity is treated as an observed nuisance
        # condition, not incorrectly inverted as an overflow. When present,
        # that nuisance forces refusal at every candidate width. Candidate-
        # dependent overlap of another anchor is evaluated below.
        if invariant_ambiguity:
            fixed &= False
        for anchor in other:
            point = (anchor.tl+anchor.br)/2
            # PyMuPDF Rect.contains(Point) uses half-open right/bottom edges.
            target_contains = (rect.x0<=point.x) & (point.x<rect.x0+targets) & (rect.y0<=point.y<rect.y1)
            old_contains = ((rect.x0<=anchor.x0) & (rect.x0+spans>=anchor.x1)
                            & (rect.y0<=anchor.y0) & (rect.y1>=anchor.y1))
            fixed &= ~(target_contains & ~old_contains)
        outputs[step] = dict(target=targets, fixed=fixed, room=room,
                             ambiguity=invariant_ambiguity, class_pt=width,
                             last_x=None if not right else right[-1].x1)
    return outputs


def main():
    c = require_private()
    # Reuse the equivalent pure lookup caches from the accepted run; no tuning.
    from rwaudit import context, observe as observation
    import fast_rules
    fast_rules.install_rules_only()
    observation.anchor_boxes = fast_rules.anchor
    c.anchor_boxes = fast_rules.anchor
    from rwaudit.textlayer import overlaps_rect
    from rwaudit.score import rank_attack
    from score import measure
    checks={(r['slot_hash'],r['variant']):r for r in load(REPO/'results/review7/main_checks.csv')
            if r['mode']=='fixed' and r['cohort']=='primary'}
    plain={(r['slot_hash'],r['variant']):r for r in load(REPO/'results/review7/main_scores.csv')
           if r['mode']=='fixed' and r['cohort']=='primary' and r['channel']=='g1'
           and r['attacker']=='bin_aware' and float(r['window'])==.25}
    groups=collections.defaultdict(list)
    for r in c.gt():
        groups[r['_doc']].append(r)
    names,prior=c.prior_table()
    scored=[];acceptance=[];diagnostics=[]
    for done,(doc_id,rows) in enumerate(sorted(groups.items()),1):
        with fitz.open(c.folder(rows[0])/'pymupdf.pdf') as doc:
            geometry={}
            for pi in sorted({int(r['page']) for r in rows}):
                annotations,words,h=c.geometry(doc[pi])
                visible=[w for w in words if not any(overlaps_rect(w,s['rect']) for s in annotations)]
                geometry[pi]=(annotations,visible,h)
            for r in rows:
                page=doc[int(r['page'])];annotations,visible,h=geometry[int(r['page'])]
                slot=c.matched_slot(annotations,r)
                spans,space,allowed=c.numeric_model(r)
                arrays=None
                if slot is not None:
                    slot['_line_height']=h
                    arrays=planner_arrays(spans,slot,visible,annotations,page)
                exact=measure(page,r,None,'pymupdf')['w1']
                for step,variant in [(.5,'class_0.5em'),(1.,'class_1em'),(2.,'class_2em')]:
                    row=checks[(r['slot_hash'],variant)];reference=plain[(r['slot_hash'],variant)]
                    mask=allowed.copy();predicted=spans;observed=exact
                    reason=row['reason'];outcome=row['group'];truth=int(r['name_index'])
                    conditioned=False
                    if arrays is not None and outcome in ['fixed','refused']:
                        model=arrays[step]
                        if outcome=='fixed':
                            mask &= model['fixed']
                            predicted=model['target'];observed=float(row['new_width']);conditioned=True
                        else:
                            mask &= ~model['fixed'];conditioned=True
                        # Invariant ambiguity gives an all-refused likelihood,
                        # so it leaves the prior unchanged. Other-anchor overlap
                        # is candidate-dependent and uses the actual predicate.
                        acceptance.append(dict(slot_hash=r['slot_hash'],doc_hash=r['doc_hash'],variant=variant,
                                               outcome=outcome,assigned_type=r['slot_type'],detected_type=slot['slot_type'],
                                               truth_tool_feasible=bool(model['fixed'][truth]),
                                               truth_in_initial_prior=bool(allowed[truth]),truth_in_outcome_prior=bool(mask[truth]),
                                               outcome_conditioned=conditioned,reason=reason))
                        diagnostics.append(dict(slot_hash=r['slot_hash'],variant=variant,
                                                geometry_truth_span=float(spans[truth]),actual_old_span=fitz.Rect(slot['rect']).width,
                                                room=model['room'],class_pt=model['class_pt'],
                                                actual_target=row['new_width'],predicted_truth_target=float(model['target'][truth]),
                                                ambiguity=model['ambiguity']))
                    result=rank_attack(predicted,prior,mask,observed,truth,c.rng(r,variant),tol=.25)
                    base=(float(reference['base_top1']),float(reference['base_top10']))
                    z=c.result_row(r,variant,'refusal_aware_rebuilt',outcome,'g1',result,base,
                                   track='main',mode='fixed',metric='liberation',window=.25,legacy_room_origin=False)
                    scored.append(z)
        if done%20==0 or done==len(groups):
            print('D4 input documents',done,'/',len(groups),flush=True)
    write(HERE/'d4_acceptance_per_slot.csv',acceptance)
    write(HERE/'d4_geometry_diagnostics.csv',diagnostics)
    counts=[]
    for variant in ['class_0.5em','class_1em','class_2em']:
        fixed=[r for r in acceptance if r['variant']==variant and r['outcome']=='fixed']
        counts.append(dict(variant=variant,fixed_slots=len(fixed),
                           true_name_tool_infeasible=sum(not r['truth_tool_feasible'] for r in fixed),
                           true_name_outcome_prior_excluded=sum(not r['truth_in_outcome_prior'] for r in fixed)))
    write(HERE/'d4_acceptance.csv',counts)
    if any(r['true_name_tool_infeasible'] or r['true_name_outcome_prior_excluded'] for r in counts):
        save(HERE/'d4_status.json',dict(passed=False,reason='Fixed-slot true-name feasibility failed; rates withheld',counts=counts))
        raise SystemExit('D4 acceptance failed; no rate tables written. See d4_geometry_diagnostics.csv.')
    write(HERE/'d4_per_slot.csv',scored)
    from statistics_public import aggregate
    end=[dict(r,group='all_retained_outputs') for r in scored]
    summary=aggregate(end,groups=('variant','attacker','channel','group'))
    for row in summary:row['weighting']='natural_type_weighted' if row['slot_type']=='weighted' else 'unweighted'
    write(HERE/'d4_end_to_end.csv',summary)
    corrected=load(REPO/'results/review7/refusal_aware_end_to_end.csv')
    oldplain=load(REPO/'results/review7/table4_end_to_end.csv');comparison=[]
    for row in summary:
        if row['slot_type']!='weighted':continue
        variant=row['variant']
        p=next(x for x in oldplain if x['variant']==variant and x['mode']=='fixed' and x['cohort']=='primary' and x['attacker']=='bin_aware' and x['channel']=='g1' and x['slot_type']=='weighted')
        q=next(x for x in corrected if x['variant']==variant and x['channel']=='g1' and x['slot_type']=='weighted')
        comparison.append(dict(variant=variant,n=422,rebuilt_top10=row['top10'],lo=row['top10_lo'],hi=row['top10_hi'],
                               rebuilt_lift=row['lift_top10'],plain_top10=float(p['top10']),old_corrected_D4=float(q['top10']),
                               higher_than_plain=row['top10']>float(p['top10']),weighting='natural_type_weighted'))
    write(HERE/'d4_comparison.csv',comparison)
    save(HERE/'d4_status.json',dict(passed=True,counts=counts,n_records=len(scored),no_new_fits=True,
                                  bootstrap_seed=20261213,bootstrap_resamples=2000,
                                  ambiguity_rule='No-anchor and enclosing-path ambiguity are observed candidate-independent nuisances: all widths refuse, retaining the prior. Other-anchor overlap uses candidate target, half-open centre containment and candidate old-box containment, for fixed and refused slots.',
                                  context_rule='Detected type, exact pre-repair room and tool-visible following words; insertion fit rule retained only through the original allowed prior, not imposed anew on T3'))


if __name__=='__main__':
    main()
