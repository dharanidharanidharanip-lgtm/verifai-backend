from io import BytesIO
from PIL import Image, ImageChops, ImageEnhance
import os


def calculate_ela_score(image_bytes: bytes) -> float:
    """
    Perform a basic Error Level Analysis (ELA).

    ELA checks differences caused by re-saving an image at a lower
    JPEG quality. This can help identify possible editing artifacts.

    IMPORTANT:
    ELA does NOT prove that an image is AI-generated.
    It only measures possible compression/editing inconsistencies.
    """

    original = Image.open(BytesIO(image_bytes)).convert("RGB")

    # Save image again at a lower JPEG quality
    temp_buffer = BytesIO()
    original.save(
        temp_buffer,
        format="JPEG",
        quality=90
    )

    temp_buffer.seek(0)

    resaved = Image.open(temp_buffer).convert("RGB")

    # Compare original and re-saved image
    difference = ImageChops.difference(
        original,
        resaved
    )

    # Get difference bounding box
    bbox = difference.getbbox()

    if bbox is None:
        return 0.0

    # Enhance differences for measurement
    enhanced = ImageEnhance.Brightness(
        difference
    ).enhance(10)

    # Calculate average pixel difference
    histogram = enhanced.histogram()

    total_pixels = (
        enhanced.width *
        enhanced.height *
        3
    )

    if total_pixels == 0:
        return 0.0

    average_difference = (
        sum(
            value * index
            for index, value in enumerate(histogram)
        )
        / total_pixels
    )

    # Normalize to 0-100
    ela_score = min(
        100.0,
        average_difference
    )

    return round(
        ela_score,
        2
    )


def analyze_image(
    image_bytes: bytes,
    filename: str = "unknown"
):
    """
    Analyze an image using ELA.

    Optional Hugging Face integration can be added later
    when HF_API_TOKEN is configured.

    Current MVP:
    Pillow-based ELA analysis.
    """

    try:
        # Validate image
        image = Image.open(
            BytesIO(image_bytes)
        )

        image.verify()

    except Exception:
        return {
            "trust_score": 0,
            "verdict": "suspicious",
            "explanation": {
                "summary": "The uploaded file is not a valid image.",
                "details": [
                    "Please upload a valid JPG, JPEG, PNG, or WebP image."
                ],
            },
        }

    try:
        # Run ELA
        ela_score = calculate_ela_score(
            image_bytes
        )

        # Convert ELA artifact score
        # into a trust score.
        trust_score = max(
            0,
            min(
                100,
                round(
                    100 - ela_score
                )
            )
        )

        # Determine verdict
        if trust_score >= 70:
            verdict = "real"

        elif trust_score >= 40:
            verdict = "suspicious"

        else:
            verdict = "fake"

        # Generate summary
        if verdict == "real":
            summary = (
                "The image shows relatively low levels of "
                "compression inconsistency in the ELA check."
            )

        elif verdict == "suspicious":
            summary = (
                "The image shows some compression or editing "
                "artifacts that may require further verification."
            )

        else:
            summary = (
                "The image shows stronger compression inconsistencies "
                "that may be associated with editing or manipulation."
            )

        details = [
            "Method used: Pillow-based Error Level Analysis (ELA).",

            (
                "ELA checks for differences in image compression "
                "and possible editing artifacts."
            ),

            (
                "This check measures editing/compression artifacts; "
                "it does NOT prove that the image was fully AI-generated."
            ),

            (
                f"Analyzed file: {filename}"
            ),

            (
                f"Measured ELA artifact level: "
                f"{ela_score}/100."
            ),
        ]

        # Optional Hugging Face status
        if os.getenv("HF_API_TOKEN"):

            details.append(
                "HF_API_TOKEN detected. "
                "External AI image analysis can be integrated "
                "as an additional verification method."
            )

        else:

            details.append(
                "Hugging Face AI model was not used because "
                "HF_API_TOKEN is not configured."
            )

        return {
            "trust_score": trust_score,
            "verdict": verdict,
            "explanation": {
                "summary": summary,
                "details": details,
            },
        }

    except Exception as error:

        return {
            "trust_score": 0,
            "verdict": "suspicious",
            "explanation": {
                "summary": "Image analysis could not be completed.",
                "details": [
                    f"Analysis error: {str(error)}",
                    (
                        "Please try uploading another image."
                    ),
                ],
            },
        }