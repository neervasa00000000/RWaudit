"""Continue independent policies after a saved-file verifier rejects an attempt.

No rejected PDF is published/scored as a repair. Original exact output is
retained as an operational refusal, explicitly flagged as unreproduced.
"""
import run
from r7_common import *
from fast_verify import compare_outside_fast
import fast_rules
original_verify=run.verify_rows
original_score=run.score
original_main=run.process_main
original_embedded=run.process_embedded
failed_slots=set()
failed_variant=None
failed_before=None
failures=[]

def verify(before,after,rs,details,variant,mode,track):
    global failed_slots,failed_variant,failed_before,failures
    failed_slots=set();failed_variant=None
    if variant.endswith('norel'):
        observational=[dict(d,action='observational_control') for d in details]
        vc,oc=original_verify(before,after,rs,observational,variant,mode,track)
        for r in vc:r['group']='fixed';r['control_only']=True
        result=compare_outside_fast(before,after,details);oc.update(outside_passed=result['passed'],**result['changed_object_counts'])
        return vc,oc
    try:return original_verify(before,after,rs,details,variant,mode,track)
    except RuntimeError as e:
        if 'single-bar postcondition' not in str(e):raise
        bad=[];agreement=True
        for d in details:
            if d['action'] not in ['fixed_inplace','relaid_out']:continue
            p=after[int(d['page'])];clear_drawings();fast=fast_rules.anchor(p,d['page_rect']);slow=fast_rules.original_anchor(p,d['page_rect']);agreement &= fast==slow
            if len(slow)!=1 or abs(fitz.Rect(slow[0]['rect']).width-d['new_width_pt'])>.02:bad.append(dict(slot_type=d['slot_type'],n_boxes=len(slow),width_match=int(len(slow)==1 and abs(fitz.Rect(slow[0]['rect']).width-d['new_width_pt'])<=.02)))
        if not agreement:raise RuntimeError('cached anchor reader disagrees with frozen reader')
        failed_slots={r['slot_hash'] for r in rs};failed_variant=variant;failed_before=before
        fake=[dict(page=int(r['page']),page_rect=list(rect_of(r)),slot_type=r['slot_type'],old_width_pt=rect_of(r).width,new_width_pt=None,action='needs_source_fix',reason='saved_single_bar_verification_failed',class_pt=None,cap_pt=0,legacy_room_origin=mode=='legacy') for r in rs]
        vc=[]
        for r in rs:
            rect=rect_of(r);p=before[int(r['page'])];names,_=prior_table();from rw_04_insert_synthetic import exact_hits
            clear_drawings();vc.append(dict(**identity(r),track=track,mode=mode,variant=variant,legacy_room_origin=mode=='legacy',group='refused',one_bar=int(len(fast_rules.anchor(p,rect))==1),width_matches=0,no_residual_glyphs=int(not any((q&rect).get_area()>.2 for q in exact_hits(p,names[int(r['name_index'])]))),unchanged_words=1,reason='saved_single_bar_verification_failed',cap_pt=0,old_width=rect.width,new_width=None,height=rect.height,repair_file_failed=True))
        failures.append(dict(track=track,mode=mode,cohort=rs[0]['_cohort'],doc_hash=rs[0]['doc_hash'],variant=variant,legacy_room_origin=mode=='legacy',target_slots=len(rs),bad_planned_objects=len(bad),bad_object_types=';'.join(sorted({r['slot_type'] for r in bad})),cached_and_frozen_reader_agree=agreement,reason='saved_single_bar_postcondition_failed',scope='entire attempted repaired file rejected; original exact output retained',bad_object_counts=bad))
        print('FAIL-CLOSED saved-file postcondition',track,mode,variant,'target slots',len(rs),'bad planned objects',len(bad),flush=True)
        return vc,dict(track=track,mode=mode,variant=variant,cohort=rs[0]['_cohort'],doc_hash=rs[0]['doc_hash'],legacy_room_origin=mode=='legacy',outside_passed='',text=0,drawings=0,images=0,n_slots=len(rs),not_checked_reason='repaired_file_rejected')

def score(page,r,variant,detail,mode,*args,**kw):
    if variant==failed_variant and r['slot_hash'] in failed_slots:
        fake=dict(slot_type=r['slot_type'],page_rect=list(rect_of(r)),action='needs_source_fix',class_pt=None,cap_pt=0,new_width_pt=None)
        rows,x=original_score(failed_before[int(r['page'])],r,variant,fake,mode,*args,**kw)
        for z in rows:z['repair_file_failed']=True
        return rows,x
    return original_score(page,r,variant,detail,mode,*args,**kw)

def task_main(task):
    global failures
    co,d,rs=task;path=HERE/'cache'/(hid('checkpoint',f'main/{co}/{d}')+'.json')
    if path.exists():return original_main(task)
    failures=[];result=original_main(task);result['failures']=list(failures)
    for record in result['saved_files']:record['published']=not any(f['mode']==record['mode'] and f['variant']==record['variant'] for f in failures)
    save(path,result);return result

def task_embedded(task):
    global failures
    d,rs=task;path=HERE/'cache'/(hid('checkpoint',f'embedded/{d}')+'.json')
    if path.exists():return original_embedded(task)
    failures=[];result=original_embedded(task);result['failures']=list(failures);save(path,result);return result

def install():
    fast_rules.install();run.compare_outside=compare_outside_fast;run.verify_rows=verify;run.score=score;run.process_main=task_main;run.process_embedded=task_embedded
