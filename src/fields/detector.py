from src.semantic.semantic_scorer import score_span_against_field
from .strategies import STRATEGY_REGISTRY


class FieldDetector:
    def __init__(self, field_config, page_meta, spans, embedder, field_embeddings):
        self.field_config = field_config
        self.page_meta = page_meta
        self.spans = spans
        self.embedder = embedder
        self.field_embeddings = field_embeddings

    def detect(self, lines):
        field_candidates = {}

        for field_name, cfg in self.field_config["fields"].items():
            candidates = []

            # ---------- Strategy-based candidates ----------
            for strat_name in cfg.get("strategies", []):
                strat_fn = STRATEGY_REGISTRY.get(strat_name)
                if not strat_fn:
                    continue

                for c in strat_fn(lines, cfg, self.page_meta):
                    c["field"] = field_name
                    candidates.append(c)

            # ---------- Semantic embedding candidates ----------
            field_emb = self.field_embeddings.get(field_name)
            if field_emb is not None:
                for span in self.spans:
                    sim = score_span_against_field(
                        span,
                        cfg,
                        self.embedder,
                        field_emb
                    )

                    if sim > 0.45:  # threshold, tunable
                        candidates.append({
                            "value": span.get("value", span["text"]),
                            "line": span["line"],
                            "strategy": "semantic_embedding",
                            "score": sim,
                            "reason": "semantic similarity to field description"
                        })

            field_candidates[field_name] = candidates

        return field_candidates
