import json
import cv2
from pathlib import Path
import yaml

from src.pipeline.run_document import run_document, make_json_safe
from src.ingestion.image_loader import load_image, list_images
from src.ocr.paddle_ocr import PaddleOCREngine
from src.ocr.visualize import draw_ocr_boxes


DATA_DIR = "data/train"
ARTIFACT_DIR = "artifacts/ocr"


def main():
    Path(ARTIFACT_DIR).mkdir(parents=True, exist_ok=True)

    engine = PaddleOCREngine()
    all_ocr_docs = []
    all_final_fields = []

    # Load field config once
    with open("src/configs/tractor_invoice_fields.yml") as f:
        field_config = yaml.safe_load(f)

    images = list_images(DATA_DIR)
    print(f"[INFO] Found {len(images)} images")

    for img_path in images:
        doc_id = img_path.stem
        print(f"[INFO] OCR -> {doc_id}")

        image = load_image(img_path)
        ocr_doc = engine.run(image, doc_id)

        # Save OCR visualization
        vis = draw_ocr_boxes(image, ocr_doc)
        cv2.imwrite(
            f"{ARTIFACT_DIR}/{doc_id}_vis.png",
            cv2.cvtColor(vis, cv2.COLOR_RGB2BGR)
        )

        # Run full document pipeline
        final_fields, debug_fields = run_document(ocr_doc, field_config)

        # Save extracted fields
        with open(f"{ARTIFACT_DIR}/{doc_id}_fields.json", "w") as f:
            json.dump(final_fields, f, indent=2, ensure_ascii=False)

        # Save debug trace
        with open(f"{ARTIFACT_DIR}/{doc_id}_debug.json", "w") as f:
            json.dump(
                make_json_safe(debug_fields),
                f,
                indent=2,
                ensure_ascii=False
            )


        # Save OCR JSON
        with open(f"{ARTIFACT_DIR}/{doc_id}.json", "w") as f:
            json.dump(ocr_doc, f, indent=2, ensure_ascii=False)

        all_ocr_docs.append(ocr_doc)
        all_final_fields.append(final_fields)

    # -----------------------------
    # Dataset-level validation stats
    # -----------------------------
    totals = [
        f["total_amount"]["value"]
        for f in all_final_fields
        if f.get("total_amount") and f["total_amount"]
    ]

    if totals:
        print("[STATS] total_amount:")
        print("  min:", min(totals))
        print("  max:", max(totals))
        print("  avg:", sum(totals) / len(totals))
    else:
        print("[STATS] No total_amount values extracted")

    # Optional: combined OCR file
    with open(f"{ARTIFACT_DIR}/all_ocr.json", "w") as f:
        json.dump(all_ocr_docs, f, indent=2, ensure_ascii=False)

    print("[DONE] Pipeline completed successfully")


if __name__ == "__main__":
    main()
