"""Real agent -> Streamable HTTP MCP -> DB flow, with SQLite and a scripted Gemini.
Run from backend/: python test_cart_confirmation.py"""
import asyncio, os, tempfile, threading, time
os.environ["MCP_SERVER_URL"] = "http://127.0.0.1:8765/mcp"
import sqlalchemy
_real = sqlalchemy.create_engine
path = os.path.join(tempfile.mkdtemp(), "t.db")
if os.getenv("TEST_MYSQL_URL"):  # must be an empty, disposable database
    sqlalchemy.create_engine = lambda *a, **k: _real(os.environ["TEST_MYSQL_URL"])
else:
    sqlalchemy.create_engine = lambda *a, **k: _real(f"sqlite:///{path}", connect_args={"check_same_thread": False})

import uvicorn
from google.genai import types
from app.database import Base, SessionLocal, engine
from app.models import User, Restaurant, Dish, Order, CartItem
from app.main import app
from app.services import agent
from app.services.security import create_access_token

Base.metadata.create_all(engine)
db = SessionLocal()
u = User(name="t", email="t@x.in", password_hash="x", city="Chennai", diet="nonveg",
         allergens=[], default_budget=500, address="1 Test Street")
db.add_all([u, Restaurant(id="R1", name="Test", city="Chennai", cuisine="South", is_open=True, open_hours="")])
db.commit()
db.add_all([Dish(id="D1", restaurant_id="R1", name="Chettinad Chicken", veg_type="nonveg", price=300, allergens=[]),
            Dish(id="D2", restaurant_id="R1", name="Hyderabadi Chicken Biryani", veg_type="nonveg", price=320, allergens=[])])
db.commit(); db.refresh(u)
token = create_access_token(u.id)

script = []
async def fake(**kw):
    step = script.pop(0)
    part = types.Part.from_text(text=step) if isinstance(step, str) else types.Part(function_call=types.FunctionCall(name=step[0], args=step[1]))
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[part]))])
agent._generate_content_with_failover = fake

async def turn(msg, *steps):
    script[:] = steps
    events = []
    async def emit(e, d): events.append((e, d))
    await agent.run_genie_turn(u, token, "c1", msg, emit)
    text = [d["text"] for e, d in events if e == "message"][-1]
    print(f"> {msg}\n  {text[:160]!r}")
    return text, events

def cart():
    s = SessionLocal(); r = {i.dish_id: i.quantity for i in s.query(CartItem).all()}; s.close(); return r

async def main():
    await turn("Add 9 Chettinad Chicken", ("get_menu", {"restaurant_id": "R1"}),
               ("add_to_cart", {"dish_id": "D2", "quantity": 9}), "blocked")
    assert cart() == {}, cart()
    await turn("Add 9 Chettinad Chicken", ("add_to_cart", {"dish_id": "D1", "quantity": 9}), "added")
    assert cart() == {"D1": 9}, cart()
    await turn("Preview my order", ("preview_order", {}), "preview")
    await turn("yes")
    text, _ = await turn("yes")
    s = SessionLocal(); orders = s.query(Order).all(); s.close()
    assert len(orders) == 1 and f"Order ID: {orders[0].id}" in text, text
    text, _ = await turn("yes")
    s = SessionLocal(); assert s.query(Order).count() == 1; s.close()

    await turn("Add 1 Chettinad Chicken", ("get_menu", {"restaurant_id": "R1"}), ("add_to_cart", {"dish_id": "D1", "quantity": 1}), "added")
    await turn("Preview my order", ("preview_order", {}), "preview")
    from app.models import Confirmation
    from datetime import datetime
    s = SessionLocal(); s.query(Confirmation).filter_by(status="pending").update({"expires_at": datetime(2000, 1, 1)}); s.commit(); s.close()
    text, _ = await turn("yes")
    s = SessionLocal(); assert s.query(Order).count() == 1 and "expired" in text.lower(), text; s.query(CartItem).delete(); s.commit(); s.close()

    async with agent.streamablehttp_client(agent.MCP_URL, headers={"Authorization": f"Bearer {token}"}) as (r, w, _):
        async with agent.ClientSession(r, w) as session:
            await session.initialize()
            names = {t.name for t in (await session.list_tools()).tools}
            assert len(names) == 11, names
            added = agent._tool_result_payload(await session.call_tool("add_to_cart", {"dish_id": "D1", "quantity": 1}))
            item = added["items"][0]["id"]
            await session.call_tool("update_cart_item", {"item_id": item, "quantity": 4}); assert cart() == {"D1": 4}
            await session.call_tool("remove_cart_item", {"item_id": item}); assert cart().get("D1") != 4
            await session.call_tool("add_to_cart", {"dish_id": "D2", "quantity": 1})
            await session.call_tool("clear_cart", {})
            s = SessionLocal(); active = agent.get_cart(s, s.get(User, u.id)); s.close()
            assert active["items"] == []
    print("ALL PASSED")

server = uvicorn.Server(uvicorn.Config(app, port=8765, log_level="error"))
threading.Thread(target=server.run, daemon=True).start()
while not server.started: time.sleep(0.1)
asyncio.run(main())
server.should_exit = True
