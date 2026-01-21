from enum import Enum

class TokenType(str, Enum):
    NUMBER = "NUMBER"
    CURRENCY = "CURRENCY"
    DATE = "DATE"
    ALPHA = "ALPHA"
    ALPHANUM = "ALPHANUM"
    SYMBOL = "SYMBOL"
    UNKNOWN = "UNKNOWN"