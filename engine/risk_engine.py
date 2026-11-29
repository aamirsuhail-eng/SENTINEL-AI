
import re

# Risk weights for different scam indicators
RISK_WEIGHTS = {
    "otp_theft": 25,
    "urgency": 15,
    "payment_request": 20,
    "suspicious_url": 20,
    "impersonation": 15,
    "fake_reward": 10
}

PATTERNS = {
    "otp_theft": [
        r"\bshare your otp\b",
        r"\benter your otp\b",
        r"\bverification code\b",
        r"\bshare your password\b",
        r"\bprovide your otp\b",
        r"\bconfirm your otp\b",
        r"\botp verification\b"
    ],

    "urgency": [
        r"\bimmediately\b",
        r"\bact now\b",
        r"\burgent\b",
        r"\bwithin \d+ minutes\b",
        r"\bwithin \d+ hours\b",
        r"\bwithout delay\b",
        r"\baccount will be blocked\b",
        r"\b(?:electricity|power) (?:connection|supply) will be disconnected\b",
        r"\b(?:electricity|power) (?:connection|supply) may be disconnected\b",
        r"\baccount will be suspended\b",
        r"\bunless you complete kyc\b",
        r"\bclick this link\b",
    ],

    "payment_request": [
        r"\bsend money\b",
        r"\bpay processing fee\b",
        r"\btransfer money\b",
        r"\bmake a payment\b",
        r"\bpay delivery charges\b",
        r"\bdelivery charges\b",
        r"\bdelivery fee\b",
        r"\bshipping fee\b",
        r"\bcustoms fee\b",
        r"\bpay customs charges\b",
        r"\brelease your parcel\b",
        r"\bpay now to avoid disconnection\b",
        r"\bpay (?:the )?(?:electricity|power) bill (?:now|immediately|today)\b",
        r"\b(?:electricity|power).{0,80}\bpay now\b",
    ],

    "suspicious_url": [
        r"https?://",
        r"\bwww\.",
    ],

    
"impersonation": [
    r"\bbank verification\b",
    r"\bkyc expired\b",
    r"\bkyc has expired\b",
    r"\bkyc is expired\b",
    r"\bkyc update\b",
    r"\bkyc verification pending\b",
    r"\bcomplete your kyc\b",
    r"\bkyc will be suspended\b",
    r"\baccount suspended\b",
    r"\brbi verification\b",
    r"\baccount will be blocked\b",
    r"\bparcel is on hold\b",
    r"\bpackage is on hold\b",
    r"\bdelivery has been suspended\b",
    r"\bparcel delivery failed\b",
    r"\bbank kyc is incomplete\b",
    r"\baccount will be suspended unless you complete kyc\b",
],


    "fake_reward": [
        r"\byou won\b",
        r"\blottery winner\b",
        r"\bclaim your prize\b",
        r"\bcongratulations.*prize\b",
        r"\bclaim your reward\b",
        r"\byou have been selected as a winner\b",
        r"\bfree gift\b",
        r"\bclaim your lottery prize\b",
    ]
}


def calculate_risk(message):

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty.")

    text = message.lower()

    score = 0
    indicators = []

    for category, patterns in PATTERNS.items():

        matched_phrases = []

        for pattern in patterns:
            matches = re.findall(pattern, text)

            if matches:
                matched_phrases.extend(matches)

        if matched_phrases:

            score += RISK_WEIGHTS[category]

            indicators.append({
                "category": category,
                "phrase": matched_phrases[0],
                "severity": (
                    "High" if RISK_WEIGHTS[category] >= 20
                    else "Medium"
                )
            })

    score = min(score, 100)

    if score >= 65:
        risk_level = "High"
        classification = "Potentially Fraudulent"

    elif score >= 30:
        risk_level = "Medium"
        classification = "Suspicious"

    else:
        risk_level = "Low"
        classification = "Safe"

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "classification": classification,
        "indicators": indicators
    }
