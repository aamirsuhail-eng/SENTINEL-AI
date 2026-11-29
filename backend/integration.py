from backend.url_checker import analyze_url
from backend.history import save_scan

def scan_url(url, persist=True):
    result = analyze_url(url)
    if persist and result["classification"] != "Invalid":
        save_scan(
            result["url"], "URL", result["classification"],
            result["risk_score"], result
        )
    return result
