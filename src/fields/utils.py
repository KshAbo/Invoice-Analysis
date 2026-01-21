import math

def token_center(token):
    x1, y1, x2, y2 = token["bbox"]
    return ((x1 + x2) / 2, (y1 + y2) / 2)


def euclidean_distance(t1, t2):
    cx1, cy1 = token_center(t1)
    cx2, cy2 = token_center(t2)
    return math.hypot(cx1 - cx2, cy1 - cy2)


def is_in_header(token, page_height, ratio=0.15):
    _, y1, _, y2 = token["bbox"]
    return y2 <= page_height * ratio

import re


def safe_float(val):
    """
    Convert a value to float if possible, else return None.
    Handles commas and OCR noise.
    """
    if val is None:
        return None

    if isinstance(val, (int, float)):
        return float(val)

    if isinstance(val, str):
        cleaned = val.replace(",", "").strip()
        try:
            return float(cleaned)
        except ValueError:
            return None

    return None

