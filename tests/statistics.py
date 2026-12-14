"""Unchanged public-score estimator functions from Review 5."""
import collections,csv,json,math
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
SEED=20261213
WEIGHTS={'T1':59/512,'T2':58/512,'T3':395/512}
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


def converted(rows):
    for r in rows:
        for k in ['top1','top10','in_window','base_top1','base_top10','lift_top1','lift_top10','bits']:
            if k in r:r[k]=clean(num(r[k]))
    return rows

