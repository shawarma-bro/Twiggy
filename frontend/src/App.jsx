import { useCallback, useEffect, useRef, useState } from "react";
import { ShoppingBag, MessageCircle, Store, ReceiptText, UserRound, Send, Minus, Plus, Trash2, X, Star, Clock, Check, LoaderCircle } from "lucide-react";

const API = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
const stored = (k, d = "") => { try { return localStorage.getItem(k) || d; } catch { return d; } };
const inr = n => `₹${Number(n || 0).toLocaleString("en-IN")}`;
const STAGES = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"];
const nice = s => s.replaceAll("_", " ").toLowerCase();

async function request(path, token, method = "GET", body) {
  const r = await fetch(API + path, { method, headers: { "Content-Type": "application/json", ...(token && { Authorization: `Bearer ${token}` }) }, body: body && JSON.stringify(body) });
  const data = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(typeof data.detail === "string" ? data.detail : data.detail?.[0]?.msg || "Request failed"), { status: r.status });
  return data;
}

function ProfileFields({ value, set }) {
  const bind = k => ({ className: "field", value: value[k] ?? "", onChange: e => set({ ...value, [k]: e.target.value }) });
  return <>
    <label className="text-sm">Delivery address<input {...bind("address")} /></label>
    <label className="text-sm">City<input required {...bind("city")} /></label>
    <label className="text-sm">Diet<select {...bind("diet")}>{["veg", "jain", "eggetarian", "nonveg"].map(d => <option key={d}>{d}</option>)}</select></label>
    <label className="text-sm">Allergens (comma separated)<input {...bind("allergens")} /></label>
    <label className="text-sm">Usual budget (₹)<input type="number" min="1" required {...bind("default_budget")} /></label>
  </>;
}
const payload = f => ({ ...f, default_budget: Number(f.default_budget), allergens: String(f.allergens || "").split(",").map(s => s.trim()).filter(Boolean) });

function Auth({ onToken }) {
  const [join, setJoin] = useState(false);
  const [f, set] = useState({ diet: "veg", default_budget: 500 });
  const [error, setError] = useState("");
  const bind = (k, type = "text") => ({ type, required: true, className: "field", value: f[k] || "", onChange: e => set({ ...f, [k]: e.target.value }) });
  async function submit(e) {
    e.preventDefault(); setError("");
    try { onToken((await request(`/api/auth/${join ? "register" : "login"}`, "", "POST", join ? payload(f) : { email: f.email, password: f.password })).access_token); }
    catch (err) { setError(err.message); }
  }
  return <main className="grid min-h-screen lg:grid-cols-2">
    <section className="flex flex-col justify-end bg-[var(--brinjal)] p-8 text-white lg:p-16">
      <h1 className="text-5xl font-extrabold leading-none lg:text-7xl">Say what you’re craving.</h1>
      <p className="mt-5 max-w-md text-white/80">Twiggy Genie finds dishes that fit your diet and budget, and orders only after you say yes.</p>
    </section>
    <form onSubmit={submit} className="m-auto grid w-full max-w-md gap-3 p-6">
      <h2 className="text-3xl font-extrabold">{join ? "Create your account" : "Welcome back"}</h2>
      {join && <label className="text-sm">Name<input {...bind("name")} /></label>}
      <label className="text-sm">Email<input {...bind("email", "email")} /></label>
      <label className="text-sm">Password<input {...bind("password", "password")} minLength={8} /></label>
      {join && <ProfileFields value={f} set={set} />}
      {error && <p role="alert" className="text-sm text-[var(--chilli)]">{error}</p>}
      <button className="btn">{join ? "Create account" : "Log in"}</button>
      <button type="button" className="text-sm underline" onClick={() => setJoin(!join)}>{join ? "I already have an account" : "New here? Create an account"}</button>
    </form>
  </main>;
}

export default function App() {
  const [token, setToken] = useState(() => stored("twiggy_token"));
  const [view, setView] = useState("genie");
  const [me, setMe] = useState(null);
  const [cart, setCart] = useState(null);
  const [cartOpen, setCartOpen] = useState(false);
  const [preview, setPreview] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [places, setPlaces] = useState(null);
  const [menu, setMenu] = useState(null);
  const [cuisine, setCuisine] = useState("");
  const [rating, setRating] = useState("");
  const [orders, setOrders] = useState([]);
  const conversation = useRef(crypto.randomUUID());
  const end = useRef(null);

  const logout = () => { localStorage.removeItem("twiggy_token"); setToken(""); setMe(null); setCart(null); setMessages([]); setPreview(null); setOrders([]); setPlaces(null); setMenu(null); conversation.current = crypto.randomUUID(); };
  const login = t => { localStorage.setItem("twiggy_token", t); setToken(t); };
  const api = useCallback(async (path, method, body) => {
    try { return await request(path, token, method, body); }
    catch (e) { if (e.status === 401) logout(); setNotice(e.message); return null; }
  }, [token]);

  useEffect(() => { if (!token) return; api("/api/auth/me").then(u => u && setMe({ ...u, allergens: u.allergens.join(", ") })); api("/api/cart").then(c => c && setCart(c)); }, [token, api]);
  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);
  useEffect(() => {
    if (view === "restaurants") api(`/api/restaurants?${new URLSearchParams({ ...(cuisine && { cuisine }), ...(rating && { min_rating: rating }) })}`).then(d => d && setPlaces(d.restaurants));
    if (view === "orders") refreshOrders();
  }, [view, rating, me?.id]);

  async function refreshOrders() {
    const data = await api("/api/orders");
    if (data) setOrders(data.orders);
  }
  useEffect(() => { if (view !== "orders") return; const t = setInterval(refreshOrders, 20000); return () => clearInterval(t); }, [view, me?.id]);

  async function change(path, method, body) {
    const next = await api(path, method, body);
    if (next) { setCart(next); setPreview(null); setNotice(""); }
  }

  async function send(text = input) {
    const message = text.trim();
    if (!message || busy) return;
    const confirming = /^(yes|confirm|place it|go ahead|proceed|i approve|approve)\b/i.test(message);
    if (!confirming) setPreview(null);
    setInput(""); setView("genie"); setBusy(true); setNotice("");
    setMessages(m => [...m, { user: message }, { reply: "", tools: [] }]);
    const update = fn => setMessages(m => [...m.slice(0, -1), fn(m[m.length - 1])]);
    try {
      const r = await fetch(`${API}/api/chat`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ message, conversation_id: conversation.current }) });
      if (r.status === 401) return logout();
      if (!r.ok || !r.body) throw new Error("Genie could not be reached. Try again.");
      const reader = r.body.getReader(), decoder = new TextDecoder();
      let buffer = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const blocks = buffer.split("\n\n");
        buffer = blocks.pop();
        for (const block of blocks) {
          const event = block.match(/^event: *(.+)$/m)?.[1];
          const raw = block.match(/^data: *(.+)$/m)?.[1];
          if (!event || !raw) continue;
          const data = JSON.parse(raw);
          if (event === "delta") update(x => ({ ...x, reply: x.reply + data.text }));
          if (event === "delta_reset") update(x => ({ ...x, reply: "" }));
          if (event === "tool_start") update(x => ({ ...x, tools: [...x.tools, { name: data.tool }] }));
          if (event === "tool_result") {
            const res = data.result || {};
            const failed = res.isError || res.blocked || res.success === false || res.error;
            update(x => { const tools = [...x.tools]; const i = tools.map(t => t.name).lastIndexOf(data.tool); const done = { name: data.tool, done: true, failed }; if (i < 0) tools.push(done); else tools[i] = done; return { ...x, tools }; });
            if (data.tool === "view_cart" && res.items) setCart(res);
            if (data.tool === "preview_order" && res.confirmation_id) setPreview(res);
            if (data.tool === "place_order" && res.id) setPreview(null);
          }
          if (event === "message") {
            update(x => ({ ...x, reply: data.text }));
            if (/approval (to proceed above ₹2,000 )?(has been|is) recorded/i.test(data.text)) setPreview(p => p && { ...p, approved: true });
            if (/no pending order|fresh order preview|confirmation (id|expired)/i.test(data.text)) setPreview(null);
          }
          if (event === "error") throw new Error("Genie hit a problem. Check your orders before retrying.");
        }
      }
    } catch (e) { setNotice(e.message); }
    finally { setBusy(false); }
  }

  if (!token) return <Auth onToken={login} />;

  const nav = [["genie", "Genie", MessageCircle], ["restaurants", "Restaurants", Store], ["orders", "Orders", ReceiptText], ["profile", "Profile", UserRound]];
  const needsApproval = preview?.requires_high_value_approval && !preview.approved;

  const cartPanel = <div className="card">
    <div className="flex items-center justify-between"><h2 className="text-xl font-extrabold">Your cart</h2>{cartOpen && <button aria-label="Close cart" onClick={() => setCartOpen(false)}><X size={20} /></button>}</div>
    {!cart?.items?.length ? <p className="mt-3 text-sm opacity-70">Your cart is empty. Ask Genie or pick a dish from a restaurant.</p> : <>
      <p className="text-sm opacity-70">{cart.restaurant_name}</p>
      {cart.items.map(i => <div key={i.id} className="mt-4 border-t border-[var(--line)] pt-3 text-sm">
        <div className="flex justify-between gap-3 font-semibold"><span>{i.dish_name}</span><span>{inr(i.line_total)}</span></div>
        <div className="mt-2 flex items-center gap-3">
          <button className="ghost !p-1.5" aria-label="Decrease" disabled={busy} onClick={() => i.quantity > 1 ? change(`/api/cart/items/${i.id}`, "PATCH", { quantity: i.quantity - 1 }) : change(`/api/cart/items/${i.id}`, "DELETE")}><Minus size={13} /></button>
          {i.quantity}
          <button className="ghost !p-1.5" aria-label="Increase" disabled={busy || i.quantity >= 50} onClick={() => change(`/api/cart/items/${i.id}`, "PATCH", { quantity: i.quantity + 1 })}><Plus size={13} /></button>
          <button className="ml-auto text-[var(--chilli)]" aria-label={`Remove ${i.dish_name}`} disabled={busy} onClick={() => change(`/api/cart/items/${i.id}`, "DELETE")}><Trash2 size={16} /></button>
        </div>
      </div>)}
      <div className="mt-4 flex justify-between text-lg font-semibold"><span>Subtotal</span><span>{inr(cart.subtotal)}</span></div>
      <button className="btn mt-3 w-full" disabled={busy} onClick={() => { setCartOpen(false); send("Preview my order"); }}>Review order</button>
      <button className="mt-2 w-full text-sm underline" disabled={busy} onClick={() => change("/api/cart", "DELETE")}>Clear cart</button>
    </>}
  </div>;

  return <div className="min-h-screen pb-20 md:pb-0">
    <header className="sticky top-0 z-10 flex items-center gap-6 border-b border-[var(--line)] bg-white px-4 py-3 md:px-8">
      <button onClick={() => setView("genie")} className="text-2xl font-extrabold text-[var(--brinjal)]" style={{ fontFamily: "Bricolage Grotesque" }}>twiggy<span className="text-[var(--turmeric)]">.</span></button>
      <nav className="fixed inset-x-0 bottom-0 z-10 flex justify-around border-t border-[var(--line)] bg-white p-2 md:static md:gap-2 md:border-0 md:p-0">
        {nav.map(([id, label, Icon]) => <button key={id} onClick={() => { setView(id); setMenu(null); }} className={`flex flex-col items-center gap-1 rounded-full px-3 py-1.5 text-xs md:flex-row md:text-sm ${view === id ? "bg-[var(--brinjal)] text-white" : ""}`}><Icon size={17} />{label}</button>)}
      </nav>
      <button className="ghost ml-auto flex gap-2 lg:hidden" onClick={() => setCartOpen(true)}><ShoppingBag size={17} />{cart?.item_count || 0}</button>
    </header>

    <div className="mx-auto grid max-w-7xl gap-8 p-4 md:p-8 lg:grid-cols-[1fr_340px]">
      <main className="min-w-0">
        {notice && <p role="alert" className="mb-4 rounded-xl bg-red-50 p-3 text-sm text-[var(--chilli)]">{notice}</p>}

        {view === "genie" && <section className="flex min-h-[70vh] flex-col">
          {!messages.length && <div className="rounded-3xl bg-[var(--brinjal)] p-8 text-white md:p-14">
            <h1 className="max-w-xl text-4xl font-extrabold leading-tight md:text-6xl">What are we eating{me ? ` in ${me.city}` : ""}?</h1>
            <div className="mt-8 flex flex-wrap gap-2">{["Find South Indian food under ₹300", "Spicy veg dishes for two", "Order something for me", "What is in my cart?"].map(s => <button key={s} onClick={() => send(s)} className="rounded-full bg-white/10 px-4 py-2 text-sm hover:bg-[var(--turmeric)] hover:text-[var(--ink)]">{s}</button>)}</div>
          </div>}
          <div className="flex-1 space-y-4 py-5" aria-live="polite">
            {messages.map((m, i) => m.user ? <p key={i} className="ml-auto w-fit max-w-[80%] rounded-3xl rounded-br-md bg-[var(--brinjal)] px-5 py-3 text-white">{m.user}</p> : <div key={i} className="max-w-[85%]">
              <div className="mb-2 flex flex-wrap gap-2">{m.tools.map((t, j) => <span key={j} className={`flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs ${t.failed ? "border-red-200 text-[var(--chilli)]" : "border-[var(--line)]"}`}>{!t.done ? <LoaderCircle size={12} className="animate-spin" /> : t.failed ? <X size={12} /> : <Check size={12} className="text-[var(--leaf)]" />}{nice(t.name)}</span>)}</div>
              {m.reply ? <p className="whitespace-pre-wrap leading-7">{m.reply}</p> : busy && i === messages.length - 1 && <p className="text-sm opacity-60">Genie is working…</p>}
            </div>)}
            {preview && !busy && <div className="card !border-2 !border-[var(--turmeric)]">
              <h2 className="text-xl font-extrabold">Order preview: {preview.restaurant_name}</h2>
              {preview.items.map(x => <p key={x.id} className="mt-2 flex justify-between text-sm"><span>{x.quantity} × {x.dish_name}</span><span>{inr(x.line_total)}</span></p>)}
              <p className="mt-3 flex justify-between border-t pt-3 text-lg font-semibold"><span>Total</span><span>{inr(preview.subtotal)}</span></p>
              <p className="text-sm opacity-70">About {preview.estimated_eta_minutes} minutes (estimate). Deliver to: {me?.address || "no address saved"}</p>
              {!me?.address ? <button className="btn mt-4" onClick={() => setView("profile")}>Add an address</button> : <button className="btn mt-4" onClick={() => send("yes")}>{needsApproval ? "Approve amount above ₹2,000" : "Place order"}</button>}
              <button className="ghost ml-2 mt-2" onClick={() => setPreview(null)}>Not now</button>
            </div>}
            <div ref={end} />
          </div>
          <form onSubmit={e => { e.preventDefault(); send(); }} className="sticky bottom-20 flex gap-2 rounded-full border border-[var(--line)] bg-white p-2 shadow-lg md:bottom-4">
            <input aria-label="Message Genie" className="min-w-0 flex-1 bg-transparent px-4 outline-none" placeholder="Try “paneer under ₹250”" value={input} onChange={e => setInput(e.target.value)} />
            <button className="btn !p-3" aria-label="Send" disabled={busy || !input.trim()}><Send size={17} /></button>
          </form>
        </section>}

        {view === "restaurants" && !menu && <section>
          <h1 className="text-4xl font-extrabold">Open now{me ? ` in ${me.city}` : ""}</h1>
          <form className="my-5 flex flex-wrap gap-2" onSubmit={e => { e.preventDefault(); api(`/api/restaurants?${new URLSearchParams({ ...(cuisine && { cuisine }), ...(rating && { min_rating: rating }) })}`).then(d => d && setPlaces(d.restaurants)); }}>
            <input className="field !w-56" placeholder="Cuisine" value={cuisine} onChange={e => setCuisine(e.target.value)} />
            <select className="field !w-40" value={rating} onChange={e => setRating(e.target.value)}><option value="">Any rating</option><option value="3.5">3.5 and up</option><option value="4">4 and up</option></select>
            <button className="btn">Search</button>
          </form>
          {!places ? <p>Loading restaurants…</p> : !places.length ? <p>No open restaurants match. Try another cuisine or rating.</p> : <div className="grid gap-4 sm:grid-cols-2">
            {places.map(r => <button key={r.id} onClick={() => api(`/api/restaurants/${r.id}/menu`).then(d => d && setMenu(d))} className="card text-left transition hover:border-[var(--brinjal)]">
              <h3 className="text-xl font-extrabold">{r.name}</h3><p className="text-sm opacity-70">{r.cuisine}</p>
              <p className="mt-4 flex gap-4 text-sm font-semibold"><span className="flex items-center gap-1"><Star size={15} fill="var(--turmeric)" stroke="none" />{r.rating}</span><span className="flex items-center gap-1"><Clock size={15} />{r.estimated_eta_minutes} min</span></p>
            </button>)}
          </div>}
        </section>}

        {view === "restaurants" && menu && <section>
          <button className="ghost" onClick={() => setMenu(null)}>Back to restaurants</button>
          <h1 className="mt-4 text-4xl font-extrabold">{menu.restaurant.name}</h1>
          <p className="text-sm opacity-70">{menu.excluded_count} dishes hidden by your diet and allergen settings.</p>
          <div className="mt-4 divide-y divide-[var(--line)]">{menu.items.map(d => <article key={d.id} className="flex items-center gap-4 py-4">
            <span title={d.veg_type} className={`h-3 w-3 shrink-0 rounded-full ${d.veg_type === "veg" ? "bg-[var(--leaf)]" : d.veg_type === "egg" ? "bg-[var(--turmeric)]" : "bg-[var(--chilli)]"}`} />
            <div className="min-w-0 flex-1"><h3 className="text-lg font-semibold">{d.name}</h3><p className="text-sm opacity-70">{d.veg_type}{d.jain_friendly ? ", Jain friendly" : ""}. Ready in {d.prep_minutes} min. {d.allergens.length ? `Contains ${d.allergens.join(", ")}` : "No allergens listed"}</p></div>
            <strong>{inr(d.price)}</strong>
            <button className="ghost" disabled={busy || !menu.restaurant.is_open} onClick={() => change("/api/cart/items", "POST", { dish_id: d.id, quantity: 1 })}>Add</button>
          </article>)}</div>
        </section>}

        {view === "orders" && <section>
          <h1 className="text-4xl font-extrabold">Your orders</h1>
          {!orders.length && <p>You have no orders yet.</p>}
          {orders.map(o => <article key={o.id} className="card mb-4">
            <div className="flex justify-between gap-3"><h2 className="text-xl font-extrabold">{o.restaurant_name}</h2><strong>{inr(o.total_amount)}</strong></div>
            <p className="text-sm opacity-70">Order {o.id}: {o.items.map(x => `${x.quantity} × ${x.dish_name}`).join(", ")}</p>
            {o.status === "CANCELLED" ? <p className="mt-3 font-semibold text-[var(--chilli)]">Cancelled</p> : <ol className="mt-5 grid grid-cols-5 gap-1">{STAGES.map((s, i) => <li key={s} className={`border-t-4 pt-2 text-[11px] capitalize sm:text-xs ${i <= STAGES.indexOf(o.status) ? "border-[var(--leaf)] font-semibold" : "border-[var(--line)] opacity-50"}`}>{nice(s)}</li>)}</ol>}
            {STAGES.indexOf(o.status) >= 0 && STAGES.indexOf(o.status) < 3 && <button className="ghost mt-4" onClick={async () => { await api(`/api/orders/${o.id}/cancel`, "POST"); refreshOrders(); }}>Cancel order</button>}
          </article>)}
        </section>}

        {view === "profile" && me && <form className="card grid max-w-lg gap-3" onSubmit={async e => { e.preventDefault(); const { address, city, diet, allergens, default_budget } = payload(me); const u = await api("/api/auth/me", "PUT", { address, city, diet, allergens, default_budget }); if (u) { setMe({ ...u, allergens: u.allergens.join(", ") }); setPreview(null); setPlaces(null); setNotice(""); alert("Profile saved"); } }}>
          <h1 className="text-3xl font-extrabold">Your profile</h1>
          <ProfileFields value={me} set={setMe} />
          <button className="btn">Save changes</button>
          <button type="button" className="text-sm underline" onClick={logout}>Log out</button>
        </form>}
      </main>
      <aside className={cartOpen ? "fixed inset-0 z-20 overflow-y-auto bg-black/40 p-4 lg:static lg:bg-transparent lg:p-0" : "hidden lg:block"}><div className="lg:sticky lg:top-24">{cartPanel}</div></aside>
    </div>
  </div>;
}
