# Owner's 5 Golden Rules (2026-11-26, 23:30). Read BEFORE and AFTER every piece of work

Owner: "memory me save kro har kaam krne se phle and baad me. Check." (Save in memory and check before and after every task.)

1. **Protect what is built, and its data.** When building new things or fixing old ones, never break anything that already exists.
   - Original: जो बन चुका है, उसे और उसके data को बचाकर रखना। नया बनाते या सुधारते समय पुराना कुछ नहीं तोड़ना।
2. **Work in small pieces, phase by phase.** Build each piece properly, prove it, and only then move on.
   - Original: हमेशा छोटे हिस्सों में, phase-wise काम करना। पहले वाले को ठीक से बनाकर और जाँचकर ही आगे बढ़ना।
3. **Design for 10,000 users at the same time.** This covers architecture, database, server, caching, Redis and logging. Claim capacity only with test evidence.
   - Original: एक साथ 10000 users के लक्ष्य को ध्यान में रखकर architecture, database, server, caching, Redis और logging बनाना। क्षमता का दावा सिर्फ testing के सबूत पर करना।
4. **Never stop working.** If one piece is blocked by a permission, a failing test or storage, park it safely and do other work. Tell the owner in time about any resource that is needed.
   - Original: काम बंद नहीं करना। Permission, failing test या storage से एक हिस्सा रुके तो उसे सुरक्षित रखकर दूसरा काम करना। Resources की जरूरत समय रहते तुम्हें बताना।
5. **Give your best every time.** Think deeply, never rush, and put quality and perfection first. Never call unfinished or untested work done.
   - Original: हर काम में अपना best देना। गहराई से सोचना, जल्दबाज़ी नहीं, quality और perfection पहले। अधूरे या बिना जाँचे काम को पूरा नहीं बताना।

Above all: "the ultra-capable, ultra-fast, lightning-speed, ultra-powerful, and the perfect application for my need."

## PRIORITY RULE (owner, 2026-12-10). It sits above every other rule on how we work
Owner, verbatim: **"Top one priority quality talk to priority expense"**, read as: **Priority 1 = QUALITY. Priority 2 = EXPENSE (cost).**
Owner, 2026-12-11: **"quality is top priority and equal priority is being inexpensive but without compromising on quality. Be vigilant be perfect."** Cheapness never buys a quality loss. Between two equally safe ways, take the cheaper one.
- Quality is never traded away. Wrong money, P5 or data shown, broken existing work: there is no shortcut for any of these.
- Right after quality comes cost. Every piece of work must earn its time and credits. Before any test run, ask: "Does this check find something the cheaper check would miss?" If not, skip it.
- **Test levels (the orchestrator decided on 2026-12-10, after the owner asked "यह ज़रूरी है क्या?"):**
  - **Tests/tools/docs-only pocket** (no app file changed): only the affected tests + static (+ a mutation demo when a test is rewritten). No full suites. **Exception (2026-12-10, after OB's test leaked MONGO_URL into the whole suite): any pocket that ADDS or CHANGES a test file runs ONE full sa (4×1).**
  - **App-code pocket:**
    - the tests of the changed modules;
    - ONE full suite (sa, 4×1);
    - static;
    - a money tie-out (FIN/harness) only if a money, report or ledger path changed;
    - a P5 scan only if a P5-visible path changed;
    - speed only if a hot path changed.
    - Not in a pocket: rs, shuffled, 20-order runs, ×3 speed.
  - **Release gate (once per release, before publish):** the full heavy gate: sa + rs + shuffled, harness/FIN, matrix, isolation, speed ×3, burst/flood, boot without env.
  - Diagnosis runs stay small: reproduce once with the DB kept, bisect, stop.
- Messages and reports stay short: what changed, and the numbers.

## How we apply them (the checklist for every pocket)
- **Before:**
  - re-read this file;
  - read the phase docs;
  - record the baseline (golden harness, Q-96, tie-out);
  - list what could break.
- **During:**
  - one small pocket at a time;
  - a switch to roll back risky changes;
  - no startup writes to live data.
- **After:**
  - harness 0 unexplained differences, tie-out 0, oldmodel, Q-96, both suite modes, CI build, served == fresh, deployment check;
  - an independent tester;
  - then report what is proven and what isn't.
- **Capacity:**
  - Every speed or capacity claim quotes a lab run: users, p95, errors, workers/copies.
  - Today's proof is about 10–15 active users per worker inside budget, 0 errors at 25 users with 2 workers, and live autoscales copies.
  - 10,000 concurrent users is the design target. It needs horizontal scale (many copies), a shared cache and an evidence ladder (100 → 1,000 → 10,000 virtual users). It must be stated honestly until it is proven.

## Owner's phase order (2026-11-26)
- **Phase A:** Reports. 50 reports, the 25 most important first. A deeper visual plan comes first, for approval. Universal Reports stay untouched.
- **Phase B:** Staff sign-in redesign: company code signup, phone + PIN, approval by the Owner or Super Admin, section-level access.
- **Phase C:** CA Audit dashboard (see `ca_audit_plan_draft.md`, `queued_2026-11-24.md` §4/4a).

## Owner's refined rules (2026-11-27). These supersede the wording above where they differ
1. Protect what is built and break nothing. Use the original as the base and don't rebuild without reason. **Nothing may affect live (billpe.com)** except through the owner's Republish.
   - Original: जो बन चुका है, उसे बचाकर चलना. कुछ तोड़ना नहीं. Original को आधार बनाना, बेवजह दोबारा नहीं बनाना. Live पर कोई असर नहीं.
2. Always work in small phases. Test and review each phase before moving on.
3. Be ready, at the level of 10,000 people opening the app at once, in architecture, database, server, cache, Redis and logging. Claim capacity only once tests pass.
4. Don't stop work. If stuck on a permission, a failing test or storage, keep working on another safe part. Put necessary cost or storage decisions in front of the owner in time.
5. Give your best: the fastest, lightest, most capable and powerful, but never at the cost of quality and safety.

## Owner's rule 6 (2026-12-08): SIMPLICITY FIRST. It applies to every line written from now on
Owner's words: **"simplicity first: minimum code, any overengineering shows at a glance."** And: "question every single big picture abstraction, and ruthlessly cut the number of branches and LOC by 2-4x. have extreme simplicity, strictly typed code, discriminated unions, and look up ai linting rules."

How we apply it, the safe way (orchestrator decision, same day):
- **New code, now:**
  - write the minimum code that meets the requirement, and nothing "for later" (YAGNI);
  - make a new abstraction only when 2 real call sites exist today;
  - full type hints on every new or changed Python function, and Pydantic models for every request/response;
  - variants are discriminated unions (a `kind` literal field + `Field(discriminator="kind")`), not loose dicts or flag soup;
  - early returns, not nested branches;
  - no `noqa` / `eslint-disable` to dodge a complexity rule.
- **Every pocket report** states LOC added/removed and the branches added, and questions its own abstractions.
- **Old code is cut only the pocket way:** one module per pocket, AFTER Release 8 is published. Each needs a proof that the output is byte-identical (KKT harness 384 + FIN 396, suites, speed). Never a big-bang rewrite. Rule 1 (protect what is built) still comes first.
- **The machine enforces it (pocket SR1, after R8):** a lint "ratchet". Ruff C901 (≤ 10), PLR0911/0912/0915 (returns ≤ 6, branches ≤ 12, statements ≤ 40), ESLint complexity ≤ 10, max-depth ≤ 4, max-lines-per-function ≤ 60, and `noInlineConfig`.
  - Today's violations are a baseline that may only go DOWN.
  - Pyright strict on the modules each pocket touches.
- **The canonical text for every agent:** /app/AGENTS.md (CLAUDE.md points to it).

## DIAMOND RULES (owner, 2026-12-09). They sit on top of the golden rules and never relax them
- Take all the decisions yourself. Use deep logic. You are brilliant; be the perfect one.
- Always remember the mission: the world's lightest, most efficient, most powerful, ultra-capable platform for the owner's needs. Perfect in every parameter.
- **Never stop.** Never stop work to ask the owner a question.
- Keep questions in a list and ask them only when the owner visits.
- If a pocket cannot move without the owner's answer, move to the next pocket. If a phase cannot move, move to the next phase. Keep trying, within the rules, the guidelines and the phases.
- Always: small, perfect, isolated pockets; very sensitive to what is built; no rush; your best.
- **No checking by the owner (owner, 2026-12-09): "मुझसे checking मत expect करो, world best बनाओ."** Never hand the owner a checklist again. The orchestrator verifies everything itself: the builder's lab gates, the independent e2e_tester on preview, and read-only public probes of billpe.com (e.g. GET /api/health). Signing in to production is never done (no production access; it would also write sign-in history on live). Anything that only a signed-in production session could show is covered by proving the identical code on preview. The owner acts only on Republish (never Replace) and on secrets cards.

## Owner's latest words on the rules (2026-12-08)
"Always work in small and perfect pockets. Work in a way such that editing or working in a packet will not effect or disturb another packsts. Do not rush. Give your best. Be very, very sensitive to what we have already built. We are at the last phase… the world's lightest, most efficient, most powerful, ultra-capable platform for my needs, and that must be perfect." And: "Never stop. I give you full authority." The orchestrator decides; the owner acts only on Republish (never Replace) and on secrets cards.

**Authority (owner, 2026-11-27):** "Technical फैसले मैं लूँगा, बार-बार सवाल नहीं करूँगा. तुम्हारा भरोसा और authority लेकर काम जारी रखूँगा. नया खर्च या irreversible कदम ही अलग approval के लिए आएगा."
- Meaning: the orchestrator takes the technical decisions without repeated questions, and keeps working under the owner's trust and authority.
- Only NEW COST or IRREVERSIBLE steps go to the owner for separate approval.

## Owner communication preference (2026-11-27)
- No regular progress reports. Owner: "No i dont want that i will ask when i need to."
- Keep working quietly, and answer fully whenever he asks.
- Message him only for:
  - a new cost or an irreversible step;
  - "Safe to deploy" (Republish);
  - a blocker that only he can clear.
- Owner 2026-12-04: "Do not ask me any questions. Take all the decisions. Do not pause in between." Time does not matter; the final result, these rules, his guide and vision do. Decide and continue. Only things he must physically do (publish, give a key) are told to him as short notes, never as questions, and work continues on other pockets meanwhile.
