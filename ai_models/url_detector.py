import re
from urllib.parse import urlparse


# Common URL shortening services
URL_SHORTENERS = [
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "ow.ly",
    "buff.ly",
    "cutt.ly",
    "shorturl.at",
]


# Keywords commonly seen in suspicious URLs
SUSPICIOUS_KEYWORDS = [
    "login",
    "verify",
    "verification",
    "secure",
    "account",
    "update",
    "confirm",
    "password",
    "signin",
    "bank",
    "payment",
    "wallet",
    "free",
    "claim",
    "reward",
]


def analyze_url(url: str):
    """
    Analyze a URL using basic phishing heuristics.

    Checks:
    - HTTPS usage
    - IP address instead of domain
    - @ symbol
    - Suspicious keywords
    - URL shorteners
    - Number of subdomains

    IMPORTANT:
    This is a heuristic URL check.
    It does NOT guarantee that a website is safe or malicious.
    """

    url = url.strip()

    if not url:
        return {
            "trust_score": 0,
            "verdict": "suspicious",
            "explanation": {
                "summary": "No URL was provided for analysis.",
                "details": [
                    "Please enter a valid website URL."
                ],
            },
        }

    # Add scheme if user did not provide one
    parsed_url = urlparse(url)

    if not parsed_url.scheme:
        url = "https://" + url
        parsed_url = urlparse(url)

    hostname = parsed_url.hostname

    if not hostname:
        return {
            "trust_score": 0,
            "verdict": "suspicious",
            "explanation": {
                "summary": "The provided URL could not be parsed correctly.",
                "details": [
                    "Please enter a valid URL such as https://example.com."
                ],
            },
        }

    hostname = hostname.lower()

    red_flags = []

    # --------------------------------------------------
    # 1. HTTPS Check
    # --------------------------------------------------

    if parsed_url.scheme.lower() != "https":
        red_flags.append(
            "The URL does not use HTTPS encryption."
        )

    # --------------------------------------------------
    # 2. IP Address Check
    # --------------------------------------------------

    ip_pattern = (
        r"^(?:\d{1,3}\.){3}\d{1,3}$"
    )

    if re.match(ip_pattern, hostname):
        red_flags.append(
            "The website uses a direct IP address instead of a normal domain name."
        )

    # --------------------------------------------------
    # 3. @ Symbol Check
    # --------------------------------------------------

    if "@" in url:
        red_flags.append(
            "The URL contains an '@' symbol, which can sometimes be used to disguise the actual destination."
        )

    # --------------------------------------------------
    # 4. Suspicious Keyword Check
    # --------------------------------------------------

    found_keywords = []

    for keyword in SUSPICIOUS_KEYWORDS:

        if keyword in hostname or keyword in url.lower():

            found_keywords.append(
                keyword
            )

    if found_keywords:

        red_flags.append(
            "Suspicious or sensitive keywords detected: "
            + ", ".join(found_keywords)
        )

    # --------------------------------------------------
    # 5. URL Shortener Check
    # --------------------------------------------------

    is_shortened = False

    for shortener in URL_SHORTENERS:

        if hostname == shortener or hostname.endswith(
            "." + shortener
        ):

            is_shortened = True

            red_flags.append(
                "The URL uses a URL shortening service, which hides the final destination."
            )

            break

    # --------------------------------------------------
    # 6. Subdomain Count Check
    # --------------------------------------------------

    # Remove common www prefix
    clean_hostname = hostname

    if clean_hostname.startswith("www."):
        clean_hostname = clean_hostname[4:]

    domain_parts = clean_hostname.split(".")

    # Example:
    # example.com = 2 parts
    # login.example.com = 3 parts
    # secure.login.example.com = 4 parts

    subdomain_count = max(
        0,
        len(domain_parts) - 2
    )

    if subdomain_count >= 3:

        red_flags.append(
            f"The URL contains {subdomain_count} subdomains, which may require additional verification."
        )

    # --------------------------------------------------
    # Calculate Risk
    # --------------------------------------------------

    risk_score = 0

    # Each red flag contributes to risk
    risk_score += len(red_flags) * 15

    # Extra risk for IP address
    if re.match(ip_pattern, hostname):
        risk_score += 20

    # Extra risk for @ symbol
    if "@" in url:
        risk_score += 20

    # Extra risk for URL shortener
    if is_shortened:
        risk_score += 10

    # Limit risk to 100
    risk_score = min(
        100,
        risk_score
    )

    # Convert risk into trust score
    trust_score = max(
        0,
        100 - risk_score
    )

    # --------------------------------------------------
    # Determine Verdict
    # --------------------------------------------------

    if trust_score >= 70:

        verdict = "real"

    elif trust_score >= 40:

        verdict = "suspicious"

    else:

        verdict = "fake"

    # --------------------------------------------------
    # Generate Summary
    # --------------------------------------------------

    if verdict == "real":

        summary = (
            "The URL does not show major phishing indicators "
            "based on the heuristic checks performed."
        )

    elif verdict == "suspicious":

        summary = (
            "The URL contains some characteristics that "
            "may require additional verification."
        )

    else:

        summary = (
            "The URL contains multiple characteristics "
            "commonly associated with phishing or suspicious links."
        )

    # --------------------------------------------------
    # Explanation Details
    # --------------------------------------------------

    details = [

        "Method used: heuristic phishing URL analysis.",

        (
            "This check examines URL structure and common phishing indicators."
        ),

        (
            "The analysis checks HTTPS usage, IP-based hosts, '@' symbols, "
            "suspicious keywords, URL shorteners, and subdomain count."
        ),

        (
            "This check does NOT guarantee that a website is safe or malicious. "
            "It does not visit or scan the website's actual content."
        ),

    ]

    # Add red flags
    if red_flags:

        details.append(
            "Phishing red flags found:"
        )

        details.extend(
            red_flags
        )

    else:

        details.append(
            "No major phishing indicators were detected "
            "by the current heuristic checks."
        )

    return {

        "trust_score": trust_score,

        "verdict": verdict,

        "explanation": {

            "summary": summary,

            "details": details,

        },

    }