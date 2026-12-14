"""Width-channel leak. Mutual information is v3lib.det_metrics, as in the paper."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

from rwaudit.fonts import AdvanceModel, model_path

_REALWORLD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_REALWORLD / "scripts"))
import rwlib  # noqa: E402

_V3 = rwlib.REPO / "experiments" / "v3" / "scripts"
sys.path.insert(0, str(_V3))
from v3lib import det_metrics  # noqa: E402

TOL_PT = 0.25
_PRIOR = None
_WIDTHS = {}


def prior_table():
    """Census prior used by the paper: first 50,000 alphabetic rows, proportional to count."""
    global _PRIOR
    if _PRIOR is not None:
        return _PRIOR
    digest = rwlib.sha256_file(rwlib.CENSUS)
    if digest != rwlib.CENSUS_SHA:
        raise SystemExit("census sha256 mismatch")
    names = []
    counts = []
    with open(rwlib.CENSUS, newline="") as handle:
        for row in csv.DictReader(handle):
            if row["name"].isalpha():
                names.append(row["name"].title())
                counts.append(int(row["count"]))
            if len(names) >= 50000:
                break
    prior = np.asarray(counts, dtype=np.float64)
    prior = prior / prior.sum()
    _PRIOR = (names, prior)
    return _PRIOR


def _model(path):
    key = str(path)
    cached = _WIDTHS.get(key)
    if cached is None:
        cached = AdvanceModel(path)
        _WIDTHS[key] = cached
    return cached


def name_widths(path, size):
    names, prior = prior_table()
    key = (str(path), round(float(size), 4))
    cached = _WIDTHS.get(("w", key))
    if cached is None:
        model = _model(path)
        widths = np.empty(len(names), dtype=np.float64)
        for index, name in enumerate(names):
            width = model.width(name, size)
            widths[index] = np.nan if width is None else width
        space = model.width(" ", size)
        cached = (widths, space)
        _WIDTHS[("w", key)] = cached
    return cached


def quantize(widths):
    return np.rint(np.asarray(widths, dtype=np.float64) * 1000.0).astype(np.int64)


def class_keys(widths, class_pt, slack_pt=None):
    spans = quantize(widths)
    step = max(1, int(round(float(class_pt) * 1000.0)))
    rounded = ((np.maximum(spans, 0) + step - 1) // step) * step
    cap = int(spans.max()) if spans.size else 0
    if slack_pt is not None:
        cap = min(cap, int(round(float(slack_pt) * 1000.0)))
    return np.minimum(rounded, cap)


def _usable(widths, prior):
    ok = np.isfinite(widths)
    kept = widths[ok]
    weight = prior[ok]
    weight = weight / weight.sum()
    return kept, weight


def _score(keys, prior):
    result = det_metrics(keys, prior)
    bits = float(result["bits"])
    expected = float((prior * result["per_name"]).sum())
    _, inverse, counts = np.unique(keys, return_inverse=True, return_counts=True)
    share = float(prior[counts[inverse] < 10].sum())
    return {
        "bits": bits,
        "expected_pointwise": expected,
        "share_lt_10": share,
    }


def _n_candidates(widths, keys, observed, model):
    if observed is None or not np.isfinite(observed):
        return 0
    if model == "exact":
        return int(np.sum(np.abs(widths - float(observed)) <= TOL_PT))
    observed_key = int(quantize([observed])[0])
    return int(np.sum(keys == observed_key))


def assess(font_path, size, box_width_pt, slot_type, g2_width_pt=None, model="exact", c_em=None, field_pt=None, slack_pt=None):
    widths_all, _space = name_widths(font_path, size)
    _names, prior_all = prior_table()
    widths, prior = _usable(widths_all, prior_all)
    spans = quantize(widths)
    if model == "exact":
        g1_keys = spans
    elif model == "class":
        if c_em is None:
            raise SystemExit("class model needs C")
        g1_keys = class_keys(widths, float(c_em) * float(size), slack_pt)
    elif model == "field":
        if field_pt is None:
            raise SystemExit("field model needs a width")
        g1_keys = np.full(spans.shape, int(quantize([field_pt])[0]), dtype=np.int64)
    else:
        raise SystemExit("unknown model")
    recovered = g2_width_pt if g2_width_pt is not None else box_width_pt
    follow_name = (
        slot_type == "T3"
        and recovered is not None
        and np.isfinite(recovered)
        and float(recovered) < float(box_width_pt) - 0.5
    )
    g2_keys = spans if follow_name else g1_keys
    g2_model = "exact" if follow_name else model
    g1 = _score(g1_keys, prior)
    g2 = _score(g2_keys, prior)
    g1["n_candidates"] = _n_candidates(widths, g1_keys, box_width_pt, model)
    g2["n_candidates"] = _n_candidates(widths, g2_keys, recovered, g2_model)
    return {"g1": g1, "g2": g2}


def candidate_has_index(font_path, size, observed_pt, name_index, tol=TOL_PT):
    widths, _space = name_widths(font_path, size)
    if name_index < 0 or name_index >= widths.shape[0] or not np.isfinite(widths[name_index]):
        return False
    return abs(float(widths[name_index]) - float(observed_pt)) <= tol


def space_width(font_path, size):
    _widths, space = name_widths(font_path, size)
    return space


def mapped_font(family, style):
    return model_path(family, style)
