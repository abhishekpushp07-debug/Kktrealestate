// MC4 (REQ-1058): one wording layer. "standard_english" companies see Cash / Cash Day Book / Cash desk / their own
// name instead of KKT's words. KKT ("kkt_classic") is untouched: nothing here runs for it.
const RULES = [
  [/\b[Dd]ay book — Roznamcha\b/g, "Cash Day Book"],
  [/\bP5 mode vs\.? Account\b/g, "Cash vs Account"],
  [/\bP5[ -]mode\b/g, "Cash"],
  [/\bP5[ -](?:counter|desk)\b/g, "Cash desk"],
  [/\bP5 day ?book\b/g, "Cash Day Book"],
  [/\bRoznamcha\b/g, "Cash Day Book"],
  [/\bCounter\b/g, "Cash desk"],
  [/\bP5\b/g, "Cash"],
  [/\bp5\b(?=[ -][a-z])/g, "cash"],
  // MC4-r1: the stylised lowercase / UPPERCASE titles and links ("roznamcha.", "view roznamcha")
  [/\broznamcha\b/g, "cash day book"],
  [/\bROZNAMCHA\b/g, "CASH DAY BOOK"],
  [/\bcounter\b/g, "cash desk"],
  [/\bCOUNTER\b/g, "CASH DESK"],
  [/\bp5\b/g, "cash"],
  [/\bCash Cash\b/g, "Cash"],
  [/\bcash cash\b/g, "cash"],
];
const KKT = /\bKKT(?: Constructions| Builders| Real Estate)?(?: Pvt\.? Ltd\.?)?\b/gi;
const ANY = /\bP5\b|\bRoznamcha\b|\bCounter\b|\bKKT\b/i;
const ATTRS = ["placeholder", "title", "aria-label", "alt"];
const SKIP = new Set(["SCRIPT", "STYLE", "TEXTAREA", "INPUT", "CODE", "PRE"]);

let profile = { wording: "kkt_classic", name: "" };
let observer = null;

export const isStandard = () => profile.wording === "standard_english";

export function std(text) {
  if (typeof text !== "string" || !isStandard() || !ANY.test(text)) return text;
  let t = text;
  for (const [rx, rep] of RULES) t = t.replace(rx, rep);
  return t.replace(KKT, profile.name || "your company");
}

function fixNode(n) {
  if (n.nodeType === 3) {
    const p = n.parentNode;
    if (p && !SKIP.has(p.nodeName) && !p.isContentEditable) {
      const v = std(n.nodeValue);
      if (v !== n.nodeValue) n.nodeValue = v;
    }
    return;
  }
  if (n.nodeType !== 1 || SKIP.has(n.nodeName)) {
    if (n.nodeType === 1) fixAttrs(n);
    return;
  }
  fixAttrs(n);
  const walker = document.createTreeWalker(n, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
  let c = walker.nextNode();
  while (c) {
    if (c.nodeType === 1) fixAttrs(c);
    else fixNode(c);
    c = walker.nextNode();
  }
}

function fixAttrs(el) {
  for (const a of ATTRS) {
    const v = el.getAttribute?.(a);
    if (v) {
      const n = std(v);
      if (n !== v) el.setAttribute(a, n);
    }
  }
}

// Called from AuthContext whenever the signed-in user changes.
export function applyWording(user) {
  const next = { wording: user?.wording || "kkt_classic", name: user?.company_display_name || "" };
  profile = next;
  if (observer) {
    observer.disconnect();
    observer = null;
  }
  if (!isStandard() || typeof MutationObserver === "undefined") return;
  const fixTitle = () => {
    const t = std(document.title);
    if (t !== document.title) document.title = t;
  };
  fixTitle();
  fixNode(document.body);
  observer = new MutationObserver((muts) => {
    for (const m of muts) {
      if (m.target === document.head || document.head.contains(m.target)) {
        fixTitle();
        continue;
      }
      if (m.type === "characterData") fixNode(m.target);
      else if (m.type === "attributes") fixAttrs(m.target);
      else m.addedNodes.forEach(fixNode);
    }
  });
  observer.observe(document.body, {
    subtree: true,
    childList: true,
    characterData: true,
    attributes: true,
    attributeFilter: ATTRS,
  });
  observer.observe(document.head, { subtree: true, childList: true, characterData: true });
}
