import re
from typing import Optional
from .types import TokenType

# Optional libraries
try:
    import dateparser
except ImportError:
    dateparser = None

try:
    from babel.numbers import parse_decimal
except ImportError:
    parse_decimal = None


def normalize_number(text: str) -> Optional[float]:
    try:
        cleaned = re.sub(r"[^\d.]", "", text)
        return float(cleaned)
    except:
        return None


def normalize_currency(text: str, locale: str = "en_IN"):
    # Try babel first (best)
    if parse_decimal:
        try:
            cleaned = re.sub(r"[^\d.,]", "", text)
            val = parse_decimal(cleaned, locale=locale)
            return float(val), "INR"
        except:
            pass

    # Fallback heuristic
    try:
        cleaned = re.sub(r"[^\d.]", "", text)
        return float(cleaned), "UNKNOWN"
    except:
        return None, None


def normalize_date(text: str):
    if dateparser:
        dt = dateparser.parse(text)
        if dt:
            return dt.date().isoformat()

    # Fallback: normalize separators
    return re.sub(r"[-.]", "/", text.strip())


def normalize_token(text: str, token_type: TokenType):
    if token_type == TokenType.NUMBER:
        return normalize_number(text), None

    if token_type == TokenType.CURRENCY:
        return normalize_currency(text)

    if token_type == TokenType.DATE:
        return normalize_date(text), None

    return text.strip(), None
