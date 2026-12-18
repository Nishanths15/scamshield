"""User-facing warning text in English, Tamil and Hindi.

Reviewed templates are used instead of live machine translation so that warnings are
predictable and safe. NOTE: Tamil and Hindi strings should be reviewed by native
speakers before any real deployment.
"""

HEADLINES = {
    "high": {
        "en": "High risk - do not pay",
        "ta": "அதிக ஆபத்து - பணம் செலுத்த வேண்டாம்",
        "hi": "ज़्यादा जोखिम - भुगतान न करें",
    },
    "medium": {
        "en": "Be careful - verify before paying",
        "ta": "கவனம் - செலுத்துவதற்கு முன் சரிபார்க்கவும்",
        "hi": "सावधान - भुगतान से पहले जाँच करें",
    },
    "low": {
        "en": "Looks like a normal payment",
        "ta": "வழக்கமான பணம் செலுத்தல் போல் தெரிகிறது",
        "hi": "सामान्य भुगतान लगता है",
    },
}

REASONS = {
    "COLLECT_REFUND": {
        "en": "This is a request for you to SEND money, not receive it. Genuine refunds never need you to approve a collect request.",
        "ta": "இது உங்களிடமிருந்து பணம் அனுப்பச் சொல்லும் கோரிக்கை, பணம் பெறுவது அல்ல. உண்மையான ரீஃபண்டுக்கு கலெக்ட் கோரிக்கையை ஏற்க வேண்டிய அவசியமே இல்லை.",
        "hi": "यह आपसे पैसे भेजने का अनुरोध है, पैसे पाने का नहीं। असली रिफंड के लिए कभी कलेक्ट रिक्वेस्ट मंज़ूर नहीं करनी पड़ती।",
    },
    "AUTHORITY": {
        "en": "Banks, police and government offices never ask you to pay a fee by call or message to secure your account or avoid action.",
        "ta": "வங்கி, காவல்துறை அல்லது அரசு அலுவலகங்கள் உங்கள் கணக்கைப் பாதுகாக்க அழைப்பிலோ செய்தியிலோ கட்டணம் செலுத்தச் சொல்லாது.",
        "hi": "बैंक, पुलिस या सरकारी दफ़्तर खाता सुरक्षित करने के लिए कॉल या मैसेज पर कभी फ़ीस नहीं मांगते।",
    },
    "PRESSURE": {
        "en": "You are being pushed to pay quickly. Scammers create urgency, so pause and verify first.",
        "ta": "உடனே பணம் செலுத்தும்படி உங்களை அவசரப்படுத்துகிறார்கள். மோசடிக்காரர்கள் அவசரத்தை உருவாக்குவார்கள், நிறுத்தி சரிபார்க்கவும்.",
        "hi": "आप पर जल्दी भुगतान करने का दबाव डाला जा रहा है। ठग जल्दबाज़ी कराते हैं, रुकें और पहले जाँच लें।",
    },
    "COLLECT": {
        "en": "This is a request asking you to send money.",
        "ta": "இது உங்களிடமிருந்து பணம் கேட்கும் கோரிக்கை.",
        "hi": "यह आपसे पैसे मांगने का अनुरोध है।",
    },
    "NEW_PAYEE": {
        "en": "You have not paid this person before.",
        "ta": "இந்த நபருக்கு நீங்கள் இதற்கு முன் பணம் செலுத்தியதில்லை.",
        "hi": "आपने इस व्यक्ति को पहले कभी भुगतान नहीं किया है।",
    },
    "SCAM_LANGUAGE": {
        "en": "The message uses wording that is common in scams.",
        "ta": "செய்தியில் மோசடிகளில் பொதுவாக வரும் வார்த்தைகள் உள்ளன.",
        "hi": "संदेश में ऐसे शब्द हैं जो अक्सर ठगी में इस्तेमाल होते हैं।",
    },
    "UNUSUAL_AMOUNT": {
        "en": "The amount is much higher than you usually pay.",
        "ta": "நீங்கள் வழக்கமாகச் செலுத்துவதை விட தொகை மிக அதிகம்.",
        "hi": "यह रकम आपके सामान्य भुगतान से बहुत ज़्यादा है।",
    },
    "ODD_TIME": {
        "en": "This request came at an unusual hour.",
        "ta": "இந்தக் கோரிக்கை வழக்கத்திற்கு மாறான நேரத்தில் வந்துள்ளது.",
        "hi": "यह अनुरोध असामान्य समय पर आया है।",
    },
    "MANY_REQUESTS": {
        "en": "You received several payment requests in a short time.",
        "ta": "குறுகிய நேரத்தில் பல பணக் கோரிக்கைகள் வந்துள்ளன.",
        "hi": "थोड़े समय में कई भुगतान अनुरोध आए हैं।",
    },
    "NEW_DEVICE": {
        "en": "This is a new or changed device.",
        "ta": "இது புதிய அல்லது மாறிய சாதனம்.",
        "hi": "यह नया या बदला हुआ डिवाइस है।",
    },
}

# Model feature -> reason code (used to turn SHAP-style contributions into words).
FEATURE_TO_REASON = {
    "is_collect": "COLLECT",
    "payee_is_new": "NEW_PAYEE",
    "payee_age_days": "NEW_PAYEE",
    "text_score": "SCAM_LANGUAGE",
    "amount": "UNUSUAL_AMOUNT",
    "log_amount": "UNUSUAL_AMOUNT",
    "amount_ratio": "UNUSUAL_AMOUNT",
    "night": "ODD_TIME",
    "hour": "ODD_TIME",
    "velocity_1h": "MANY_REQUESTS",
    "device_changed": "NEW_DEVICE",
}


def text_for(code: str, lang: str) -> str:
    return REASONS[code].get(lang) or REASONS[code]["en"]


def headline_for(level: str, lang: str) -> str:
    return HEADLINES[level].get(lang) or HEADLINES[level]["en"]
