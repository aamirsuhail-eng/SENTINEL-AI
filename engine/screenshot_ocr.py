
from pathlib import Path
import re

import pytesseract
from PIL import (
    Image,
    ImageEnhance,
    ImageFilter,
    ImageOps,
    UnidentifiedImageError
)

from engine.multilingual_detector import analyze_multilingual_message


# Configure Tesseract for Windows
TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

if TESSERACT_PATH.exists():
    pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_PATH)


# Screenshot validation limits
MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def preprocess_image(image):
    """Improve screenshot quality before OCR."""

    image = ImageOps.grayscale(image)

    width, height = image.size

    if max(width, height) < 2000:
        image = image.resize(
            (width * 2, height * 2),
            Image.Resampling.LANCZOS
        )

    image = ImageEnhance.Contrast(image).enhance(1.8)
    image = image.filter(ImageFilter.SHARPEN)

    return image



def clean_ocr_text(text):
    """
    Remove recognizable screenshot interface artifacts.
    Preserve message content, URLs and suspicious phrases.
    """

    cleaned_lines = []

    interface_labels = {
        "text message",
        "delivered",
        "send message",
        "message"
    }

    for line in text.splitlines():

        line = re.sub(r"\s+", " ", line).strip()

        if not line:
            continue

        lower_line = line.lower()

        # Remove exact interface labels
        if lower_line in interface_labels:
            continue

        # Remove common OCR variations of interface labels,
        # such as "< a Tea! message"
        if (
            lower_line.startswith(("<", "|", ">"))
            and re.search(r"\bmessage\b$", lower_line)
            and len(lower_line.split()) <= 5
        ):
            continue

        # Remove variations such as "Text message WV"
        if re.fullmatch(
            r"text message(?:\s+[\w<>|]+)?",
            lower_line
        ):
            continue

        # Remove standalone timestamps
        if re.fullmatch(
            r"\d{1,2}:\d{2}(?:\s*(?:am|pm))?(?:\s+.*)?",
            lower_line
        ):
            continue

        # Remove date/time interface labels
        if re.fullmatch(
            r"(today|yesterday)\s+\d{1,2}:\d{2}(?:\s*(?:am|pm))?",
            lower_line
        ):
            continue

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()


def get_ocr_quality(confidence):
    """Generate a readable OCR quality status."""

    if confidence < 60:
        return {
            "quality": "Low",
            "warning": (
                "Low OCR confidence. The screenshot may be blurry "
                "or some text may have been recognized incorrectly."
            )
        }

    elif confidence < 80:
        return {
            "quality": "Moderate",
            "warning": (
                "Moderate OCR confidence. Please verify the extracted "
                "message before relying on the analysis."
            )
        }

    return {
        "quality": "Good",
        "warning": None
    }


def extract_text_from_screenshot(image_path):
    """Extract, clean and evaluate text from a screenshot."""

    if not isinstance(image_path, (str, Path)):
        raise ValueError("Image path must be a valid string or Path.")

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError("Screenshot file was not found.")

    if image_path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Unsupported image format. Use PNG, JPG, JPEG or WEBP."
        )

    if image_path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("Screenshot exceeds the 5 MB size limit.")

    try:
        with Image.open(image_path) as img:
            img.verify()

        with Image.open(image_path) as img:

            if img.width * img.height > MAX_IMAGE_PIXELS:
                raise ValueError("Image dimensions are too large.")

            image = img.convert("RGB")

        processed_image = preprocess_image(image)

        ocr_data = pytesseract.image_to_data(
            processed_image,
            lang="eng",
            config="--psm 6",
            output_type=pytesseract.Output.DICT
        )

        extracted_text = pytesseract.image_to_string(
            processed_image,
            lang="eng",
            config="--psm 6"
        ).strip()

        confidence_values = []

        for value in ocr_data["conf"]:
            try:
                confidence = float(value)

                if confidence >= 0:
                    confidence_values.append(confidence)

            except (ValueError, TypeError):
                continue

        average_confidence = (
            round(
                sum(confidence_values) / len(confidence_values),
                2
            )
            if confidence_values else 0.0
        )

        if not extracted_text:
            raise ValueError(
                "No readable text detected. Try a clearer screenshot."
            )

        cleaned_text = clean_ocr_text(extracted_text)

        if not cleaned_text:
            raise ValueError(
                "No usable message text found in the screenshot."
            )

        quality_result = get_ocr_quality(average_confidence)

        return {
            "extracted_text": extracted_text,
            "cleaned_text": cleaned_text,
            "ocr_confidence": average_confidence,
            "ocr_quality": quality_result["quality"],
            "ocr_warning": quality_result["warning"],
            "ocr_status": "success"
        }

    except (UnidentifiedImageError, OSError) as error:
        raise ValueError(
            "Invalid or unreadable screenshot."
        ) from error

    except pytesseract.TesseractNotFoundError as error:
        raise RuntimeError(
            "Tesseract OCR is not installed or configured."
        ) from error


def analyze_screenshot(image_path):
    """Extract screenshot text and analyze it using SENTINEL AI."""

    ocr_result = extract_text_from_screenshot(image_path)

    # Analyze cleaned text while retaining the original OCR output
    analysis = analyze_multilingual_message(
        ocr_result["cleaned_text"]
    )

    return {
        "success": True,
        "source": "screenshot",
        "ocr_status": ocr_result["ocr_status"],
        "ocr_confidence": ocr_result["ocr_confidence"],
        "ocr_quality": ocr_result["ocr_quality"],
        "ocr_warning": ocr_result["ocr_warning"],
        "extracted_text": ocr_result["extracted_text"],
        "cleaned_text": ocr_result["cleaned_text"],
        "message_analysis": analysis
    }
