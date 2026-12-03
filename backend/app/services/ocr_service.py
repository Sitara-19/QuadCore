
from functools import lru_cache
from paddleocr import PaddleOCR


@lru_cache(maxsize=1)
def get_ocr_engine():
    return PaddleOCR(
        lang="en",
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False
    )


def extract_text(image_path: str):
    ocr = get_ocr_engine()

    results = ocr.predict(image_path)

    extracted_lines = []

    for result in results:
        texts = result["rec_texts"]
        scores = result["rec_scores"]

        for text, score in zip(texts, scores):
            extracted_lines.append({
                "text": text,
                "confidence": round(float(score), 3)
            })

    return {
        "extracted_text": "\n".join(
            line["text"] for line in extracted_lines
        ),
        "lines": extracted_lines
    }
