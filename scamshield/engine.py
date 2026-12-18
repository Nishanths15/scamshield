"""Scoring engine: features -> models -> rules -> risk level -> explanation."""
from __future__ import annotations

import time
from pathlib import Path

import joblib
import pandas as pd

from . import config
from .explain import top_reasons
from .features import build_features
from .messages import headline_for, text_for
from .rules import evaluate_rules


class ModelsNotFound(RuntimeError):
    pass


class ScamShield:
    def __init__(self, model_dir: Path | str | None = None):
        model_dir = Path(model_dir or config.MODEL_DIR)
        text_path, risk_path = model_dir / "text_model.joblib", model_dir / "risk_model.joblib"
        if not text_path.exists() or not risk_path.exists():
            raise ModelsNotFound(f"No trained models in {model_dir}. Run `python -m scamshield.train` first.")
        self.text_model = joblib.load(text_path)
        bundle = joblib.load(risk_path)
        self.risk_model = bundle["model"]
        self.features: list[str] = bundle["features"]
        self.warn_threshold: float = bundle["warn_threshold"]

    # -- helpers ------------------------------------------------------------
    @staticmethod
    def _defaults(req: dict) -> dict:
        r = dict(req)
        r.setdefault("request_type", "pay")
        r.setdefault("avg_amount", 1000.0)
        r.setdefault("payee_is_new", 0)
        r.setdefault("payee_age_days", 365)
        r.setdefault("hour", 12)
        r.setdefault("velocity_1h", 0)
        r.setdefault("device_changed", 0)
        r.setdefault("note", "")
        r["payee_is_new"] = int(bool(r["payee_is_new"]))
        r["device_changed"] = int(bool(r["device_changed"]))
        return r

    def _level(self, score: float) -> tuple[str, str]:
        if score >= config.BLOCK_THRESHOLD:
            return "high", "block"
        if score >= config.HIGH_RISK_THRESHOLD:
            return "high", "delay"
        if score >= self.warn_threshold:
            return "medium", "warn"
        return "low", "allow"

    # -- public API ---------------------------------------------------------
    def score(self, req: dict, lang: str = "en") -> dict:
        t0 = time.perf_counter()
        r = self._defaults(req)
        lang = lang if lang in config.LANGUAGES else "en"

        X = build_features(pd.DataFrame([r]))
        X["text_score"] = float(self.text_model.predict_proba(X["note"])[0, 1])
        X = X[self.features]

        model_score = float(self.risk_model.predict_proba(X)[0, 1])
        hits = evaluate_rules(r)
        final = max([model_score] + [h.floor for h in hits])
        level, action = self._level(final)

        reasons: list[str] = []
        if level != "low":
            for h in sorted(hits, key=lambda h: h.floor, reverse=True):
                if h.reason not in reasons:
                    reasons.append(h.reason)
            # A blank message carries no scam wording, so never cite the message as a reason.
            skip = {"SCAM_LANGUAGE"} if not r["note"].strip() else set()
            for code in top_reasons(self.risk_model, X, exclude=skip):
                if code not in reasons:
                    reasons.append(code)
            reasons = reasons[:3]

        return {
            "risk_score": round(final, 4),
            "model_score": round(model_score, 4),
            "risk_level": level,
            "action": action,
            "headline": headline_for(level, lang),
            "reasons": [{"code": c, "text": text_for(c, lang)} for c in reasons],
            "rules_triggered": [h.code for h in hits],
            "language": lang,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        }
