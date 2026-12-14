"""Implement the sealed D4 ambiguity exception; preserve raw scorer output.

The frozen scorer mistakenly applied geometric outcome conditioning to
ambiguity refusals and used assigned rather than detected T3 for overflow.
This correction changes no constant/model and uses only unchanged exact pages
for the affected refused slots. All other rows are reused, not reranked.
"""
from r7_common import *
from score import measure,refusal_context,prediction

def main():
    raw=numeric(load(HERE/'main_scores.csv'));out=[dict(r,implementation_corrected=False,window=.25) for r in raw if r['mode']=='fixed' and r['cohort']=='primary' and r['attacker']=='refusal_aware' and num(r['window'])==.25];checks=load(HERE/'main_checks.csv');lookup={r['slot_hash']:r for r in gt()};index={(r['slot_hash'],r['variant']):r for r in checks if r['mode']=='fixed' and r['cohort']=='primary'};replacements={};audit=[];names,prior=prior_table()
    legacy={(r['slot_hash'],r['variant']):r for r in checks if r['mode']=='legacy' and r['cohort']=='primary'}
    for key,c in index.items():
        if c['variant'] not in POLICIES[:3] or c['group'] not in ['fixed','refused']:continue
        nongeometric=c['group']=='refused' and c['reason'] not in ['room_too_short','line_overflow_after_relayout'];r=lookup[c['slot_hash']];mismatch=(r['slot_type']!='T3' and c['reason']=='line_overflow_after_relayout') or (r['slot_type']=='T3' and c['group']=='fixed' and legacy[key]['reason']=='room_too_short')
        if not nongeometric and not mismatch:continue
        with fitz.open(folder(r)/'pymupdf.pdf') as doc:
            p=doc[int(r['page'])];slots,words,h=geometry(p);s=matched_slot(slots,r);x=measure(p,r,None,'pymupdf');spans,space,allowed=numeric_model(r);base=baseline(r,prior,allowed);usable=allowed&(spans<=float(r['room_pt'])+.05)
            if not nongeometric:
                ref=refusal_context(p,r,slots);cl=.5 if c['variant']=='class_0.5em' else 1. if c['variant']=='class_1em' else 2.;cl*=ref['size'];pub=np.minimum(np.ceil(spans/cl-1e-9)*cl,ref['room']);would_fit=spans<=ref['room']+.2
                if s and s['slot_type']=='T3':would_fit &= pub<=ref['tail_capacity']+.5
                usable &= would_fit if c['group']=='fixed' else ~would_fit
            generator=rng(r,c['variant'])
            for ch,k in [('g1','w1'),('g2','w2')]:
                pred=spans;obs=x[k]
                if c['group']=='fixed':
                    detail=dict(slot_type=s['slot_type'],class_pt=cl,cap_pt=num(c['cap_pt']));actual=dict(group='fixed',action='fixed_inplace',detail=detail,context=None);pred,feasible=prediction(spans,r,actual,c['variant'],ch,False);channel_allowed=usable&feasible;obs=num(c['new_width']) if ch=='g1' or r['slot_type']!='T3' else x[k]
                else:channel_allowed=usable
                res=rank_attack(pred,prior,channel_allowed,obs,int(r['name_index']),generator,tol=.25);z=result_row(r,c['variant'],'refusal_aware',c['group'],ch,res,base,track='main',mode='fixed',metric='liberation',window=.25,legacy_room_origin=False,implementation_corrected=True);replacements[(r['slot_hash'],c['variant'],ch)]=z
        audit.append(dict(slot_hash=r['slot_hash'],variant=c['variant'],reason=c['reason'],correction='omit outcome condition for nongeometric refusal' if nongeometric else 'use detected T3 overflow branch',legacy_room_origin=False))
    out=[replacements.get((r['slot_hash'],r['variant'],r['channel']),r) for r in out];write(HERE/'refusal_aware_per_slot.csv',out);write(HERE/'refusal_correction_audit.csv',audit)
    groups=('track','mode','cohort','variant','attacker','group','channel','window','metric');write(HERE/'refusal_aware_by_outcome.csv',aggregate(out,groups));write(HERE/'refusal_aware_end_to_end.csv',aggregate([dict(r,group='all_retained_outputs') for r in out],groups));plain={(r['slot_hash'],r['variant'],r['channel']):r for r in raw if r['mode']=='fixed' and r['cohort']=='primary' and r['attacker']=='bin_aware' and num(r['window'])==.25};delta=[]
    for r in out:
        q=plain[(r['slot_hash'],r['variant'],r['channel'])];z=dict(r,group='paired_gain')
        for k in ['top1','top10','in_window','lift_top1','lift_top10','base_top1','base_top10']:z[k]=r[k]-q[k]
        z['bits']=None;delta.append(z)
    write(HERE/'refusal_aware_gain.csv',aggregate(delta,groups));save(HERE/'refusal_correction.json',dict(corrected_utc=utc(),constant_or_model_changes=False,raw_frozen_scores_preserved=True,affected_slot_policy_rows=len(audit),new_repairs_or_insertions=False,protocol_status='implementation correction after seal; disclose as deviation, not a new fitted model',legacy_room_origin=False))
if __name__=='__main__':main()
