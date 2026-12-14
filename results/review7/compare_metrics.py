"""Paired metric/insertion comparisons on the identical rendered subset."""
from r7_common import *
from analyze import GROUPS,agg

def main():
    embedded=numeric(load(HERE/'embedded_scores.csv'));selected=[r for r in embedded if num(r['window'])==.25];idx={(r['slot_hash'],r['variant'],r['channel'],r['metric']):r for r in selected};mainrows=numeric(load(HERE/'main_scores.csv'));matched={(r['slot_hash'],r['variant'],r['channel']):r for r in mainrows if r['mode']=='fixed' and r['cohort']=='primary' and r['attacker']=='bin_aware' and num(r['window'])==.25};families={r['slot_hash']:r['family'] for r in load(HERE/'embedded_statuses.csv')};diff=[]
    for a,b,label in [('embedded_kern','liberation','embedded minus Liberation'),('base14','liberation','Base14 minus Liberation'),('liberation','matched_main','real-font insertion minus matched insertion')]:
        for r in selected:
            if r['metric']!=a:continue
            q=matched[(r['slot_hash'],r['variant'],r['channel'])] if b=='matched_main' else idx[(r['slot_hash'],r['variant'],r['channel'],b)];z=dict(r,group='paired_metric_difference',comparison=label,family=families[r['slot_hash']])
            for k in ['top1','top10','in_window','lift_top1','lift_top10','base_top1','base_top10']:z[k]=r[k]-q[k]
            z['bits']=None;diff.append(z)
    write(HERE/'embedded_metric_difference_per_slot.csv',diff);write(HERE/'embedded_metric_differences.csv',agg(diff,GROUPS+('comparison',)));write(HERE/'embedded_metric_family_differences.csv',agg(diff,GROUPS+('comparison','family')));print('Paired embedded-metric and same-slot insertion comparisons complete',flush=True)
if __name__=='__main__':main()
