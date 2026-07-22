from fastapi import APIRouter
from pydantic import BaseModel
import re


router = APIRouter()


class TextRequest(BaseModel):
    text: str


# Heuristic patterns commonly associated with clickbait,
# urgency, sensationalism, and misleading content.
CLICKBAIT_PATTERNS = [
    r"\bbreaking\b",
    r"\bshocking\b",
    r"\byou won't believe\b",
    r"\bmust see\b",
    r"\bsecret\b",
    r"\bexposed\b",
    r"\burgent\b",
    r"\bshare this\b",
    r"\bshare immediately\b",
    r"\b100% guaranteed\b",
    r"\bthey don't want you to know\b",
]

URGENCY_PATTERNS = [
    r"\bact now\b",
    r"\bimmediately\b",
    r"\bright now\b",
    r"\blast chance\b",
    r"\bdon't wait\b",
    r"\bbefore it's too late\b",
]


def analyze_text(text: str):
    """
    Analyze text using simple heuristic patterns.

    This is NOT a fact-checking system.
    It checks linguistic patterns that may be associated
    with sensational or misleading content.
    """

    text_lower = text.lower()

    flagged_phrases = []

    # Check clickbait patterns
    for pattern in CLICKBAIT_PATTERNS:
        matches = re.findall(pattern, text_lower)

        if matches:
            flagged_phrases.append(
                f"Clickbait or sensational language detected: "
                f"'{matches[0]}'"
            )

    # Check urgency patterns
    for pattern in URGENCY_PATTERNS:
        matches = re.findall(pattern, text_lower)

        if matches:
            flagged_phrases.append(
                f"Urgency-based language detected: "
                f"'{matches[0]}'"
            )

    # Count excessive exclamation marks
    exclamation_count = text.count("!")

    if exclamation_count >= 3:
        flagged_phrases.append(
            "Excessive use of exclamation marks may indicate "
            "sensational presentation."
        )

    # Count uppercase words
    words = text.split()

    uppercase_words = [
        word for word in words
        if len(word) >= 4 and word.isupper()
    ]

    if len(uppercase_words) >= 3:
        flagged_phrases.append(
            "Multiple words written in uppercase were detected, "
            "which may indicate emphasis or sensational presentation."
        )

    # Calculate risk
    risk_score = min(
        100,
        len(flagged_phrases) * 15
    )

    # Convert risk into trust score
    trust_score = max(
        0,
        100 - risk_score
    )

    # Determine verdict
    if trust_score >= 70:
        verdict = "real"

    elif trust_score >= 40:
        verdict = "suspicious"

    else:
        verdict = "fake"

    # Summary
    if verdict == "real":
        summary = (
            "The text contains relatively few of the linguistic "
            "patterns checked by this heuristic analysis."
        )

    elif verdict == "suspicious":
        summary = (
            "The text contains some clickbait, urgency, or "
            "sensational language patterns that may require verification."
        )

    else:
        summary = (
            "The text contains several patterns commonly associated "
            "with sensational or potentially misleading presentation."
        )

    details = [
        "Method used: heuristic linguistic pattern analysis.",
        (
            "This check looks for clickbait, urgency, sensational "
            "phrasing, excessive punctuation, and unusual capitalization."
        ),
        (
            "This analysis does not verify whether the underlying "
            "claims are factually true or false."
        ),
    ]

    if flagged_phrases:
        details.extend(flagged_phrases)

    else:
        details.append(
            "No major clickbait or urgency patterns were detected "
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


@router.post("/text")
async def verify_text(request: TextRequest):
    """
    Analyze news or text content.
    """

    text = request.text.strip()

    if not text:
        return {
            "trust_score": 0,
            "verdict": "suspicious",
            "explanation": {
                "summary": "No text was provided for analysis.",
                "details": [
                    "Please provide some text or a news article.",
                ],
            },
        }

    return analyze_text(text)