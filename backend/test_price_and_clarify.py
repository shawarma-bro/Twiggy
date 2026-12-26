"""Offline unit tests (no database, no Gemini). Run: python test_price_and_clarify.py"""
from app.services.price import parse_price_filter as p, price_ok
from app.services.agent import _VAGUE, _normalize_text

for msg, price, ok in [
    ("under ₹250", 250, True), ("under ₹250", 251, False), ("below ₹250", 250, False),
    ("less than 250", 249, True), ("up to Rs 250", 250, True), ("above ₹270", 270, False),
    ("more than 270", 271, True), ("at least ₹270", 270, True), ("₹270 or more", 269, False),
    ("250 or less", 250, True), ("between 200 and 300", 301, False), ("not more than 200", 201, False),
]:
    assert price_ok(price, p(msg)) is ok, (msg, price, p(msg))
assert p("remove the price filter") == {} and p("any price is fine") == {}
for msg in ["delivery under 30 minutes", "rated above 4", "add 2 dosa", "yes"]:
    assert p(msg) is None, (msg, p(msg))
for msg, vague in [("Order something for me", True), ("I'm hungry", True),
                   ("Order something spicy under 200", False), ("Order 2 dosa", False)]:
    assert bool(_VAGUE.match(_normalize_text(msg))) is vague, msg
print("PRICE AND CLARIFY: ALL PASSED")
