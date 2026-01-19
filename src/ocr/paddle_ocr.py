import numpy as np
from paddleocr import PaddleOCR
from .schema import ocr_token_schema, ocr_document_schema


class PaddleOCREngine:
    def __init__(self):
        self.engines = {
            "en": PaddleOCR(lang="en", use_angle_cls=True),
            # "hi": PaddleOCR(lang="hi", use_angle_cls=True),
        }

    def run(self, image, doc_id: str):
        img = np.array(image)
        h, w = img.shape[:2]

        tokens = []

        for lang, engine in self.engines.items():
            results = engine.predict(img)

            if not results:
                continue

            for res in results:
                polys = res.get("dt_polys", [])
                texts = res.get("rec_texts", [])
                scores = res.get("rec_scores", [])

                if not polys:
                    continue

                for poly, text, conf in zip(polys, texts, scores):
                    if not text or text.strip() == "":
                        continue

                    # Use coordinates directly without scaling
                    xs = [int(p[0]) for p in poly]
                    ys = [int(p[1]) for p in poly]


                    bbox = [
                        min(xs),
                        min(ys),
                        max(xs),
                        max(ys)
                    ]

                    tokens.append(
                        ocr_token_schema(
                            text=text.strip(),
                            bbox=bbox,
                            confidence=float(conf)
                        )
                    )


        return ocr_document_schema(
            doc_id=doc_id,
            width=w,
            height=h,
            tokens=tokens
        )
