"""Turn model contributions into short reason codes.

LightGBM can return exact SHAP-style per-feature contributions with
``predict(..., pred_contrib=True)``, so no extra dependency is needed.
"""
from __future__ import annotations

from collections import defaultdict

import pandas as pd

from .messages import FEATURE_TO_REASON


def top_reasons(model, X: pd.DataFrame, k: int = 3, min_contribution: float = 0.15, exclude: set[str] | None = None) -> list[str]:
    """Return up to k reason codes that push the risk score UP, strongest first."""
    contribs = model.predict(X, pred_contrib=True)[0][:-1]  # last value is the bias term
    grouped: dict[str, float] = defaultdict(float)
    for name, value in zip(X.columns, contribs):
        code = FEATURE_TO_REASON.get(name)
        if code and value > 0 and code not in (exclude or set()):
            grouped[code] += float(value)
    ranked = sorted(grouped.items(), key=lambda kv: kv[1], reverse=True)
    return [code for code, v in ranked if v >= min_contribution][:k]
