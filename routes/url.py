from fastapi import APIRouter
from pydantic import BaseModel
from urllib.parse import urlparse
import re


router = APIRouter()


class URLRequest(BaseModel):
    url: str


# Common URL shortener services
URL_SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "ow.ly",
    "buff.ly",
    "cutt.ly",
    "rb.gy",
}


# Keywords that can sometimes appear in suspicious URLs
SUSPICIOUS_KEYWORDS = [
    "login",
    "verify",
    "verification",
    "secure",
    "account",
    "update",
    "confirm",
    "password",
    "bank",
    "wallet",
    "signin",
]


def analyze_url(url: str):
    """
    Analyze a URL using basic phishing heuristics.

    This does NOT confirm that a website is malicious.
    It only checks visible URL characteristics that may
    be associated with phishing.
    """

    # Add scheme if missing
    normalized_url = url.strip()

    if not re.match(r"^https?://", normalized_url, re.IGNORECASE):
        normalized_url = "https://" + normalized_url

    try:
        parsed = urlparse(normalized_url)

        hostname = parsed.hostname or ""
        hostname_lower = hostname.lower()

    except Exception:
        return {
            "trust_score": 0,
            "verdict": "fake",
            "explanation": {
                "summary": "The provided URL could not be parsed correctly.",
                "details": [
                    "Please provide a valid website URL."
                ],
            },
        }

    red_flags = []
    risk_points = 0

    # 1. HTTPS check
    if parsed.scheme.lower() != "https":
        risk_points += 20
        red_flags.append(
            "The URL does not use HTTPS encryption."
        )

    # 2. IP address check
    ip_pattern = r"^\d{1,3}(\.\d{1,3}){3}$"

    if re.match(ip_pattern, hostname):
        risk_points += 25
        red_flags.append(
            "The website uses a raw IP address instead of a normal domain name."
        )

    # 3. @ symbol check
    if "@" in normalized_url:
        risk_points += 25
        red_flags.append(
            "The URL contains an '@' symbol, which can be used to obscure "
            "the actual destination."
        )

    # 4. Suspicious keywords
    found_keywords = []

    for keyword in SUSPICIOUS_KEYWORDS:
        if keyword in normalized_url.lower():
            found_keywords.append(keyword)

    if found_keywords:
        risk_points += min(
            25,
            len(found_keywords) * 5
        )

        red_flags.append(
            "Potentially sensitive keywords detected: "
            + ", ".join(found_keywords)
        )

    # 5. URL shortener check
    if hostname_lower in URL_SHORTENERS:
        risk_points += 20
        red_flags.append(
            "The URL uses a URL shortening service, which hides "
            "the final destination."
        )

    # 6. Subdomain count
    domain_parts = hostname_lower.split(".")

    # Example:
    # login.secure.account.example.com
    # has many subdomains
    if len(domain_parts) >= 4:
        risk_points += 15
        red_flags.append(
            "The URL contains an unusually high number of subdomains."
        )

    # 7. Very long URL
    if len(normalized_url) > 150:
        risk_points += 10
        red_flags.append(
            "The URL is unusually long, which can sometimes be used "
            "to hide suspicious parameters."
        )

    # Keep risk between 0 and 100
    risk_points = min(100, risk_points)

    # Convert risk to trust score
    trust_score = max(
        0,
        100 - risk_points
    )

    # Verdict
    if trust_score >= 70:
        verdict = "real"

    elif trust_score >= 40:
        verdict = "suspicious"

    else:
        verdict = "fake"

    # Summary
    if verdict == "real":
        summary = (
            "The URL does not show major phishing indicators "
            "in the heuristic checks performed."
        )

    elif verdict == "suspicious":
        summary = (
            "The URL contains some characteristics that may require "
            "additional verification before visiting."
        )

    else:
        summary = (
            "The URL contains multiple characteristics commonly "
            "associated with suspicious or phishing links."
        )

    details = [
        "Method used: URL-based phishing heuristic analysis.",
        (
            "This check examines HTTPS usage, IP-based hosts, '@' symbols, "
            "suspicious keywords, URL shorteners, subdomain count, and URL length."
        ),
        (
            "This analysis does not prove that a website is malicious "
            "and does not inspect the actual website content."
        ),
    ]

    if red_flags:
        details.extend(red_flags)

    else:
        details.append(
            "No major phishing indicators were detected "
            "by the current URL heuristic checks."
        )

    return {
        "trust_score": trust_score,
        "verdict": verdict,
        "explanation": {
            "summary": summary,
            "details": details,
        },
    }


@router.post("/url")
async def verify_url(request: URLRequest):
    """
    Analyze a website URL for potential phishing indicators.
    """

    url = request.url.strip()

    if not url:
        return {
            "trust_score": 0,
            "verdict": "suspicious",
            "explanation": {
                "summary": "No URL was provided for analysis.",
                "details": [
                    "Please provide a valid website URL."
                ],
            },
        }

    return analyze_url(url)