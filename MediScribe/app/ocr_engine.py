
from pathlib import Path
from functools import lru_cache

from paddleocr import PaddleOCR


@lru_cache(maxsize=1)
def get_ocr():
    """
    Load lightweight PaddleOCR models once.

    Mobile models are selected to reduce CPU and memory
    requirements on a laptop.
    """

    return PaddleOCR(
        text_detection_model_name="PP-OCRv5_mobile_det",
        text_recognition_model_name="PP-OCRv5_mobile_rec",

        device="cpu",
        enable_mkldnn=True,
        cpu_threads=4,

        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False
    )


def extract_ocr_segments(image_path: Path) -> list[dict]:

    if not image_path.exists():
        raise FileNotFoundError(
            f"OCR image not found: {image_path}"
        )

    results = get_ocr().predict(str(image_path))

    segments = []

    for result in results:

        payload = getattr(result, "json", None)

        if callable(payload):
            payload = payload()

        if payload is None and isinstance(result, dict):
            payload = result

        if payload is None:
            continue

        data = (
            payload.get("res", payload)
            if isinstance(payload, dict)
            else {}
        )

        texts = data.get("rec_texts", []) or []
        scores = data.get("rec_scores", []) or []

        for index, text in enumerate(texts):

            if not str(text).strip():
                continue

            score = (
                float(scores[index])
                if index < len(scores)
                and scores[index] is not None
                else None
            )

            segments.append({
                "text": str(text),
                "confidence": (
                    round(score, 4)
                    if score is not None
                    else None
                ),
                "confidence_unit": (
                    "detected_text_region_not_individual_word"
                )
            })

    return segments
