"""Feature engineering shared by training and serving (one code path, no train/serve skew)."""
from __future__ import annotations

import numpy as np
import pandas as pd


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived columns to a frame that has the raw request columns."""
    out = df.copy()
    out["is_collect"] = (out["request_type"] == "collect").astype(int)
    out["log_amount"] = np.log1p(out["amount"])
    out["amount_ratio"] = (out["amount"] / out["avg_amount"].clip(lower=1.0)).clip(upper=50.0)
    out["night"] = ((out["hour"] >= 22) | (out["hour"] <= 5)).astype(int)
    out["note"] = out["note"].fillna("").astype(str)
    return out
