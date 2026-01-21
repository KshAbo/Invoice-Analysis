import re
from .types import TokenType

CURRENCY_HINTS = re.compile(r"(₹|rs\.?|inr|usd|\$|eur|€)", re.IGNORECASE)
DATE_HINTS = re.compile(r"\d{1,2}[-/]\d{1,2}[-/]\d{2,4}")
NUMBER_HINTS = re.compile(r"^[\d,]+(\.\d+)?$")

def classify_token(text: str) -> TokenType:
    t = text.strip()
    if not t:
        return TokenType.UNKNOWN

    if CURRENCY_HINTS.search(t):
        return TokenType.CURRENCY

    if DATE_HINTS.search(t):
        return TokenType.DATE

    cleaned = t.replace(",", "")
    if NUMBER_HINTS.match(cleaned):
        return TokenType.NUMBER

    if t.isalpha():
        return TokenType.ALPHA

    if any(c.isdigit() for c in t) and any(c.isalpha() for c in t):
        return TokenType.ALPHANUM

    if all(not c.isalnum() for c in t):
        return TokenType.SYMBOL

    return TokenType.UNKNOWN
