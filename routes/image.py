from fastapi import APIRouter, File, UploadFile, HTTPException
from PIL import Image, ImageChops, ImageEnhance
from io import BytesIO
import os


router = APIRouter()


def calculate_ela_score(image: Image.Image) -> float:
    """
    Basic Error Level Analysis (ELA).

    This measures differences introduced by JPEG re-saving.
    It can help identify possible editing/compression inconsistencies.

    IMPORTANT:
    ELA does NOT prove that an image is AI-generated.
    """

    try:
        if image.mode != "RGB":
            image = image.convert("RGB")

        # Save image at a lower JPEG quality
        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=90)

        buffer.seek(0)
        resaved_image = Image.open(buffer)

        # Compare original and re-saved image
        difference = ImageChops.difference(image, resaved_image)

        # Find the maximum difference
        extrema = difference.getextrema()

        max_difference = max(
            channel_max
            for channel_min, channel_max in extrema
        )

        # Convert difference to a score
        # Higher difference = more possible editing artifacts
        score = min(100, (max_difference / 255) * 100)

        return round(score, 2)

    except Exception:
        return 0.0


def create_verdict(trust_score: int) -> str:
    """
    Convert trust score into a unified verdict.
    """

    if trust_score >= 70:
        return "real"

    elif trust_score >= 40:
        return "suspicious"

    return "fake"


@router.post("/image")
async def verify_image(file: UploadFile = File(...)):
    """
    Analyze an uploaded image.

    Current MVP method:
    - Pillow-based Error Level Analysis (ELA)

    Optional future method:
    - Hugging Face image detection API
    """

    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a valid image file."
        )

    try:
        # Read uploaded file
        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="The uploaded image is empty."
            )

        # Open image using Pillow
        image = Image.open(BytesIO(file_bytes))

        # Make sure image is loaded
        image.load()

        # Run ELA analysis
        ela_score = calculate_ela_score(image)

        # Convert ELA artifact score into trust score
        # Higher ELA artifacts → lower trust
        trust_score = max(
            0,
            min(
                100,
                round(100 - ela_score)
            )
        )

        # Generate verdict
        verdict = create_verdict(trust_score)

        # Explanation
        if verdict == "real":
            summary = (
                "The image shows relatively low levels of editing "
                "artifacts in the ELA check."
            )

        elif verdict == "suspicious":
            summary = (
                "The image shows some editing or compression patterns "
                "that may require further verification."
            )

        else:
            summary = (
                "The image shows stronger editing or compression "
                "inconsistencies in the ELA check."
            )

        details = [
            "Method used: Pillow-based Error Level Analysis (ELA).",
            (
                "This check measures possible editing and JPEG "
                "compression artifacts."
            ),
            (
                "ELA does not prove that an image was fully AI-generated "
                "and should not be treated as definitive proof of AI generation."
            ),
            f"Measured ELA artifact level: {ela_score}/100.",
        ]

        return {
            "trust_score": trust_score,
            "verdict": verdict,
            "explanation": {
                "summary": summary,
                "details": details,
            },
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Image analysis failed: {str(error)}"
        )