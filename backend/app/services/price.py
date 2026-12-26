"""Explicit per-dish price filters parsed from the user's message."""
import re

_NUM = r"(?:₹|rs\.?|inr)?\s*(\d+)(?![\d,])(?!\s*(?:minutes?|mins?|hours?|hrs?|km|stars?|people|items?|rating))"
_LEAD = r"(?:(?:the\s+)?(?:price|cost)\s+(?:of\s+)?)?"
_RULES = [  # (bound, strict, phrase before the number)
    ("max", True, r"below|less than|cheaper than|lower than"),
    ("max", False, r"under|up ?to|at most|not more than|no more than|within|max(?:imum)?(?: of)?|budget(?: of| is)?"),
    ("min", True, r"(?<!not )(?<!no )(?:above|over|more than|greater than|higher than|costlier than)"),
    ("min", False, r"at least|min(?:imum)?(?: of)?|starting (?:from|at)"),
]
_CLEAR = (r"\b(no (?:budget|price) limit|without a (?:budget|price) limit|any price|no budget|regardless of price|"
          r"(?:remove|ignore|clear|drop|forget) (?:the |my |that )?(?:previous )?(?:price|budget)(?: limit| filter| restriction)?|"
          r"show all (?:dishes|options))\b")


def parse_price_filter(message: str):
    """Return new bounds {'min'|'max': (value, strict)}, {} to clear, or None for no change."""
    text = (message or "").lower()
    text = re.sub(r"(\d),(\d{3})", r"\1\2", text)
    found = {}
    for value in re.findall(r"(?:₹|rs\.?)?\s*(\d+)\s+(?:or|and) (?:more|above)\b", text):
        found["min"] = (int(value), False)
    for value in re.findall(r"(?:₹|rs\.?)?\s*(\d+)\s+or (?:less|below|under)\b", text):
        found["max"] = (int(value), False)
    between = re.search(rf"between\s+{_NUM}\s+(?:and|to)\s+{_NUM}", text)
    if between:
        found = {"min": (int(between[1]), False), "max": (int(between[2]), False)}
    for bound, strict, phrase in _RULES:
        for m in re.finditer(rf"(?<!rated )(?<!rating )\b(?:{phrase})\s+{_LEAD}{_NUM}", text):
            if int(m[1]) >= 20:  # smaller numbers are ratings or counts
                found.setdefault(bound, (int(m[1]), strict))
    if found:
        return found
    return {} if re.search(_CLEAR, text) else None


def price_ok(price, bounds: dict) -> bool:
    if not bounds:
        return True
    try:
        price = float(price)
    except (TypeError, ValueError):
        return False
    for bound, (value, strict) in bounds.items():
        if bound == "max" and (price > value or (strict and price == value)):
            return False
        if bound == "min" and (price < value or (strict and price == value)):
            return False
    return True


def describe(bounds: dict) -> str:
    words = {("max", True): "below", ("max", False): "at most", ("min", True): "above", ("min", False): "at least"}
    return " and ".join(f"{words[(k, s)]} ₹{v}" for k, (v, s) in bounds.items())
