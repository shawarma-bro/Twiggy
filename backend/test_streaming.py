"""Streaming and failover with a fake Gemini client (no network). Run: python test_streaming.py"""
import asyncio
from types import SimpleNamespace as NS
from google.genai import types
from app.services import agent

def chunk(text):
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[types.Part.from_text(text=text)]))])

class Err(Exception):
    def __init__(self, code): super().__init__(str(code)); self.code = code

async def run(plan):
    """plan: per call, a list of text chunks and/or HTTP error codes."""
    used, seen = [], []
    def client(api_key):
        async def stream(**kw):
            used.append(api_key); steps = plan.pop(0)
            async def gen():
                for s in steps:
                    if isinstance(s, int): raise Err(s)
                    yield chunk(s)
            return gen()
        return NS(aio=NS(models=NS(generate_content_stream=stream)))
    agent.genai.Client, agent.GEMINI_API_KEYS = client, ["k1", "k2", "k3"]
    async def on_text(t): seen.append(t)
    try:
        r = await agent._generate_content_with_failover(model="m", contents=[], config=None, on_text=on_text)
        out = "".join(p.text for p in r.candidates[0].content.parts)
    except Exception as e:
        out = type(e).__name__
    return used, seen, out

async def main():
    assert await run([["Hel", "lo"]]) == (["k1"], ["Hel", "lo"], "Hello")
    assert await run([[429], ["ok"]]) == (["k1", "k2"], ["ok"], "ok")
    assert await run([[503], ["ok"]]) == (["k1", "k1"], ["ok"], "ok")
    assert await run([[503], [503], ["ok"]]) == (["k1", "k1", "k2"], ["ok"], "ok")
    used, seen, out = await run([["par", 503]])
    assert (used, seen, out) == (["k1"], ["par"], "Err"), (used, seen, out)
    assert (await run([[429], [429], [429]]))[2] == "RuntimeError"
    print("STREAMING AND FAILOVER: ALL PASSED")
asyncio.run(main())
