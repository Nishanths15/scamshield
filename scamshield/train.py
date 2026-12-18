"""Train the text model and the risk model, tune the cost-based threshold, write metrics.

    python -m scamshield.train                 # default: 60k synthetic rows
    python -m scamshield.train --n 8000        # quick run
    python -m scamshield.train --csv my.csv    # train on your own labelled data
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, confusion_matrix, precision_recall_fscore_support, roc_auc_score
from sklearn.model_selection import cross_val_predict, train_test_split

from . import config
from .data import generate
from .features import build_features
from .text_model import build_text_model


def pick_threshold(y_true: np.ndarray, prob: np.ndarray) -> float:
    """Threshold that minimises expected cost (missed scams cost far more than false alarms)."""
    best_t, best_cost = 0.5, float("inf")
    for t in np.linspace(0.02, 0.95, 94):
        pred = prob >= t
        fn = int(((~pred) & (y_true == 1)).sum())
        fp = int((pred & (y_true == 0)).sum())
        cost = config.COST_FALSE_NEGATIVE * fn + config.COST_FALSE_POSITIVE * fp
        if cost < best_cost:
            best_t, best_cost = float(t), cost
    return round(best_t, 3)


def evaluate(y_true: np.ndarray, prob: np.ndarray, threshold: float) -> dict:
    pred = (prob >= threshold).astype(int)
    p, r, f1, _ = precision_recall_fscore_support(y_true, pred, average="binary", zero_division=0)
    tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
    return {
        "threshold": threshold,
        "precision": round(float(p), 4),
        "recall": round(float(r), 4),
        "f1": round(float(f1), 4),
        "false_positive_rate": round(float(fp / max(fp + tn, 1)), 4),
        "pr_auc": round(float(average_precision_score(y_true, prob)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, prob)), 4),
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "expected_cost": float(config.COST_FALSE_NEGATIVE * fn + config.COST_FALSE_POSITIVE * fp),
    }


def train(n: int = 60_000, csv: str | None = None, model_dir: Path | str | None = None, seed: int = config.RANDOM_SEED) -> dict:
    model_dir = Path(model_dir or config.MODEL_DIR)
    model_dir.mkdir(parents=True, exist_ok=True)

    if csv:
        raw = pd.read_csv(csv)
    else:
        raw = generate(n=n, seed=seed)
        config.DATA_DIR.mkdir(parents=True, exist_ok=True)
        if model_dir == config.MODEL_DIR:  # keep a copy of the default synthetic data
            raw.to_csv(config.DATA_DIR / "synthetic.csv", index=False)

    df = build_features(raw)
    train_df, rest = train_test_split(df, test_size=0.4, stratify=df["is_fraud"], random_state=seed)
    val_df, test_df = train_test_split(rest, test_size=0.5, stratify=rest["is_fraud"], random_state=seed)
    train_df, val_df, test_df = (d.copy() for d in (train_df, val_df, test_df))

    # Text model. Out-of-fold scores for training rows avoid leaking labels into the risk model.
    text_model = build_text_model()
    train_df["text_score"] = cross_val_predict(
        build_text_model(), train_df["note"], train_df["is_fraud"], cv=5, method="predict_proba"
    )[:, 1]
    text_model.fit(train_df["note"], train_df["is_fraud"])
    for d in (val_df, test_df):
        d["text_score"] = text_model.predict_proba(d["note"])[:, 1]

    X_train, y_train = train_df[config.NUMERIC_FEATURES], train_df["is_fraud"].values
    X_val, y_val = val_df[config.NUMERIC_FEATURES], val_df["is_fraud"].values
    X_test, y_test = test_df[config.NUMERIC_FEATURES], test_df["is_fraud"].values

    model = lgb.LGBMClassifier(
        n_estimators=300, learning_rate=0.05, num_leaves=31, min_child_samples=30,
        subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=seed, verbose=-1,
    )
    model.fit(X_train, y_train, eval_set=[(X_val, y_val)], callbacks=[lgb.early_stopping(30, verbose=False)])

    threshold = pick_threshold(y_val, model.predict_proba(X_val)[:, 1])
    metrics = {
        "note": "Computed on SYNTHETIC data. Not a real-world performance claim.",
        "rows": {"train": len(train_df), "val": len(val_df), "test": len(test_df)},
        "fraud_rate_test": round(float(y_test.mean()), 4),
        "text_model_roc_auc_test": round(float(roc_auc_score(y_test, test_df["text_score"])), 4),
        "risk_model_test": evaluate(y_test, model.predict_proba(X_test)[:, 1], threshold),
        "cost_assumption": {"false_negative": config.COST_FALSE_NEGATIVE, "false_positive": config.COST_FALSE_POSITIVE},
    }

    joblib.dump(text_model, model_dir / "text_model.joblib")
    joblib.dump(
        {"model": model, "features": config.NUMERIC_FEATURES, "warn_threshold": threshold},
        model_dir / "risk_model.joblib",
    )
    (model_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))
    return metrics


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=60_000, help="synthetic rows to generate")
    ap.add_argument("--csv", type=str, default=None, help="train on a labelled CSV instead")
    ap.add_argument("--model-dir", type=str, default=None)
    args = ap.parse_args()
    m = train(n=args.n, csv=args.csv, model_dir=args.model_dir)
    print(json.dumps(m, indent=2))


if __name__ == "__main__":
    main()
