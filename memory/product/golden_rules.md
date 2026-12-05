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
