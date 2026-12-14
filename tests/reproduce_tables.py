"""Public-score statistical replay and numerical reference gate; no attacks."""
import sys,json,csv,math,importlib.util,argparse
from pathlib import Path
import numpy as np

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();src=Path(__file__).resolve().parents[1]/'results/review7';a.out.mkdir(parents=True,exist_ok=True);spec=importlib.util.spec_from_file_location('public_stats',Path(__file__).resolve().parent/'statistics.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    groups=('track','mode','cohort','variant','attacker','group','channel','window','metric')
    def agg(rows,extra=()):
        rs=m.aggregate(rows,groups+extra)
        for r in rs:r['legacy_room_origin']='both compared modes' if 'minus' in r.get('mode','') else r.get('mode')=='legacy';r['weighting']='natural_type_weighted' if r['slot_type']=='weighted' else 'unweighted'
        return rs
    jobs={}
    end=m.converted(m.load(src/'end_to_end_per_slot.csv'));jobs['table4_end_to_end.csv']=agg(end);mainrows=m.converted(m.load(src/'main_scores.csv'));embedded=m.converted(m.load(src/'embedded_scores.csv'));jobs['table3_fixed_and_refused.csv']=agg([r for r in mainrows if float(r['window'])==.25 and r['attacker']!='refusal_aware']);jobs['paired_differences.csv']=agg(m.converted(m.load(src/'paired_difference_per_slot.csv')),('comparison',));jobs['embedded_rates.csv']=agg([r for r in embedded if float(r['window'])==.25]);jobs['embedded_end_to_end.csv']=agg([dict(r,group='all_retained_outputs') for r in embedded if float(r['window'])==.25]);jobs['window_curve.csv']=agg([dict(r,group='all_retained_outputs') for r in mainrows+embedded if r['attacker']=='bin_aware' and r['variant'] in ['pymupdf','class_0.5em','class_1em','class_2em']]);jobs['embedded_metric_differences.csv']=agg(m.converted(m.load(src/'embedded_metric_difference_per_slot.csv')),('comparison',));fields=[r for r in mainrows if r['variant']=='field' and r['slot_type']=='T1' and r['attacker']=='bin_aware' and float(r['window'])==.25]
    jobs['table6_field_rates.csv']=agg(fields);pairs=[]
    for mode in ['fixed','legacy']:
        for channel in ['g1','g2']:
            left={r['context_hash']:r for r in fields if r['mode']==mode and r['channel']==channel and r['cohort']=='primary'};right={r['context_hash']:r for r in fields if r['mode']==mode and r['channel']==channel and r['cohort']=='unfit_t1'}
            for scope in ['both_inserted','both_fixed']:
                ids={h for h in set(left)&set(right) if scope=='both_inserted' or left[h]['group']==right[h]['group']=='fixed'};rs=[dict(doc_hash=left[h]['doc_hash'],difference=right[h]['top10']-left[h]['top10']) for h in sorted(ids)];ci=m.paired_ci(rs);bc=sum(left[h]['top10']==1 and right[h]['top10']==0 for h in ids);cb=sum(left[h]['top10']==0 and right[h]['top10']==1 for h in ids);pairs.append(dict(mode=mode,legacy_room_origin=mode=='legacy',channel=channel,scope=scope,**ci,b=bc,c=cb,mcnemar_p=1 if not bc+cb else float(m.binomtest(min(bc,cb),bc+cb,.5).pvalue),weighting='unweighted paired T1'))
    jobs['table6_field_pairs.csv']=pairs
    statuses=m.load(src/'embedded_statuses.csv');ids={r['slot_hash'] for r in statuses if r['status']=='rendered'};jobs['matched_same_slots.csv']=agg([dict(r,track='matched_same_embedded_slots',group='all_retained_outputs') for r in mainrows if r['mode']=='fixed' and r['cohort']=='primary' and r['slot_hash'] in ids and float(r['window'])==.25 and r['attacker']=='bin_aware' and r['variant'] in ['pymupdf','class_0.5em','class_1em','class_2em','field']])
    members=m.load(src/'common_fixed_membership.csv');sets={label:{r['slot_hash'] for r in members if r['set']==label} for label in {r['set'] for r in members}};jobs['common_fixed_rates.csv']=agg([dict(r,group=label) for label,ids in sets.items() for r in mainrows if r['cohort']=='primary' and float(r['window'])==.25 and r['attacker']!='refusal_aware' and r['variant'] in ['class_0.5em','class_1em','class_2em'] and r['slot_hash'] in ids])
    keys=groups+('slot_type','comparison','scope')
    def order(rows):return sorted(rows,key=lambda r:tuple(str(r.get(k,'')) for k in keys))
    def same(x,y):
        if x==y:return True
        try:return math.isclose(float(x),float(y),rel_tol=1e-10,abs_tol=5e-12)
        except (ValueError,TypeError):return False
    comparison=[]
    for name,rs in jobs.items():
        m.write(a.out/name,rs);x=order(m.load(a.out/name));y=order(m.load(src/name));ok=len(x)==len(y) and all(set(i)==set(j) and all(same(i[k],j[k]) for k in i) for i,j in zip(x,y));comparison.append(dict(file=name,passed=ok,rows=len(x)))
    primary=[r for r in end if r['attacker']=='bin_aware'];identity=[]
    for mode in ['fixed','legacy']:
        for v in ['pymupdf','class_0.5em','class_1em','class_2em','field','class_0.5em_norel']:
            for ch in ['g1','g2']:
                rs=[r for r in primary if r['mode']==mode and r['variant']==v and r['channel']==ch];counts={t:sum(r['slot_type']==t for r in rs) for t in ['T1','T2','T3']};ok=len(rs)==422 and counts=={'T1':56,'T2':57,'T3':309};identity.append(dict(mode=mode,variant=v,channel=ch,n=len(rs),**counts,passed=ok))
    cov=m.load(src/'coverage.csv');coverage_ok=True
    for row in cov:
        expected=422 if row['cohort']=='primary' else 58
        if row['slot_type']=='all':coverage_ok &= int(row['n'])==expected and sum(int(row[k]) for k in ['fixed','refused','unmatched'])==expected
        coverage_ok &= sum(int(row[k]) for k in ['fixed','refused','unmatched'])==int(row['n'])
    weighted_ok=True
    published=m.load(src/'table4_end_to_end.csv')
    for row in published:
        if row['slot_type']!='weighted':continue
        peers=[r for r in published if r['slot_type'] in m.WEIGHTS and all(r[k]==row[k] for k in groups)]
        mass=sum(m.WEIGHTS[r['slot_type']] for r in peers)
        for metric in ['top1','top10','in_window','lift_top1','lift_top10']:
            point=sum(m.WEIGHTS[r['slot_type']]*float(r[metric]) for r in peers)/mass;weighted_ok &= math.isclose(point,float(row[metric]),rel_tol=1e-12,abs_tol=1e-12)
    assert math.isclose(sum(m.WEIGHTS.values()),1.,abs_tol=1e-15)
    reference=m.load(src.parent/'reference_cells.csv');width=float(np.mean([float(r['width_only_bits']) for r in reference]));exact=float(np.mean([float(r['exact_box_bits']) for r in reference]));gate=abs(width-5.281303013132832)<1e-12 and abs(exact-6.65431120912241)<1e-12
    result=dict(passed=all(r['passed'] for r in comparison+identity) and gate and coverage_ok and weighted_ok,coverage_identities_passed=bool(coverage_ok),weighted_identities_passed=bool(weighted_ok),tables= comparison,identities=identity,weights=m.WEIGHTS,reference_gate=dict(passed=gate,width_only_bits=width,exact_box_bits=exact),legacy_room_origin='both modes',reference_scope='published per-cell geometry summaries; no private geometry cache recomputation',scope='statistical replay from public numeric scores; no document/salt/attack access');(a.out/'replay.json').write_text(json.dumps(result,indent=2)+'\n');print('Replay tables',len(comparison),'count identities',len(identity),'gate',gate,'all passed',result['passed'],flush=True);assert result['passed']
if __name__=='__main__':main()
