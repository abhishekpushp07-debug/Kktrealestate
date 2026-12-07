/* global esc, mlabel, line, funnel, waterfall */
/* global inr, exact, pct, esc, mlabel, stackedBars, hStacked, hbars, donut, waterfall, funnel, line, grouped, legend */
/* Gallery v2 — review only. Phone-first royal reports: tabbed, segmented, carded. Data: window.DATA (read-only preview snapshot). */
const D = window.DATA;
const S = {
  start: { name: "Before → After", c1: "#2a2116", c2: "#f3d58c", c2a: "rgba(243,213,140,.5)", c2s: "#f4eedc", t: ["#f3d58c", "#2fa865", "#2a2116"] },
  fin: { name: "Financials", c1: "#17694a", c2: "#d9b45a", c2a: "rgba(217,180,90,.55)", c2s: "#f4eedc", t: ["#2fa865", "#d9b45a", "#0f5c3d"] },
  cus: { name: "Customers", c1: "#2350b8", c2: "#c9d2de", c2a: "rgba(201,210,222,.5)", c2s: "#e9eef7", t: ["#2f6fe4", "#c9d2de", "#173a8a"] },
  inv: { name: "Inventories", c1: "#0f7f86", c2: "#efe7d6", c2a: "rgba(239,231,214,.45)", c2s: "#e5f2f1", t: ["#1fb5c9", "#efe7d6", "#0b5f65"] },
  prj: { name: "Projects", c1: "#6a45b5", c2: "#e2a790", c2a: "rgba(226,167,144,.55)", c2s: "#f1ebf8", t: ["#8a63d2", "#e2a790", "#4b2d8a"] },
  enq: { name: "Inquiries", c1: "#b36a0c", c2: "#f0dcaa", c2a: "rgba(240,220,170,.55)", c2s: "#fbf1de", t: ["#e29a2a", "#f0dcaa", "#8a4f06"] },
  pdf: { name: "PDF & proof", c1: "#2a2116", c2: "#f3d58c", c2a: "rgba(243,213,140,.5)", c2s: "#f4eedc", t: ["#f3d58c", "#2fa865", "#2a2116"] },
};
const MODE = { CASH: ["P5 / Cash", "#17694a"], NEFT_RTGS: ["NEFT / RTGS", "#2f6fe4"], UPI: ["UPI", "#1fb5c9"], CHEQUE: ["Cheque", "#d9b45a"], DD: ["DD", "#8a63d2"], LOAN_DISBURSEMENT: ["Home loan", "#e0475b"] };
const ST = { Available: "#2fa865", Hold: "#e29a2a", Booked: "#2f6fe4", Sold: "#173a8a", Blocked: "#7a8396", Landowner: "#8a63d2" };
const T = (n) => Number(n || 0).toLocaleString("en-IN");
/* jewel themes: fixed, documented mapping from the snapshot (projects by code order, towers by project + tower order) */
const TH = D.THEMES, JW = Object.fromEntries(TH.jewels.map((j) => [j.name, j])), M = TH.meaning;
const PCODE = Object.fromEntries(Object.entries(D.projects).map(([c, n]) => [n, c]));
const jT = (key) => JW[TH.towers[key]] || null;
const jP = (p) => JW[TH.projects[p] || TH.projects[PCODE[p]]] || null;
const jv = (j) => (j ? `--g1:${j.g1};--g2:${j.g2};--ring:${j.ring};--t1:${j.triad[0]};--t2:${j.triad[1]};--t3:${j.triad[2]};--tint:${j.tint};--c1:${j.acc};--c2:${j.ring};--c2s:${j.tint};--c2a:${j.ring}66` : "");
const jdot = (j) => (j ? `<i class="jdot" style="background:linear-gradient(135deg,${j.g1},${j.g2})" title="${j.name}"></i>` : "");
const tdot = (key) => jdot(jT(key)) + window.esc(key);
const GLY = (l) => (/^(Received|Recd)/i.test(l) ? "✓ " : /^Due/i.test(l) ? "⚑ " : /^Not billed/i.test(l) ? "○ " : "");
const vars = (s) => `--c1:${s.c1};--c2:${s.c2};--c2a:${s.c2a};--c2s:${s.c2s};--t1:${s.t[0]};--t2:${s.t[1]};--t3:${s.t[2]};--sc:${s.c1}`;
const tid = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const short = (t) => t.replace(/^[^·]+· /, "");
const arrow = (a, b) => (a > b ? "up" : a < b ? "dn" : "eq");
const sym = { up: "▲", dn: "▼", eq: "■" };
const dl = (a, b, f, tail = "last month") => ({ dir: arrow(a, b), text: `${sym[arrow(a, b)]} ${f(a)} this month · ${f(b)} ${tail}` });

/* ---------- building blocks ---------- */
const cubes = (l) => `<div class="cubes">${l.map((k, i) => `<div class="cube ${k.cls || ""}" style="--i:${i}" data-testid="kpi-${k.id}"><div class="l">${window.esc(k.l)}</div><div class="v num">${k.v}</div>${k.s ? `<div class="s">${k.s}</div>` : ""}${k.d ? `<div class="d ${k.d.dir}">${k.d.text}</div>` : ""}</div>`).join("")}</div>`;
const panel = (t, body, sub = "", id = "") => `<div class="panel" ${id ? `data-testid="${id}"` : ""}><h3>${window.esc(t)}</h3>${sub ? `<div class="sub">${sub}</div>` : ""}${body}</div>`;
const tells = (l) => `<div class="tells" data-testid="tells"><h3>What this tells you</h3><ol>${l.map((x) => `<li>${x}</li>`).join("")}</ol></div>`;
function ring(p, col = "#fff") {
  const r = 23, c = 2 * Math.PI * r, v = Math.max(0, Math.min(100, p));
  return `<svg class="mring" viewBox="0 0 58 58"><circle cx="29" cy="29" r="${r}" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="6"/><circle cx="29" cy="29" r="${r}" fill="none" stroke="${col}" stroke-width="6" stroke-linecap="round" stroke-dasharray="${(c * v) / 100} ${c}" transform="rotate(-90 29 29)"/><text x="29" y="33" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">${Math.round(v)}%</text></svg>`;
}
function card(o, i = 0) {
  const tot = o.bar ? o.bar.reduce((a, b) => a + Math.max(b[0], 0), 0) || 1 : 1;
  return `<article class="scard" style="--i:${i};${jv(o.j)}" data-testid="card-${tid(o.title)}">
    <header class="crest"><div>${o.j ? `<div class="jtag">◆ ${o.j.name}</div>` : ""}<div class="ct">${window.esc(o.title)}</div><div class="cs">${o.sub || ""}</div></div>${o.ring != null ? ring(o.ring, "var(--ring, var(--c2))") : ""}</header>
    <div class="body"><div class="tiles">${o.tiles.map(([l, v, c]) => `<div class="tile3"><div class="l">${c === "pos" ? "✓ " : c === "neg" ? "⚑ " : ""}${window.esc(l)}</div><div class="v num ${c || ""}">${v}</div></div>`).join("")}</div>
    ${o.bar ? `<div class="sbar">${o.bar.map(([v, c, l]) => `<i style="width:${(Math.max(v, 0) * 100) / tot}%;background:${c}" title="${window.esc(l)}"></i>`).join("")}</div><div class="sbar-l">${o.bar.map(([v, c, l]) => `<span><i style="display:inline-block;width:8px;height:8px;border-radius:2px;background:${c};margin-right:4px"></i>${GLY(l)}${window.esc(l)} ${window.pct(v, tot, 0)}</span>`).join("")}</div>` : ""}
    ${o.chips ? `<div class="chips3">${o.chips.map(([l, v, st]) => `<span class="ch-${tid(l)}" ${st ? `style="${st}"` : ""}><em>${window.esc(l)}</em>${v}</span>`).join("")}</div>` : ""}
    ${o.more ? `<details class="more"><summary data-testid="card-more-${tid(o.title)}">More · ${o.more.length} measures</summary><div class="mgrid">${o.more.map(([l, v]) => `<div><small>${window.esc(l)}</small><b>${v}</b></div>`).join("")}</div></details>` : ""}</div></article>`;
}
function totband(title, items) {
  return `<div class="totband" data-testid="total-band"><div class="tt">${window.esc(title)}</div>${items.map(([l, v]) => `<div><small>${window.esc(l)}</small><b class="num">${v}</b></div>`).join("")}</div>`;
}
/* royal table: desktop table (sticky head + first column, gold rules, zebra, totals band); phone card rows (3 key figures + expand) */
function rtable(cols, rows, tot, o = {}) {
  const val = (c, r) => (c.f ? c.f(r[c.k], r) : window.esc(r[c.k] ?? ""));
  const cls = (c, r) => (c.r ? "r " : "") + (c.cls ? c.cls(r[c.k], r) : "");
  const head = `<tr>${cols.map((c) => `<th class="${c.r ? "r" : ""}">${window.esc(c.l)}</th>`).join("")}</tr>`;
  const tr = (r, t) => `<tr class="${t ? "tot" : ""}">${cols.map((c) => `<td class="${cls(c, r)}">${val(c, r)}</td>`).join("")}</tr>`;
  const keys = (o.key || cols.slice(1, 4).map((c) => c.k)).map((k) => cols.find((c) => c.k === k));
  const rest = cols.slice(1).filter((c) => !keys.includes(c) && c.k !== o.sub);
  const sub = o.sub ? cols.find((c) => c.k === o.sub) : null;
  const card = (r, t) => `<div class="rrow ${t ? "tot" : ""}"><div class="rh"><span>${val(cols[0], r)}</span>${sub ? `<small>${val(sub, r)}</small>` : ""}</div><div class="k3">${keys.map((c) => `<div><small>${window.esc(c.l)}</small><b class="${c.cls ? c.cls(r[c.k], r) : ""}">${c.pf ? c.pf(r[c.k], r) : val(c, r)}</b></div>`).join("")}</div>${rest.length && !t ? `<details class="more"><summary>More</summary><div class="mgrid">${rest.map((c) => `<div><small>${window.esc(c.l)}</small><b>${val(c, r)}</b></div>`).join("")}</div></details>` : ""}</div>`;
  return `${o.tools ? `<div class="ttools">${o.tools.map((x) => `<span>${window.esc(x)}</span>`).join("")}</div>` : ""}
  <div class="rt-desk"><div class="rtable-wrap"><table class="rt"><thead>${head}</thead><tbody>${rows.map((r) => tr(r)).join("")}${tot ? tr(tot, true) : ""}</tbody></table></div></div>
  <div class="rt-phone"><div class="rrows">${rows.map((r) => card(r)).join("")}${tot ? card(tot, true) : ""}</div></div>`;
}
const money = (k, l, x = {}) => ({ k, l, r: true, f: (v) => (v === undefined || v === "" ? "" : window.exact(v)), pf: (v) => (v === undefined || v === "" ? "" : window.inr(v, 2)), ...x });
const seg = (name, opts, on) => `<div class="seg" role="tablist" data-seg="${name}">${opts.map(([k, l]) => `<button data-k="${k}" data-on="${k === on}" data-testid="seg-${name}-${k}">${window.esc(l)}</button>`).join("")}</div>`;
const pband = (p, n) => { const j = jP(p); return `<div class="pband" style="${jv(j)}" data-testid="project-band-${tid(p)}"><div><div class="jtag">◆ ${j ? j.name : ""} · project</div><b>${window.esc(p)}</b></div><small>${n} tower${n > 1 ? "s" : ""}${n > 1 ? '<span class="swipe"> · swipe</span>' : ""}</small></div>`; };
const ptot = (p, items) => { const j = jP(p); return `<div class="ptot" style="${jv(j)}" data-testid="project-total-${tid(p)}"><div class="tt">All towers · ${window.esc(p)}</div>${items.map(([l, v]) => `<div><small>${GLY(l)}${window.esc(l)}</small><b class="num">${v}</b></div>`).join("")}</div>`; };
const carouselByProject = (groups) => groups.map(([p, cs, tot]) => `<div class="pgroup">${pband(p, cs.length)}<div class="carousel">${cs.join("")}</div>${tot ? ptot(p, tot) : ""}</div>`).join("");
const groupBy = (arr, f) => { const m = new Map(); arr.forEach((x) => { const k = f(x); m.set(k, [...(m.get(k) || []), x]); }); return [...m.entries()]; };

/* ---------- filters ---------- */
const BASEF = () => [
  ["Project", Object.values(D.projects), "all"], ["Tower", D.FIN1.towers.map((t) => short(t.tower)), "all"], ["Flat type / BHK", ["2BHK", "3BHK", "4BHK", "Villa"], "all"],
  ["Floor band", ["Ground–4", "5–9", "10–14"], "all"], ["Facing", ["N", "E", "S", "W"], "all"], ["Customer type", ["Regular", "Family"], "all"], ["Sales person", ["All sales staff"], "all"],
  ["Booking status", ["Active", "Completed", "Cancelled"], ["Active", "Completed"]], ["Date", ["Today", "This week", "This month", "Quarter", "FY 2026-27", "Custom"], ["FY 2026-27"]],
  ["Compare with", ["Previous period", "Same period last year"], ["Previous period"]], ["Money", ["P5", "Account", "Both"], ["Both"]], ["Scale", ["Exact ₹", "₹ L", "₹ Cr"], ["₹ Cr"]],
];
function filters(m) {
  const n = 12 + m.extra.length;
  const chips = [...m.chips, ...m.extra.map((e) => `${e}: all`)];
  return `<div class="fl only-phone"><button class="fbtn" data-sheet="${m.code}" data-testid="filters-button">Filters <i>${n} active</i></button><div class="fchips" data-testid="active-chips">${chips.map((c) => `<span class="fchip">${window.esc(c)}</span>`).join("")}</div></div>
  <div class="fl only-desk" data-testid="filter-row">${[["Project", "4 of 4"], ["Tower", "All"], ["Date", "FY 2026-27"], ["Compare", "Previous period"], ["Money", "Both"], ["Scale", "₹ Cr"]].map(([l, v]) => `<button class="fpill" data-sheet="${m.code}">${l} <b>${v}</b> ▾</button>`).join("")}<button class="fbtn" data-sheet="${m.code}" data-testid="more-filters">More filters <i>${n - 6 + 6} active</i></button><button class="fpill" style="background:var(--ink);color:#f3d58c">★ Saved views ▾</button></div>`;
}
function sheetHTML(m) {
  const groups = [...BASEF(), ...m.extra.map((e) => [e, m.extraOpts?.[e] || ["All"], "all"])];
  return `<div class="grab"></div><h3>Filters <small>${m.code} · ${groups.length} active</small></h3>${groups.map(([l, opts, on]) => `<div class="fg"><b>${window.esc(l)} · multi-select</b><div class="opts">${opts.map((o) => `<button class="opt" data-on="${on === "all" || on.includes(o)}">${window.esc(o)}</button>`).join("")}</div></div>`).join("")}
  <div class="fg"><b>As-of date</b><div class="opts"><button class="opt" data-on="true">${window.esc(D.as_of.split(",")[0])}</button></div></div>
  <div class="acts"><button class="btn-clear" data-close>Clear all</button><button class="btn-apply" data-close data-testid="filters-apply">Apply · show results</button></div>`;
}

/* ---------- report shell ---------- */
function shell(m) {
  const s = S[m.sec];
  return `<section class="rep" data-testid="mock-${m.code}" style="${vars(s)}">
  <div class="crown" data-testid="crown-${m.code}"><div class="rc">${m.code} · ${s.name}</div><h2>${window.esc(m.name)}</h2><div class="q">“${window.esc(m.q)}”</div>
    <div class="meta">${m.money ? `<span class="seal" data-testid="seal-${m.code}">Ties to ledger ✓</span>` : `<span class="seal na">Counts from records</span>`}<span class="asof">As of ${window.esc(D.as_of)}</span></div></div>
  ${filters(m)}
  <nav class="rtabs" data-testid="report-tabs">${m.tabs.map((t, i) => `<button class="rtab ring5" data-tab="${t.k}" data-on="${i === 0}" data-testid="tab-${m.code}-${t.k}">${window.esc(t.l)}</button>`).join("")}</nav>
  ${m.tabs.map((t, i) => `<div class="pane" data-pane="${t.k}" data-on="${i === 0}" data-testid="pane-${m.code}-${t.k}">${t.html}</div>`).join("")}
  <details class="defbox" data-testid="defs-${m.code}"><summary>Definitions · ${m.defs.length} terms</summary><div class="panel"><div class="defs">${m.defs.map(([a, b]) => `<div><b>${window.esc(a)}</b> — ${window.esc(b)}</div>`).join("")}</div>
  <div class="exports"><span>Royal PDF</span><span>Excel</span><span>Print A4 ${m.land ? "landscape" : "portrait"}</span></div></div></details>
  <div class="sub" style="font-size:12px;color:var(--ink-3)">Replaces today's: ${window.esc(m.merges)}</div></section>`;
}

/* ---------- FIN-1 ---------- */
const F1 = D.FIN1, F1T = F1.totals;
function towerCard(t, i) {
  return card({ j: t.pj ? jP(t.tower) : jT(t.tower), title: short(t.tower), sub: `${window.esc(t.project)} · ${t.n} bookings`, ring: (t.received * 100) / (t.billed || 1),
    tiles: [["Deal", window.inr(t.deal, 1)], ["Received", window.inr(t.received, 1), "pos"], ["Due", window.inr(t.due, 1), t.due ? "neg" : ""]],
    bar: [[t.received, M.received, "Received"], [t.due, M.due, "Due"], [t.notbilled, M.notbilled, "Not billed"]],
    chips: [["P5", window.inr(t.p5, 1)], ["Account", window.inr(t.account, 1)], ["Home loan", window.inr(t.loan, 1)]],
    more: [["Bills raised", window.exact(t.billed)], ["Not yet billed", window.exact(t.notbilled)], ["Advance held", window.exact(t.advance)], ["Waived", window.exact(t.waived)], ["Other charges recd", window.exact(t.other)], ["% collected", window.pct(t.received, t.billed)], ["Bookings", T(t.n)], ["Avg deal / booking", window.inr(Math.round(t.deal / t.n), 1)]] }, i);
}
function projAgg() {
  return groupBy(F1.towers, (t) => t.project).map(([p, ts]) => {
    const a = { tower: p, pj: true, project: `${ts.length} tower${ts.length > 1 ? "s" : ""}` };
    ["deal", "billed", "received", "p5", "account", "other", "waived", "due", "advance", "notbilled", "loan", "n"].forEach((k) => (a[k] = ts.reduce((x, t) => x + t[k], 0)));
    return a;
  });
}
const GROUPS = {
  tower: () => carouselByProject(groupBy(F1.towers, (t) => t.project).map(([p, ts]) => [p, ts.map(towerCard), [["Deal", window.inr(ts.reduce((a, t) => a + t.deal, 0))], ["Received", window.inr(ts.reduce((a, t) => a + t.received, 0))], ["Due", window.inr(ts.reduce((a, t) => a + t.due, 0))]]])),
  project: () => `<div class="cards">${projAgg().map((p, i) => towerCard({ ...p, tower: p.tower }, i).replace(/data-testid="card-[^"]+"/, `data-testid="card-project-${tid(p.tower)}"`)).join("")}</div>`,
  customer: () => `<div class="sub">Top 10 bookings by balance due · each card wears its tower's jewel</div><div class="cards">${F1.rows.map((r, i) => card({ j: jT(r.tower), title: r.customer, sub: `${window.esc(r.flat)} · ${window.esc(r.tower)}`, ring: (r.received * 100) / (r.billed || 1),
    tiles: [["Deal", window.inr(r.deal, 1)], ["Received", window.inr(r.received, 1), "pos"], ["Due", window.inr(r.due, 1), "neg"]], bar: [[r.received, M.received, "Received"], [r.due, M.due, "Due"], [r.notbilled, M.notbilled, "Not billed"]],
    chips: [["P5", window.inr(r.p5, 1)], ["Account", window.inr(r.account, 1)], ["Home loan", window.inr(r.loan, 1)]], more: [["Booking", window.esc(r.booking)], ["Bills raised", window.exact(r.billed)], ["Advance", window.exact(r.advance)], ["Not yet billed", window.exact(r.notbilled)]] }, i)).join("")}</div>`,
  month: () => `<div class="sub">Ledger movement per month (all projects)</div><div class="cards">${Object.entries(F1.ledger_month).reverse().map(([m, v], i) => card({ title: window.mlabel(m), sub: "bills raised vs money in", ring: (v.jama * 100) / (v.udhar || 1),
    tiles: [["Billed", window.inr(v.udhar, 1)], ["Received", window.inr(v.jama, 1), "pos"], ["Net", window.inr(v.udhar - v.jama, 1), v.udhar > v.jama ? "neg" : "pos"]], bar: [[v.jama, M.received, "Received"], [Math.max(v.udhar - v.jama, 0), "#c0392b", "Still open"]] }, i)).join("")}</div>`,
};
function FIN1() {
  const t = F1T, lm = F1.ledger_month, ms = Object.keys(lm), [m1, m2] = ms.slice(-2), big = [...F1.towers].sort((a, b) => b.due - a.due)[0];
  const trows = F1.towers.map((x) => ({ ...x, pc: window.pct(x.received, x.billed) }));
  const ttot = { tower: "Total · all projects", project: "", n: F1.bookings, ...t, pc: window.pct(t.received, t.billed) };
  return {
    sec: "fin", code: "FIN-1", name: "Money Position", q: "Where is all our money right now?", money: true,
    merges: "project-statement (money), cash-vs-account, bills-vs-collection (summary), advance-holders", chips: ["4 projects", "All towers", "Active + Completed", "Both shares", "₹ Cr"], extra: ["Share"], extraOpts: { Share: ["P5", "Account", "Other charges"] },
    tabs: [
      { k: "overview", l: "Overview", html: cubes([
        { id: "total-deal", l: "Total deal", v: window.inr(t.deal), s: `${F1.bookings} live bookings` },
        { id: "bills-raised", l: "Bills raised", v: window.inr(t.billed), s: window.pct(t.billed, t.deal, 0) + " of deal", d: dl(lm[m2].udhar, lm[m1].udhar, window.inr) },
        { id: "received", l: "Received", v: window.inr(t.received), s: window.pct(t.received, t.billed, 0) + " of bills", d: dl(lm[m2].jama, lm[m1].jama, window.inr) },
        { id: "balance-due", l: "Balance due", v: window.inr(t.due), s: "customers still owe", cls: "due" },
        { id: "not-billed", l: "Not yet billed", v: window.inr(t.notbilled), s: "stages to come" },
        { id: "advance", l: "Advance held", v: window.inr(t.advance), s: `${D.CUS1.advance_holders} bookings` },
        { id: "refunds", l: "Refunds owed", v: window.inr(F1.refunds_owed), d: { dir: "eq", text: "■ nothing pending" } },
      ]) + panel("From the total deal to what is still due", window.waterfall([
        { label: "Total deal", value: t.deal, kind: "total", color: "#0f5c3d" }, { label: "Not yet|billed", value: t.notbilled, kind: "minus", color: "#c9d2de" },
        { label: "Bills|raised", value: t.billed, kind: "sub", color: "#17694a" }, { label: "Received", value: t.received, kind: "minus", color: "#2fa865" },
        { label: "Waived", value: t.waived, kind: "minus", color: "#d9b45a" }, { label: "Net|due", value: t.due - t.advance, kind: "sub", color: "#c0392b" }]) +
        `<div class="legend"><span>Net due ${window.exact(t.due - t.advance)} = Balance due ${window.exact(t.due)} − Advance ${window.exact(t.advance)}</span></div>`, "Every step is a ledger total", "hero-FIN-1-overview") },
      { k: "bytower", l: "By project & tower", html: seg("g", [["project", "Project"], ["tower", "Tower"], ["customer", "Customer"], ["month", "Month"]], "tower") + `<div data-groups>${GROUPS.tower()}</div>` +
        totband("All projects", [["Deal", window.inr(t.deal)], ["Received", window.inr(t.received)], ["Due", window.inr(t.due)]]) },
      { k: "p5acc", l: "P5 vs Account", html: `<div class="two">${panel("Received, by share", window.donut([{ label: "P5", value: t.p5, color: "#17694a" }, { label: "Account", value: t.account, color: "#d9b45a" }, { label: "Other charges", value: t.other, color: "#8a63d2" }], window.inr(t.received), "received"), "", "hero-FIN-1-p5acc")}
        ${panel("Share per tower", window.hStacked(F1.towers.map((x) => short(x.tower)), [{ label: "P5", color: "#17694a", values: F1.towers.map((x) => x.p5) }, { label: "Account", color: "#d9b45a", values: F1.towers.map((x) => x.account) }, { label: "Other", color: "#8a63d2", values: F1.towers.map((x) => x.other) }], { L: 110 }) + window.legend([["P5", "#17694a"], ["Account", "#d9b45a"], ["Other charges", "#8a63d2"]]))}</div>` +
        cubes([{ id: "p5", l: "P5 received", v: window.inr(t.p5), s: window.pct(t.p5, t.received, 0) }, { id: "account", l: "Account received", v: window.inr(t.account), s: window.pct(t.account, t.received, 0) + ` · home loan ${window.inr(t.loan)}` }, { id: "other", l: "Other charges", v: window.inr(t.other), s: window.pct(t.other, t.received, 1) }]) },
      { k: "table", l: "Table", html: panel("Project → tower", rtable([{ k: "tower", l: "Project · Tower", f: (v, r) => (r.project === "" ? window.esc(v) : tdot(v)) }, money("deal", "Total deal"), money("received", "Received", { cls: () => "pos" }), money("due", "Balance due", { cls: () => "neg" }), { k: "n", l: "Bookings", r: true }, money("billed", "Bills raised"), money("advance", "Advance"), money("notbilled", "Not yet billed"), { k: "pc", l: "% collected", r: true }], trows, ttot, { tools: ["Group: Project → Tower", "Columns ▾", "Sort: Due ↓"] }), "Totals band = the whole company", "table-FIN-1") },
      { k: "insights", l: "Insights", html: tells([
        `We have collected <b>${window.pct(t.received, t.billed)}</b> of everything billed (${window.inr(t.received)} of ${window.inr(t.billed)}).`,
        `<b>${window.esc(big.tower)}</b> holds <b>${window.pct(big.due, t.due, 0)}</b> of all dues — ${window.inr(big.due)} across ${big.n} bookings.`,
        `${window.inr(t.notbilled)} (${window.pct(t.notbilled, t.deal, 0)} of the total deal) is not billed yet; it becomes bills as stages complete.`,
        `P5 is ${window.pct(t.p5, t.received, 0)} of money received; Account is ${window.pct(t.account, t.received, 0)}, of which home loans ${window.inr(t.loan)}.`,
        `${D.CUS1.advance_holders} bookings have paid ahead and hold ${window.inr(t.advance)} in advance.`]) },
    ],
    defs: [["Total deal", "agreement value plus every other charge agreed on the booking."], ["Bills raised", "every demand, other-charge demand and agreement increase (Udhar)."], ["Received", "cleared receipts, reversals and refunds negative (Jama), less waivers."], ["Balance due", "bills − received − waived where the customer still owes."], ["Advance", "money received beyond the bills raised so far."], ["Not yet billed", "total deal − bills raised."], ["P5 / Account", "the two shares of the deal and of receipts; P5 shown only to staff allowed."], ["Home loan", "disbursements by the customer's bank, part of the Account share."]],
  };
}

/* ---------- FIN-2 ---------- */
function FIN2() {
  const f = D.FIN2, keys = Object.keys(MODE), reg = f.register;
  const banks = Object.entries(f.banks);
  return {
    sec: "fin", code: "FIN-2", name: "Collections", q: "How much came in, when, how, and into which bank?", money: true, land: true, merges: "collections, day-book, bank-receipts, cheques",
    chips: ["Last 12 months", "All modes", "Cleared"], extra: ["Mode", "Bank", "Cheque status", "Received by"], extraOpts: { Mode: keys.map((k) => MODE[k][0]), Bank: banks.map((b) => b[0]), "Cheque status": ["Cleared", "In hand", "Bounced"] },
    tabs: [
      { k: "overview", l: "Overview", html: cubes([
        { id: "collected", l: "Collected · 12 mo", v: window.inr(f.total), s: `${T(f.count)} receipts` }, { id: "this-month", l: "This month", v: window.inr(f.this_month), d: dl(f.this_month, f.last_month, window.inr) },
        { id: "average", l: "Average receipt", v: window.inr(Math.round(f.total / f.count)) }, { id: "loan", l: "Home-loan money", v: window.inr(f.loan), s: window.pct(f.loan, f.total, 0) }]) +
        panel("Money in, month by month", window.stackedBars(f.months.map(window.mlabel), keys.map((k) => ({ label: MODE[k][0], color: MODE[k][1], values: f.by_month.map((m) => m[k] || 0) })), { top: true }) + window.legend(keys.map((k) => MODE[k])), "stacked by mode", "hero-FIN-2-overview") },
      { k: "daybook", l: "Day book", html: panel("Day book (Roznamcha) · latest 12", rtable([{ k: "customer", l: "Customer" }, money("amt", "Amount"), { k: "mode", l: "Mode" }, { k: "date", l: "Date" }, { k: "no", l: "Receipt no." }, { k: "flat", l: "Flat" }, { k: "bank", l: "Bank" }, { k: "share", l: "Share", f: (v) => (v === "Cash" ? "P5" : window.esc(v)) }], reg, { customer: `Σ these ${reg.length}`, amt: reg.reduce((a, r) => a + r.amt, 0) }, { key: ["amt", "mode", "date"], sub: "no" }), `The full day book has ${T(f.count)} receipts = ${window.exact(f.total)}`) },
      { k: "bank", l: "Bank-wise", html: `<div class="cards">${banks.map(([b, v], i) => card({ title: b.replace(/\*+/, "··"), sub: "12 months", ring: (v * 100) / f.total, tiles: [["Received", window.inr(v, 1), "pos"], ["Share", window.pct(v, f.total, 0)], ["Of total", window.inr(f.total, 1)]] }, i)).join("")}</div>` + totband("All banks and cash", [["Received", window.inr(f.total)], ["Receipts", T(f.count)], ["Avg", window.inr(Math.round(f.total / f.count))]]) },
      { k: "cheques", l: "Cheques", html: `<div class="cards">${card({ title: "Cheques in hand", sub: "received, not yet cleared", tiles: [["Amount", window.inr(f.cheques_in_hand, 1)], ["Count", T(f.cheques_in_hand_n)], ["Bounced", "0"]] })}${card({ title: "Cheques cleared", sub: "12 months", tiles: [["Cheque", window.inr(f.modes.CHEQUE || 0, 1), "pos"], ["DD", window.inr(f.modes.DD || 0, 1), "pos"], ["Share", window.pct((f.modes.CHEQUE || 0) + (f.modes.DD || 0), f.total, 0)]] }, 1)}</div>` },
      { k: "modes", l: "Modes", html: `<div class="two">${panel("By mode", window.donut(keys.filter((k) => f.modes[k]).map((k) => ({ label: MODE[k][0], value: f.modes[k], color: MODE[k][1] })), window.inr(f.total), "12 months"), "", "hero-FIN-2-modes")}${panel("Top 10 payers", window.hbars(f.top_payers, "#17694a", { L: 140 }))}</div>` },
    ],
    defs: [["Collected", "cleared receipts only."], ["Cheques in hand", "cheques and DDs received but not yet cleared."], ["Day book", "every receipt of a day in number order."], ["Home-loan money", "disbursements paid by the customer's bank."]],
  };
}

/* ---------- FIN-3 ---------- */
function FIN3() {
  const f = D.FIN3, bands = ["Not yet due", "0–30", "31–60", "61–90", "90+"], cols = ["#c9d2de", "#d9b45a", "#e29a2a", "#d35400", "#a93226"];
  const by = Object.fromEntries(f.towers.map((x) => [x.tower, x]));
  const rows = F1.towers.filter((x) => x.due > 0).map((x) => { const b = by[x.tower] || {}, s = bands.reduce((a, k) => a + (b[k] || 0), 0); return { tower: x.tower, ...Object.fromEntries(bands.map((k) => [k, b[k] || 0])), other: x.due - s, total: x.due }; });
  const tot = Object.fromEntries([...bands, "other", "total"].map((k) => [k, rows.reduce((a, r) => a + r[k], 0)]));
  const overdue = tot["0–30"] + tot["31–60"] + tot["61–90"] + tot["90+"], tr = f.trend, top = f.debtors.slice(0, 10);
  const all = [...bands.map((k, i) => [k, cols[i]]), ["other", "#8a63d2"]];
  return {
    sec: "fin", code: "FIN-3", name: "Dues & Ageing", q: "Who owes what, and for how long?", money: true, merges: "outstanding, customer-ageing, bills-vs-collection (detail)",
    chips: ["All projects", "Every age band", "Both shares"], extra: ["Age band", "Promise status"], extraOpts: { "Age band": ["0–30", "31–60", "61–90", "90+"], "Promise status": ["Promised", "Missed", "None"] },
    tabs: [
      { k: "overview", l: "Overview", html: cubes([
        { id: "total-due", l: "Total due", v: window.inr(tot.total), s: "= FIN-1 balance due", cls: "due" }, { id: "overdue", l: "Overdue", v: window.inr(overdue), d: dl(tr[5].v, tr[4].v, window.inr, "last month-end") },
        { id: "d90", l: "90+ days", v: window.inr(tot["90+"]), s: window.pct(tot["90+"], overdue, 0) + " of overdue", cls: "due" }, { id: "cust", l: "Customers overdue", v: T(f.customers_overdue), s: `avg ${f.avg_late} days late` }]) +
        panel("Ageing per tower", window.hStacked(rows.map((r) => short(r.tower)), all.map(([k, c]) => ({ label: k, color: c, values: rows.map((r) => r[k]) })), { L: 100 }) + window.legend(all.map(([k, c]) => [k === "other" ? "Other bills" : k === "Not yet due" ? k : k + " days", c])), "bars add up to FIN-1 balance due", "hero-FIN-3-overview") +
        tells([`${window.inr(tot.total)} is due; ${window.inr(overdue)} is past its due date.`, `${window.inr(tot["90+"])} is more than 90 days late.`, `${f.customers_overdue} customers are overdue, on average ${f.avg_late} days on their oldest bill.`]) },
      { k: "bands", l: "Ageing bands", html: `<div class="cards">${all.map(([k, c], i) => card({ title: k === "other" ? "Other bills" : k === "Not yet due" ? k : `${k} days`, sub: k === "other" ? "charges & agreement changes" : "by due date", ring: (tot[k] * 100) / tot.total,
        tiles: rows.slice(0, 3).map((r) => [short(r.tower), window.inr(r[k], 1), r[k] && k !== "Not yet due" ? "neg" : ""]), bar: rows.map((r) => [r[k], jT(r.tower).g2, short(r.tower)]), more: rows.slice(3).map((r) => [r.tower, window.exact(r[k])]).concat([["Band total", window.exact(tot[k])]]) }, i)).join("")}</div>` + totband("All bands", [["Total due", window.inr(tot.total)], ["Overdue", window.inr(overdue)], ["90+", window.inr(tot["90+"])]]) },
      { k: "debtors", l: "Top debtors", html: panel("Top 10 debtors", window.hbars(top.map((r) => [`${r.customer} · ${r.flat}`, r.due]), "#c0392b", { L: 190 }), "bill-wise amount due", "hero-FIN-3-debtors") },
      { k: "customers", l: "Customers", html: panel(`Customers who owe · top 10 of ${f.debtors.length}`, rtable([{ k: "customer", l: "Customer" }, money("due", "Due", { cls: () => "neg" }), money("overdue", "Overdue"), { k: "oldest", l: "Oldest (days)", r: true }, { k: "flat", l: "Flat" }, { k: "tower", l: "Tower", f: (v) => (v ? tdot(v) : "") }, { k: "last_paid", l: "Last paid" }, { k: "phone", l: "Phone" }], top, { customer: "Σ top 10", due: top.reduce((a, r) => a + r.due, 0), overdue: top.reduce((a, r) => a + r.overdue, 0) }, { sub: "flat" })) },
      { k: "trend", l: "Trend", html: panel("Overdue at each month-end", window.line(tr.map((x) => window.mlabel(x.m)), [{ label: "Overdue", color: "#c0392b", values: tr.map((x) => x.v) }]), "today's unpaid bills, by when they fell overdue", "hero-FIN-3-trend") + tells([`Overdue grew from ${window.inr(tr[0].v)} at the end of ${window.mlabel(tr[0].m)} to ${window.inr(tr[5].v)} now.`]) },
    ],
    defs: [["Overdue", "due where the bill's due date has passed."], ["Age band", "days since the bill's due date."], ["Other bills", "other charges and agreement-change lines due; no instalment date."], ["Promised", "promise dates start with CUS-3; shown as — until recorded."]],
  };
}

/* ---------- FIN-4 ---------- */
function FIN4() {
  const f = D.FIN4, ms = f.months, rates = Object.entries(f.rates), last = ms[ms.length - 1], prev = ms[ms.length - 2], series = Object.entries(f.skip_series), reg = f.register;
  return {
    sec: "fin", code: "FIN-4", name: "GST Register", q: "What GST did we bill and collect, by rate and month?", money: true, land: true, merges: "other-charges & GST",
    chips: ["Last 12 months", "Account share only", "All rates"], extra: ["Rate", "Series"], extraOpts: { Rate: rates.map((r) => r[0]), Series: series.map((s) => s[0]) },
    tabs: [
      { k: "overview", l: "Overview", html: cubes([{ id: "taxable", l: "Taxable value", v: window.inr(f.taxable), d: dl(last.taxable, prev.taxable, window.inr) }, { id: "gst", l: "GST billed", v: window.inr(f.gst), d: dl(last.gst, prev.gst, window.inr) }, { id: "cgst", l: "CGST", v: window.inr(f.cgst) }, { id: "sgst", l: "SGST", v: window.inr(f.sgst) }]) +
        panel("GST billed, month by month", window.stackedBars(ms.map((m) => window.mlabel(m.m)), [{ label: "GST", color: "#d9b45a", values: ms.map((m) => m.gst) }], { top: true, h: 240 }), `on ${window.inr(f.taxable)} taxable Account value`, "hero-FIN-4-overview") },
      { k: "invoices", l: "Invoices", html: panel(`Invoice register · latest 10 of ${T(f.invoices)}`, rtable([{ k: "customer", l: "Customer" }, money("taxable", "Taxable"), { k: "date", l: "Date" }, { k: "no", l: "Bill no." }, { k: "flat", l: "Flat" }], reg, { customer: "Σ these 10", taxable: reg.reduce((a, r) => a + r.taxable, 0) }, { key: ["taxable", "date", "no"], sub: "flat" })) },
      { k: "rates", l: "Rates", html: `<div class="two">${panel("GST by rate", window.donut(rates.map(([k, v], i) => ({ label: k, value: v, color: ["#d9b45a", "#17694a"][i % 2] })), window.inr(f.gst), "GST billed"), "", "hero-FIN-4-rates")}<div class="cards">${rates.map(([k, v], i) => card({ title: `${k} GST`, sub: "12 months", ring: (v * 100) / f.gst, tiles: [["GST", window.inr(v, 1)], ["CGST", window.inr(Math.floor(v / 2), 1)], ["SGST", window.inr(v - Math.floor(v / 2), 1)]] }, i)).join("")}</div></div>` },
      { k: "series", l: "Series check", html: panel("Number-series continuity", window.hbars(series, "#8a63d2", { fmt: (v) => T(v), L: 110 }), `${T(series.reduce((a, x) => a + x[1], 0))} skipped numbers in all, ${T(f.skips)} outside receipts — each with its recorded reason`, "hero-FIN-4-series") },
    ],
    defs: [["Taxable value", "Account share of each bill."], ["GST billed", "GST lines demanded in the month."], ["CGST / SGST", "half and half (sale within the state)."], ["Series gap", "a number taken but not used; reason stored."]],
  };
}

/* ---------- FIN-5 ---------- */
function FIN5() {
  const f = D.FIN5, ms = f.months, pp = Object.entries(f.per_project), cats = ms.map((m) => window.mlabel(m.m));
  const rows = ms.map((m, i) => ({ m: window.mlabel(m.m), due: m.due, exp: m.exp, tot: m.due + m.exp, ...Object.fromEntries(pp.map(([k, v]) => [k, v[i]])) }));
  return {
    sec: "fin", code: "FIN-5", name: "Cash-flow Forecast", q: "What money should come in over the next 12 months?", money: true, land: true, merges: "receivables-forecast",
    chips: ["Next 12 months", "Due + expected", "Both shares"], extra: ["Expected vs due"], extraOpts: { "Expected vs due": ["Already due", "Expected"] },
    tabs: [
      { k: "overview", l: "Overview", html: cubes([{ id: "n30", l: "Next 30 days", v: window.inr(f.next30), s: "bills already due" }, { id: "n90", l: "Next 90 days", v: window.inr(f.next90) }, { id: "n365", l: "Next 12 months", v: window.inr(f.next365) }, { id: "exp", l: "Expected from stages", v: window.inr(f.expected12), s: "= FIN-1 not yet billed" }]) +
        panel("Already due vs expected stage bills", window.stackedBars(cats, [{ label: "Already due", color: "#c0392b", values: ms.map((m) => m.due) }, { label: "Expected", color: "#17694a", values: ms.map((m) => m.exp) }], { top: true }) + window.legend([["Already due", "#c0392b"], ["Expected from stages", "#17694a"]]), "", "hero-FIN-5-overview") },
      { k: "month", l: "By month", html: panel("Month by month", rtable([{ k: "m", l: "Month" }, money("tot", "Total"), money("due", "Already due"), money("exp", "Expected"), ...pp.map(([k]) => money(k, D.projects[k] || k))], rows, { m: "12 months", due: f.already, exp: f.expected12, tot: f.next365, ...Object.fromEntries(pp.map(([k, v]) => [k, v.reduce((a, b) => a + b, 0)])) })) },
      { k: "project", l: "By project", html: `<div class="cards">${pp.map(([k, v], i) => { const s = v.reduce((a, b) => a + b, 0); return card({ j: jP(k), title: D.projects[k] || k, sub: "next 12 months", ring: (s * 100) / f.next365, tiles: [["12 months", window.inr(s, 1)], ["Next 90 d", window.inr(v.slice(0, 3).reduce((a, b) => a + b, 0), 1)], ["Share", window.pct(s, f.next365, 0)]] }, i); }).join("")}</div>` + panel("Per project, month by month", window.line(cats.map((c, i) => (i % 2 ? "" : c)), pp.map(([k, v]) => ({ label: k, color: jP(k).g2, values: v }))) + window.legend(pp.map(([k]) => [D.projects[k] || k, jP(k).g2])), "", "hero-FIN-5-project") },
      { k: "stages", l: "Stages", html: `<div class="note" data-testid="hero-FIN-5-stages">No construction stage has a planned date in the demo data yet. This mock-up therefore spreads each booking's remaining bills in 10 % steps every two months (the usual rhythm in the ledger). Once planned dates are entered, the forecast follows them, and this tab lists every stage still without a date.</div>` },
    ],
    defs: [["Already due", "FIN-1 balance due, counted in the first month."], ["Expected from stages", "the not-yet-billed part of each deal, placed in the month its stage should bill."]],
  };
}

/* ---------- CUS-1 ---------- */
function CUS1() {
  const c = D.CUS1, b = c.booking, L = c.lines, U = L.reduce((a, l) => a + l.udhar, 0), J = L.reduce((a, l) => a + l.jama, 0);
  const bills = L.filter((l) => l.udhar), recs = L.filter((l) => l.jama);
  const lcols = (k, l) => [{ k: "note", l: "Particulars" }, money(k, l), { k: "date", l: "Date" }, money("bal", "Balance after"), { k: "type", l: "Type" }];
  return {
    sec: "cus", code: "CUS-1", name: "Customer 360 Statement Book", q: "Everything about one customer, or all of them, one page each", money: true, merges: "customer-statement, customer-status, customer-directory",
    chips: [`${b.customer} · ${b.flat}`, "Regular first, then Family"], extra: ["Customer", "Has dues"], extraOpts: { Customer: c.directory.map((d) => d.customer), "Has dues": ["Yes", "No"] },
    tabs: [
      { k: "statement", l: "Statement", html: `<div class="cards" style="grid-template-columns:1fr">${card({ j: jT(b.tower), title: b.customer, sub: `${window.esc(b.booking)} · ${window.esc(c.phone)}`, ring: (b.received * 100) / b.billed,
        tiles: [["Billed", window.inr(b.billed, 2)], ["Received", window.inr(b.received, 2), "pos"], ["Balance", b.due ? window.inr(-b.due, 2) : "Settled ✓", b.due ? "neg" : "pos"]],
        bar: [[c.p5_paid, "#2350b8", "P5 recd"], [c.acct_paid, "#c9a24a", "Account recd"], [c.oc_paid, "#8a63d2", "Other recd"], [c.oc_due + c.p5_due + c.acct_due, M.due, "Due"]],
        chips: [["Project", window.esc(D.projects[b.tower.split(" · ")[0]] || ""), `background:linear-gradient(135deg,${jP(b.tower.split(" · ")[0]).g1},${jP(b.tower.split(" · ")[0]).g2});color:#fff`], ["Flat", `${window.esc(b.flat)} · ${window.esc(short(b.tower))}`, `background:linear-gradient(135deg,${jT(b.tower).g1},${jT(b.tower).g2});color:#fff`], ["Plan billed", c.plan_pct + " %"], ["Construction", c.constr_pct + " %"], ["Other charges due", window.inr(c.oc_due)]],
        more: [["P5 received", window.exact(c.p5_paid)], ["P5 due", window.exact(c.p5_due)], ["Account received", window.exact(c.acct_paid)], ["Account due", window.exact(c.acct_due)], ["Other charges received", window.exact(c.oc_paid)], ["Other charges due", window.exact(c.oc_due)], ["Ledger lines", T(L.length)], ["Total deal", window.exact(b.deal)]] })}</div>` +
        panel("Running balance", window.line(L.map((l, i) => (i % 6 ? "" : l.date.slice(2, 7))), [{ label: "Balance", color: "#2350b8", values: L.map((l) => Math.max(l.bal, 0)) }]), "after each ledger line", "hero-CUS-1-statement") +
        tells([`${window.esc(b.customer)} has been billed ${window.inr(b.billed)} and has paid ${window.inr(b.received)}; ${b.due ? `${window.inr(b.due)} is still due, all of it other charges` : "fully settled"}.`, `Construction ${c.constr_pct} % and plan billed ${c.plan_pct} %: billing is in step.`]) },
      { k: "bills", l: "Bills", html: panel(`Bills · ${bills.length} lines`, rtable(lcols("udhar", "Bill"), bills, { note: "All bills", udhar: U }, { key: ["udhar", "date", "type"] }), `Σ = ${window.exact(U)} = billed`) },
      { k: "receipts", l: "Receipts", html: panel(`Receipts · ${recs.length} lines`, rtable(lcols("jama", "Received"), recs, { note: "All receipts", jama: J }, { key: ["jama", "date", "type"] }), `Σ = ${window.exact(J)} = received + waived`) },
      { k: "directory", l: "Directory", html: `<div class="sub">${c.customers} customers · ${c.active} live bookings · most due first</div><div class="cards">${c.directory.map((r, i) => card({ j: jT(r.tower), title: r.customer, sub: `${window.esc(r.flat)} · ${window.esc(short(r.tower))}`, ring: (r.received * 100) / (r.billed || 1), tiles: [["Deal", window.inr(r.deal, 1)], ["Received", window.inr(r.received, 1), "pos"], ["Due", window.inr(r.due, 1), "neg"]] }, i)).join("")}</div>` },
    ],
    defs: [["Statement book", "one page per customer."], ["Udhar / Jama", "bill raised / money received or waived."], ["Family", "family members, listed after Regular customers."]],
  };
}

/* ---------- INV-1 ---------- */
function INV1() {
  const v = D.INV1, cnt = v.counts, order = ["Available", "Hold", "Booked", "Sold", "Blocked", "Landowner"];
  const board = v.board.map((tw) => `<div class="btower" style="${jv(jT(tw.tower))}"><div class="bcrest"><span class="jtag">◆ ${jT(tw.tower).name}</span><b>${window.esc(short(tw.tower))}</b><small>${window.esc(D.projects[tw.tower.split(" · ")[0]] || "")}</small></div>${tw.floors.map((f) => `<div class="bfloor"><em>${f.floor}</em>${f.flats.map((x) => `<div class="ftile" style="background:${ST[x.s]}" title="${window.esc(x.n)} · ${window.esc(x.s)}">${window.esc(x.n)}<small>${window.esc(x.t)}${x.a ? " · " + x.a : ""}</small></div>`).join("")}</div>`).join("")}</div>`).join("");
  const sold = (c) => (c.Booked || 0) + (c.Sold || 0);
  const tc = Object.entries(v.towers).map(([t, c]) => ({ t, c, n: order.reduce((a, s) => a + (c[s] || 0), 0) }));
  const types = {}; v.board.forEach((tw) => tw.floors.forEach((f) => f.flats.forEach((x) => { const k = x.t || "—"; types[k] = types[k] || {}; types[k][x.s] = (types[k][x.s] || 0) + 1; })));
  const statusCard = (title, sub, c, n, i, j) => card({ j, title, sub, ring: (sold(c) * 100) / (n || 1), tiles: [["Total", T(n)], ["Free", T(c.Available || 0), "pos"], ["Sold", T(sold(c))]], bar: order.map((s) => [c[s] || 0, ST[s], s]).filter((x) => x[0]), more: order.map((s) => [s, T(c[s] || 0)]) }, i);
  return {
    sec: "inv", code: "INV-1", name: "Flat Status Board", q: "What is sold, held and free, flat by flat?", money: false, land: true, merges: "inventory-status, stacking-plan",
    chips: ["All projects", "Every tower", "All statuses"], extra: ["Status", "Allocation"], extraOpts: { Status: order, Allocation: ["Builder", "Landowner"] },
    tabs: [
      { k: "board", l: "Board", html: cubes([{ id: "total", l: "Total flats", v: T(v.total) }, { id: "available", l: "Available", v: T(cnt.Available), s: window.pct(cnt.Available, v.total, 0) }, { id: "booked", l: "Booked", v: T(cnt.Booked), d: { dir: arrow(F1.new30, F1.prev30), text: `${sym[arrow(F1.new30, F1.prev30)]} ${F1.new30} in 30 days · ${F1.prev30} before` } }, { id: "hold", l: "Hold · Blocked", v: `${T(cnt.Hold || 0)} · ${T(cnt.Blocked || 0)}` }]) +
        panel("Every flat, tower by tower", `<div class="board" data-testid="status-board">${board}</div>` + window.legend(order.map((s) => [s, ST[s]])), "tile = flat no. · type · super built-up sq ft", "hero-INV-1-board") },
      { k: "tower", l: "By tower", html: `<div class="cards">${tc.map((x, i) => statusCard(short(x.t), D.projects[x.t.split(" · ")[0]] || x.t.split(" · ")[0], x.c, x.n, i, jT(x.t))).join("")}</div>` + totband("All towers", [["Flats", T(v.total)], ["Free", T(cnt.Available)], ["Sold", T(sold(cnt))]]) },
      { k: "type", l: "By type", html: `<div class="cards">${Object.entries(types).map(([k, c], i) => statusCard(k, "flat type", c, Object.values(c).reduce((a, b) => a + b, 0), i)).join("")}</div>` },
    ],
    defs: [["Available", "free to book."], ["Hold", "kept for a buyer briefly; expires."], ["Booked / Sold", "live / completed booking."], ["Blocked", "kept out of sale."], ["Landowner", "landowner's share."]],
  };
}

/* ---------- PRJ-2 ---------- */
function PRJ2() {
  const p = D.PRJ2, rows = p.rows, inStep = rows.filter((r) => !r.unbilled_n).length;
  const unb = rows.reduce((a, r) => a + r.unbilled_n, 0), billed = rows.reduce((a, r) => a + r.billed, 0);
  const dual = rows.map((r) => `<div style="margin:12px 0"><b style="font-size:14px">${tdot(r.tower)}</b><div style="font-size:12px;color:var(--ink-3)">stage ${r.constr} % · billed ${r.billed_pct} % avg${r.special ? ` · ${r.special} on P5-first rule (${r.special_levels.join(" / ")} %)` : ""}</div><div class="bar2"><i style="width:${r.constr}%;background:#e2a790"></i></div><div class="bar2"><i style="width:${r.billed_pct}%;background:#6a45b5"></i></div></div>`).join("");
  return {
    sec: "prj", code: "PRJ-2", name: "Construction vs Billing", q: "Have we billed every completed stage?", money: true, merges: "construction-vs-plan, stage-bills",
    chips: ["All projects", "Towers with bookings"], extra: ["Stage", "Billing rule"], extraOpts: { "Billing rule": ["Proportional", "P5-first"] },
    tabs: [
      { k: "overview", l: "Overview", html: cubes([{ id: "done", l: "Stages done", v: T(p.done), d: { dir: "up", text: `▲ ${p.done30} in the last 30 days` } }, { id: "instep", l: "Towers in step", v: `${inStep} / ${rows.length}` }, { id: "unbilled", l: "Unbilled completed", v: T(unb), s: "must be 0 ✓" }, { id: "billed", l: "Billed so far", v: window.inr(billed), s: "= FIN-1 bills raised" }]) +
        panel("Tower stage vs billed %", dual + window.legend([["Tower stage %", "#e2a790"], ["Billed % (avg)", "#6a45b5"]]), "", "hero-PRJ-2-overview") +
        tells([`All ${inStep} of ${rows.length} towers are billed up to the stage each booking has reached.`, ...rows.filter((r) => r.special).map((r) => `${window.esc(r.tower)} averages ${r.billed_pct} % because ${r.special} bookings follow the P5-first rule; each is fully billed for its rule.`)]) },
      { k: "tower", l: "Per tower", html: `<div class="cards">${rows.map((r, i) => card({ j: jT(r.tower), title: short(r.tower), sub: `${window.esc(D.projects[r.tower.split(" · ")[0]] || "")} · ${r.n} bookings`, ring: r.constr, tiles: [["Stage", r.constr + " %"], ["Billed avg", r.billed_pct + " %"], ["Unbilled", window.inr(r.unbilled, 0), "pos"]], bar: [[r.billed_pct, "#6a45b5", "Billed"], [100 - r.billed_pct, "#eee6d6", "Plan left"]], chips: [["P5-first", T(r.special)], ["Behind", T(r.unbilled_n)], ["Billed vs own stage", "100 % ✓"]], more: [["Bills raised", window.exact(r.billed)], ["Bookings", T(r.n)]] }, i)).join("")}</div>` + totband("All towers", [["Bills raised", window.inr(billed)], ["Unbilled", window.inr(0)], ["Behind", T(unb)]]) },
      { k: "unbilled", l: "Unbilled stages", html: `<div class="okbox" data-testid="hero-PRJ-2-unbilled">None — every completed stage is billed ✓</div>` + panel("Latest completed stages", `<ul class="list">${p.stages.slice(0, 8).map((s) => `<li><span>${window.esc(s.tower)} · ${window.esc(s.stage)}</span><b>${window.esc(s.on)}</b></li>`).join("")}</ul>`) },
    ],
    defs: [["Tower stage %", "highest stage reached by the tower's bookings."], ["Billed %", "share of the payment plan billed, averaged."], ["P5-first rule", "bills P5 first while the agreement is pending."], ["Unbilled completed", "a completed stage not billed. Must be 0."]],
  };
}

/* ---------- ENQ-1 ---------- */
function ENQ1() {
  const e = D.ENQ1, s = e.steps, names = ["New", "Contacted", "Visit scheduled", "Visit done", "Negotiation", "Booked"];
  const rows = Object.entries(e.by_project).map(([k, v]) => ({ p: jdot(jP(k)) + window.esc(D.projects[k] || "No project"), ...Object.fromEntries(names.map((n, i) => [n, v[i]])), conv: window.pct(v[5], v[0], 0) }));
  const tot = { p: "Total", ...Object.fromEntries(names.map((n, i) => [n, s[i].n])), conv: window.pct(s[5].n, s[0].n, 0) };
  return {
    sec: "enq", code: "ENQ-1", name: "Inquiry Funnel", q: "How many inquiries turn into bookings?", money: false, merges: "lead-funnel",
    chips: ["All projects", "All sources", "All time"], extra: ["Source", "Lead owner"], extraOpts: { Source: Object.keys(e.sources) },
    tabs: [
      { k: "funnel", l: "Funnel", html: cubes([{ id: "inq", l: "Inquiries", v: T(e.total), d: { dir: arrow(e.this_q, e.last_q), text: `${sym[arrow(e.this_q, e.last_q)]} ${e.this_q} last 90 d · ${e.last_q} before` } }, { id: "visit", l: "Visited", v: window.pct(s[3].n, e.total, 0) }, { id: "booked", l: "Booked", v: window.pct(s[5].n, e.total, 0) }, { id: "lost", l: "Lost", v: window.pct(e.lost, e.total, 0), cls: "due" }]) +
        panel("From first call to booking", window.funnel(names.map((n, i) => ({ s: n, n: s[i].n })), "#b36a0c", "#d9902a", e.lost), "each lead at the furthest step it reached", "hero-ENQ-1-funnel") +
        tells([`${window.pct(s[5].n, e.total, 0)} of ${e.total} inquiries became bookings.`, `Biggest drop: New → Contacted, ${s[0].n - s[1].n} never reached.`, `After a visit, ${window.pct(s[5].n, s[3].n, 0)} book.`]) },
      { k: "source", l: "By source", html: `<div class="cards">${Object.entries(e.sources).map(([k, n], i) => card({ title: k, sub: "lead source", ring: ((e.src_booked[k] || 0) * 100) / n, tiles: [["Inquiries", T(n)], ["Visited", T(e.src_visit[k] || 0)], ["Booked", T(e.src_booked[k] || 0), "pos"]], bar: [[e.src_booked[k] || 0, "#b36a0c", "Booked"], [(e.src_visit[k] || 0) - (e.src_booked[k] || 0), "#e29a2a", "Visited, not booked"], [n - (e.src_visit[k] || 0), "#f0dcaa", "No visit"]] }, i)).join("")}</div>` },
      { k: "project", l: "By project", html: `<div class="cards">${Object.entries(e.by_project).map(([k, v], i) => card({ j: jP(k), title: D.projects[k] || "No project yet", sub: "inquiries by project", ring: (v[5] * 100) / (v[0] || 1), tiles: [["Inquiries", T(v[0])], ["Visited", T(v[3])], ["Booked", T(v[5]), "pos"]], bar: [[v[5], "#b36a0c", "Booked"], [v[3] - v[5], "#e29a2a", "Visited, not booked"], [v[0] - v[3], "#f0dcaa", "No visit"]] }, i)).join("")}</div>` + panel("Step counts by project", rtable([{ k: "p", l: "Project" }, { k: "New", l: "Inquiries", r: true }, { k: "Booked", l: "Booked", r: true }, { k: "conv", l: "Booked %", r: true }, ...names.slice(1, 5).map((n) => ({ k: n, l: n, r: true }))], rows, tot), "", "hero-ENQ-1-project") },
    ],
    defs: [["Inquiry", "a lead from staff, the website or a broker."], ["Visited", "site visit completed."], ["Booked", "turned into a booking."], ["Lost", "closed without a booking; reason kept."]],
  };
}

/* ---------- Before → After (his screenshot: Universal Company summary) ---------- */
function START() {
  const cs = D.CS, rows = cs.rows, t = cs.total;
  const kv = (r) => [["Flats", T(r.flats)], ["Sold", T((r.sold_regular || 0) + (r.sold_family || 0))], ["Left", T(r.remaining)], ["Area sold (sq ft)", T(r.area_sqft)], ["Progress %", r.progress_pct == null ? "—" : r.progress_pct + " %"], ["Deal value", window.exact(r.total_deal_value)], ["Bills raised", window.exact(r.bills_raised)], ["Received P5", window.exact(r.cash_received)], ["Received Account", window.exact(r.account_self)], ["Received Home loan", window.exact(r.home_loan)], ["Received", window.exact(r.received)], ["Balance due", window.exact(r.total_due)], ["Advance", window.exact(r.advance_total)], ["Refunds owed", window.exact(r.refunds_owed)]];
  const before = `<div class="phone plain" data-testid="before-list"><div style="font-weight:700;font-size:16px">Company summary</div><div class="pt">R1-CS · ${window.esc(cs.scope)} · Ties to ledger ✓</div>${[...rows, { ...t, project: "Total", tower: "All towers" }].map((r) => `<div class="grp"><h4>${window.esc(r.project)} · ${window.esc(r.tower)}</h4>${kv(r).map(([l, v]) => `<div class="kv"><span>${l}</span><span>${v}</span></div>`).join("")}</div>`).join("")}</div>`;
  const csCard = (r, i) => card({ j: jT(`${PCODE[r.project]} · ${r.tower}`), title: r.tower, sub: `${window.esc(r.project)} · ${T(r.flats)} flats · ${r.progress_pct ?? "—"} % built`, ring: (r.received * 100) / (r.bills_raised || 1),
    tiles: [["Deal", window.inr(r.total_deal_value, 1)], ["Received", window.inr(r.received, 1), "pos"], ["Due", window.inr(r.total_due, 1), r.total_due ? "neg" : ""]],
    bar: [[r.received, M.received, "Received"], [r.total_due, M.due, "Due"], [Math.max(r.total_deal_value - r.bills_raised, 0), M.notbilled, "Not billed"]],
    chips: [["P5", window.inr(r.cash_received, 1)], ["Account", window.inr(r.account_self, 1)], ["Home loan", window.inr(r.home_loan, 1)]],
    more: kv(r).filter(([l]) => !["Deal value", "Received", "Balance due", "Received P5", "Received Account", "Received Home loan"].includes(l)) }, i);
  const after = carouselByProject(groupBy(rows, (r) => r.project).map(([p, rs]) => [p, rs.map(csCard), [["Deal", window.inr(rs.reduce((a, r) => a + r.total_deal_value, 0))], ["Received", window.inr(rs.reduce((a, r) => a + r.received, 0))], ["Due", window.inr(rs.reduce((a, r) => a + r.total_due, 0))]]])) + totband("Total · all towers", [["Deal", window.inr(t.total_deal_value)], ["Received", window.inr(t.received)], ["Due", window.inr(t.total_due)], ["Flats", T(t.flats)], ["Sold", T(t.sold_regular + t.sold_family)], ["Refunds owed", window.inr(t.refunds_owed)]]);
  return `<section class="rep" data-testid="before-after" style="${vars(S.fin)}">
    <div class="crown"><div class="rc">Before → After · the same numbers</div><h2>Company summary, redone the royal way</h2><div class="q">Today's Universal R1-CS on a phone, then the same figures as segment cards</div><div class="meta"><span class="seal">Ties to ledger ✓</span><span class="asof">As of ${window.esc(D.as_of)}</span></div></div>
    <div style="margin-top:14px">${seg("ba", [["before", "Before · today"], ["after", "After · royal"]], "after").replace('class="seg"', 'class="seg baseg"')}</div>
    <div class="ba"><div class="ba-col" data-col="before" hidden><span class="tag b">Before</span><h3>A label: value list</h3><div class="sub" style="color:var(--ink-3);font-size:13px">${rows.length + 1} blocks × 14 lines = ${(rows.length + 1) * 14} lines to scroll</div>${before}</div>
    <div class="ba-col" data-col="after"><span class="tag a">After</span><h3>Royal segment cards</h3><div class="sub" style="color:var(--ink-3);font-size:13px;margin-bottom:8px">Crest + collected ring · 3 carved figures · received / due / not billed bar · P5 / Account / Home-loan chips · “More” opens the other 8 measures</div>${after}</div></div></section>`;
}

/* ---------- PDF & proof ---------- */
function PDFP() {
  return `<section class="rep" data-testid="mock-PDF" style="${vars(S.pdf)}"><div class="crown"><div class="rc">Export look</div><h2>FIN-1 royal PDF</h2><div class="q">Cover and one content page, A4 portrait</div></div>
  <div class="panel" style="margin-top:14px"><div class="pdfs"><figure><img src="fin1_pdf_cover.png" alt="FIN-1 royal PDF cover" data-testid="pdf-cover-img"><figcaption>Cover: crown, code, question, filters used, as-of, seal, contents.</figcaption></figure><figure><img src="fin1_pdf_page.png" alt="FIN-1 royal PDF page" data-testid="pdf-page-img"><figcaption>Content page: carved cubes, waterfall, per tower, donut, table with totals, insights, definitions.</figcaption></figure></div></div>
  ${panel("Proof: FIN-1 ties to the ledger", rtable([{ k: "check", l: "Check" }, { k: "a", l: "FIN-1 mock-up", r: true, f: (v) => window.exact(v) }, { k: "b", l: "Ledger / API", r: true, f: (v) => window.exact(v) }, { k: "ok", l: "Result", f: (v) => (v ? '<b class="pos">Ties ✓</b>' : '<b class="neg">Differs</b>') }], D.tie, null), "read-only snapshot, same data as the mock-ups", "tieout-proof")}</section>`;
}

/* ---------- app ---------- */
const BUILD = { fin: [FIN1, FIN2, FIN3, FIN4, FIN5], cus: [CUS1], inv: [INV1], prj: [PRJ2], enq: [ENQ1] };
const CODE = (f) => f.name.replace(/(\D+)(\d)/, "$1-$2");
const SEC_OF = {}; Object.entries(BUILD).forEach(([s, fs]) => fs.forEach((f) => (SEC_OF[CODE(f)] = s)));
const cache = {};
function model(code) { const f = Object.values(BUILD).flat().find((x) => CODE(x) === code); return (cache[code] = cache[code] || f()); }
function show(h) {
  let [code, tab] = h.split("/");
  const sec = code === "start" || !code ? "start" : code === "PDF" ? "pdf" : SEC_OF[code] || (BUILD[code] ? code : "start");
  if (BUILD[code]) code = CODE(BUILD[code][0]);
  document.querySelectorAll(".stab").forEach((b) => (b.dataset.on = String(b.dataset.sec === sec)));
  const pk = document.getElementById("picker");
  pk.innerHTML = (BUILD[sec] || []).length > 1 ? BUILD[sec].map((f) => `<button class="pick" data-go="${CODE(f)}" data-on="${CODE(f) === code}" data-testid="pick-${CODE(f)}" style="--sc:${S[sec].c1}"><b>${CODE(f)}</b><span>${{ FIN1: "Money Position", FIN2: "Collections", FIN3: "Dues & Ageing", FIN4: "GST Register", FIN5: "Cash-flow" }[f.name]}</span></button>`).join("") : "";
  const main = document.getElementById("main");
  if (sec === "start") main.innerHTML = START();
  else if (sec === "pdf") main.innerHTML = PDFP();
  else { const m = model(code); main.innerHTML = shell(m); document.getElementById("sheet").innerHTML = sheetHTML(m); document.getElementById("sheet").setAttribute("style", vars(S[m.sec])); if (tab) setTab(tab); }
  window.scrollTo(0, 0);
}
function setTab(k) {
  document.querySelectorAll(".rtab").forEach((b) => (b.dataset.on = String(b.dataset.tab === k)));
  document.querySelectorAll(".pane").forEach((p) => (p.dataset.on = String(p.dataset.pane === k)));
}
document.getElementById("asof").textContent = D.as_of;
document.getElementById("ckey").innerHTML = `<div class="ck-h"><b>Colour key</b><span>Every project and tower always wears the same jewel, in every report, tab, PDF and Excel.</span></div>` +
  Object.keys(D.projects).sort().map((c) => { const j = jP(c); const ts = Object.keys(TH.towers).filter((k) => k.startsWith(c + " · "));
    return `<div class="ck-row"><span class="ck-p" style="background:linear-gradient(135deg,${j.g1},${j.g2})" data-testid="ckey-project-${tid(c)}">${window.esc(D.projects[c])} <em>◆ ${j.name}</em></span>${ts.map((k) => { const t = jT(k); return `<span class="ck-t" data-testid="ckey-tower-${tid(k)}"><i class="jdot" style="background:linear-gradient(135deg,${t.g1},${t.g2})"></i>${window.esc(short(k))} <em>${t.name}</em></span>`; }).join("")}</div>`; }).join("") +
  `<div class="ck-row ck-m"><span><i class="jdot" style="background:${M.received}"></i>✓ Received</span><span><i class="jdot" style="background:${M.due}"></i>⚑ Due</span><span><i class="jdot" style="background:${M.notbilled}"></i>○ Not billed</span><span class="ch-p5"><em>P5</em></span><span class="ch-account"><em>Account</em></span><span class="ch-home-loan"><em>Home loan</em></span><span style="color:#146c47">▲ up</span><span style="color:#c0392b">▼ down</span><span class="ck-note">Meaning colours never change with the jewel.</span></div>`;
document.getElementById("stabs").innerHTML = Object.entries(S).map(([k, s]) => `<button class="stab" data-sec="${k}" data-testid="section-${k}" style="--sc:${s.c1}">${s.name}</button>`).join("");
document.addEventListener("click", (e) => {
  const b = e.target.closest("button, [data-close]");
  if (!b) return;
  if (b.classList.contains("stab")) location.hash = b.dataset.sec === "fin" ? "FIN-1" : b.dataset.sec === "pdf" ? "PDF" : b.dataset.sec === "start" ? "start" : CODE(BUILD[b.dataset.sec][0]);
  else if (b.dataset.go) location.hash = b.dataset.go;
  else if (b.dataset.tab) { setTab(b.dataset.tab); history.replaceState(null, "", "#" + location.hash.slice(1).split("/")[0] + "/" + b.dataset.tab); }
  else if (b.dataset.sheet) document.body.classList.add("sheet-open");
  else if (b.hasAttribute("data-close")) document.body.classList.remove("sheet-open");
  else if (b.classList.contains("opt")) b.dataset.on = String(b.dataset.on !== "true");
  else if (b.closest(".seg")) {
    const sg = b.closest(".seg"); sg.querySelectorAll("button").forEach((x) => (x.dataset.on = String(x === b)));
    if (sg.dataset.seg === "g") sg.parentElement.querySelector("[data-groups]").innerHTML = GROUPS[b.dataset.k]();
    if (sg.dataset.seg === "ba") document.querySelectorAll(".ba-col").forEach((c) => (c.hidden = c.dataset.col !== b.dataset.k));
  }
});
document.getElementById("sheet-bg").addEventListener("click", () => document.body.classList.remove("sheet-open"));
window.addEventListener("hashchange", () => show(location.hash.slice(1)));
show(location.hash.slice(1));
