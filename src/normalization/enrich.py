from .classify import classify_token
from .normalize import normalize_token
from .types import TokenType

def enrich_tokens(tokens, locale: str = "en_IN"):
    enriched = []

    for t in tokens:
        raw = t["text"]
        token_type = classify_token(raw)

        value, subtype = normalize_token(raw, token_type)

        enriched.append({
            "raw_text": raw,
            "norm_text": str(value) if value is not None else None,
            "value": value,
            "type": token_type.value,
            "subtype": subtype,
            "bbox": t["bbox"],
            "confidence": t["confidence"],
        })

    return enriched
