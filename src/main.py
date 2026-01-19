import json
import cv2
from pathlib import Path

from src.ingestion.image_loader import load_image, list_images
from src.ocr.paddle_ocr import PaddleOCREngine
from src.ocr.visualize import draw_ocr_boxes


DATA_DIR = "data/train"
ARTIFACT_DIR = "artifacts/ocr"


def main():
    Path(ARTIFACT_DIR).mkdir(parents=True, exist_ok=True)

    engine = PaddleOCREngine()
    all_docs = []

    images = list_images(DATA_DIR)
    print(f"[INFO] Found {len(images)} images")

    for img_path in images:
        doc_id = img_path.stem
        print(f"[INFO] OCR -> {doc_id}")

        image = load_image(img_path)
        ocr_doc = engine.run(image, doc_id)

        # Save visualization
        vis = draw_ocr_boxes(image, ocr_doc)
        cv2.imwrite(
            f"{ARTIFACT_DIR}/{doc_id}_vis.png",
            cv2.cvtColor(vis, cv2.COLOR_RGB2BGR)
        )

        # Save OCR JSON per document
        with open(f"{ARTIFACT_DIR}/{doc_id}.json", "w") as f:
            json.dump(ocr_doc, f, indent=2, ensure_ascii=False)

        all_docs.append(ocr_doc)

    # Optional: combined file
    with open(f"{ARTIFACT_DIR}/all_ocr.json", "w") as f:
        json.dump(all_docs, f, indent=2, ensure_ascii=False)

    print("[DONE] OCR completed successfully")


if __name__ == "__main__":
    main()