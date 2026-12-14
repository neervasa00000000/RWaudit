"""Protocol tables from numeric rerun records; no parameter fitting."""
from r7_common import *
from scipy.stats import binomtest
GROUPS=('track','mode','cohort','variant','attacker','group','channel','window','metric')

def agg(rows,groups=GROUPS):
    rs=aggregate(rows,groups)
    for r in rs:
        if 'minus' in str(r.get('mode')):r['legacy_room_origin']='both compared modes'
    return rs

def main_tables():
    allrows=numeric(load(HERE/'main_scores.csv'));primary=[r for r in allrows if r['cohort']=='primary' and num(r['window'])==.25 and r['attacker']!='refusal_aware'];checks=load(HERE/'main_checks.csv');write(HERE/'table3_fixed_and_refused.csv',agg([r for r in allrows if num(r['window'])==.25 and r['attacker']!='refusal_aware']));e=[dict(r,original_group=r['group'],group='all_retained_outputs') for r in primary];exact=[r for r in e if r['variant']=='pymupdf'];e.extend(dict(r,mode='legacy',legacy_room_origin=True) for r in exact);write(HERE/'end_to_end_per_slot.csv',e);write(HERE/'table4_end_to_end.csv',agg(e))
    cov=[];causes=[]
    for mode in ['legacy','fixed']:
        for co in ['primary','unfit_t1']:
            for v in POLICIES:
                g=[r for r in checks if r['mode']==mode and r['cohort']==co and r['variant']==v]
                for typ in ['T1','T2','T3','all']:
                    h=[r for r in g if typ=='all' or r['slot_type']==typ]
                    if h:cov.append(dict(mode=mode,legacy_room_origin=mode=='legacy',cohort=co,variant=v,slot_type=typ,n=len(h),fixed=sum(r['group']=='fixed' for r in h),refused=sum(r['group']=='refused' for r in h),unmatched=sum(r['group']=='unmatched' for r in h),weighting='unweighted counts'))
                counter=collections.Counter((r['slot_type'],r['reason'] or 'unmatched_or_unspecified') for r in g if r['group']!='fixed')
                causes.extend(dict(mode=mode,legacy_room_origin=mode=='legacy',cohort=co,variant=v,slot_type=k[0],reason=k[1],n=n,weighting='unweighted counts') for k,n in sorted(counter.items()))
    write(HERE/'coverage.csv',cov);write(HERE/'refusal_causes.csv',causes)
    index={(r['mode'],r['slot_hash'],r['variant'],r['attacker'],r['channel']):r for r in e};diff=[]
    for mode in ['fixed','legacy']:
        for a,b in [(v,'pymupdf') for v in POLICIES[:3]]+[('class_2em','class_1em'),('class_0.5em','class_1em')]:
            for r in e:
                if r['mode']!=mode or r['variant']!=a or r['attacker']!='bin_aware':continue
                q=index[(mode,r['slot_hash'],b,r['attacker'],r['channel'])];z=dict(r,comparison=a+' minus '+b)
                for k in ['top1','top10','in_window','lift_top1','lift_top10','base_top1','base_top10']:z[k]=r[k]-q[k]
                z['bits']=None;diff.append(z)
    for r in e:
        if r['mode']!='fixed' or r['attacker']!='bin_aware':continue
        q=index[('legacy',r['slot_hash'],r['variant'],r['attacker'],r['channel'])];z=dict(r,mode='fixed-minus-legacy',comparison='fixed minus legacy')
        for k in ['top1','top10','in_window','lift_top1','lift_top10','base_top1','base_top10']:z[k]=r[k]-q[k]
        z['bits']=None;diff.append(z)
    write(HERE/'paired_differences.csv',agg(diff,GROUPS+('comparison',)));write(HERE/'paired_difference_per_slot.csv',diff)
    common=[];membership=[]
    for mode,label in [('fixed','new_common_fixed'),('legacy','legacy_common_fixed')]:
        ids=set.intersection(*[{r['slot_hash'] for r in checks if r['mode']==mode and r['cohort']=='primary' and r['variant']==v and r['group']=='fixed'} for v in POLICIES[:3]])
        membership.extend(dict(set=label,slot_hash=h,legacy_room_origin='both compared modes') for h in sorted(ids));common.extend(dict(r,group=label) for r in primary if r['variant'] in POLICIES[:3] and r['slot_hash'] in ids)
    write(HERE/'common_fixed_membership.csv',membership);write(HERE/'common_fixed_rates.csv',agg(common))
    cost=[]
    for key in sorted({(r['mode'],r['cohort'],r['variant'],r['slot_type']) for r in checks}):
        h=[r for r in checks if (r['mode'],r['cohort'],r['variant'],r['slot_type'])==key and r['group']=='fixed'];a=[num(r['new_width'])/num(r['old_width']) for r in h];b=[(num(r['new_width'])-num(r['old_width']))*num(r['height']) for r in h]
        if h:cost.append(dict(zip(['mode','cohort','variant','slot_type'],key),legacy_room_origin=key[0]=='legacy',n=len(h),width_ratio_mean=float(np.mean(a)),width_ratio_median=float(np.median(a)),extra_area_mean=float(np.mean(b)),extra_area_median=float(np.median(b)),weighting='unweighted fixed slots'))
    for mode in ['fixed','legacy']:
        for co in ['primary','unfit_t1']:
            for variant in POLICIES:
                h=[r for r in checks if r['mode']==mode and r['cohort']==co and r['variant']==variant and r['group']=='fixed']
                if not h:continue
                a=[num(r['new_width'])/num(r['old_width']) for r in h];b=[(num(r['new_width'])-num(r['old_width']))*num(r['height']) for r in h];cost.append(dict(mode=mode,cohort=co,variant=variant,slot_type='all',legacy_room_origin=mode=='legacy',n=len(h),width_ratio_mean=float(np.mean(a)),width_ratio_median=float(np.median(a)),extra_area_mean=float(np.mean(b)),extra_area_median=float(np.median(b)),weighting='unweighted fixed slots'))
    write(HERE/'cost.csv',cost)
    perpdf=[]
    for v in POLICIES:
        g=[r for r in checks if r['mode']=='fixed' and r['cohort']=='primary' and r['variant']==v];docs=sorted({r['doc_hash'] for r in g});counts=[sum(r['group']=='refused' for r in g if r['doc_hash']==d) for d in docs];allref=sum(all(r['group']=='refused' for r in g if r['doc_hash']==d) for d in docs)
        for population,arr in [('evaluated_primary_PDFs',counts),('all_226_attempted_PDFs',counts+[0]*(226-len(docs)))]:perpdf.append(dict(variant=v,legacy_room_origin=False,population=population,n_pdfs=len(arr),mean_refusals=float(np.mean(arr)),median_refusals=float(np.median(arr)),pdfs_with_refusal=sum(n>0 for n in arr),share_with_refusal=sum(n>0 for n in arr)/len(arr),all_slots_refused_pdfs=allref,share_all_refused=allref/len(arr),weighting='unweighted PDF rate; zero-slot PDFs never all-refused'))
    write(HERE/'per_pdf_refusals.csv',perpdf)
    write(HERE/'field_T1T2_fixed.csv',agg([r for r in allrows if r['variant']=='field' and r['slot_type'] in ['T1','T2'] and r['group']=='fixed' and num(r['window'])==.25]))
    old=numeric(load(R5/'accepted_per_slot.csv'));oldindex={(r['cohort'],r['slot_hash'],r['variant'],r['attacker'],r['channel']):r for r in old};comparison=[]
    for r in allrows:
        if r['mode']!='legacy' or num(r['window'])!=.25 or r['attacker']=='refusal_aware':continue
        q=oldindex[(r['cohort'],r['slot_hash'],r['variant'],r['attacker'],r['channel'])]
        for k in ['top1','top10','in_window','lift_top1','lift_top10','bits']:
            a=num(r[k]);b=num(q[k]);same=(not np.isfinite(a) and not np.isfinite(b)) or np.isclose(a,b,atol=1e-10,rtol=1e-10)
            if not same:comparison.append(dict(cohort=r['cohort'],slot_hash=r['slot_hash'],variant=r['variant'],attacker=r['attacker'],channel=r['channel'],metric=k,old=clean(b),rerun=clean(a),legacy_room_origin=True))
    write(HERE/'legacy_discrepancies.csv',comparison,fields=['cohort','slot_hash','variant','attacker','channel','metric','old','rerun','legacy_room_origin']);save(HERE/'legacy_reproduction.json',dict(primary_metrics_exact=not any(r['metric']!='bits' for r in comparison),all_metrics_including_bits_exact=not comparison,mismatches=len(comparison),primary_metric_mismatches=sum(r['metric']!='bits' for r in comparison),legacy_room_origin=True))
    # Every verification is diagnostic evidence, not an imputed privacy success.
    verification=[]
    for mode in ['fixed','legacy']:
        for v in POLICIES:
            g=[r for r in checks if r['mode']==mode and r['variant']==v];fixed=[r for r in g if r['group']=='fixed'];outs=[r for r in load(HERE/'main_outside.csv') if r['mode']==mode and r['variant']==v]
            verification.append(dict(mode=mode,legacy_room_origin=mode=='legacy',variant=v,fixed_slots=len(fixed),one_bar_pass=sum(r['one_bar']=='1' for r in fixed),width_pass=sum(r['width_matches']=='1' for r in fixed),no_residual_glyphs_pass=sum(r['no_residual_glyphs']=='1' for r in g),observed_slots=len(g),relayout_word_order_failures=sum(r['unchanged_words']=='0' for r in fixed),outside_checked_files=len(outs),outside_failed_files=sum(r['outside_passed']=='False' for r in outs),text_changed_files=sum(int(r['text'])>0 for r in outs),drawing_changed_files=sum(int(r['drawings'])>0 for r in outs),image_changed_files=sum(int(r['images'])>0 for r in outs)))
    write(HERE/'verification.csv',verification)
    # Field cohorts: all-retained paired contexts, and separate fixed populations.
    fields=[r for r in allrows if r['variant']=='field' and r['slot_type']=='T1' and r['attacker']=='bin_aware' and num(r['window'])==.25];write(HERE/'table6_field_rates.csv',agg(fields));pairs=[]
    for mode in ['fixed','legacy']:
        for channel in ['g1','g2']:
            a={r['context_hash']:r for r in fields if r['mode']==mode and r['channel']==channel and r['cohort']=='primary'};b={r['context_hash']:r for r in fields if r['mode']==mode and r['channel']==channel and r['cohort']=='unfit_t1'};ids=set(a)&set(b)
            for scope in ['both_inserted','both_fixed']:
                subset={h for h in ids if scope=='both_inserted' or a[h]['group']==b[h]['group']=='fixed'};rs=[dict(doc_hash=a[h]['doc_hash'],difference=b[h]['top10']-a[h]['top10']) for h in sorted(subset)];ci=prev.old.paired_ci(rs);bc=sum(a[h]['top10']==1 and b[h]['top10']==0 for h in subset);cb=sum(a[h]['top10']==0 and b[h]['top10']==1 for h in subset);pairs.append(dict(mode=mode,legacy_room_origin=mode=='legacy',channel=channel,scope=scope,**ci,b=bc,c=cb,mcnemar_p=1 if not bc+cb else float(binomtest(min(bc,cb),bc+cb,.5).pvalue),weighting='unweighted paired T1'))
    write(HERE/'table6_field_pairs.csv',pairs)

def embedded_tables():
    rows=numeric(load(HERE/'embedded_scores.csv'));write(HERE/'embedded_rates.csv',agg([r for r in rows if num(r['window'])==.25]));write(HERE/'embedded_end_to_end.csv',agg([dict(r,original_group=r['group'],group='all_retained_outputs') for r in rows if num(r['window'])==.25]));write(HERE/'window_curve.csv',agg([dict(r,group='all_retained_outputs') for r in rows+numeric(load(HERE/'main_scores.csv')) if r['attacker']=='bin_aware' and r['variant'] in ['pymupdf']+POLICIES[:3]]));statuses=load(HERE/'embedded_statuses.csv');families={r['slot_hash']:r['family'] for r in statuses};write(HERE/'embedded_family_rates.csv',agg([dict(r,family=families[r['slot_hash']],group='all_retained_outputs') for r in rows if num(r['window'])==.25],GROUPS+('family',)));counter=collections.Counter((r['slot_type'],r['family'],r['status'],r['feasible']) for r in statuses);write(HERE/'embedded_feasibility.csv',[dict(slot_type=k[0],family=k[1],status=k[2],font_feasible=k[3],n=n,legacy_room_origin=False,weighting='unweighted counts') for k,n in sorted(counter.items())]);ids={r['slot_hash'] for r in statuses if r['status']=='rendered'};matched=[dict(r,track='matched_same_embedded_slots') for r in numeric(load(HERE/'main_scores.csv')) if r['mode']=='fixed' and r['cohort']=='primary' and r['slot_hash'] in ids and num(r['window'])==.25 and r['attacker']=='bin_aware' and r['variant'] in ['pymupdf']+POLICIES[:4]];write(HERE/'matched_same_slots.csv',agg([dict(r,group='all_retained_outputs') for r in matched]));save(HERE/'embedded_population.json',dict(assigned=422,font_feasible=sum(r['feasible']=='1' for r in statuses),rendered=len(ids),kerning_data_rendered=sum(r['status']=='rendered' and r.get('kerning_data')=='True' for r in statuses),legacy_room_origin=False))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('part',choices=['main','embedded']);a=p.parse_args();main_tables() if a.part=='main' else embedded_tables();print(a.part,'tables complete',flush=True)
