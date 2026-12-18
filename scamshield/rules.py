"""Transparent rules for well-known scam patterns.

Each rule sets a *floor* on the final risk score, so a clear textbook scam is flagged
even if the ML model is unsure. Rules are easy to audit and to update when scammers
change tactics.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

REFUND_LURE = re.compile(r"refund|cashback|prize|lottery|reward|wapas|won\b|claim", re.I)
URGENCY = re.compile(r"urgent|immediately|pay now|right now|tonight|blocked|disconnect|legal action|fee|secure your account", re.I)
AUTHORITY = re.compile(r"bank officer|kyc|rbi|police|customs|tax|sim will be|electricity disconnect|case settlement", re.I)


@dataclass(frozen=True)
class RuleHit:
    code: str          # rule identifier
    floor: float       # minimum final risk score when the rule fires
    reason: str        # message code used for the user-facing explanation


def evaluate_rules(req: dict) -> list[RuleHit]:
    """Return the rules triggered by a request dict (raw request fields)."""
    hits: list[RuleHit] = []
    note = req.get("note", "") or ""
    is_collect = req.get("request_type") == "collect"
    new = bool(req.get("payee_is_new"))
    ratio = float(req.get("amount", 0)) / max(float(req.get("avg_amount", 1.0)), 1.0)

    if is_collect and new and REFUND_LURE.search(note):
        hits.append(RuleHit("COLLECT_REFUND_LURE", 0.92, "COLLECT_REFUND"))
    if is_collect and new and ratio > 3:
        hits.append(RuleHit("COLLECT_NEW_PAYEE_LARGE", 0.80, "COLLECT"))
    if (not is_collect) and new and AUTHORITY.search(note):
        hits.append(RuleHit("AUTHORITY_IMPERSONATION", 0.88, "AUTHORITY"))
    if (not is_collect) and new and URGENCY.search(note):
        hits.append(RuleHit("PRESSURE_NEW_PAYEE", 0.75, "PRESSURE"))
    return hits
