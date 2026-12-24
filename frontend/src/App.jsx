import { useEffect, useRef, useState } from "react";
import { Send, ShoppingBag, Sparkles, Utensils, Bot, User, CheckCircle2, LoaderCircle } from "lucide-react";

const API = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function readStored(key, fallback = "") {
  try { return localStorage.getItem(key) || fallback; } catch { return fallback; }
}

export default function App() {
  const [token, setToken] = useState(() => readStored("twiggy_token"));
  const [conversationId] = useState(() => crypto.randomUUID());
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([
    { role: "assistant", text: "Hi! I'm Twiggy Genie. Tell me what you'd like to eat, and I'll find options that match your preferences." }
  ]);
  const [tools, setTools] = useState([]);
  const [cart, setCart] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [loginToken, setLoginToken] = useState(token);
  const bottomRef = useRef(null);

  useEffect(() => {bottomRef.current?.scrollIntoView({ behavior: "smooth" })}, [messages, tools]);

  function saveToken(value) {
    setToken(value.trim());
    setLoginToken(value.trim());
    localStorage.setItem("twiggy_token", value.trim());
    setError("");
  }

  async function sendMessage(text = input) {
    const clean = text.trim();
    if (!clean || busy) return;
    if (!token) { setError("Add your API access token first."); return; }

    setInput("");
    setError("");
    setMessages(prev => [...prev, { role: "user", text: clean }]);
    setTools([]);
    setBusy(true);

    try {
      const response = await fetch(`${API}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify({ message: clean, conversation_id: conversationId })
      });
      if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(body.detail || `Request failed (${response.status})`);
      }
      if (!response.body) throw new Error("Streaming is not supported by this browser.");
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      let finalText = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const blocks = buffer.split("\n\n");
        buffer = blocks.pop() || "";
        for (const block of blocks) {
          const eventLine = block.split("\n").find(line => line.startsWith("event:"));
          const dataLine = block.split("\n").find(line => line.startsWith("data:"));
          if (!eventLine || !dataLine) continue;
          const event = eventLine.slice(6).trim();
          const data = JSON.parse(dataLine.slice(5).trim());
          if (event === "tool_start") {
            setTools(prev => [...prev, { name: data.tool, status: "running", args: data.arguments }]);
          } else if (event === "tool_result") {
            setTools(prev => {
              const copy = [...prev];
              const index = copy.map(x => x.name).lastIndexOf(data.tool);
              if (index >= 0) copy[index] = { ...copy[index], status: "complete", result: data.result };
              return copy;
            });
            if (data.tool === "view_cart") setCart(data.result);
            if (data.tool === "add_to_cart") {
              // Agent may follow this with view_cart; cart refresh is reflected by that result.
            }
          } else if (event === "message") {
            finalText = data.text || "";
          } else if (event === "error") {
            throw new Error(data.message || "Agent error");
          }
        }
      }
      if (finalText) setMessages(prev => [...prev, { role: "assistant", text: finalText }]);
    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }

  function ToolActivity({ item }) {
    const Icon = item.status === "running" ? LoaderCircle : CheckCircle2;
    return (
      <div className="flex items-start gap-2 rounded-xl border border-stone-200 bg-white px-3 py-2 text-xs">
        <Icon size={15} className={item.status === "running" ? "animate-spin text-amber-600 mt-0.5" : "text-green-600 mt-0.5"} />
        <div className="min-w-0">
          <div className="font-semibold text-stone-700">{item.name.replaceAll("_", " ")}</div>
          {item.result?.message && <div className="mt-1 text-stone-500">{item.result.message}</div>}
          {item.result?.confirmation_id && <div className="mt-1 break-all text-stone-400">Preview ready · confirmation required</div>}
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#f7f8f5]">
      <header className="border-b border-stone-200 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4">
          <div className="flex items-center gap-3">
            <div className="rounded-2xl bg-green-700 p-2 text-white"><Utensils size={22} /></div>
            <div><div className="text-xl font-bold tracking-tight">twiggy genie</div><div className="text-xs text-stone-500">Your AI food-ordering assistant</div></div>
          </div>
          <div className="flex items-center gap-2 rounded-full bg-green-50 px-3 py-1.5 text-xs font-medium text-green-800"><span className="h-2 w-2 rounded-full bg-green-600" /> MCP connected through API</div>
        </div>
      </header>

      <main className="mx-auto grid max-w-7xl gap-5 px-4 py-6 lg:grid-cols-[minmax(0,1fr)_340px]">
        <section className="flex min-h-[78vh] flex-col overflow-hidden rounded-3xl border border-stone-200 bg-white shadow-sm">
          <div className="flex items-center gap-3 border-b border-stone-100 px-5 py-4">
            <div className="rounded-xl bg-amber-100 p-2 text-amber-800"><Sparkles size={20} /></div>
            <div><h1 className="font-semibold">Chat with Genie</h1><p className="text-xs text-stone-500">Search · Compare · Preview · Confirm</p></div>
          </div>

          {!token && (
            <div className="border-b border-amber-100 bg-amber-50 p-4">
              <label className="mb-2 block text-sm font-semibold text-amber-950">API access token</label>
              <div className="flex gap-2">
                <input value={loginToken} onChange={e => setLoginToken(e.target.value)} placeholder="Paste token from /api/eval/token or login" className="min-w-0 flex-1 rounded-xl border border-amber-200 bg-white px-3 py-2 text-sm outline-none focus:border-green-600" />
                <button onClick={() => saveToken(loginToken)} className="rounded-xl bg-green-700 px-4 py-2 text-sm font-semibold text-white">Connect</button>
              </div>
              <p className="mt-2 text-xs text-amber-800">For local evaluation, obtain a token from POST /api/eval/token.</p>
            </div>
          )}

          <div className="flex-1 space-y-4 overflow-y-auto p-5">
            {messages.map((msg, i) => (
              <div key={i} className={`flex gap-3 ${msg.role === "user" ? "flex-row-reverse" : ""}`}>
                <div className={`mt-1 h-8 w-8 shrink-0 rounded-full flex items-center justify-center ${msg.role === "user" ? "bg-stone-200" : "bg-green-100 text-green-800"}`}>
                  {msg.role === "user" ? <User size={16} /> : <Bot size={17} />}
                </div>
                <div className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-3 text-sm leading-6 ${msg.role === "user" ? "bg-green-700 text-white" : "bg-stone-100 text-stone-800"}`}>{msg.text}</div>
              </div>
            ))}
            {tools.length > 0 && (
              <div className="ml-11 space-y-2">
                <div className="text-xs font-semibold uppercase tracking-wide text-stone-400">Live tool activity</div>
                {tools.map((item, i) => <ToolActivity item={item} key={`${item.name}-${i}`} />)}
              </div>
            )}
            {busy && <div className="ml-11 flex items-center gap-2 text-xs text-stone-400"><LoaderCircle size={14} className="animate-spin" /> Genie is working…</div>}
            <div ref={bottomRef} />
          </div>

          {error && <div className="mx-5 mb-3 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>}
          <form onSubmit={e => { e.preventDefault(); sendMessage(); }} className="border-t border-stone-100 p-4">
            <div className="flex items-center gap-2 rounded-2xl border border-stone-200 bg-stone-50 p-2 focus-within:border-green-600">
              <input value={input} onChange={e => setInput(e.target.value)} disabled={busy} placeholder="e.g. Find spicy vegetarian food under ₹300…" className="min-w-0 flex-1 bg-transparent px-2 py-2 text-sm outline-none" />
              <button disabled={busy || !input.trim()} className="rounded-xl bg-green-700 p-3 text-white transition hover:bg-green-800 disabled:opacity-40"><Send size={17} /></button>
            </div>
            <p className="mt-2 text-center text-[11px] text-stone-400">Genie always previews your order and waits for your confirmation.</p>
          </form>
        </section>

        <aside className="space-y-4">
          <section className="rounded-3xl border border-stone-200 bg-white p-5 shadow-sm">
            <div className="mb-4 flex items-center gap-2"><ShoppingBag size={19} className="text-green-700" /><h2 className="font-semibold">Your cart</h2></div>
            {!cart ? <div className="rounded-2xl bg-stone-50 p-4 text-center text-sm text-stone-500">Your cart details will appear here when Genie checks your cart.</div> : (
              <pre className="max-h-[360px] overflow-auto whitespace-pre-wrap break-words rounded-xl bg-stone-50 p-3 text-xs text-stone-700">{JSON.stringify(cart, null, 2)}</pre>
            )}
            <button onClick={() => sendMessage("Show my current cart.")} disabled={busy || !token} className="mt-3 w-full rounded-xl border border-green-700 px-3 py-2 text-sm font-semibold text-green-800 disabled:opacity-40">Refresh cart</button>
          </section>

          <section className="rounded-3xl border border-stone-200 bg-white p-5 shadow-sm">
            <h2 className="mb-2 font-semibold">How ordering works</h2>
            <ol className="space-y-3 text-sm text-stone-600">
              <li className="flex gap-2"><span className="font-bold text-green-700">01</span> Tell Genie your food preferences.</li>
              <li className="flex gap-2"><span className="font-bold text-green-700">02</span> Genie searches menus and checks constraints.</li>
              <li className="flex gap-2"><span className="font-bold text-green-700">03</span> Review the order preview and ETA.</li>
              <li className="flex gap-2"><span className="font-bold text-green-700">04</span> Reply “yes” to place the order.</li>
            </ol>
          </section>

          <section className="rounded-3xl bg-green-900 p-5 text-green-50">
            <div className="mb-2 text-sm font-semibold">Safety first</div>
            <p className="text-xs leading-5 text-green-100">Diet and allergen restrictions are enforced by the commerce service. Restaurant-provided text is treated as untrusted data.</p>
          </section>
          {token && <button onClick={() => { localStorage.removeItem("twiggy_token"); setToken(""); setLoginToken(""); setCart(null); }} className="w-full text-xs text-stone-400 underline">Disconnect token</button>}
        </aside>
      </main>
    </div>
  );
}
