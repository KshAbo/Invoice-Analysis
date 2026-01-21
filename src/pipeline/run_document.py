import yaml
from src.normalization.enrich import enrich_tokens
from src.fields.detector import FieldDetector
from src.fields.resolver import FieldResolver
from src.layout.line_grouper import LineGrouper
from src.semantic.embedder import Embedder
from src.semantic.span_generator import generate_spans_from_line

def make_json_safe(obj):
    """
    Recursively remove or convert non-JSON-serializable objects.
    """
    if isinstance(obj, dict):
        safe = {}
        for k, v in obj.items():
            if k == "embedding":
                continue  # drop embeddings
            safe[k] = make_json_safe(v)
        return safe

    if isinstance(obj, list):
        return [make_json_safe(v) for v in obj]

    if hasattr(obj, "tolist"):
        return obj.tolist()

    return obj

def run_document(ocr_doc, field_config):

    # ---- normalization ----
    tokens = enrich_tokens(ocr_doc["tokens"])
    ocr_doc["tokens"] = tokens

    # ---- line grouping ----
    grouper = LineGrouper()
    lines = grouper.group(tokens)

    # ---- embed lines ----
    embedder = Embedder()
    line_texts = [l["text"] for l in lines]
    line_embeddings = embedder.embed(line_texts)

    for line, emb in zip(lines, line_embeddings):
        line["embedding"] = emb

    # ---- generate semantic spans (generic) ----
    spans = []
    for line in lines:
        spans.extend(generate_spans_from_line(line))

    # ---- embed field descriptions ----
    field_embeddings = {}
    desc_texts = []
    field_names = []

    for fname, cfg in field_config["fields"].items():
        desc = cfg.get("description", fname)
        desc_texts.append(desc)
        field_names.append(fname)

    desc_embeddings = embedder.embed(desc_texts)
    for fname, emb in zip(field_names, desc_embeddings):
        field_embeddings[fname] = emb

    # ---- page meta ----
    page_meta = {
        "width": ocr_doc["width"],
        "height": ocr_doc["height"],
        **field_config.get("globals", {})
    }

    # ---- field detection ----
    detector = FieldDetector(
        field_config=field_config,
        page_meta=page_meta,
        spans=spans,
        embedder=embedder,
        field_embeddings=field_embeddings
    )

    field_candidates = detector.detect(lines)

    # ---- field resolution ----
    resolver = FieldResolver(field_config)
    selected = resolver.resolve_all(field_candidates, lines, page_meta)

    final_fields = {}
    debug_fields = {}

    for field, best in selected.items():
        if best:
            final_fields[field] = {
                "value": best["value"],
                "confidence": best["final_score"],
                "strategy": best["strategy"],
                "reason": best["reason"]
            }
            debug_fields[field] = best
        else:
            final_fields[field] = None
            debug_fields[field] = []

    return final_fields, debug_fields
