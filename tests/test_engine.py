from scamshield.scenarios import SCENARIOS

BY_ID = {s["id"]: s["request"] for s in SCENARIOS}


def test_fake_refund_is_high_risk(engine):
    r = engine.score(BY_ID["fake_refund"])
    assert r["risk_level"] == "high"
    assert r["action"] in {"delay", "block"}
    assert r["reasons"][0]["code"] == "COLLECT_REFUND"


def test_bank_impersonation_is_high_risk(engine):
    assert engine.score(BY_ID["bank_impersonation"])["risk_level"] == "high"


def test_normal_payments_are_allowed(engine):
    for key in ("friend_split", "regular_bill"):
        r = engine.score(BY_ID[key])
        assert r["risk_level"] == "low" and r["action"] == "allow" and r["reasons"] == []


def test_blank_note_never_blamed_on_message(engine):
    r = engine.score(BY_ID["new_payee_night"])
    assert "SCAM_LANGUAGE" not in {x["code"] for x in r["reasons"]}


def test_tamil_and_hindi_warnings(engine):
    ta = engine.score(BY_ID["fake_refund"], lang="ta")
    hi = engine.score(BY_ID["fake_refund"], lang="hi")
    assert any("\u0b80" <= ch <= "\u0bff" for ch in ta["headline"])   # Tamil block
    assert any("\u0900" <= ch <= "\u097f" for ch in hi["headline"])   # Devanagari block


def test_unknown_language_falls_back_to_english(engine):
    assert engine.score(BY_ID["fake_refund"], lang="xx")["language"] == "en"


def test_latency_is_reasonable(engine):
    engine.score(BY_ID["fake_refund"])  # warm-up
    assert engine.score(BY_ID["fake_refund"])["latency_ms"] < 300
