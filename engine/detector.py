from engine.risk_engine import calculate_risk
from engine.explainability import generate_explanation

def analyze_message(message):
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Please enter a non-empty message.")

    rules = calculate_risk(message)
    ml_prediction = "unavailable"
    ml_confidence = None
    ml_category = "Unknown"
    try:
        from engine.ml_classifier import predict_message
        ml = predict_message(message)
        ml_prediction = str(ml["prediction"]).strip()
        ml_confidence = float(ml["confidence"])
        label = ml_prediction.lower()
        if "scam" in label or "fraud" in label:
            ml_category = "Scam"
        elif "safe" in label or "legitimate" in label:
            ml_category = "Safe"
    except (FileNotFoundError, ImportError, OSError, ValueError, AttributeError) as exc:
        # Rule-based scanning remains available if the optional ML artifact
        # cannot be loaded on a different Python/scikit-learn version.
        ml_error = str(exc)
    else:
        ml_error = None

    score = int(rules["risk_score"])
    # A confident ML scam prediction raises a low rule score to a reviewable
    # medium-risk score; it never overrides a high rule-based score downward.
    if ml_category == "Scam" and (ml_confidence or 0) >= 65:
        score = max(score, 40)

    if score >= 65:
        level, verdict = "HIGH", "POTENTIALLY FRAUDULENT"
        advice = "Do not click links, send money, or share sensitive information. Verify through an official channel."
    elif score >= 30:
        level, verdict = "MEDIUM", "SUSPICIOUS"
        advice = "Proceed carefully. Verify the sender and any links independently."
    else:
        level, verdict = "LOW", "LOW RISK"
        advice = "No strong known scam indicators were detected. This is not a guarantee of safety."

    indicators = rules["indicators"]
    explanation = generate_explanation(rules)
    if ml_confidence is not None:
        explanation += f" ML model prediction: {ml_prediction} ({ml_confidence:.1f}% confidence)."
    else:
        explanation += " ML assessment unavailable; rule-based analysis was used."

    recommendations = []
    category_advice = {
        "otp_theft": "Never share your OTP, PIN, CVV, or password.",
        "urgency": "Do not act under pressure; verify independently.",
        "payment_request": "Verify payment requests through an official channel.",
        "suspicious_url": "Avoid opening unverified links.",
        "impersonation": "Contact the organization using its official contact details.",
        "fake_reward": "Do not pay fees to claim unexpected prizes."
    }
    for item in indicators:
        advice_item = category_advice.get(item.get("category"))
        if advice_item and advice_item not in recommendations:
            recommendations.append(advice_item)
    if not recommendations:
        recommendations.append("Stay alert and verify unexpected requests independently.")

    return {
        "score": score,
        "risk_score": score,
        "level": level,
        "risk_level": level.title(),
        "verdict": verdict,
        "classification": verdict,
        "final_classification": verdict,
        "final_risk_level": level.title(),
        "indicators": indicators,
        "advice": advice,
        "explanation": explanation,
        "recommendations": recommendations,
        "ml_prediction": ml_prediction,
        "ml_category": ml_category,
        "ml_confidence": ml_confidence,
        "ml_error": ml_error,
        "rule_based_score": rules["risk_score"]
    }
