
def generate_explanation(result):

    indicators = result.get("indicators", [])

    if not indicators:
        return (
            "No known suspicious patterns were detected. "
            "This does not guarantee that the message is safe."
        )

    explanations = {
        "otp_theft":
            "Requests sensitive OTP or password information.",

        "urgency":
            "Uses urgency or pressure to influence the recipient.",

        "payment_request":
            "Contains a request for money or payment.",

        "suspicious_url":
            "Contains a URL that requires further verification.",

        "impersonation":
            "Contains language associated with possible "
            "banking or institutional impersonation.",

        "fake_reward":
            "Contains language commonly associated with "
            "prize or lottery scams."
    }

    reasons = []

    for indicator in indicators:

        category = indicator["category"]
        phrase = indicator["phrase"]

        reason = explanations.get(
            category,
            "Contains a potentially suspicious indicator."
        )

        reasons.append(
            f"Detected '{phrase}': {reason}"
        )

    return " ".join(reasons)
