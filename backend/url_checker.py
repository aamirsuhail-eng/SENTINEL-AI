
import re
import ipaddress
from urllib.parse import urlparse, unquote

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co",
    "goo.gl", "ow.ly", "is.gd",
    "buff.ly", "cutt.ly"
}

SUSPICIOUS_WORDS = {
    "login", "verify", "update", "secure",
    "account", "banking", "wallet", "payment",
    "password", "free", "prize"
}


def analyze_url(url):
    url = url.strip()
    result = {
        "url": url,
        "risk_score": 0,
        "classification": "Safe",
        "indicators": [],
        "recommendations": []
    }

    if not url:
        result["classification"] = "Invalid"
        result["indicators"].append("Empty URL")
        return result

    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url

    try:
        parsed = urlparse(url)
        hostname = parsed.hostname

        if not hostname:
            raise ValueError("Invalid hostname")

        host = hostname.lower()
        score = 0
        indicators = []

        # Check HTTPS
        if parsed.scheme != "https":
            score += 15
            indicators.append("URL does not use HTTPS")

        # Check IP address
        try:
            ipaddress.ip_address(host)
            score += 30
            indicators.append("Uses an IP address instead of a domain")
        except ValueError:
            pass

        # Check URL shorteners
        if host in SHORTENERS:
            score += 25
            indicators.append("Uses a URL shortening service")

        # Check suspicious words
        decoded_url = unquote(url).lower()
        matches = [
            word for word in SUSPICIOUS_WORDS
            if word in decoded_url
        ]

        if matches:
            score += min(len(matches) * 8, 24)
            indicators.append(
                "Suspicious keywords: " + ", ".join(matches)
            )

        # Check misleading @ symbol
        if "@" in parsed.netloc:
            score += 25
            indicators.append("Contains misleading @ symbol")

        # Check unusually long URL
        if len(url) > 120:
            score += 10
            indicators.append("Unusually long URL")

        # Check excessive subdomains
        if len(host.split(".")) > 4:
            score += 10
            indicators.append("Unusually many subdomains")

        score = min(score, 100)

        if score >= 60:
            classification = "Potentially Fraudulent"
        elif score >= 30:
            classification = "Suspicious"
        else:
            classification = "Low Risk"

        result.update({
            "url": url,
            "risk_score": score,
            "classification": classification,
            "indicators": indicators,
            "recommendations": [
                "Do not enter passwords or OTPs on unverified websites.",
                "Verify the domain through the organization's official website.",
                "Do not click links from unexpected messages."
            ]
        })

        return result

    except Exception:
        result["classification"] = "Invalid"
        result["indicators"].append("Unable to parse URL")
        return result


if __name__ == "__main__":
    test_urls = [
        "https://www.google.com",
        "http://192.168.1.1/login",
        "https://bit.ly/example",
        "http://example.com/verify-account"
    ]

    for test in test_urls:
        print(analyze_url(test))
