"""Candidate ranking for a width observation. Name strings stay in memory."""
from __future__ import annotations

import math
from collections import Counter

import numpy as np

TOL_PT = 0.25


def rank_attack(widths, prior, allowed, observed, truth, rng, tol=TOL_PT):
    usable = allowed & np.isfinite(widths)
    base = float(prior[usable].sum())
    if observed is None or not np.isfinite(observed) or base <= 0:
        return {"n": 0, "truth_in_set": 0, "top1": 0, "top10": 0, "bits": float("nan")}
    match = usable & (np.abs(widths - float(observed)) <= tol)
    return rank_candidates(prior, usable, match, truth, rng)


def rank_candidates(prior, allowed, match, truth, rng):
    """Rank a specified candidate set with the same prior and tie handling."""
    base = float(prior[allowed].sum())
    idx = np.flatnonzero(allowed & match)
    n = int(idx.size)
    if n == 0:
        return {"n": 0, "truth_in_set": 0, "top1": 0, "top10": 0, "bits": float("nan")}
    mass = float(prior[idx].sum())
    bits = float(-math.log2(mass / base)) if mass > 0 else float("nan")
    truth_in = int(np.any(idx == truth))
    noise = rng.random(n)
    order = np.lexsort((noise, -prior[idx]))
    ranked = idx[order]
    top1 = int(ranked[0] == truth)
    top10 = int(np.any(ranked[:10] == truth))
    return {"n": n, "truth_in_set": truth_in, "top1": top1, "top10": top10, "bits": bits}


def rank_bin_attack(widths, prior, allowed, observed, truth, rng, *, class_pt=None, cap_pt=None,
                    context_span_pt=None, cap_depends_on_span=False, tol=TOL_PT):
    """Policy-aware candidates: widths whose capped rounding produces this bar.

    A fixed-cap field is constant. For the remaining-room implementation the
    cap is F-S and must be recomputed for each candidate using visible F.
    Successful-fix selection is explicit.
    No nearest-width fallback, per-slot offset, or use of the true name's width.
    """
    usable = allowed & np.isfinite(widths)
    if observed is None or not np.isfinite(observed):
        return rank_candidates(prior, usable, np.zeros_like(usable), truth, rng)
    if cap_pt is None or cap_pt <= 0:
        raise ValueError('bin-aware attack requires a positive observed-context cap')
    if cap_depends_on_span:
        if context_span_pt is None:raise ValueError('remaining-room cap needs full visible context span')
        caps=float(context_span_pt)-widths
    else:
        caps=np.full_like(widths,float(cap_pt))
    feasible=(caps>0) & (widths<=caps+.2)
    if class_pt is None:
        published = caps
    else:
        if class_pt <= 0:raise ValueError('class width must be positive')
        published = np.minimum(np.ceil(widths / float(class_pt)-1e-9)*float(class_pt), caps)
    match = feasible & (np.abs(published-float(observed))<=tol)
    return rank_candidates(prior, usable, match, truth, rng)


def fit_advances(pairs):
    rows = []
    targets = []
    for text, width in pairs:
        if not text or width is None or width <= 0:
            continue
        counts = Counter(ch for ch in text if ch.isalpha())
        if not counts:
            continue
        rows.append(counts)
        targets.append(width)
    cols = sorted({ch for row in rows for ch in row})
    if len(cols) < 4 or len(rows) < 8:
        return None
    index = {ch: i for i, ch in enumerate(cols)}
    design = np.zeros((len(rows), len(cols)), dtype=np.float64)
    for i, counts in enumerate(rows):
        for ch, count in counts.items():
            design[i, index[ch]] = count
    coef, *_ = np.linalg.lstsq(design, np.asarray(targets, dtype=np.float64), rcond=None)
    return {ch: float(coef[i]) for ch, i in index.items()}


def predict_width(text, advances):
    if not advances:
        return None
    total = 0.0
    for ch in text:
        step = advances.get(ch)
        if step is None:
            return None
        total += step
    return total
