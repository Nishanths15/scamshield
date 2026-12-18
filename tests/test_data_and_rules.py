from scamshield.data import generate
from scamshield.rules import evaluate_rules


def test_generator_shape_and_balance():
    df = generate(n=5000, seed=1)
    assert len(df) == 5000
    assert {"request_type", "amount", "note", "is_fraud"} <= set(df.columns)
    assert 0.02 < df["is_fraud"].mean() < 0.12


def test_generator_is_deterministic():
    assert generate(n=500, seed=3).equals(generate(n=500, seed=3))


def test_refund_collect_rule_fires():
    hits = evaluate_rules({"request_type": "collect", "amount": 5000, "avg_amount": 1000,
                           "payee_is_new": True, "note": "refund approval"})
    assert "COLLECT_REFUND_LURE" in {h.code for h in hits}


def test_known_payee_rent_has_no_rules():
    assert evaluate_rules({"request_type": "pay", "amount": 800, "avg_amount": 900,
                           "payee_is_new": False, "note": "urgent - rent due today"}) == []
