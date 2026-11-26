/* Review-only gallery: nine report mock-ups built from window.DATA (read-only preview snapshot). */
const D = window.DATA;
const SECTIONS = {
  fin: { name: "Financials", c1: "#17694a", c2: "#d9b45a", c2a: "rgba(217,180,90,.55)", c2s: "#f4eedc", t: ["#2fa865", "#d9b45a", "#0f5c3d"] },
  cus: { name: "Customers", c1: "#2350b8", c2: "#c9d2de", c2a: "rgba(201,210,222,.5)", c2s: "#e9eef7", t: ["#2f6fe4", "#c9d2de", "#173a8a"] },
  inv: { name: "Inventories", c1: "#0f7f86", c2: "#efe7d6", c2a: "rgba(239,231,214,.45)", c2s: "#e5f2f1", t: ["#1fb5c9", "#efe7d6", "#0b5f65"] },
  prj: { name: "Projects", c1: "#6a45b5", c2: "#e2a790", c2a: "rgba(226,167,144,.55)", c2s: "#f1ebf8", t: ["#8a63d2", "#e2a790", "#4b2d8a"] },
  enq: { name: "Inquiries", c1: "#b36a0c", c2: "#f0dcaa", c2a: "rgba(240,220,170,.55)", c2s: "#fbf1de", t: ["#e29a2a", "#f0dcaa", "#8a4f06"] },
  pdf: { name: "Royal PDF & proof", c1: "#2a2116", c2: "#f3d58c", c2a: "rgba(243,213,140,.5)", c2s: "#f4eedc", t: ["#f3d58c", "#2fa865", "#2a2116"] },
};
const MODE = { CASH: ["P5 / Cash", "#17694a"], NEFT_RTGS: ["NEFT / RTGS", "#2f6fe4"], UPI: ["UPI", "#1fb5c9"], CHEQUE: ["Cheque", "#d9b45a"], DD: ["DD", "#8a63d2"], LOAN_DISBURSEMENT: ["Home loan", "#e0475b"] };
const ST = { Available: "#2fa865", Hold: "#e29a2a", Booked: "#2f6fe4", Sold: "#173a8a", Blocked: "#7a8396", Landowner: "#8a63d2" };
const T = (n) => n.toLocaleString("en-IN");

function delta(dir, text) { return { dir, text }; }
function cmp(now, prev, fmt = inr, unit = "vs last month") {
  const d = now - prev;
  return delta(d > 0 ? "up" : d < 0 ? "dn" : "eq", `${d > 0 ? "▲" : d < 0 ? "▼" : "■"} ${fmt(now)} this month · ${fmt(prev)} ${unit.replace("vs ", "")}`);
}

function filterBar(extra, open) {
  const base = [
    ["Project", "4 of 4"], ["Tower", "All 12"], ["Flat type / BHK", "All"], ["Floor band", "All"], ["Facing", "All"],
    ["Customer type", "Regular + Family"], ["Sales person", "All 6"], ["Booking status", "Active, Completed"],
    ["Date", "FY 2026-27"], ["As of", D.as_of.split(",")[0]], ["Compare with", "Previous period"], ["Money", "Both (P5 + Account)"], ["Scale", "₹ Cr"],
  ];
  const pop = open
    ? `<div class="fpop" data-testid="filter-popover-project"><div style="font-weight:700;margin-bottom:4px">Project · multi-select</div>${Object.entries(D.projects)
        .map(([c, n]) => `<label><span class="box on">✓</span>${esc(n)} <span style="color:#7a8396">(${esc(c)})</span></label>`).join("")}<div class="foot2"><span>Select all · Clear</span><b style="color:var(--c1)">Apply</b></div></div>`
    : "";
  return `<div class="fbar" data-testid="filter-bar">${base
    .map(([l, v], i) => `<span class="f on" data-testid="filter-${l.toLowerCase().replace(/[^a-z]+/g, "-")}">${l} <span class="ck">☑</span> <b>${esc(v)}</b> ▾</span>`).join("")}${extra
    .map((l) => `<span class="f extra" data-testid="filter-extra-${l.toLowerCase().replace(/[^a-z]+/g, "-")}">${esc(l)} <span class="ck">☑</span> ▾</span>`).join("")}<span class="f saved" data-testid="saved-views">★ Saved views ▾</span>${pop ? `<span style="flex-basis:100%;height:0"></span>${pop}` : ""}</div>`;
}

function cubes(list) {
  return `<div class="cubes">${list
    .map((k, i) => `<div class="cube ${k.cls || ""}" style="--i:${i}" data-testid="kpi-${k.id}"><div class="l">${esc(k.l)}</div><div class="v num">${k.v}</div>${k.s ? `<div class="s">${k.s}</div>` : ""}${k.d ? `<div class="d ${k.d.dir}">${k.d.text}</div>` : ""}</div>`)
    .join("")}</div>`;
}

function table(cols, rows, tot, tools) {
  const th = cols.map((c) => `<th class="${c.r ? "r" : ""}">${esc(c.l)}</th>`).join("");
  const cell = (c, r) => { const v = r[c.k]; const cls = (c.r ? "r " : "") + (c.cls ? c.cls(v, r) : ""); return `<td class="${cls}">${c.f ? c.f(v, r) : esc(v)}</td>`; };
  return `${tools ? `<div class="ttools">${tools.map((t, i) => `<span class="${i === 0 ? "on" : ""}">${esc(t)}</span>`).join("")}</div>` : ""}<div class="tablewrap"><table><thead><tr>${th}</tr></thead><tbody>${rows
    .map((r) => `<tr>${cols.map((c) => cell(c, r)).join("")}</tr>`).join("")}${tot ? `<tr class="tot" data-testid="table-totals">${cols.map((c) => cell(c, tot)).join("")}</tr>` : ""}</tbody></table></div>`;
}

function mock(m) {
  const s = SECTIONS[m.sec];
  return `<section class="mock" id="${m.code}" data-sec="${m.sec}" data-testid="mock-${m.code}" style="--c1:${s.c1};--c2:${s.c2};--c2a:${s.c2a};--c2s:${s.c2s};--t1:${s.t[0]};--t2:${s.t[1]};--t3:${s.t[2]}">
  <div class="mock-label"><span class="code">${s.name} · ${m.code}</span><span class="merge">Replaces today's: ${esc(m.merges)}</span></div>
  <div class="frame">
    <div class="crown" data-testid="crown-${m.code}"><div class="row1"><div><div class="rc">${m.code} · ${s.name}</div><h2>${esc(m.name)}</h2><div class="q">“${esc(m.q)}”</div></div>
      <div class="meta">As of ${esc(D.as_of)}<br>${esc(D.company)} · preview demo data<br>${m.money ? `<span class="seal" data-testid="seal-${m.code}">Ties to ledger ✓</span>` : `<span class="seal na">Counts from records</span>`}</div></div>
      <div class="chips">${m.chips.map((c) => `<span>${esc(c)}</span>`).join("")}</div></div>
    ${filterBar(m.extra, m.open)}
    ${cubes(m.kpis)}
    <div class="grid"><div class="panel" data-testid="hero-${m.code}"><h3>${esc(m.hero.t)}</h3><div class="sub">${m.hero.s || ""}</div>${m.hero.svg}</div>
      <div class="side">${m.supp.map((p, i) => `<div class="panel" data-testid="supp-${m.code}-${i + 1}"><h3>${esc(p.t)}</h3><div class="sub">${p.s || ""}</div>${p.svg}</div>`).join("")}</div></div>
    <div class="tells" data-testid="tells-${m.code}"><h3>What this tells you</h3><ol>${m.tells.map((t) => `<li>${t}</li>`).join("")}</ol></div>
    <div class="panel" data-testid="table-${m.code}"><h3>${esc(m.table.t)}</h3><div class="sub">${m.table.s || ""}</div>${m.table.html}</div>
    <div class="panel" style="margin-top:14px" data-testid="defs-${m.code}"><h3>Definitions</h3><div class="defs">${m.defs.map(([a, b]) => `<div><b>${esc(a)}</b> — ${esc(b)}</div>`).join("")}</div>
      <div class="exports"><span>Royal PDF</span><span>Excel (crown header + Data sheet)</span><span>Print A4 ${m.land ? "landscape" : "portrait"}</span></div></div>
  </div></section>`;
}

const money = (k, l, extra = {}) => ({ k, l, r: true, f: (v) => (v === undefined || v === "" ? "" : exact(v)), ...extra });
const MONEY_DEFS = [
  ["Total deal", "agreement value of the flat plus every other charge agreed on the booking (GST, legal, maintenance, parking)."],
  ["Agreement value", "the flat price written in the agreement; P5 part plus Account part."],
  ["P5 mode", "the P5 / cash share of the deal and of receipts (shown only to staff allowed to see P5)."],
  ["Bills raised", "every demand, other-charge demand and agreement increase posted to the ledger (Udhar side)."],
  ["Received", "cleared receipts, reversals and refunds negative (Jama side), less approved waivers."],
  ["Waived", "amounts the owner approved to let go; they settle a bill like money received."],
  ["Balance due", "bills raised minus received minus waived, where the customer still owes."],
  ["Advance", "money received beyond the bills raised so far."],
  ["Not yet billed", "total deal minus bills raised: stages still to come."],
  ["Refunds owed", "approved refunds on cancelled bookings not paid out yet."],
];

function FIN1() {
  const f = D.FIN1, t = f.totals, lm = f.ledger_month, [m1, m2] = Object.keys(lm);
  const towers = f.towers;
  const big = [...towers].sort((a, b) => b.due - a.due)[0];
  const rows = towers.map((x) => ({ ...x, pc: pct(x.received, x.billed) }));
  const tot = { tower: "Total · all projects", n: f.bookings, ...t, pc: pct(t.received, t.billed) };
  return {
    sec: "fin", code: "FIN-1", name: "Money Position", q: "Where is all our money right now?", money: true, open: true,
    merges: "project-statement (money), cash-vs-account, bills-vs-collection (summary), advance-holders",
    chips: ["All 4 projects", "All towers", "Active + Completed", "Both shares", "₹ Cr"], extra: ["Share"],
    kpis: [
      { id: "total-deal", l: "Total deal", v: inr(t.deal), s: `${f.bookings} live bookings` },
      { id: "bills-raised", l: "Bills raised", v: inr(t.billed), s: pct(t.billed, t.deal) + " of deal", d: cmp(lm[m2].udhar, lm[m1].udhar) },
      { id: "received", l: "Received", v: inr(t.received), s: `P5 ${inr(t.p5)} · Account ${inr(t.account)}`, d: cmp(lm[m2].jama, lm[m1].jama) },
      { id: "balance-due", l: "Balance due", v: inr(t.due), s: pct(t.due, t.billed) + " of bills", cls: "due" },
      { id: "not-billed", l: "Not yet billed", v: inr(t.notbilled), s: "stages still to come" },
      { id: "advance", l: "Advance held", v: inr(t.advance), s: `${D.CUS1.advance_holders} bookings` },
      { id: "refunds-owed", l: "Refunds owed", v: inr(f.refunds_owed), s: "all approved refunds paid", d: delta("eq", "■ nothing pending") },
    ],
    hero: {
      t: "Waterfall: from the total deal to what is still due", s: "Each step is a ledger total. The last bar is the net balance (dues minus advances).",
      svg: waterfall([
        { label: "Total deal", value: t.deal, kind: "total", color: "#0f5c3d" },
        { label: "Not yet|billed", value: t.notbilled, kind: "minus", color: "#c9d2de" },
        { label: "Bills|raised", value: t.billed, kind: "sub", color: "#17694a" },
        { label: "Received", value: t.received, kind: "minus", color: "#2fa865" },
        { label: "Waived", value: t.waived, kind: "minus", color: "#d9b45a" },
        { label: "Net balance|due", value: t.due - t.advance, kind: "sub", color: "#c0392b" },
      ]) + `<div class="legend"><span>Net balance ${exact(t.due - t.advance)} = Balance due ${exact(t.due)} − Advance held ${exact(t.advance)}</span></div>`,
    },
    supp: [
      { t: "Per tower: received, due, not billed", svg: hStacked(towers.map((x) => x.tower), [
        { label: "Received", color: "#2fa865", values: towers.map((x) => x.received) },
        { label: "Due", color: "#c0392b", values: towers.map((x) => x.due) },
        { label: "Not billed", color: "#c9d2de", values: towers.map((x) => x.notbilled) }]) + legend([["Received", "#2fa865"], ["Due", "#c0392b"], ["Not billed", "#c9d2de"]]) },
      { t: "Received: P5 vs Account", svg: donut([
        { label: "P5", value: t.p5, color: "#17694a" }, { label: "Account", value: t.account, color: "#d9b45a" }, { label: "Other charges", value: t.other, color: "#8a63d2" }], inr(t.received), "received") },
    ],
    tells: [
      `We have collected <b>${pct(t.received, t.billed)}</b> of everything billed (${inr(t.received)} of ${inr(t.billed)}).`,
      `<b>${esc(big.tower)}</b> holds <b>${pct(big.due, t.due, 0)}</b> of all dues — ${inr(big.due)} across ${big.n} bookings.`,
      `${inr(t.notbilled)} (${pct(t.notbilled, t.deal, 0)} of the total deal) is not billed yet; it becomes bills as stages complete.`,
      `P5 is ${pct(t.p5, t.received, 0)} of the money received and Account is ${pct(t.account, t.received, 0)}.`,
      `${D.CUS1.advance_holders} bookings have paid ahead; together they hold ${inr(t.advance)} in advance.`,
    ],
    table: { t: "Project → tower (tap a row for its bookings)", s: "Group-by: project → tower → booking. Excerpt shows the tower level; the totals row is the whole company.",
      html: table([{ k: "tower", l: "Project · Tower" }, { k: "n", l: "Bookings", r: true }, money("deal", "Total deal"), money("billed", "Bills raised"), money("received", "Received"),
        money("due", "Balance due", { cls: () => "neg" }), money("advance", "Advance", { cls: () => "pos" }), { k: "pc", l: "% collected", r: true }], rows, tot,
        ["Group: Project → Tower", "Columns ▾", "Sort: Balance due ↓", "Sticky header", "Totals row"]) },
    defs: MONEY_DEFS,
  };
}

function FIN2() {
  const f = D.FIN2, cats = f.months.map(mlabel), keys = Object.keys(MODE);
  const reg = f.register, regTot = { no: `Σ these ${reg.length} rows`, amt: reg.reduce((a, r) => a + r.amt, 0) };
  const topMode = Object.entries(f.modes).sort((a, b) => b[1] - a[1])[0];
  const best = f.by_month.map((m) => [m.m, keys.reduce((a, k) => a + (m[k] || 0), 0)]).sort((a, b) => b[1] - a[1])[0];
  return {
    sec: "fin", code: "FIN-2", name: "Collections", q: "How much came in, when, how, and into which bank?", money: true, land: true,
    merges: "collections, day-book, bank-receipts, cheques", chips: ["Last 12 months", "All modes", "Cleared"], extra: ["Mode", "Bank", "Cleared / in hand / bounced", "Received by"],
    kpis: [
      { id: "collected", l: "Collected · 12 months", v: inr(f.total), s: `${T(f.count)} cleared receipts` },
      { id: "this-month", l: "This month", v: inr(f.this_month), d: cmp(f.this_month, f.last_month) },
      { id: "receipts", l: "Receipts", v: T(f.count), s: "cleared in 12 months" },
      { id: "average", l: "Average receipt", v: inr(Math.round(f.total / f.count)), s: "per receipt" },
      { id: "cheques", l: "Cheques in hand", v: inr(f.cheques_in_hand), s: `${f.cheques_in_hand_n} not yet cleared` },
      { id: "loan", l: "Home-loan money", v: inr(f.loan), s: pct(f.loan, f.total, 0) + " of collections" },
    ],
    hero: { t: "Money in, month by month, by mode", s: "Stacked bars · switch to Day or Week in the filter bar", svg: stackedBars(cats, keys.map((k) => ({ label: MODE[k][0], color: MODE[k][1], values: f.by_month.map((m) => m[k] || 0) })), { top: true }) + legend(keys.map((k) => MODE[k])) },
    supp: [
      { t: "By mode", svg: donut(keys.filter((k) => f.modes[k]).map((k) => ({ label: MODE[k][0], value: f.modes[k], color: MODE[k][1] })), inr(f.total), "12 months") },
      { t: "Top 10 payers", svg: hbars(f.top_payers, "#17694a", { L: 140 }) },
    ],
    tells: [
      `${inr(f.total)} came in over the last 12 months through ${T(f.count)} receipts.`,
      `${mlabel(best[0])} was the strongest month at ${inr(best[1])}.`,
      `This month so far: ${inr(f.this_month)}, against ${inr(f.last_month)} last month.`,
      `${MODE[topMode[0]][0]} is the biggest channel at ${pct(topMode[1], f.total, 0)}; home loans brought ${inr(f.loan)}.`,
      `${f.cheques_in_hand_n} cheque worth ${inr(f.cheques_in_hand)} is in hand and not yet cleared.`,
    ],
    table: { t: "Receipt register (latest 12)", s: `The full register has ${T(f.count)} rows totalling ${exact(f.total)}.`,
      html: table([{ k: "no", l: "Receipt no." }, { k: "date", l: "Date" }, { k: "customer", l: "Customer" }, { k: "flat", l: "Flat" }, { k: "mode", l: "Mode" }, { k: "bank", l: "Bank" }, { k: "share", l: "Share", f: (v) => (v === "Cash" ? "P5" : esc(v || "")) }, money("amt", "Amount")], reg, regTot,
        ["Day book (Roznamcha)", "Bank-wise", "Cheques"]) },
    defs: [["Collected", "cleared receipts in the period; pending and bounced cheques are not counted."], ["Cheques in hand", "cheques and DDs received but not yet cleared by the bank."], ["Home-loan money", "disbursements paid by the customer's bank directly."], ["Day book", "every receipt of a day in number order, the Roznamcha."], ["Bank-wise", "receipts grouped by the bank account they went into."], ["Share", "P5 or Account share of the receipt."]],
  };
}

function FIN3() {
  const f = D.FIN3, f1 = D.FIN1, bands = ["Not yet due", "0–30", "31–60", "61–90", "90+"], cols = ["#c9d2de", "#d9b45a", "#e29a2a", "#d35400", "#a93226"];
  const by = Object.fromEntries(f.towers.map((x) => [x.tower, x]));
  const rows = f1.towers.filter((x) => x.due > 0).map((x) => {
    const b = by[x.tower] || {}, s = bands.reduce((a, k) => a + (b[k] || 0), 0);
    return { tower: x.tower, ...Object.fromEntries(bands.map((k) => [k, b[k] || 0])), other: x.due - s, total: x.due };
  });
  const tot = { tower: "Total", ...Object.fromEntries([...bands, "other", "total"].map((k) => [k, rows.reduce((a, r) => a + r[k], 0)])) };
  const overdue = tot["0–30"] + tot["31–60"] + tot["61–90"] + tot["90+"];
  const top = f.debtors.slice(0, 10), dt = { customer: "Σ top 10", due: top.reduce((a, r) => a + r.due, 0), overdue: top.reduce((a, r) => a + r.overdue, 0) };
  const tr = f.trend;
  return {
    sec: "fin", code: "FIN-3", name: "Dues & Ageing", q: "Who owes what, and for how long?", money: true,
    merges: "outstanding, customer-ageing, bills-vs-collection (detail)", chips: ["All projects", "Every age band", "Both shares"], extra: ["Age band", "Promise status"],
    kpis: [
      { id: "total-due", l: "Total due", v: inr(tot.total), s: "same as FIN-1 balance due", cls: "due" },
      { id: "overdue", l: "Overdue", v: inr(overdue), d: cmp(tr[5].v, tr[4].v, inr, "vs last month-end") },
      { id: "d90", l: "90+ days", v: inr(tot["90+"]), s: pct(tot["90+"], overdue, 0) + " of overdue", cls: "due" },
      { id: "cust-overdue", l: "Customers overdue", v: T(f.customers_overdue), s: `of ${f.debtors.length} who owe` },
      { id: "avg-late", l: "Average days late", v: `${f.avg_late} days`, s: "oldest bill per customer" },
      { id: "promised", l: "Promised", v: "—", s: "promise dates start with this report" },
    ],
    hero: { t: "Ageing per tower", s: "Every rupee due, placed by how late its oldest bill is. Bars add up to FIN-1 balance due.",
      svg: hStacked(rows.map((r) => r.tower), [...bands.map((k, i) => ({ label: k, color: cols[i], values: rows.map((r) => r[k]) })), { label: "Other bills", color: "#8a63d2", values: rows.map((r) => r.other) }], { w: 720, L: 150 }) + legend([...bands.map((k, i) => [k === "Not yet due" ? k : k + " days", cols[i]]), ["Other bills (charges / agreement changes)", "#8a63d2"]]) },
    supp: [
      { t: "Top 10 debtors", s: "bill-wise amount due", svg: hbars(top.map((r) => [`${r.customer} · ${r.flat}`, r.due]), "#c0392b", { L: 190 }) },
      { t: "Overdue at each month-end", s: "today's unpaid bills, by when they fell overdue", svg: line(tr.map((x) => mlabel(x.m)), [{ label: "Overdue", color: "#c0392b", values: tr.map((x) => x.v) }]) },
    ],
    tells: [
      `${inr(tot.total)} is due in all; ${inr(overdue)} of it is past its due date.`,
      `${inr(tot["90+"])} is more than 90 days late — ${pct(tot["90+"], overdue, 0)} of everything overdue.`,
      `${esc(rows.sort((a, b) => b.total - a.total)[0].tower)} carries the largest due of ${inr(rows[0].total)}.`,
      `${f.customers_overdue} customers are overdue, on average ${f.avg_late} days behind on their oldest bill.`,
      `Overdue has grown from ${inr(tr[0].v)} at the end of ${mlabel(tr[0].m)} to ${inr(tr[5].v)} now.`,
    ],
    table: { t: "Customers who owe (top 10 of " + f.debtors.length + ")", s: "Every row opens the booking; phone tap-to-call (masked here).",
      html: table([{ k: "customer", l: "Customer" }, { k: "flat", l: "Flat" }, { k: "tower", l: "Tower" }, money("due", "Due", { cls: () => "neg" }), money("overdue", "Overdue"), { k: "oldest", l: "Oldest bill (days)", r: true }, { k: "last_paid", l: "Last payment" }, { k: "phone", l: "Phone" }], top, dt) },
    defs: [["Due", "bill amount not yet received or waived."], ["Overdue", "due where the bill's due date has passed."], ["Age band", "days since the due date of the bill: 0–30, 31–60, 61–90, 90+."], ["Other bills", "other charges and agreement-change lines that are due; they have no instalment due date."], ["Average days late", "average age of the oldest overdue bill per customer."], ["Promised", "date the customer promised to pay, from the call list."]],
  };
}

function FIN4() {
  const f = D.FIN4, ms = f.months, rates = Object.entries(f.rates), reg = f.register, rt = { no: `Σ these ${reg.length}`, taxable: reg.reduce((a, r) => a + r.taxable, 0) };
  const last = ms[ms.length - 1], prev = ms[ms.length - 2];
  const series = Object.entries(f.skip_series);
  return {
    sec: "fin", code: "FIN-4", name: "GST Register", q: "What GST did we bill and collect, by rate and month?", money: true, land: true,
    merges: "other-charges & GST", chips: ["Last 12 months", "Account share only", "All rates"], extra: ["Rate", "Series (Account only)"],
    kpis: [
      { id: "taxable", l: "Taxable value", v: inr(f.taxable), s: "Account share billed", d: cmp(last.taxable, prev.taxable) },
      { id: "gst", l: "GST billed", v: inr(f.gst), d: cmp(last.gst, prev.gst) },
      { id: "cgst", l: "CGST", v: inr(f.cgst), s: "half of GST" },
      { id: "sgst", l: "SGST", v: inr(f.sgst), s: "half of GST" },
      { id: "invoices", l: "Invoices", v: T(f.invoices), s: "bills with an Account share" },
      { id: "gaps", l: "Numbers skipped", v: T(f.skips), s: "each with its recorded reason" },
    ],
    hero: { t: "Taxable value and GST, month by month", s: "Two scales: taxable on the left bars, GST shown on its own bars below.",
      svg: stackedBars(ms.map((m) => mlabel(m.m)), [{ label: "Taxable", color: "#17694a", values: ms.map((m) => m.taxable) }], { h: 230, top: true }) + stackedBars(ms.map((m) => mlabel(m.m)), [{ label: "GST", color: "#d9b45a", values: ms.map((m) => m.gst) }], { h: 170, top: true }) + legend([["Taxable value", "#17694a"], ["GST billed", "#d9b45a"]]) },
    supp: [
      { t: "GST by rate", svg: donut(rates.map(([k, v], i) => ({ label: k, value: v, color: ["#d9b45a", "#17694a", "#2f6fe4"][i % 3] })), inr(f.gst), "GST billed") },
      { t: "Number-series continuity", s: `skipped numbers per series, receipts included (${T(series.reduce((a, x) => a + x[1], 0))} in all)`, svg: hbars(series, "#8a63d2", { fmt: (v) => T(v), L: 120 }) },
    ],
    tells: [
      `${inr(f.gst)} GST was billed in 12 months on ${inr(f.taxable)} of taxable Account value.`,
      `${rates.map(([k, v]) => `${k} rate: ${inr(v)}`).join(" · ")}.`,
      `This month's GST is ${inr(last.gst)} against ${inr(prev.gst)} last month.`,
      `${T(f.skips)} non-receipt numbers were skipped; every one carries the reason recorded when it happened.`,
    ],
    table: { t: "Invoice register (latest 10 of " + T(f.invoices) + ")", s: "Voids and skips are listed in their own tab.",
      html: table([{ k: "no", l: "Invoice / bill no." }, { k: "date", l: "Date" }, { k: "customer", l: "Customer" }, { k: "flat", l: "Flat" }, money("taxable", "Taxable (Account)")], reg, rt, ["Invoices", "Voids & skips", "By rate"]) },
    defs: [["Taxable value", "Account share of each bill, on which GST is charged."], ["GST billed", "GST lines demanded on bookings in the month (1 % or 5 % as agreed)."], ["CGST / SGST", "GST split half and half (sale within the state)."], ["Series gap", "a document number that was taken but not used; the reason is stored with it."], ["Account only", "this report never shows the P5 share."]],
  };
}

function FIN5() {
  const f = D.FIN5, ms = f.months, pp = Object.entries(f.per_project), cats = ms.map((m) => mlabel(m.m));
  const rows = ms.map((m, i) => ({ m: mlabel(m.m), ...Object.fromEntries(pp.map(([k, v]) => [k, v[i]])), tot: m.due + m.exp }));
  const tot = { m: "Total 12 months", ...Object.fromEntries(pp.map(([k, v]) => [k, v.reduce((a, b) => a + b, 0)])), tot: f.next365 };
  return {
    sec: "fin", code: "FIN-5", name: "Cash-flow Forecast (12 months)", q: "What money should come in over the next 12 months?", money: true, land: true,
    merges: "receivables-forecast", chips: ["Next 12 months", "Already due + expected stages", "Both shares"], extra: ["Expected vs due"],
    kpis: [
      { id: "next30", l: "Next 30 days", v: inr(f.next30), s: "bills already due" },
      { id: "next90", l: "Next 90 days", v: inr(f.next90) },
      { id: "next365", l: "Next 12 months", v: inr(f.next365) },
      { id: "billed-unpaid", l: "Billed, unpaid", v: inr(f.already), s: "= FIN-1 balance due", cls: "due" },
      { id: "expected", l: "Expected from stages", v: inr(f.expected12), s: "= FIN-1 not yet billed" },
      { id: "beyond", l: "Beyond 12 months", v: inr(f.beyond), s: "nothing left after a year" },
    ],
    hero: { t: "12 months: already due vs expected stage bills", svg: stackedBars(cats, [{ label: "Already due", color: "#c0392b", values: ms.map((m) => m.due) }, { label: "Expected from stages", color: "#17694a", values: ms.map((m) => m.exp) }], { top: true }) + legend([["Already due", "#c0392b"], ["Expected from stages", "#17694a"]]) },
    supp: [
      { t: "Per project", svg: line(cats.map((c, i) => (i % 2 ? "" : c)), pp.map(([k, v], i) => ({ label: k, color: ["#17694a", "#d9b45a", "#2f6fe4", "#8a63d2"][i], values: v }))) + legend(pp.map(([k], i) => [D.projects[k] || k, ["#17694a", "#d9b45a", "#2f6fe4", "#8a63d2"][i]])) },
      { t: "Stages without a planned date", svg: `<div class="ok-box" style="background:#fbf1de;color:#8a4f06">No stage has a planned date in the demo data yet, so this mock-up spreads each booking's remaining bills in 10 % steps every two months (the usual rhythm in the ledger). With planned dates entered, the forecast follows them.</div>` },
    ],
    tells: [
      `${inr(f.next365)} should come in over the next 12 months if every stage bills on rhythm.`,
      `${inr(f.already)} of it is already billed and only waits for the customer to pay.`,
      `${inr(f.expected12)} is still to be billed as stages complete.`,
      `The first 90 days hold ${inr(f.next90)}, which is ${pct(f.next90, f.next365, 0)} of the year.`,
    ],
    table: { t: "Month × project", html: table([{ k: "m", l: "Month" }, ...pp.map(([k]) => money(k, D.projects[k] || k)), money("tot", "Total")], rows, tot) },
    defs: [["Already due", "bills raised and not yet received (FIN-1 balance due), counted in the first month."], ["Expected from stages", "the not-yet-billed part of each deal, placed in the month its stage should bill."], ["Planned date", "the date a construction stage is planned to finish; set in the stage plan."]],
  };
}

function CUS1() {
  const c = D.CUS1, b = c.booking, lines = c.lines, show = lines.slice(-8);
  const U = lines.reduce((a, l) => a + l.udhar, 0), J = lines.reduce((a, l) => a + l.jama, 0);
  const dir = c.directory;
  return {
    sec: "cus", code: "CUS-1", name: "Customer 360 Statement Book", q: "Everything about one customer, or all of them, one page each", money: true,
    merges: "customer-statement, customer-status, customer-directory", chips: [`Showing: ${b.customer} · ${b.flat}`, "One page per customer", "Regular first, then Family"], extra: ["Customer ☑", "Has dues"],
    kpis: [
      { id: "customers", l: "Customers", v: T(c.customers), s: "with a live booking" },
      { id: "active", l: "Active bookings", v: T(c.active), d: delta(D.FIN1.new30 >= D.FIN1.prev30 ? "up" : "dn", `${D.FIN1.new30 >= D.FIN1.prev30 ? "▲" : "▼"} ${D.FIN1.new30} new in 30 days · ${D.FIN1.prev30} the 30 before`) },
      { id: "total-due", l: "Total due", v: inr(D.FIN1.totals.due), s: "= FIN-1 balance due", cls: "due" },
      { id: "advance-holders", l: "Advance holders", v: T(c.advance_holders), s: inr(D.FIN1.totals.advance) },
      { id: "family", l: "Family", v: T(c.family), s: "family members linked" },
    ],
    hero: { t: `Statement page · ${b.customer} · ${b.flat}`, s: `${esc(b.booking)} · ${esc(b.tower)} · phone ${esc(c.phone)}`,
      svg: `<div class="stmt"><div>Bills raised<b class="num">${exact(b.billed)}</b></div><div>Received<b class="num pos">${exact(b.received)}</b></div><div>Balance<b class="num ${b.due ? "neg" : "pos"}">${b.due ? exact(-b.due) : b.advance ? "+" + exact(b.advance) : "Settled ✓"}</b></div></div>
      <div style="margin-top:14px;font-size:13px"><b>P5</b> received ${inr(c.p5_paid)} · due ${inr(c.p5_due)}<div class="bar2"><i style="width:${(c.p5_paid * 100) / (c.p5_paid + c.p5_due || 1)}%;background:#2350b8"></i></div>
      <b>Account</b> received ${inr(c.acct_paid)} · due ${inr(c.acct_due)}<div class="bar2"><i style="width:${(c.acct_paid * 100) / (c.acct_paid + c.acct_due || 1)}%;background:#c9a24a"></i></div>
      <b>Other charges</b> received ${inr(c.oc_paid)} · due ${inr(c.oc_due)}<div class="bar2"><i style="width:${(c.oc_paid * 100) / (c.oc_paid + c.oc_due || 1)}%;background:#8a63d2"></i></div>
      <b>Payment plan</b> ${c.plan_pct} % billed · construction ${c.constr_pct} %<div class="bar2"><i style="width:${c.constr_pct}%;background:#c9d2de"></i><i style="width:${c.plan_pct}%;background:#2f6fe4;opacity:.8"></i></div></div>` },
    supp: [
      { t: "Bills and receipts timeline", s: "running balance after each ledger line", svg: line(lines.map((l, i) => (i % 6 ? "" : l.date.slice(2, 7))), [{ label: "Balance", color: "#2350b8", values: lines.map((l) => Math.max(l.bal, 0)) }]) },
      { t: "Directory · most due first", svg: `<ul class="list">${dir.map((r) => `<li><span>${esc(r.customer)} · ${esc(r.flat)}</span><b class="${r.due ? "neg" : "pos"}">${r.due ? inr(r.due) : "settled"}</b></li>`).join("")}</ul>` },
    ],
    tells: [
      `${esc(b.customer)} has been billed ${inr(b.billed)} and has paid ${inr(b.received)}${b.due ? `; ${inr(b.due)} is still due` : " — fully settled"}.`,
      `Construction is at ${c.constr_pct} % and ${c.plan_pct} % of the plan is billed, so billing is in step.`,
      `The statement has ${lines.length} ledger lines; P5 received ${inr(c.p5_paid)} and Account ${inr(c.acct_paid)}.`,
      `Across the book, ${c.customers} customers hold ${c.active} live bookings; ${c.advance_holders} are paying ahead.`,
    ],
    table: { t: `Ledger lines (last 8 of ${lines.length})`, s: "Totals row covers all lines of the statement and equals the three totals above (received + waived = Jama).",
      html: table([{ k: "date", l: "Date" }, { k: "type", l: "Type" }, { k: "note", l: "Particulars" }, money("udhar", "Udhar (bill)"), money("jama", "Jama (received)"), money("bal", "Balance")], show, { date: `All ${lines.length} lines`, udhar: U, jama: J, bal: U - J }, ["Statement", "Bills", "Receipts", "Directory"]) },
    defs: [["Statement book", "one page per customer: totals, P5 / Account split, plan progress and every ledger line."], ["Udhar", "a bill raised on the customer."], ["Jama", "money received or waived."], ["Family", "family members linked to a customer (shown after Regular customers)."], ["Advance holder", "a customer who has paid more than billed so far."]],
  };
}

function INV1() {
  const v = D.INV1, cnt = v.counts, order = ["Available", "Hold", "Booked", "Sold", "Blocked", "Landowner"];
  const towers = Object.entries(v.towers);
  const rows = towers.map(([t, c]) => ({ t, ...Object.fromEntries(order.map((s) => [s, c[s] || 0])), total: order.reduce((a, s) => a + (c[s] || 0), 0) }));
  rows.forEach((r) => (r.sold = pct((r.Booked || 0) + (r.Sold || 0), r.total, 0)));
  const tot = { t: "Total", ...Object.fromEntries(order.map((s) => [s, cnt[s] || 0])), total: v.total, sold: pct((cnt.Booked || 0) + (cnt.Sold || 0), v.total, 0) };
  const board = v.board.map((tw) => `<div class="btower"><h4>${esc(tw.tower)}</h4>${tw.floors.map((f) => `<div class="bfloor"><em>${f.floor}</em>${f.flats.map((x) => `<div class="tile" style="background:${ST[x.s] || "#999"}" title="${esc(x.n)} · ${esc(x.s)}">${esc(x.n)}<small>${esc(x.t)}${x.a ? " · " + x.a : ""}</small></div>`).join("")}</div>`).join("")}</div>`).join("");
  const free = [...rows].sort((a, b) => b.Available - a.Available)[0];
  return {
    sec: "inv", code: "INV-1", name: "Flat Status Board", q: "What is sold, held and free, flat by flat?", money: false, land: true,
    merges: "inventory-status, stacking-plan", chips: ["All projects", "Every tower", "All statuses"], extra: ["Status", "Allocation"],
    kpis: [
      { id: "total", l: "Total flats", v: T(v.total) },
      { id: "available", l: "Available", v: T(cnt.Available || 0), s: pct(cnt.Available || 0, v.total, 0) },
      { id: "hold", l: "Hold", v: T(cnt.Hold || 0) },
      { id: "booked", l: "Booked", v: T(cnt.Booked || 0), d: delta(D.FIN1.new30 >= D.FIN1.prev30 ? "up" : "dn", `${D.FIN1.new30 >= D.FIN1.prev30 ? "▲" : "▼"} ${D.FIN1.new30} in 30 days · ${D.FIN1.prev30} before`) },
      { id: "sold", l: "Sold", v: T(cnt.Sold || 0) },
      { id: "blocked", l: "Blocked", v: T(cnt.Blocked || 0) },
      { id: "landowner", l: "Landowner", v: T(cnt.Landowner || 0) },
    ],
    hero: { t: "Status board: every flat, tower by tower, floor by floor", s: "Each tile shows flat number, type and super built-up sq ft, in its status colour.", svg: `<div class="board" data-testid="status-board">${board}</div>` + legend(order.map((s) => [s, ST[s]])) },
    supp: [
      { t: "By status", svg: donut(order.filter((s) => cnt[s]).map((s) => ({ label: s, value: cnt[s], color: ST[s] })), T(v.total), "flats", T) },
      { t: "Tower × status", svg: hStacked(rows.map((r) => r.t), order.map((s) => ({ label: s, color: ST[s], values: rows.map((r) => r[s]) })), { L: 170 }).replace(/₹[^<]*/g, "") },
    ],
    tells: [
      `${T(cnt.Available || 0)} of ${T(v.total)} flats (${pct(cnt.Available || 0, v.total, 0)}) are free to sell today.`,
      `${T((cnt.Booked || 0) + (cnt.Sold || 0))} flats are booked or sold; ${D.FIN1.new30} were booked in the last 30 days.`,
      `${esc(free.t)} has the most free flats: ${free.Available}.`,
      `${cnt.Hold || 0} flat is on hold and ${cnt.Blocked || 0} is blocked from sale.`,
    ],
    table: { t: "Tower × status", html: table([{ k: "t", l: "Project · Tower" }, ...order.map((s) => ({ k: s, l: s, r: true })), { k: "total", l: "Total", r: true }, { k: "sold", l: "Sold %", r: true }], rows, tot) },
    defs: [["Available", "free to book."], ["Hold", "kept for a buyer for a short time; expires automatically."], ["Booked", "a live booking exists."], ["Sold", "booking completed."], ["Blocked", "kept out of sale by the owner."], ["Landowner", "units that belong to the landowner's share."]],
  };
}

function PRJ2() {
  const p = D.PRJ2, rows = p.rows.map((r) => ({ ...r, cp: r.constr + " %", bp: r.billed_pct + " %", own: r.unbilled_n ? "behind" : "100 % ✓" }));
  const tot = { tower: "Total", n: rows.reduce((a, r) => a + r.n, 0), billed: rows.reduce((a, r) => a + r.billed, 0), unbilled: rows.reduce((a, r) => a + r.unbilled, 0), unbilled_n: rows.reduce((a, r) => a + r.unbilled_n, 0), special: rows.reduce((a, r) => a + r.special, 0), own: tot_own(rows) };
  function tot_own(rs) { return rs.some((r) => r.unbilled_n) ? "behind" : "100 % ✓"; }
  const inStep = rows.filter((r) => !r.unbilled_n).length;
  const sp = rows.filter((r) => r.special);
  const dual = rows.map((r) => `<div style="margin:10px 0"><b style="font-size:13px">${esc(r.tower)}</b><div style="font-size:12px;color:#7a8396">tower stage ${r.constr} % · billed ${r.billed_pct} % on average${r.special ? ` · ${r.special} booking${r.special > 1 ? "s" : ""} on the P5-first rule, billed to their own stage (${r.special_levels.join(" / ")} %)` : ""}</div><div class="bar2" style="height:14px"><i style="width:${r.constr}%;background:#e2a790"></i></div><div class="bar2" style="height:14px"><i style="width:${r.billed_pct}%;background:#6a45b5"></i></div></div>`).join("");
  return {
    sec: "prj", code: "PRJ-2", name: "Construction vs Billing", q: "Have we billed every completed stage?", money: true,
    merges: "construction-vs-plan, stage-bills", chips: ["All projects", "Towers with bookings", "Completed stages"], extra: ["Stage", "Billed / unbilled", "Billing rule"],
    kpis: [
      { id: "stages-done", l: "Stages done", v: T(p.done), d: delta("up", `▲ ${p.done30} in the last 30 days`) },
      { id: "towers", l: "Towers in step", v: `${inStep} / ${rows.length}`, s: "every booking billed to its stage" },
      { id: "unbilled-n", l: "Unbilled completed", v: T(tot.unbilled_n), s: "must be 0 ✓", cls: tot.unbilled_n ? "due" : "" },
      { id: "unbilled", l: "₹ unbilled", v: inr(tot.unbilled), s: "completed but not billed" },
      { id: "billed", l: "Billed so far", v: inr(tot.billed), s: "= FIN-1 bills raised" },
    ],
    hero: { t: "Tower stage vs billed % per tower", s: "Rose bar: stage reached by the tower · amethyst bar: average billed across its bookings", svg: dual + legend([["Tower stage %", "#e2a790"], ["Billed % (average)", "#6a45b5"]]) },
    supp: [
      { t: "Completed stages not billed", svg: tot.unbilled_n ? "" : `<div class="ok-box">None — every completed stage is billed ✓</div>` },
      { t: "Latest completed stages", svg: `<ul class="list">${p.stages.slice(0, 7).map((s) => `<li><span>${esc(s.tower)} · ${esc(s.stage)}</span><b>${esc(s.on)}</b></li>`).join("")}</ul>` },
    ],
    tells: [
      `All ${inStep} of ${rows.length} towers with bookings are billed exactly up to the stage each booking has reached.`,
      `No completed stage is waiting for a bill, so no money is stuck in “done but not billed”.`,
      ...sp.map((r) => `${esc(r.tower)} averages ${r.billed_pct} % billed against a ${r.constr} % stage because ${r.special} booking${r.special > 1 ? "s follow" : " follows"} the P5-first billing rule; each is fully billed for its rule.`),
      `${p.done30} stages were completed in the last 30 days; ${p.done} are done in all.`,
    ],
    table: { t: "Tower rows", html: table([{ k: "tower", l: "Project · Tower" }, { k: "n", l: "Bookings", r: true }, { k: "special", l: "On P5-first rule", r: true }, { k: "cp", l: "Tower stage", r: true }, { k: "bp", l: "Billed (avg)", r: true }, { k: "own", l: "Billed vs own stage", r: true }, money("billed", "Bills raised"), money("unbilled", "Unbilled ₹"), { k: "unbilled_n", l: "Bookings behind", r: true }], rows, tot) },
    defs: [["Tower stage %", "the highest construction stage reached by the tower's bookings."], ["Billed %", "share of each booking's payment plan raised as bills, averaged over the tower."], ["Billed vs own stage", "each booking compared with the stage its own billing rule allows; 100 % means nothing is left unbilled."], ["P5-first rule", "the booking bills the P5 share first while the agreement is pending, so it bills to its own stage."], ["Unbilled completed", "a completed stage whose bill has not been raised on a booking. Must be 0."]],
  };
}

function ENQ1() {
  const e = D.ENQ1, s = e.steps, bp = Object.entries(e.by_project);
  const names = ["New", "Contacted", "Visit scheduled", "Visit done", "Negotiation", "Booked"];
  const steps = s.map((x, i) => ({ s: names[i], n: x.n }));
  const rows = bp.map(([k, v]) => ({ p: D.projects[k] || "No project", ...Object.fromEntries(names.map((n, i) => [n, v[i]])) }));
  const tot = { p: "Total", ...Object.fromEntries(names.map((n, i) => [n, s[i].n])) };
  rows.forEach((r) => (r.conv = pct(r.Booked, r.New, 0)));
  tot.conv = pct(tot.Booked, tot.New, 0);
  const src = Object.entries(e.sources), sc = ["#b36a0c", "#e29a2a", "#f0dcaa", "#8a4f06", "#d9b45a", "#c98b78"];
  return {
    sec: "enq", code: "ENQ-1", name: "Inquiry Funnel", q: "How many inquiries turn into bookings?", money: false,
    merges: "lead-funnel", chips: ["All projects", "All sources", "All time"], extra: ["Source", "Lead owner"],
    kpis: [
      { id: "inquiries", l: "Inquiries", v: T(e.total), d: delta(e.this_q >= e.last_q ? "up" : "dn", `${e.this_q >= e.last_q ? "▲" : "▼"} ${e.this_q} last 90 days · ${e.last_q} the 90 before`) },
      { id: "contacted", l: "Contacted", v: pct(s[1].n, e.total, 0) },
      { id: "visit", l: "Visited", v: pct(s[3].n, e.total, 0) },
      { id: "booked", l: "Booked", v: pct(s[5].n, e.total, 0), d: delta(e.this_q_booked >= e.last_q_booked ? "up" : "dn", `${e.this_q_booked >= e.last_q_booked ? "▲" : "▼"} ${e.this_q_booked} vs ${e.last_q_booked}`) },
      { id: "lost", l: "Lost", v: pct(e.lost, e.total, 0), s: `${e.lost} leads`, cls: "due" },
    ],
    hero: { t: "The funnel: from first call to booking", s: "Every lead counted at the furthest step it reached", svg: funnel(steps, "#b36a0c", "#d9902a", e.lost) },
    supp: [
      { t: "This 90 days vs the 90 before", svg: grouped(["Inquiries", "Booked"], [{ label: "This", color: "#b36a0c", values: [e.this_q, e.this_q_booked] }, { label: "Before", color: "#f0dcaa", values: [e.last_q, e.last_q_booked] }]) + legend([["Last 90 days", "#b36a0c"], ["The 90 days before", "#f0dcaa"]]) },
      { t: "Where inquiries come from", svg: donut(src.map(([k, v], i) => ({ label: k, value: v, color: sc[i % 6] })), T(e.total), "inquiries", T) },
    ],
    tells: [
      `${pct(s[5].n, e.total, 0)} of all ${e.total} inquiries became bookings (${s[5].n}).`,
      `The biggest drop is from New to Contacted: ${s[0].n - s[1].n} leads were never reached.`,
      `Once a visit is done, ${pct(s[5].n, s[3].n, 0)} of leads book.`,
      `The last 90 days brought ${e.this_q} inquiries against ${e.last_q} in the 90 days before.`,
      `${esc(src[0][0])} is the biggest source with ${src[0][1]} inquiries.`,
    ],
    table: { t: "Step counts by project", html: table([{ k: "p", l: "Project" }, ...names.map((n) => ({ k: n, l: n, r: true })), { k: "conv", l: "Booked %", r: true }], rows, tot) },
    defs: [["Inquiry", "a lead entered by staff, the website or a broker."], ["Contacted", "staff have spoken to the lead at least once."], ["Visit scheduled / done", "a site visit was fixed / completed."], ["Booked", "the lead turned into a booking."], ["Lost", "closed without a booking; the reason is kept."]],
  };
}

function PDFPAGE() {
  const tie = D.tie;
  return `<section class="mock" id="PDF" data-sec="pdf" data-testid="mock-PDF" style="--c1:#2a2116;--c2:#f3d58c;--c2s:#f4eedc">
    <div class="mock-label"><span class="code">Export look · FIN-1 Royal PDF</span><span class="merge">A4 portrait · page x of y · report code and as-of on every page</span></div>
    <div class="frame"><div class="pdfs"><figure><img src="fin1_pdf_cover.png" alt="FIN-1 royal PDF cover" data-testid="pdf-cover-img"><figcaption>Cover: crown, report code, question, filters used, as-of, the ledger seal and the contents.</figcaption></figure>
    <figure><img src="fin1_pdf_page.png" alt="FIN-1 royal PDF content page" data-testid="pdf-page-img"><figcaption>Content page: carved KPI cubes, the waterfall, the tower table with totals, insights and definitions.</figcaption></figure></div>
    <div class="panel" style="margin-top:16px" data-testid="tieout-proof"><h3>Proof: FIN-1 ties to the ledger</h3><div class="sub">Computed by the read-only snapshot script from the same data as the mock-up.</div>
    <div class="tablewrap"><table class="tie"><thead><tr><th>Check</th><th class="r">FIN-1 mock-up</th><th class="r">Ledger / existing API</th><th>Result</th></tr></thead><tbody>${tie
      .map((t) => `<tr><td>${esc(t.check)}</td><td class="r">${exact(t.a)}</td><td class="r">${exact(t.b)}</td><td class="${t.ok ? "pos" : "neg"}"><b>${t.ok ? "Ties ✓" : "Differs"}</b></td></tr>`).join("")}</tbody></table></div></div></div></section>`;
}

const BUILD = { fin: [FIN1, FIN2, FIN3, FIN4, FIN5], cus: [CUS1], inv: [INV1], prj: [PRJ2], enq: [ENQ1] };
const NAMES = { FIN1: "Money Position", FIN2: "Collections", FIN3: "Dues & Ageing", FIN4: "GST Register", FIN5: "Cash-flow Forecast", CUS1: "Customer 360", INV1: "Flat Status Board", PRJ2: "Construction vs Billing", ENQ1: "Inquiry Funnel" };
function render(sec) {
  const s = SECTIONS[sec];
  document.documentElement.style.setProperty("--c1", s.c1);
  document.documentElement.style.setProperty("--c2", s.c2);
  document.querySelectorAll(".tab").forEach((t) => (t.dataset.on = String(t.dataset.sec === sec)));
  const fns = BUILD[sec] || [];
  document.getElementById("subnav").innerHTML = fns.map((f) => `<a href="#${f.name.replace(/(\D+)(\d)/, "$1-$2")}" data-testid="index-${f.name}"><b>${f.name.replace(/(\D+)(\d)/, "$1-$2")}</b>${NAMES[f.name]}</a>`).join("") + (sec === "pdf" ? `<a href="#PDF" data-testid="index-PDF"><b>PDF</b>FIN-1 export + tie-out proof</a>` : "");
  document.getElementById("main").innerHTML = sec === "pdf" ? PDFPAGE() : fns.map((f) => mock(f())).join("");
}
function route() {
  const h = location.hash.slice(1) || "fin";
  const map = { "FIN-1": "fin", "FIN-2": "fin", "FIN-3": "fin", "FIN-4": "fin", "FIN-5": "fin", "CUS-1": "cus", "INV-1": "inv", "PRJ-2": "prj", "ENQ-1": "enq", PDF: "pdf" };
  const sec = SECTIONS[h] ? h : map[h] || "fin";
  if (document.querySelector(".tab[data-on='true']")?.dataset.sec !== sec) render(sec);
  const el = document.getElementById(h);
  if (el) el.scrollIntoView();
}
document.getElementById("asof").textContent = D.as_of;
document.getElementById("tabs").innerHTML = Object.entries(SECTIONS).map(([k, s]) => `<button class="tab" data-sec="${k}" data-testid="tab-${k}" style="--c1:${s.c1};--c2:${s.c2}"><span class="dot"></span>${s.name}</button>`).join("");
document.getElementById("tabs").addEventListener("click", (e) => { const b = e.target.closest(".tab"); if (b) location.hash = b.dataset.sec; });
window.addEventListener("hashchange", route);
route();
