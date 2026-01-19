import cv2
import numpy as np


def draw_ocr_boxes(image, ocr_doc):
    img = np.array(image).copy()

    for token in ocr_doc["tokens"]:
        x1, y1, x2, y2 = token["bbox"]

        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 1)

        cv2.putText(
            img,
            token["text"][:25],
            (x1, max(y1 - 5, 0)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (255, 0, 0),
            1
        )

    return img
