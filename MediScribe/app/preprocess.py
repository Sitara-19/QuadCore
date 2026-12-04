
from pathlib import Path

import cv2
import numpy as np


def resize_image(image, max_side=2400):
    """
    Reduce excessively large images.
    Do not enlarge small images because upscaling
    cannot restore missing text details.
    """

    height, width = image.shape[:2]
    largest_side = max(height, width)

    if largest_side <= max_side:
        return image

    scale = max_side / largest_side

    return cv2.resize(
        image,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_AREA
    )


def analyze_image_quality(source: Path) -> dict:
    """
    Analyze the original prescription image.

    Checks:
    - Blur indicator
    - Brightness
    - Contrast
    - Resolution

    Thresholds are initial estimates and require
    testing with real prescription images.
    """

    source = Path(source)

    image = cv2.imread(
        str(source),
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError(
            "The uploaded file is not a readable image."
        )

    height, width = image.shape[:2]

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    blur_score = float(
        cv2.Laplacian(
            gray,
            cv2.CV_64F
        ).var()
    )

    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))
    min_side = min(width, height)

    issues = []

    # Resolution warnings.
    if min_side < 300:
        issues.append(
            "The image resolution is very low."
        )
    elif min_side < 600:
        issues.append(
            "The image resolution is low."
        )

    # Blur warning.
    if blur_score < 80:
        issues.append(
            "The image may be blurry."
        )

    # Brightness warnings.
    if brightness < 65:
        issues.append(
            "The image is too dark."
        )

    if brightness > 225:
        issues.append(
            "The image may be too bright."
        )

    # Contrast warning.
    if contrast < 30:
        issues.append(
            "The image has low contrast."
        )

    # Extremely unclear image.
    extremely_unclear = (
        min_side < 180
        or brightness < 12
        or brightness > 252
        or (
            blur_score < 5
            and contrast < 18
        )
    )

    # Severe problems.
    severe_blur = (
        blur_score < 25
        and contrast < 20
    )

    severe_brightness = (
        brightness < 35
        or brightness > 245
    )

    severe_contrast = contrast < 15

    very_poor = (
        severe_blur
        or severe_brightness
        or severe_contrast
    )

    if extremely_unclear:

        quality_status = "extremely_unclear"

        recommendation = (
            "This image is too unclear to process safely. "
            "Please upload a clearer prescription image."
        )

    elif very_poor:

        quality_status = "very_poor"

        recommendation = (
            "The image quality is very poor. "
            "Please upload a clearer image. "
            "You may explicitly choose to continue."
        )

    elif issues:

        quality_status = "warning"

        recommendation = (
            "Some image-quality problems were detected. "
            "The image will be enhanced before OCR."
        )

    else:

        quality_status = "good"

        recommendation = (
            "Image quality appears suitable for processing."
        )

    return {
        "quality_status": quality_status,
        "metrics": {
            "width": width,
            "height": height,
            "blur_score": round(blur_score, 2),
            "brightness": round(brightness, 2),
            "contrast": round(contrast, 2)
        },
        "issues": issues,
        "recommendation": recommendation,
        "enhancements_applied": []
    }


def correct_skew(image):
    """Correct small rotations in the prescription image."""

    _, binary = cv2.threshold(
        image,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    coordinates = cv2.findNonZero(binary)

    if coordinates is None or len(coordinates) < 30:
        return image, False

    angle = cv2.minAreaRect(coordinates)[-1]

    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle

    if abs(angle) < 0.3 or abs(angle) > 12:
        return image, False

    height, width = image.shape[:2]

    matrix = cv2.getRotationMatrix2D(
        (width / 2, height / 2),
        angle,
        1.0
    )

    corrected = cv2.warpAffine(
        image,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE
    )

    return corrected, True


def preprocess_image(
    source: Path,
    destination: Path,
    quality_report: dict | None = None
) -> Path:
    """
    Enhance prescription images before PaddleOCR.

    Processing:
    1. Read image.
    2. Resize excessively large images.
    3. Convert to grayscale.
    4. Correct brightness.
    5. Reduce noise.
    6. Improve local contrast.
    7. Apply mild sharpening when suitable.
    8. Correct small rotations.
    9. Save processed image.
    """

    source = Path(source)
    destination = Path(destination)

    image = cv2.imread(
        str(source),
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError(
            "The uploaded file is not a readable image."
        )

    if quality_report is None:
        quality_report = {
            "metrics": {},
            "enhancements_applied": []
        }

    enhancements = quality_report.setdefault(
        "enhancements_applied",
        []
    )

    original_height, original_width = image.shape[:2]

    # Step 1: Resize large images only.
    image = resize_image(image)

    if image.shape[:2] != (
        original_height,
        original_width
    ):
        enhancements.append("Large image resizing")

    # Step 2: Convert to grayscale.
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    metrics = quality_report.get("metrics", {})

    brightness = metrics.get("brightness", 128)
    blur_score = metrics.get("blur_score", 100)
    contrast = metrics.get("contrast", 40)

    # Step 3: Brightness correction.
    if brightness < 65:

        gamma = 0.75

        enhancements.append(
            "Dark image brightness correction"
        )

    elif brightness > 225:

        gamma = 1.15

        enhancements.append(
            "Bright image correction"
        )

    else:
        gamma = 1.0

    if gamma != 1.0:

        lookup_table = np.array(
            [
                ((value / 255.0) ** gamma) * 255
                for value in range(256)
            ],
            dtype=np.uint8
        )

        gray = cv2.LUT(
            gray,
            lookup_table
        )

    # Step 4: Noise reduction.
    denoised = cv2.fastNlMeansDenoising(
        gray,
        None,
        h=5,
        templateWindowSize=7,
        searchWindowSize=21
    )

    enhancements.append("Noise reduction")

    # Step 5: Local contrast enhancement.
    clip_limit = 2.5 if contrast < 35 else 1.8

    clahe = cv2.createCLAHE(
        clipLimit=clip_limit,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(denoised)

    enhancements.append(
        "Local contrast enhancement"
    )

    # Step 6: Mild sharpening.
    if 25 <= blur_score < 100:

        blurred = cv2.GaussianBlur(
            enhanced,
            (0, 0),
            sigmaX=1.0
        )

        enhanced = cv2.addWeighted(
            enhanced,
            1.2,
            blurred,
            -0.2,
            0
        )

        enhancements.append("Mild sharpening")

    # Step 7: Rotation correction.
    corrected, was_rotated = correct_skew(enhanced)

    if was_rotated:
        enhancements.append("Rotation correction")

    # Step 8: Save processed image.
    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    success = cv2.imwrite(
        str(destination),
        corrected
    )

    if not success:
        raise ValueError(
            "Could not save the preprocessed image."
        )

    return destination
