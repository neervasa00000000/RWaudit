"""Rebuild metric tables from public sanitized evidence only. No attacks, documents or salt.
Historical source/provenance records are immutable inputs; source-dependent extraction
is separately implemented in review5_sources.py and review5_extract.py.
"""
import argparse,collections,csv,json,math,shutil
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
SEED=20261213
WEIGHTS={'T1':59/512,'T2':58/512,'T3':395/512}
VARIANTS=['pymupdf','stirling_pad0','stirling_pad3','pdfredactor','class_0.5em','class_1em','class_2em','field','class_0.5em_norel']

def num(x):return float('nan') if x in ('',None) else float(x)


def clean(x):return None if x is None or not np.isfinite(float(x)) else float(x)


def load(p):
    with Path(p).open(newline='') as f:return list(csv.DictReader(f))


def write(p,rows,fields=None):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
    tmp=p.with_suffix(p.suffix+'.tmp')
    with tmp.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
    tmp.replace(p)


def aggregate(rows,groups=('split','cohort','variant','attacker','group','channel'),label=''):
    """Every rate and lift gets a document-cluster, fixed-type-weight CI."""
    from collections import defaultdict
    buckets=defaultdict(list)
    for r in rows:buckets[tuple(r.get(k,'') for k in groups)].append(r)
    out=[];metrics=['top1','top10','in_window','base_top1','base_top10','lift_top1','lift_top10','bits']
    for key,group in sorted(buckets.items()):
        for kind in ['T1','T2','T3','all','weighted']:
            g=[r for r in group if kind in ('all','weighted') or r['slot_type']==kind]
            if not g:continue
            types=sorted({r['slot_type'] for r in g});mass=sum(WEIGHTS[t] for t in types)
            row=dict(zip(groups,key));row.update(slot_type=kind,n=len(g),n_docs=len({r['doc_hash'] for r in g}),included_types=';'.join(types),weight_mass=mass if kind=='weighted' else '',population=label)
            docs=sorted({r['doc_hash'] for r in g});di={d:i for i,d in enumerate(docs)}
            ts=types if kind=='weighted' else ['all'];ti={t:i for i,t in enumerate(ts)}
            a=np.zeros((len(docs),len(ts),len(metrics)));b=np.zeros_like(a)
            for r in g:
                i=di[r['doc_hash']];j=ti[r['slot_type'] if kind=='weighted' else 'all']
                for k,m in enumerate(metrics):
                    x=num(r.get(m))
                    if np.isfinite(x):a[i,j,k]+=x;b[i,j,k]+=1
            w=np.array([WEIGHTS[t]/mass for t in types]) if kind=='weighted' else np.ones(1)
            draws=np.random.default_rng(SEED).multinomial(len(docs),np.full(len(docs),1/len(docs)),size=2000)
            aa=(draws @ a.reshape(len(docs),-1)).reshape(2000,len(ts),len(metrics));bb=(draws @ b.reshape(len(docs),-1)).reshape(2000,len(ts),len(metrics))
            with np.errstate(divide='ignore',invalid='ignore'):
                point=(a.sum(axis=0)/b.sum(axis=0)*w[:,None]).sum(axis=0)
                boots=(aa/bb*w[None,:,None]).sum(axis=1)
            for k,m in enumerate(metrics):
                vals=boots[:,k];vals=vals[np.isfinite(vals)];row[m]=clean(point[k]);row[m+'_lo']=None if not len(vals) else float(np.quantile(vals,.025));row[m+'_hi']=None if not len(vals) else float(np.quantile(vals,.975));row[m+'_valid_bootstraps']=len(vals)
            out.append(row)
    return out


def paired_ci(rows,metric='difference'):
    if not rows:return dict(n=0,mean=None,lo=None,hi=None)
    docs=sorted({r['doc_hash'] for r in rows});s=np.array([sum(float(r[metric]) for r in rows if r['doc_hash']==d) for d in docs]);n=np.array([sum(r['doc_hash']==d for r in rows) for d in docs]);draw=np.random.default_rng(SEED).multinomial(len(docs),np.full(len(docs),1/len(docs)),size=2000);v=(draw @ s)/(draw @ n)
    return dict(n=len(rows),mean=float(s.sum()/n.sum()),lo=float(np.quantile(v,.025)),hi=float(np.quantile(v,.975)))


def descriptive(rows,key):
    x=np.asarray([num(r.get(key)) for r in rows]);x=x[np.isfinite(x)]
    return {key+'_n':len(x),key+'_mean':None if not len(x) else float(x.mean()),key+'_median':None if not len(x) else float(np.median(x)),key+'_q25':None if not len(x) else float(np.quantile(x,.25)),key+'_q75':None if not len(x) else float(np.quantile(x,.75))}


def cap_cost(geo,old):
    lookup={(r['slot_hash'],r['variant']):r for r in geo if r['split']=='thread1' and r['cohort']=='primary'}
    capcounts=[];cost=[];metrics=[]
    for v in ['class_0.5em','class_1em','class_2em']:
        g=[r for r in lookup.values() if r['variant']==v and r['group']=='fixed']
        for kind in ['T1','T2','T3','all']:
            s=[r for r in g if kind=='all' or r['slot_type']==kind]
            if not s:continue
            capcounts.append(dict(variant=v,slot_type=kind,n=len(s),cap_equal=sum(abs(num(r['new_width'])-num(r['cap_pt']))<=.02 for r in s),strict_binding=sum(int(r['cap_hit']) for r in s)))
            derived=[dict(width_ratio=num(r['new_width'])/num(r['old_width']),extra_area=num(r['new_width'])*num(r['box_height'])-num(r['old_width'])*num(r['old_height']),extra_area_fraction=(num(r['new_width'])*num(r['box_height']))/(num(r['old_width'])*num(r['old_height']))-1) for r in s]
            cost.append(dict(variant=v,slot_type=kind,n=len(s),**descriptive(derived,'width_ratio'),**descriptive(derived,'extra_area'),**descriptive(derived,'extra_area_fraction')))
    for r in old:
        if r['cohort']!='primary' or r['variant'] not in ['class_0.5em','class_1em','class_2em'] or r['group']!='fixed':continue
        x=lookup[(r['slot_hash'],r['variant'])]
        metrics.append(dict(r,cap_group='cap_equal' if abs(num(x['new_width'])-num(x['cap_pt']))<=.02 else 'non_cap'))
    write(HERE/'a2_cap_counts.csv',capcounts);write(HERE/'a2_cap_metrics.csv',aggregate(metrics,groups=('variant','attacker','group','channel','cap_group')));write(HERE/'a3_width_area_cost.csv',cost)


def common_and_pair(old):
    primary=[r for r in old if r['cohort']=='primary'];index={(r['slot_hash'],r['variant'],r['attacker'],r['channel']):r for r in primary};out=[];common_records=[]
    for cl in ['class_0.5em','class_1em','class_2em']:
        ids={r['slot_hash'] for r in primary if r['variant']=='field' and r['group']=='fixed' and r['slot_type'] in ['T1','T2']}
        ids &= {r['slot_hash'] for r in primary if r['variant']==cl and r['group']=='fixed'}
        common_records.extend(dict(r,comparison=cl) for r in primary if r['slot_hash'] in ids and r['variant'] in ('field',cl))
        for attacker in ['tightest_exact','bin_aware','tool_aware_offset']:
            for ch in ['g1','g2']:
                for metric in ['top1','top10','in_window','lift_top1','lift_top10']:
                    diffs=[]
                    for h in sorted(ids):
                        left=index[(h,'field',attacker,ch)];right=index[(h,cl,attacker,ch)];diffs.append(dict(doc_hash=left['doc_hash'],difference=float(left[metric])-float(right[metric])))
                    out.append(dict(comparison='field_minus_'+cl,attacker=attacker,channel=ch,metric=metric,**paired_ci(diffs)))
    write(HERE/'a6_common_t1t2_differences.csv',out)
    write(HERE/'a6_common_t1t2_rates.csv',aggregate(common_records,groups=('comparison','variant','attacker','group','channel')))
    fields=[r for r in old if r['variant']=='field' and r['slot_type']=='T1'];paired=[];membership=[]
    for attacker in ['tightest_exact','bin_aware','tool_aware_offset']:
        for ch in ['g1','g2']:
            a={r['context_hash']:r for r in fields if r['cohort']=='primary' and r['attacker']==attacker and r['channel']==ch};b={r['context_hash']:r for r in fields if r['cohort']=='unfit_t1' and r['attacker']==attacker and r['channel']==ch}
            for scope in ['both_rendered','both_fixed']:
                ids=set(a)&set(b);ids={h for h in ids if a[h]['group'] not in ['tool_failure','fix_failure'] and b[h]['group'] not in ['tool_failure','fix_failure']}
                if scope=='both_fixed':ids={h for h in ids if a[h]['group']=='fixed' and b[h]['group']=='fixed'}
                diffs=[dict(doc_hash=a[h]['doc_hash'],difference=float(b[h]['top10'])-float(a[h]['top10'])) for h in ids];bc=sum(a[h]['top10']==1 and b[h]['top10']==0 for h in ids);cb=sum(a[h]['top10']==0 and b[h]['top10']==1 for h in ids)
                paired.append(dict(scope=scope,attacker=attacker,channel=ch,fit_successes=sum(int(a[h]['top10']) for h in ids),unfit_successes=sum(int(b[h]['top10']) for h in ids),b=bc,c=cb,mcnemar_p=1. if not bc+cb else float(binomtest(min(bc,cb),bc+cb,.5).pvalue),**paired_ci(diffs)))
                if attacker=='bin_aware' and ch=='g1':membership.extend(dict(context_hash=h,doc_hash=a[h]['doc_hash'],scope=scope,fit_group=a[h]['group'],unfit_group=b[h]['group'],fit_top10=a[h]['top10'],unfit_top10=b[h]['top10']) for h in sorted(ids))
    write(HERE/'a6_field_paired.csv',paired);write(HERE/'a6_field_paired_membership.csv',membership)
    write(HERE/'a6_field_separate_fixed.csv',aggregate([r for r in fields if r['group']=='fixed']))


def detection_and_non_targets():
    det=load(HERE/'detections.csv');out=[]
    for split in ['thread0','thread1']:
        rows=[r for r in det if r['split']==split and r['cohort']=='primary'];docs=sorted({r['doc_hash'] for r in rows})
        a=np.array([[sum(int(r[k]) for r in rows if r['doc_hash']==d) for k in ['tp','fp','fn']] for d in docs]);tot=a.sum(axis=0);draw=np.random.default_rng(SEED).multinomial(len(docs),np.full(len(docs),1/len(docs)),size=2000);b=draw @ a
        with np.errstate(invalid='ignore',divide='ignore'):p=b[:,0]/(b[:,0]+b[:,1]);rec=b[:,0]/(b[:,0]+b[:,2])
        out.append(dict(split=split,mode='boxes',tp=int(tot[0]),fp=int(tot[1]),fn=int(tot[2]),precision=float(tot[0]/(tot[0]+tot[1])),precision_lo=float(np.nanquantile(p,.025)),precision_hi=float(np.nanquantile(p,.975)),recall=float(tot[0]/(tot[0]+tot[2])),recall_lo=float(np.nanquantile(rec,.025)),recall_hi=float(np.nanquantile(rec,.975))))
    write(HERE/'a4_detection.csv',out)
    groups=collections.Counter((r['split'],r['cohort'],r['variant'],r['action'],r['geometry_category']) for r in load(HERE/'unmatched.csv'))
    write(HERE/'a4_unmatched_fixed_rectangles.csv',[dict(split=k[0],cohort=k[1],variant=k[2],action=k[3],geometry_category=k[4],n=n,interpretation='unmatched to synthetic ground truth; geometry proxy is not a manual semantic non-redaction label') for k,n in sorted(groups.items())])


def justification_and_overlap(geo,old):
    assigned=assigned_justification();a={r['context_hash']:int(r['justified']) for r in assigned};out=[]
    for pop,rs in [('assigned_T3',assigned),('inserted_T3',[r for r in load(HERE/'slots.csv') if r['split']=='thread1' and r['cohort']=='primary' and r['slot_type']=='T3'])]:
        out.append(dict(population=pop,variant='none',outcome='all',n=len(rs),justified=sum(int(r['justified']) for r in rs),share=sum(int(r['justified']) for r in rs)/len(rs) if rs else None))
    lookup={(r['slot_hash'],r['variant']):r for r in geo if r['split']=='thread1'}
    for v in ['class_0.5em','class_1em','class_2em','field']:
        for group in ['fixed','refused','unmatched']:
            rows=[r for r in geo if r['split']=='thread1' and r['cohort']=='primary' and r['slot_type']=='T3' and r['variant']==v and r['group']==group]
            out.append(dict(population='inserted_T3',variant=v,outcome=group,n=len(rows),justified=sum(int(r['justified']) for r in rows),share=sum(int(r['justified']) for r in rows)/len(rows) if rows else None))
    write(HERE/'a5_justified_counts.csv',out)
    overlap=[];counts=[]
    for r in old:
        x=lookup.get((r['slot_hash'],r['variant']))
        if x is None or r['cohort']!='primary':continue
        overlap.append(dict(r,overlap_group='overlap' if int(x.get('overlap') or 0) else 'no_overlap'))
    for v in VARIANTS:
        for t in ['T1','T2','T3','all']:
            g=[r for r in geo if r['split']=='thread1' and r['cohort']=='primary' and r['variant']==v and (t=='all' or r['slot_type']==t)]
            counts.append(dict(variant=v,slot_type=t,n=len(g),with_next_word=sum(int(r.get('next_word_present') or 0) for r in g),overlap=sum(int(r.get('overlap') or 0) for r in g),reader_skips_next=sum(num(r.get('next_reader_jump_pt'))>.4 for r in g),g2_fallback=sum(int(r.get('g2_fallback') or 0) for r in g)))
    write(HERE/'a7_overlap_counts.csv',counts);write(HERE/'a7_overlap_metrics.csv',aggregate(overlap,groups=('variant','attacker','group','channel','overlap_group')))



def assigned_justification():return load(HERE/'a5_assigned_contexts.csv')

def converted(rows):
    for r in rows:
        for k in ['top1','top10','in_window','base_top1','base_top10','lift_top1','lift_top10','bits']:
            if k in r:r[k]=clean(num(r[k]))
    return rows

def main():
    global HERE
    p=argparse.ArgumentParser();p.add_argument('--output-dir',type=Path,required=True);p.add_argument('--plot',action='store_true');args=p.parse_args();source=Path(__file__).resolve().parent;HERE=args.output_dir.resolve();HERE.mkdir(parents=True,exist_ok=True)
    if HERE==source:raise SystemExit('Use a separate output directory; published evidence is read-only.')
    inputs=['geometry.csv','slots.csv','unmatched.csv','detections.csv','accepted_per_slot.csv','a1_model_per_slot.csv','b1_whole_line_per_slot.csv','b1_whole_line_status.csv','b1_safe_whole_line_per_slot.csv','b1_safe_whole_line_status.csv','b2_cross_metric_per_slot.csv','b2_original_font_per_slot.csv','b2_original_font_status.csv','b3_justified_per_slot.csv','b3_justified_status.csv','a5_assigned_contexts.csv','a4_unmatched_object_actions.csv','benchmark_step_cells.csv','a8_consistency.csv']
    for name in inputs:shutil.copyfile(source/name,HERE/name)
    for name in ['a8_no_slot_documents.csv','c_prereg_git_history.csv','c_provenance.json','prereg_amendment_hashes.json','a1_execution_path.csv','a1_engine_source_evidence.csv','a1_engine_log_counts.csv','a1_historical_reader_comparison.csv','a1_synthetic_padding_probe.csv','a1_synthetic_option_transport_probe.csv','source_quotes.csv']:
        shutil.copyfile(source/name,HERE/name)
    old=converted(load(HERE/'accepted_per_slot.csv'));geo=load(HERE/'geometry.csv')
    write(HERE/'a6_per_type_all_policies.csv',aggregate(old));write(HERE/'a1_model_evaluation.csv',aggregate(converted(load(HERE/'a1_model_per_slot.csv'))))
    cap_cost(geo,old);detection_and_non_targets();justification_and_overlap(geo,old);common_and_pair(old)
    for stage in ['b1_whole_line','b1_safe_whole_line','b2_original_font','b3_justified']:
        rs=converted(load(HERE/(stage+'_per_slot.csv')));write(HERE/(stage+'_summary.csv'),aggregate(rs))
        if stage=='b3_justified':write(HERE/'b3_common_context_summary.csv',aggregate([dict(r,group='all_outputs') for r in rs]))
    cross=converted(load(HERE/'b2_cross_metric_per_slot.csv'));write(HERE/'b2_cross_metric_summary.csv',aggregate(cross,groups=('metric_case','variant','attacker','group','channel')))
    available={r['slot_hash'] for r in cross if r['metric_case']=='dejavu' and r['group']!='metric_font_unavailable'};common=[r for r in cross if r['slot_hash'] in available and r['group']!='metric_font_unavailable'];common.extend(dict(r,metric_case='matched_liberation') for r in old if r['slot_hash'] in available and r['cohort']=='primary' and r['variant'] in ['pymupdf','class_0.5em','class_1em','class_2em']);write(HERE/'b2_cross_metric_common_summary.csv',aggregate(common,groups=('metric_case','variant','attacker','group','channel')))
    stats=[];per=[]
    for split in ['thread0','thread1']:
        for cohort in ['primary','unfit_t1']:
            for variant in ['stirling_pad0','stirling_pad3']:
                g=[r for r in geo if r['split']==split and r['cohort']==cohort and r['variant']==variant and r['kind']=='vector'];z=dict(split=split,cohort=cohort,variant=variant,n_vector=len(g))
                if not g:continue
                for m in ['ratio','offset']:
                    xs=np.array([num(r['w1'])/num(r['true_width']) if m=='ratio' else num(r['w1'])-num(r['true_width']) for r in g]);z[m+'_q25']=float(np.quantile(xs,.25));z[m+'_median']=float(np.median(xs));z[m+'_q75']=float(np.quantile(xs,.75));z[m+'_iqr']=z[m+'_q75']-z[m+'_q25']
                stats.append(z)
    write(HERE/'a1_all_cohort_geometry_summary.csv',stats)
    primary_summary=[];slot_geometry=[]
    for split in ['thread0','thread1']:
        for variant in ['stirling_pad0','stirling_pad3']:
            g=[r for r in geo if r['split']==split and r['cohort']=='primary' and r['variant']==variant and r['kind']=='vector'];derived=[dict(r,ratio=num(r['w1'])/num(r['true_width']),offset=num(r['w1'])-num(r['true_width'])) for r in g];primary_summary.append(dict(split=split,variant=variant,n_vector=len(g),**descriptive(derived,'ratio'),**descriptive(derived,'offset')))
    for r in geo:
        if r['variant'].startswith('stirling'):
            s=num(r.get('true_width'));w=num(r.get('w1'));slot_geometry.append({**{k:r[k] for k in ['split','cohort','slot_hash','doc_hash','name_hash','slot_type','variant','kind']},'text_width':clean(s),'observed_width':clean(w),'ratio':clean(w/s) if s>0 else None,'offset':clean(w-s)})
    write(HERE/'a1_width_offset_summary.csv',primary_summary);write(HERE/'a1_stirling_per_slot_geometry.csv',slot_geometry)
    pairs={(r['split'],r['cohort'],r['slot_hash'],r['variant']):r for r in geo};deltas=[]
    for split in ['thread0','thread1']:
        values=[]
        for r in geo:
            if r['split']!=split or r['cohort']!='primary' or r['variant']!='stirling_pad0' or r['kind']!='vector':continue
            q=pairs[(split,'primary',r['slot_hash'],'stirling_pad3')]
            if q['kind']=='vector':values.append([num(q['w1'])-num(r['w1']),num(q['box_height'])-num(r['box_height'])])
        x=np.array(values);deltas.append(dict(split=split,n_paired=len(x),width_delta_min=float(x[:,0].min()),width_delta_median=float(np.median(x[:,0])),width_delta_max=float(x[:,0].max()),height_delta_min=float(x[:,1].min()),height_delta_median=float(np.median(x[:,1])),height_delta_max=float(x[:,1].max())))
    write(HERE/'a1_padding_deltas.csv',deltas)
    statuses=load(HERE/'b1_safe_whole_line_status.csv');cost=[]
    for typ in ['T1','T2','T3','all']:
        g=[r for r in statuses if typ=='all' or r['slot_type']==typ];s=[r for r in g if r['status']=='rendered'];cost.append(dict(slot_type=typ,assigned=len(g),rendered=len(s),refused=len(g)-len(s),all_published_outside_line_unchanged=all(r['outside_line_unchanged']=='1' for r in s),mean_words_hidden=float(np.mean([num(r['words_hidden']) for r in s])),median_words_hidden=float(np.median([num(r['words_hidden']) for r in s])),mean_additional_words_hidden=float(np.mean([num(r['additional_words_hidden']) for r in s])),median_additional_words_hidden=float(np.median([num(r['additional_words_hidden']) for r in s])),line_word_share_lost=1.))
    write(HERE/'b1_cost_and_safety.csv',cost)
    primary_n=len({r['slot_hash'] for r in old if r['cohort']=='primary'});eligibility=load(HERE/'b2_original_font_status.csv');ec=collections.Counter(r['status'] for r in eligibility);write(HERE/'b2_embedded_font_feasibility.csv',[dict(inserted_primary_n=primary_n,embedded_eligible=len(eligibility),rendered=ec['rendered'],overflow=ec['original_metric_overflow'],other_failures=sum(v for k,v in ec.items() if k not in ['rendered','original_metric_overflow']))])
    old_just=load(HERE/'a5_justified_counts.csv');new_just=load(HERE/'b3_justified_status.csv');alt=[]
    for variant in ['class_0.5em','class_1em','class_2em']:
        groups={r['outcome']:r for r in old_just if r['variant']==variant};current=sum(r['cohort']=='primary' and r['variant']==variant and r['attacker']=='tightest_exact' and r['channel']=='g1' and r['group']=='refused' for r in old);added=int(groups['fixed']['justified'])+int(groups['unmatched']['justified']);changed=current-int(groups['refused']['justified'])+sum(r.get(variant+'_outcome')=='refused' for r in new_just);total=current+added;alt.append(dict(variant=variant,inserted_primary_n=primary_n,current_refused=current,additional_refusals_from_successful_fixes=groups['fixed']['justified'],additional_refusals_from_unmatched=groups['unmatched']['justified'],all_justified_T3_refused=len(new_just),alternative_total_refused=total,old_refusal_share=current/primary_n,new_refusal_share=total/primary_n,increase_pp=100*added/primary_n,rejustified_pipeline_refused=changed,increase_from_rejustified_pp=100*(total-changed)/primary_n))
    write(HERE/'b3_refuse_justified_alternative.csv',alt)
    # Source-number/history records are immutable audit inputs. Recompute the
    # benchmark population/gain fields from public aggregate cells.
    cons=load(HERE/'a8_consistency.csv');cells=load(HERE/'benchmark_step_cells.csv');by={r['item']:r for r in cons}
    for lid in ['all']+sorted({r['list_id'] for r in cells}):
        for family in ['all','proportional']:
            g=[r for r in cells if (lid=='all' or r['list_id']==lid) and (family=='all' or r['font']!='LiberationMono')];by['step_cells_'+lid+'_'+family]['value']=len(g);by['gain_C32_C64_'+lid+'_'+family]['value']=float(np.mean([num(r['C32'])-num(r['C64']) for r in g]));by['step_max_abs_error_'+lid+'_'+family]['value']=max(abs(num(r['d_meas'])-num(r['d_pred'])) for r in g)
    write(HERE/'a8_consistency.csv',cons)
    failures=collections.Counter(r['reason'] for r in load(HERE/'a8_no_slot_documents.csv'));write(HERE/'a8_all_insertion_failure_reasons.csv',[dict(reason=k,documents=v) for k,v in sorted(failures.items())])
    actions=load(HERE/'a4_unmatched_object_actions.csv');objects=[]
    for split in ['thread0','thread1']:
        for cohort in ['primary','unfit_t1']:
            g=[r for r in actions if r['split']==split and r['cohort']==cohort]
            if g:objects.append(dict(split=split,cohort=cohort,policy_actions=len(g),unique_original_rectangles=len({r['object_hash'] for r in g}),widen_actions=sum(num(r['new_width'])>num(r['old_width'])+.02 for r in g),relayout_actions=sum(r['action']=='relaid_out' for r in g),confirmed_semantic_nonredaction_count='not manually labelled'))
    write(HERE/'a4_unmatched_object_counts.csv',objects)
    unequal=[];fields=[r for r in old if r['variant']=='field' and r['slot_type']=='T1' and r['group']=='fixed']
    for attacker in ['tightest_exact','bin_aware','tool_aware_offset']:
        for channel in ['g1','g2']:
            g=[r for r in fields if r['attacker']==attacker and r['channel']==channel];docs=sorted({r['doc_hash'] for r in g});s=np.zeros((len(docs),2));n=np.zeros_like(s)
            for i,doc in enumerate(docs):
                for j,cohort in enumerate(['primary','unfit_t1']):
                    rs=[r for r in g if r['doc_hash']==doc and r['cohort']==cohort];s[i,j]=sum(r['top10'] for r in rs);n[i,j]=len(rs)
            draws=np.random.default_rng(SEED).multinomial(len(docs),np.full(len(docs),1/len(docs)),size=2000)
            with np.errstate(divide='ignore',invalid='ignore'):v=(draws @ s)/(draws @ n)
            delta=v[:,1]-v[:,0];delta=delta[np.isfinite(delta)];point=s.sum(axis=0)/n.sum(axis=0);unequal.append(dict(attacker=attacker,channel=channel,fit_n=int(n[:,0].sum()),unfit_n=int(n[:,1].sum()),fit_successes=int(s[:,0].sum()),unfit_successes=int(s[:,1].sum()),difference=float(point[1]-point[0]),lo=float(np.quantile(delta,.025)),hi=float(np.quantile(delta,.975)),interpretation='unequal conditional fixed populations; descriptive, not a paired causal effect'))
    write(HERE/'a6_unequal_fixed_difference.csv',unequal)
    if args.plot:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig,axes=plt.subplots(1,2,figsize=(10,4),sharey=True)
        for ax,split in zip(axes,['thread0','thread1']):
            g=[r for r in geo if r['split']==split and r['cohort']=='primary' and r['variant']=='stirling_pad0' and r['kind']=='vector'];ax.scatter([num(r['true_width']) for r in g],[num(r['w1'])-num(r['true_width']) for r in g],s=9,alpha=.45,color='#2563eb');ax.set_title(split);ax.set_xlabel('Inserted synthetic text width (pt)');ax.axhline(0,color='gray',linewidth=.7);ax.grid(alpha=.2)
        axes[0].set_ylabel('Tightest box minus text width (pt)');fig.suptitle('Saved Stirling observations; padding settings coincide');fig.tight_layout();fig.savefig(HERE/'a1_offset_scatter.svg',metadata={'Date':None});plt.close(fig)
    print('Public evidence replay complete: no documents, names, salt, network, calibration or candidate attacks read/executed.')

if __name__=='__main__':main()
