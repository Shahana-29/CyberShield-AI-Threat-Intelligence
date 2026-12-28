import re
from urllib.parse import urlparse

URGENT_TERMS = [
    "urgent", "immediately", "act now", "account suspended",
    "account will be closed", "within 24 hours", "verify now"
]
CREDENTIAL_TERMS = [
    "password", "one-time password", "otp", "pin",
    "bank details", "credit card", "login credentials"
]
REWARD_TERMS = [
    "you won", "won a prize", "claim your reward",
    "lottery winner", "free gift", "cash prize"
]
THREAT_TERMS = [
    "legal action", "arrest warrant", "penalty",
    "your package is on hold", "payment failed"
]
URL_RE = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>()]+")
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "rb.gy"}

def extract_urls(text):
    return URL_RE.findall(text)

def inspect_url(raw_url):
    candidate = raw_url.rstrip(".,!?;:)")
    normalized = candidate if "://" in candidate else "http://" + candidate
    parsed = urlparse(normalized)
    host = (parsed.hostname or "").lower()
    flags = []
    if not host:
        flags.append("The URL could not be parsed.")
    if host in SHORTENERS:
        flags.append("The URL uses a link-shortening service, which hides the final destination.")
    if parsed.scheme != "https":
        flags.append("The URL does not use HTTPS.")
    if "@" in parsed.netloc:
        flags.append("The URL contains an @ symbol in its address section.")
    if host and (host.replace(".", "").isdigit()):
        flags.append("The URL uses an IP address instead of a domain name.")
    if host.startswith("xn--") or ".xn--" in host:
        flags.append("The domain contains an internationalized/punycode label.")
    if len(candidate) > 100:
        flags.append("The URL is unusually long.")
    return {"url": candidate, "host": host or "Unknown host", "flags": flags}

def analyze_content(content, scan_type="message"):
    text = content.lower()
    indicators = []
    score = 0
    matched = []

    checks = [
        (URGENT_TERMS, 18, "Urgency or pressure"),
        (CREDENTIAL_TERMS, 24, "Request for sensitive information"),
        (REWARD_TERMS, 20, "Unexpected prize or reward"),
        (THREAT_TERMS, 16, "Threatening or alarming language"),
    ]
    for terms, points, label in checks:
        found = [term for term in terms if term in text]
        if found:
            score += points
            matched.extend(found)
            indicators.append({
                "title": label,
                "detail": "Matched phrase(s): " + ", ".join(found[:4]),
                "severity": "high" if points >= 20 else "medium"
            })

    urls = [inspect_url(u) for u in extract_urls(content)]
    for item in urls:
        if item["flags"]:
            score += min(10 * len(item["flags"]), 25)
            indicators.append({
                "title": "URL warning",
                "detail": item["host"] + ": " + " ".join(item["flags"]),
                "severity": "medium"
            })

    if scan_type == "url" and not urls:
        # Treat a bare domain or URL as a URL input.
        if "." in content and " " not in content:
            urls = [inspect_url(content)]
            if urls[0]["flags"]:
                score += min(10 * len(urls[0]["flags"]), 25)
                indicators.append({
                    "title": "URL warning",
                    "detail": urls[0]["host"] + ": " + " ".join(urls[0]["flags"]),
                    "severity": "medium"
                })
        else:
            indicators.append({
                "title": "Input format",
                "detail": "No recognizable URL was found in the submitted input.",
                "severity": "info"
            })

    if not indicators:
        indicators.append({
            "title": "No obvious warning patterns found",
            "detail": "This basic scanner did not identify the configured warning patterns.",
            "severity": "info"
        })

    score = min(score, 100)
    level = "High" if score >= 60 else "Medium" if score >= 30 else "Low"
    summary = {
        "High": "Several warning patterns were found. Treat this content as potentially dangerous.",
        "Medium": "Some warning patterns were found. Verify the sender and destination independently.",
        "Low": "Few or no configured warning patterns were found. This does not prove the content is safe."
    }[level]

    return {
        "risk": level,
        "score": score,
        "summary": summary,
        "indicators": indicators,
        "urls": urls,
        "scan_type": scan_type,
        "disclaimer": "This is a preliminary heuristic assessment, not a definitive malware or phishing verdict. Do not open suspicious links or share passwords, OTPs, or financial information."
    }
