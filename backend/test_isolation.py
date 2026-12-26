"""Cross-user and guardrail checks over REST. SQLite, no Gemini. Run: python test_isolation.py"""
import os, tempfile, sqlalchemy
_real = sqlalchemy.create_engine
path = os.path.join(tempfile.mkdtemp(), "t.db")
sqlalchemy.create_engine = lambda *a, **k: _real(f"sqlite:///{path}", connect_args={"check_same_thread": False})
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from app.models import Restaurant, Dish

Base.metadata.create_all(engine)
db = SessionLocal()
db.add_all([Restaurant(id="R1", name="Open", city="Chennai", cuisine="South Indian", rating=4.2, is_open=True, open_hours=""),
            Restaurant(id="R2", name="Shut", city="Chennai", cuisine="South Indian", rating=4, is_open=False),
            Restaurant(id="R3", name="Away", city="Mumbai", cuisine="South Indian", rating=4, is_open=True, open_hours="")])
db.commit()
for i, r, veg, al in [("D1", "R1", "veg", []), ("D2", "R2", "veg", []), ("D3", "R3", "veg", []), ("D4", "R1", "nonveg", []), ("D5", "R1", "veg", ["dairy"])]:
    db.add(Dish(id=i, restaurant_id=r, name=i, veg_type=veg, price=100, allergens=al, prep_minutes=10))
db.commit()

client = TestClient(app)  # no context manager: MCP session manager not needed for REST
def user(email):
    r = client.post("/api/auth/register", json={"name": "Test", "email": email, "password": "password123",
                    "city": "Chennai", "address": "1 Street", "diet": "veg", "allergens": ["dairy"]})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
a, b = user("a@example.com"), user("b@example.com")
add = lambda h, d: client.post("/api/cart/items", headers=h, json={"dish_id": d, "quantity": 1})

item = add(a, "D1").json()["items"][0]["id"]
assert client.get("/api/cart", headers=b).json()["items"] == []
assert client.patch(f"/api/cart/items/{item}", headers=b, json={"quantity": 9}).status_code == 404
assert client.delete(f"/api/cart/items/{item}", headers=b).status_code == 404
cid = client.post("/api/orders/preview", headers=a).json()["confirmation_id"]
assert client.post("/api/orders", headers=b, json={"confirmation_id": cid}).status_code == 400
order = client.post("/api/orders", headers=a, json={"confirmation_id": cid}).json()["id"]
assert client.get(f"/api/orders/{order}", headers=b).status_code == 404
assert client.post(f"/api/orders/{order}/cancel", headers=b).status_code == 404
assert [o["id"] for o in client.get("/api/orders", headers=a).json()["orders"]] == [order]
assert client.get("/api/orders", headers=b).json()["orders"] == []
assert client.get("/api/orders").status_code in (401, 403)
again = client.post("/api/auth/login", json={"email": "a@example.com", "password": "password123"}).json()["access_token"]
assert len(client.get("/api/orders", headers={"Authorization": f"Bearer {again}"}).json()["orders"]) == 1
print("order history ownership: PASSED")
print("cross-user isolation: PASSED")
for dish, why in [("D2", "closed"), ("D3", "other city"), ("D4", "diet"), ("D5", "allergen")]:
    assert add(a, dish).status_code == 400, why
assert client.post("/api/eval/token", json={"diet": "veg", "city": "Chennai", "budget": 500}).status_code == 404
print("closed / city / diet / allergen / eval gate: PASSED")
