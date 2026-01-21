from .scoring import score_candidate
from .validator import validate_candidate
from src.semantic.embedder import Embedder
from src.fields.consistency import apply_cross_field_consistency
from src.fields.scoring import score_candidate
from src.fields.consistency import apply_cross_field_consistency
from src.fields.validator import validate_candidate

from src.fields.scoring import score_candidate
from src.fields.consistency import apply_cross_field_consistency
from src.fields.validator import validate_candidate


class FieldResolver:
    def __init__(self, config):
        self.config = config

    def resolve_all(self, field_candidates, all_lines, page_meta):
        selected = {}

        for field_name, candidates in field_candidates.items():
            cfg = self.config["fields"][field_name]
            constraints = cfg.get("constraints", {})

            # 1️⃣ validate + base scoring
            valid_candidates = []
            for c in candidates:
                if validate_candidate(c, constraints, all_lines):
                    c["final_score"] = score_candidate(c, cfg)
                    valid_candidates.append(c)

            if not valid_candidates:
                selected[field_name] = None
                continue

            # 2️⃣ cross-field consistency penalties
            valid_candidates = apply_cross_field_consistency(
                field_name,
                valid_candidates,
                selected,
                cfg,
                page_meta
            )

            # 3️⃣ select best
            best = max(valid_candidates, key=lambda x: x["final_score"])
            best["semantic_type"] = cfg.get("semantic_type")

            selected[field_name] = best

        return selected