def score_candidate(candidate, field_cfg):
    score = 0.0

    # ---- semantic similarity (dominant) ----
    score += candidate.get("score", 0.0) * 0.6

    # ---- OCR / line confidence ----
    if candidate.get("token"):
        score += candidate["token"].get("confidence", 0.0) * 0.2
    elif candidate.get("line"):
        score += candidate["line"].get("confidence", 0.0) * 0.2

    # ---- strategy priors ----
    strategy_bonus = {
        "semantic_embedding": 0.4,
        "near_keywords": 0.2,
        "max_value": 0.3,
        "header_text": 0.15
    }

    score += strategy_bonus.get(candidate["strategy"], 0.1)

    # ---- constraint bonuses ----
    constraints = field_cfg.get("constraints", {})
    if constraints.get("must_be_unique"):
        score += 0.1

    return round(score, 3)
