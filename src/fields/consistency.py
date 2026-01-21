from .utils import safe_float

def apply_cross_field_consistency(
    field_name,
    candidates,
    selected_fields,
    field_cfg,
    page_meta
):
    """
    Adjust candidate scores based on already-selected fields.
    """

    semantic_type = field_cfg.get("semantic_type")

    header_ratio = page_meta.get("header_zone_ratio", 0.15)
    footer_ratio = page_meta.get("footer_zone_ratio", 0.15)
    page_h = page_meta["height"]

    for c in candidates:
        penalty = 0.0
        line = c.get("line")

        if not line:
            continue

        y1, y2 = line["bbox"][1], line["bbox"][3]

        # -------- Rule 1: Line exclusivity --------
        for other_field, other in selected_fields.items():
            if other and other.get("line") is line:
                penalty += 0.4

        # -------- Rule 2: Semantic type collision --------
        for other_field, other in selected_fields.items():
            if not other:
                continue

            other_semantic = other.get("semantic_type")
            if other_semantic and other_semantic != semantic_type:
                if other.get("line") is line:
                    penalty += 0.3

        # -------- Rule 3: Header / footer alignment --------
        if field_name == "total_amount":
            if y2 < page_h * (1 - footer_ratio):
                penalty += 0.2

        if field_name in ("dealer_name", "dealer_address"):
            if y2 > page_h * header_ratio:
                penalty += 0.2

        # -------- Rule 4: Numeric dominance --------

        # -------- Rule 4: Numeric dominance --------
        if semantic_type == "AMOUNT":
            c_val = safe_float(c.get("value"))

            if c_val is not None:
                for other in selected_fields.values():
                    if not other:
                        continue

                    if other.get("semantic_type") != "AMOUNT":
                        continue

                    o_val = safe_float(other.get("value"))

                    if o_val is None:
                        continue

                    if abs(o_val - c_val) < 1e-6:
                        penalty += 0.25


    return candidates
