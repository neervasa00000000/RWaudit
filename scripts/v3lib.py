"""Unchanged numerical channel functions extracted from the evaluated v3lib.
Only import-time dependencies on the surrounding Guard tree have been removed.
See results/release/source_manifest.csv for source provenance.
"""
import math
import numpy as np
def channel(x, y, w, p, q=None, ks=(1, 10)):
    """General finite channel given as entries (name x, outcome id y, P(y|x)=w).
    p: true prior, q: attacker prior used for ranking (default p).
    Returns mutual information, min-entropy leakage, per-name expected pointwise leak, top-k success."""
    q = p if q is None else q
    x = np.asarray(x, np.int64); y = np.asarray(y, np.int64); w = np.asarray(w, float)
    _, yi = np.unique(y, return_inverse=True)
    # merge repeated (x, y) entries so that w is P(y|x); needed when several latent states (e.g. fonts) give the same box
    pair = yi.astype(np.int64) * p.size + x
    up, inv = np.unique(pair, return_inverse=True)
    if up.size < pair.size:
        w = np.bincount(inv.ravel(), weights=w); x = up % p.size; yi = up // p.size
    pxw = p[x] * w
    Py = np.bincount(yi, weights=pxw)
    pw_entry = np.log2(w / Py[yi])
    per_name = np.bincount(x, weights=w * pw_entry, minlength=p.size)
    mi = float((p * per_name).sum())
    vmax = np.zeros(Py.size); np.maximum.at(vmax, yi, pxw)
    lmin = float(math.log2(vmax.sum() / p.max()))
    gsize = np.bincount(yi)
    alone = np.zeros(p.size, bool); alone[x[gsize[yi] == 1]] = True
    score = q[x] * w
    order = np.lexsort((-score, yi))
    ys, ss = yi[order], score[order]
    n = ys.size
    gstart_flag = np.r_[True, ys[1:] != ys[:-1]]
    gstart = np.maximum.accumulate(np.where(gstart_flag, np.arange(n), 0))
    rstart_flag = gstart_flag | np.r_[True, ss[1:] != ss[:-1]]
    rid = np.cumsum(rstart_flag) - 1
    rstart = np.flatnonzero(rstart_flag)
    rlen = np.bincount(rid)
    A = rstart[rid] - gstart; T = rlen[rid]
    tops = {}
    for k in ks:
        prob = np.clip((k - A) / T, 0, 1)
        tops[k] = float((pxw[order] * prob).sum())
    return dict(bits=mi, min_entropy=lmin, per_name=per_name, n_alone=int(alone.sum()), top=tops)


def det_metrics(key, p, q=None):
    """Deterministic box: key is any per-name outcome id (array or rows)."""
    key = np.asarray(key)
    if key.ndim == 2:
        _, key = np.unique(key, axis=0, return_inverse=True)
    return channel(np.arange(p.size), key.ravel(), np.ones(p.size), p, q)

