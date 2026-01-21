from .utils import safe_float


def strategy_max_value(lines, field_cfg, page_meta):
    """
    Pick the largest numeric value found anywhere in the document.
    """

    candidates = []

    numeric_pairs = []

    for line in lines:
        for t in line["tokens"]:
            num = safe_float(t.get("value"))
            if num is not None:
                numeric_pairs.append((num, t, line))

    if not numeric_pairs:
        return []

    num, token, line = max(numeric_pairs, key=lambda x: x[0])

    candidates.append({
        "value": num,
        "token": token,
        "line": line,
        "strategy": "max_value",
        "score": token["confidence"],
        "reason": "largest numeric value on page"
    })

    return candidates


def strategy_header_text(lines, field_cfg, page_meta):
    """
    Extract text from header region.
    """

    header_ratio = page_meta.get("header_zone_ratio", 0.15)
    page_h = page_meta["height"]

    candidates = []

    for line in lines:
        _, y1, _, y2 = line["bbox"]

        if y2 <= page_h * header_ratio:
            candidates.append({
                "value": line["text"],
                "token": None,
                "line": line,
                "strategy": "header_text",
                "score": line["confidence"] * 0.8,
                "reason": "line located in header region"
            })

    return candidates


def strategy_near_keywords(lines, field_cfg, page_meta):
    """
    Extract numeric values near keyword-bearing lines.
    """

    keywords = field_cfg.get("keywords", [])
    radius = page_meta.get("keyword_search_radius_px", 150)

    candidates = []

    keyword_lines = [
        l for l in lines
        if any(k.lower() in l["text"].lower() for k in keywords)
    ]

    for kl in keyword_lines:
        for vl in lines:
            dx = kl["center"][0] - vl["center"][0]
            dy = kl["center"][1] - vl["center"][1]
            dist = (dx * dx + dy * dy) ** 0.5

            if dist > radius:
                continue

            for t in vl["tokens"]:
                num = safe_float(t.get("value"))
                if num is None:
                    continue

                score = t["confidence"] * (1 - dist / radius)

                candidates.append({
                    "value": num,
                    "token": t,
                    "line": vl,
                    "strategy": "near_keywords",
                    "score": score,
                    "reason": f"value near keyword line '{kl['text']}'"
                })

    return candidates


STRATEGY_REGISTRY = {
    "max_value": strategy_max_value,
    "near_keywords": strategy_near_keywords,
    "header_text": strategy_header_text,
}
