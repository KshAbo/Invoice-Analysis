from typing import List
import math


def bbox_center(bbox):
    x1, y1, x2, y2 = bbox
    return ((x1 + x2) / 2, (y1 + y2) / 2)


def vertical_overlap(b1, b2):
    _, y1_min, _, y1_max = b1
    _, y2_min, _, y2_max = b2

    overlap = max(0, min(y1_max, y2_max) - max(y1_min, y2_min))
    height = min(y1_max - y1_min, y2_max - y2_min)

    if height <= 0:
        return 0.0

    return overlap / height


class LineGrouper:
    def __init__(self, y_overlap_threshold=0.6):
        self.y_overlap_threshold = y_overlap_threshold

    def group(self, tokens: List[dict]) -> List[dict]:
        """
        Group OCR tokens into text lines.
        """
        if not tokens:
            return []

        # Sort tokens top-to-bottom, then left-to-right
        tokens = sorted(
            tokens,
            key=lambda t: (t["bbox"][1], t["bbox"][0])
        )

        lines = []

        for token in tokens:
            placed = False

            for line in lines:
                # Check vertical overlap with any token in the line
                overlaps = [
                    vertical_overlap(token["bbox"], t["bbox"])
                    for t in line["tokens"]
                ]

                if overlaps and max(overlaps) >= self.y_overlap_threshold:
                    line["tokens"].append(token)
                    placed = True
                    break

            if not placed:
                lines.append({
                    "tokens": [token]
                })

        return self._finalize_lines(lines)

    def _finalize_lines(self, raw_lines):
        finalized = []

        for line in raw_lines:
            tokens = sorted(
                line["tokens"],
                key=lambda t: t["bbox"][0]
            )

            texts = [t["raw_text"] for t in tokens]
            xs = [t["bbox"][0] for t in tokens] + [t["bbox"][2] for t in tokens]
            ys = [t["bbox"][1] for t in tokens] + [t["bbox"][3] for t in tokens]

            bbox = [
                min(xs),
                min(ys),
                max(xs),
                max(ys)
            ]

            cx, cy = bbox_center(bbox)

            confidence = sum(t["confidence"] for t in tokens) / len(tokens)

            finalized.append({
                "text": " ".join(texts),
                "tokens": tokens,
                "bbox": bbox,
                "center": (cx, cy),
                "confidence": round(confidence, 3)
            })

        return finalized