"use strict";
const $ = (id) => document.getElementById(id);
const ORDER = { urgent: 0, high: 1, normal: 2, low: 3 };
const PRIORITY = { urgent: "Urgent", high: "High", normal: "Normal", low: "Low" };
const LANGUAGE = { english: "English", roman_urdu: "Roman Urdu", urdu_script: "Urdu script" };
const state = { items: [], categories: {}, category: "", selected: null };
const edits = new Map(); // unsaved reply text, kept while you look at other messages

// Message text comes from strangers, so it only ever goes in as text, never as HTML.
function el(tag, props = {}, ...kids) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...kids.filter((k) => k !== null && k !== undefined && k !== false));
  return node;
}

let toastTimer;
function toast(text) {
  $("toast").textContent = text;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { $("toast").textContent = ""; }, 3000);
}

async function api(path, body) {
  const res = await fetch(path, body === undefined ? {} : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}

async function load() {
  const data = await api("/api/queue");
  state.items = data.items.sort((a, b) => ORDER[a.priority] - ORDER[b.priority] || a.id - b.id);
  state.categories = data.categories;
}

function matches(item, ignoreCategory) {
  const q = $("search").value.trim().toLowerCase();
  const hay = [item.sender, item.text, item.extracted.name, item.extracted.phone, item.extracted.order_number].join(" ").toLowerCase();
  return (!$("status").value || item.status === $("status").value)
    && (!$("priority").value || item.priority === $("priority").value)
    && (!q || hay.includes(q))
    && (ignoreCategory || !state.category || item.category === state.category);
}

function drawFilters() {
  const pool = state.items.filter((i) => matches(i, true));
  const focused = document.activeElement?.dataset?.cat;
  $("categories").replaceChildren(...[["", "All"], ...Object.entries(state.categories)].map(([key, label]) => {
    const count = key ? pool.filter((i) => i.category === key).length : pool.length;
    const b = el("button", { type: "button", onclick: () => { state.category = key; draw(); } }, label, el("span", { textContent: count }));
    b.dataset.cat = key;
    b.setAttribute("aria-pressed", String(state.category === key));
    return b;
  }));
  if (focused !== undefined) document.querySelector(`[data-cat="${focused}"]`)?.focus();
}

function gapText(item) {
  if (item.category === "needs_human") return "Read it yourself";
  return item.missing.length ? `Missing ${item.missing.length}` : "Nothing missing";
}

function drawList() {
  const shown = state.items.filter((i) => matches(i));
  if (!shown.length) {
    $("list").replaceChildren(el("p", { className: "empty", textContent: "No messages match these filters." }));
    return;
  }
  $("list").replaceChildren(...shown.map((item) => {
    const b = el("button", { type: "button", onclick: () => select(item.id) },
      el("span", { className: "who", textContent: item.extracted.name || item.sender || "Unknown sender" }),
      el("span", { className: `pri ${item.priority}`, textContent: PRIORITY[item.priority] }),
      el("span", { className: "text", textContent: item.text.replace(/\s+/g, " ") }),
      el("span", { className: "meta" },
        el("span", { textContent: item.category_label }),
        el("span", { className: "gap", textContent: item.status === "waiting" ? gapText(item) : item.status === "approved" ? "Reply approved" : "Done" })));
    b.dataset.id = item.id;
    b.setAttribute("aria-current", String(item.id === state.selected));
    return b;
  }));
}

function highlighted(item) {
  const spans = [];
  const lower = item.text.toLowerCase();
  for (const { match } of item.by_model ? [] : item.why) {
    const at = match ? lower.indexOf(match.toLowerCase()) : -1;
    if (at >= 0 && !spans.some(([s, e]) => at < e && s < at + match.length)) spans.push([at, at + match.length]);
  }
  spans.sort((a, b) => a[0] - b[0]);
  const out = [];
  let pos = 0;
  for (const [s, e] of spans) {
    out.push(item.text.slice(pos, s), el("mark", { textContent: item.text.slice(s, e) }));
    pos = e;
  }
  return [...out, item.text.slice(pos)];
}

function itemLine(row) {
  const bits = [row.quantity ? `${row.quantity} x` : "Quantity not given:", row.colour, row.name].filter(Boolean).join(" ");
  return row.size ? `${bits}, size ${row.size}` : bits;
}

function facts(item) {
  const x = item.extracted;
  const rows = [
    ["Items", x.items.length ? el("ul", {}, ...x.items.map((r) => el("li", { textContent: itemLine(r) }))) : null],
    ["Name", x.name], ["Phone", x.phone], ["Address", x.address], ["City", x.city],
    ["Order number", x.order_number], ["Amount", x.amount ? `Rs ${x.amount.toLocaleString("en")}` : null],
    ["Payment method", x.payment_method], ["Reference", x.payment_reference],
    ["Urgency", x.urgency.length ? x.urgency.join(", ") : null],
    ["Language", LANGUAGE[item.language]],
  ].filter(([, value]) => value);
  return el("dl", {}, ...rows.flatMap(([k, v]) => [el("dt", { textContent: k }), el("dd", {}, v)]));
}

function drawDetail() {
  const item = state.items.find((i) => i.id === state.selected);
  if (!item) {
    $("detail").replaceChildren(el("p", { className: "empty", textContent: "Pick a message from the queue." }));
    return;
  }
  const human = item.category === "needs_human";
  const reply = el("textarea", { id: "reply", rows: 5, value: edits.get(item.id) ?? item.reply });
  const approve = el("button", { type: "button", id: "approve", className: "main", textContent: "Approve this reply", onclick: () => act(item, "approve", { reply: reply.value }) });
  const copy = el("button", { type: "button", id: "copy", className: "plain", textContent: "Copy reply", onclick: () => copyReply(reply) });
  const sync = () => {
    const same = item.status !== "waiting" && reply.value.trim() === item.reply;
    copy.disabled = !same || item.status === "done";
    approve.disabled = !reply.value.trim() || same;
  };
  reply.oninput = () => { edits.set(item.id, reply.value); sync(); };
  sync();

  const fix = el("select", { id: "fix", onchange: (e) => act(item, "category", { category: e.target.value }) },
    ...Object.entries(state.categories).map(([k, label]) => el("option", { value: k, textContent: label, selected: k === item.category })));
  const meter = el("progress", { max: 1, value: item.confidence });
  meter.setAttribute("aria-label", "Rule match score");

  $("detail").replaceChildren(...[
    el("button", { type: "button", className: "plain back", textContent: "Back to queue", onclick: () => { document.body.classList.remove("reading"); focusRow(); } }),
    el("h2", { textContent: item.category_label }),
    el("p", { className: "lead" }, `From ${item.sender || "an unknown sender"}${item.time ? ` at ${item.time}` : ""}. `,
      el("span", { className: `pri ${item.priority}`, textContent: `${PRIORITY[item.priority]} priority. ` }), item.priority_reason),
    el("p", { className: "bubble", dir: "auto" }, ...highlighted(item)),

    el("h3", { textContent: human ? "Why a person should read this" : "Why it landed here" }),
    item.set_by_person
      ? el("p", { className: "lead", textContent: "You chose this category." })
      : item.by_model && !human
        ? el("p", { className: "lead", textContent: "The trained model chose this. It cannot point to the exact words it used." })
      : el("ul", {}, ...(human ? item.human_reasons.map((r) => `It ${r}.`) : item.why.map((w) => `It ${w.reason}.`)).map((t) => el("li", { textContent: t }))),
    item.best_guess && !item.set_by_person && el("p", { className: "hint", textContent: `The closest match was ${item.best_guess.toLowerCase()}.` }),
    item.also.length > 0 && !human && el("p", { className: "hint", textContent: `It may also be about: ${item.also.join(", ").toLowerCase()}.` }),
    !human && !item.set_by_person && el("div", { className: "conf hint" }, "Confidence", meter, `${Math.round(item.confidence * 100)} of 100, ${item.confidence_label}`),

    el("h3", { textContent: "What it says" }), facts(item),
    ...item.notes.map((n) => el("p", { className: "hint", textContent: n })),

    !human && el("h3", { textContent: "Still missing" }),
    !human && (item.missing.length
      ? el("p", { className: "lead need", textContent: item.missing.join(", ") })
      : el("p", { className: "lead ok", textContent: "Nothing the checklist asks for" })),

    el("h3", {}, el("label", { htmlFor: "reply", textContent: "Suggested reply" })),
    reply,
    el("div", { className: "row" }, approve, copy,
      item.status === "done"
        ? el("button", { type: "button", id: "reopen", className: "plain", textContent: "Put back in queue", onclick: () => act(item, "reopen", {}) })
        : el("button", { type: "button", id: "done", className: "plain", textContent: "Mark as done", onclick: () => act(item, "done", {}) })),
    el("p", { className: "hint", textContent: item.status === "approved"
      ? "Approved. Copy it and send it yourself. If you edit it, approve it again first."
      : "Read and edit this first. You can copy it once you approve it. This demo never sends anything." }),

    el("div", { className: "row fix" }, el("label", { htmlFor: "fix", textContent: "Wrong category? Move it to" }), fix),
  ].filter(Boolean));
}

function draw() { drawFilters(); drawList(); drawDetail(); }
function focusRow() { document.querySelector(`#list [data-id="${state.selected}"]`)?.focus(); }

function select(id) {
  state.selected = id;
  document.body.classList.add("reading");
  drawList(); drawDetail();
  $("detail").scrollTop = 0;
  if (matchMedia("(max-width: 760px)").matches) { scrollTo(0, 0); $("detail").focus(); } else focusRow();
}

async function act(item, action, body) {
  try {
    await api(`/api/items/${item.id}/${action}`, body);
    if (action === "approve" || action === "category") edits.delete(item.id);
    await load();
    draw();
    toast({ approve: "Reply approved. Nothing was sent.", done: "Marked as done.", reopen: "Back in the queue.", category: "Moved, with a new draft." }[action]);
  } catch (e) { toast(e.message); }
}

async function copyReply(box) {
  try { await navigator.clipboard.writeText(box.value); } catch { box.select(); document.execCommand("copy"); }
  toast("Copied. Send it yourself when you are ready.");
}

$("open-paste").onclick = () => { $("paste-error").textContent = ""; $("paste").showModal(); };
$("close-paste").onclick = () => $("paste").close();
$("paste-form").onsubmit = async (e) => {
  e.preventDefault();
  const now = new Date();
  const time = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
  try {
    const { ids } = await api("/api/messages", { text: $("paste-text").value, sender: $("paste-sender").value, time });
    $("paste-form").reset();
    $("paste").close();
    $("search").value = ""; $("priority").value = ""; $("status").value = "waiting"; state.category = "";
    await load();
    drawFilters(); select(ids[0]);
    toast(ids.length === 1 ? "Message sorted." : `${ids.length} messages sorted.`);
  } catch (err) { $("paste-error").textContent = err.message; }
};
$("reset").onclick = async () => {
  try {
    await api("/api/reset", {});
    edits.clear();
    await load();
    state.selected = state.items[0].id;
    draw(); toast("Sample messages restored.");
  } catch (e) { toast(e.message); }
};
for (const id of ["search", "priority", "status"]) $(id).oninput = () => { drawFilters(); drawList(); };

load().then(() => { state.selected = state.items[0].id; draw(); }).catch(() => toast("Could not load the queue."));
