from typing import List, Dict, Any


def ocr_token_schema(
    text: str,
    bbox: List[int],
    confidence: float
) -> Dict[str, Any]:
    return {
        "text": text,
        "bbox": bbox,  # [x1, y1, x2, y2] absolute pixels
        "confidence": confidence
    }


def ocr_document_schema(
    doc_id: str,
    width: int,
    height: int,
    tokens: List[Dict[str, Any]]
) -> Dict[str, Any]:
    return {
        "doc_id": doc_id,
        "width": width,
        "height": height,
        "tokens": tokens
    }