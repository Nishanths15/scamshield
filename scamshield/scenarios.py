"""Demo scenarios used by the web UI, the tests and the benchmark."""

SCENARIOS = [
    {
        "id": "fake_refund",
        "title": "Fake refund (collect request)",
        "payee": "refund.support@oksbi",
        "request": {
            "request_type": "collect", "amount": 4999, "avg_amount": 900, "payee_is_new": True,
            "payee_age_days": 1, "hour": 23, "velocity_1h": 2, "device_changed": False,
            "note": "refund approval - accept to receive",
        },
    },
    {
        "id": "bank_impersonation",
        "title": "Caller says your account will be blocked",
        "payee": "kyc.verify@ybl",
        "request": {
            "request_type": "pay", "amount": 9500, "avg_amount": 1000, "payee_is_new": True,
            "payee_age_days": 0, "hour": 21, "velocity_1h": 1, "device_changed": False,
            "note": "KYC update fee pay immediately",
        },
    },
    {
        "id": "urgent_new_payee",
        "title": "Urgent payment to someone new",
        "payee": "9876501234@paytm",
        "request": {
            "request_type": "pay", "amount": 3200, "avg_amount": 1100, "payee_is_new": True,
            "payee_age_days": 2, "hour": 2, "velocity_1h": 3, "device_changed": True,
            "note": "pay now urgent",
        },
    },
    {
        "id": "new_payee_night",
        "title": "New payee, late at night, no message",
        "payee": "8765432109@ybl",
        "request": {
            "request_type": "pay", "amount": 4500, "avg_amount": 1000, "payee_is_new": True,
            "payee_age_days": 1, "hour": 1, "velocity_1h": 0, "device_changed": False,
            "note": "",
        },
    },
    {
        "id": "friend_split",
        "title": "Dinner split from a friend",
        "payee": "karthik@okaxis",
        "request": {
            "request_type": "collect", "amount": 650, "avg_amount": 900, "payee_is_new": False,
            "payee_age_days": 540, "hour": 21, "velocity_1h": 0, "device_changed": False,
            "note": "dinner split",
        },
    },
    {
        "id": "regular_bill",
        "title": "Regular electricity bill",
        "payee": "tneb.billpay@icici",
        "request": {
            "request_type": "pay", "amount": 1240, "avg_amount": 1000, "payee_is_new": False,
            "payee_age_days": 900, "hour": 11, "velocity_1h": 0, "device_changed": False,
            "note": "electricity bill",
        },
    },
]
