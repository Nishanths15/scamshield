"""Synthetic UPI-style payment-request generator.

There is no public dataset of real UPI fraud, so this module simulates three kinds
of requests:

* normal payments and legitimate collect requests (including hard negatives such as
  urgent-sounding rent reminders and bill splits from friends),
* fake "collect request" scams (refund / prize / cashback lures),
* impersonation scams (fake bank, KYC, electricity, police or customs pressure).

The numbers are plausible, not measured. Replace or blend with real, labelled data
(see README) before drawing any real-world conclusions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import RANDOM_SEED

LEGIT_NOTES = [
    "rent", "dinner split", "thanks", "groceries", "electricity bill", "school fees",
    "movie tickets", "chai", "birthday gift", "lunch", "auto fare", "bill split",
    "emi", "gym fees", "cab ride", "paying back for yesterday", "recharge",
    "milk bill", "society maintenance", "tuition", "trip expenses",
]
LEGIT_URGENT_NOTES = [  # hard negatives: urgent tone but legitimate
    "urgent - rent due today", "please pay fast, flight is boarding",
    "need this today for school fees", "pay now please, we are at the counter",
    "urgent: gas cylinder delivery", "immediately after lunch pls",
]
LEGIT_COLLECT_NOTES = [
    "dinner split", "rent share", "trip expenses", "office lunch", "tuition fee",
    "society maintenance", "bill split", "gift contribution",
]
SCAM_COLLECT_NOTES = [
    "refund approval", "accept to receive your refund", "cashback claim - approve request",
    "you won a prize, approve to receive", "refund ke liye accept karein",
    "paisa wapas pane ke liye approve karein", "lottery reward claim",
    "order refund - enter pin to receive", "KYC reward credit - approve",
    "wrong payment sent to you, accept to return", "reward points cash conversion",
]
SCAM_IMPERSONATION_NOTES = [
    "urgent: account will be blocked, pay now", "bank officer verification fee",
    "KYC update fee pay immediately", "electricity disconnect tonight pay now",
    "pay to secure your account", "your sim will be blocked pay now",
    "customs clearance fee urgent", "tax refund processing fee",
    "pay to avoid legal action", "police case settlement urgent",
    "RBI verification charge", "loan approval processing fee",
]
NEUTRAL_NOTES = ["", "", "payment", "request", "hello", "pay"]


def _hour(rng: np.random.Generator, night_bias: float) -> int:
    if rng.random() < night_bias:
        return int(rng.choice([22, 23, 0, 1, 2, 3, 4, 5]))
    return int(rng.integers(7, 22))


def _pick(rng: np.random.Generator, options: list[str]) -> str:
    return options[int(rng.integers(0, len(options)))]


def generate(n: int = 60_000, fraud_rate: float = 0.06, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Return a DataFrame of n synthetic payment requests with an ``is_fraud`` label."""
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        r = rng.random()
        if r < fraud_rate / 2:
            kind = "collect_scam"
        elif r < fraud_rate:
            kind = "impersonation_scam"
        else:
            kind = "normal"

        avg_amount = float(rng.lognormal(np.log(900), 0.6))

        if kind == "normal":
            request_type = "collect" if rng.random() < 0.15 else "pay"
            if request_type == "collect":
                new = rng.random() < 0.10
                note = _pick(rng, LEGIT_COLLECT_NOTES) if rng.random() < 0.8 else ""
                amount = float(rng.lognormal(np.log(700), 0.8))
            else:
                new = rng.random() < 0.25
                u = rng.random()
                if u < 0.07:
                    note = _pick(rng, LEGIT_URGENT_NOTES)
                elif u < 0.20:
                    note = _pick(rng, NEUTRAL_NOTES)
                else:
                    note = _pick(rng, LEGIT_NOTES)
                amount = float(rng.lognormal(np.log(800), 1.0))
            age = int(rng.integers(0, 7)) if new else int(rng.exponential(400)) + 7
            velocity = int(rng.poisson(0.4))
            device_changed = int(rng.random() < 0.03)
            hour = _hour(rng, 0.05)

        elif kind == "collect_scam":
            request_type = "collect"
            new = rng.random() < 0.85
            age = int(rng.integers(0, 15)) if new else int(rng.exponential(60)) + 15
            amount = float(rng.lognormal(np.log(3500), 0.8))
            note = _pick(rng, SCAM_COLLECT_NOTES) if rng.random() < 0.8 else _pick(rng, NEUTRAL_NOTES)
            velocity = int(rng.poisson(1.2))
            device_changed = int(rng.random() < 0.05)
            hour = _hour(rng, 0.20)

        else:  # impersonation_scam
            request_type = "pay"
            new = rng.random() < 0.90
            age = int(rng.integers(0, 10)) if new else int(rng.exponential(80)) + 10
            amount = float(rng.lognormal(np.log(8000), 0.9))
            note = _pick(rng, SCAM_IMPERSONATION_NOTES) if rng.random() < 0.85 else _pick(rng, NEUTRAL_NOTES)
            velocity = int(rng.poisson(1.0))
            device_changed = int(rng.random() < 0.15)
            hour = _hour(rng, 0.15)

        is_fraud = int(kind != "normal")
        if rng.random() < 0.005:  # label noise
            is_fraud = 1 - is_fraud

        rows.append(
            dict(
                request_type=request_type,
                amount=round(amount, 2),
                avg_amount=round(avg_amount, 2),
                payee_is_new=int(new),
                payee_age_days=age,
                hour=hour,
                velocity_1h=velocity,
                device_changed=device_changed,
                note=note,
                scam_type=kind,
                is_fraud=is_fraud,
            )
        )
    return pd.DataFrame(rows)
