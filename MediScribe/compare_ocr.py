
from pathlib import Path
import cv2

from app.ocr_engine import get_ocr

BASE_DIR = Path(__file__).resolve().parent

IMAGE_PATH = BASE_DIR / "prescription-placeholder.webp"
OUTPUT_DIR = BASE_DIR / "ocr_comparison"

OUTPUT_DIR.mkdir(exist_ok=True)


def create_variants(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Method 1: Grayscale + CLAHE
    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )
    contrast = clahe.apply(gray)

    # Method 2: Adaptive thresholding
    adaptive = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11
    )

    # Method 3: Sharpening + CLAHE
    blurred = cv2.GaussianBlur(
        contrast, (0, 0), 1.0
    )
    sharpened = cv2.addWeighted(
        contrast, 1.5, blurred, -0.5, 0
    )

    return {
        "grayscale_clahe": contrast,
        "adaptive_threshold": adaptive,
        "sharpened_clahe": sharpened
    }


def run_ocr(image_path):
    results = get_ocr().predict(str(image_path))
    texts = []

    for result in results:
        payload = getattr(result, "json", None)

        if callable(payload):
            payload = payload()

        if payload is None and isinstance(result, dict):
            payload = result

        if not isinstance(payload, dict):
            continue

        data = payload.get("res", payload)

        for text in data.get("rec_texts", []) or []:
            if str(text).strip():
                texts.append(str(text))

    return texts


def main():
    if not IMAGE_PATH.exists():
        raise FileNotFoundError(
            f"Image not found: {IMAGE_PATH}"
        )

    original = cv2.imread(str(IMAGE_PATH))

    if original is None:
        raise ValueError("Could not read the image.")

    variants = create_variants(original)

    print("\n========== OCR COMPARISON ==========\n")

    original_output = OUTPUT_DIR / "original.png"
    cv2.imwrite(str(original_output), original)

    tests = [("original", original_output)]

    for name, image in variants.items():
        output_path = OUTPUT_DIR / f"{name}.png"
        cv2.imwrite(str(output_path), image)
        tests.append((name, output_path))

    for name, path in tests:
        print(f"\n--- {name.upper()} ---")

        texts = run_ocr(path)

        for text in texts:
            print(text)

    print("\n====================================")
    print("Comparison completed.")
    print(f"Images saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
