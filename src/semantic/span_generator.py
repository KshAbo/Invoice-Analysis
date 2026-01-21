import re
from itertools import combinations

WORD_RE = re.compile(r"\b\w+\b")
NUMERIC_RE = re.compile(r"\d+(?:[\.,]\d+)?")
ALPHANUM_RE = re.compile(r"[A-Za-z]+\s*\d+")


def generate_spans_from_line(line, max_ngram=5):
    """
    Generate generic candidate spans from a line.
    """
    text = line["text"]
    words = WORD_RE.findall(text)

    spans = []

    # ---- word n-grams ----
    for n in range(1, min(len(words), max_ngram) + 1):
        for i in range(len(words) - n + 1):
            span_text = " ".join(words[i:i+n])
            spans.append({
                "text": span_text,
                "line": line,
                "type": "TEXT_SPAN"
            })

    # ---- numeric spans ----
    for m in NUMERIC_RE.finditer(text):
        spans.append({
            "text": m.group(),
            "value": m.group(),
            "line": line,
            "type": "NUMERIC_SPAN"
        })

    # ---- alphanumeric spans (very common in models, IDs) ----
    for m in ALPHANUM_RE.finditer(text):
        spans.append({
            "text": m.group(),
            "line": line,
            "type": "ALPHANUM_SPAN"
        })

    return spans
