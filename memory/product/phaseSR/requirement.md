# Phase SR: Simplicity rules (owner rule 6). SR0 = the agent rules file now; SR1 = the lint ratchet after R8; SP = cut old code pocket by pocket after R8

## Goal
Owner (2026-12-08): **"simplicity first: minimum code, any overengineering shows at a glance."** Also: question every big-picture abstraction, ruthlessly cut branches and LOC by 2–4x, extreme simplicity, strictly typed code, discriminated unions, and look up AI linting rules. Put it in AGENTS.md / CLAUDE.md so no agent writes fat code again.

The platform is live, multi-company and money-bearing, and Release 8 is in its final gate. Golden rule 1 (protect what is built) and rule 6 (simplicity) are both honoured by this order:
- rules for NEW code right away;
- machine enforcement that can only tighten;
- old code cut one proven module at a time after Release 8 is published.

## SR0: the rules file (now, docs only, before the Release-8 gate freeze)
- **Files:**
  - `/app/AGENTS.md`: the canonical rules, ≤ 60 lines, the exact text below.
  - `/app/CLAUDE.md`: one line pointing to AGENTS.md. No symlink, because some tools and deploys mishandle them.
  - Both have zero runtime effect. Commit them as ONE docs-only commit on main right after TO is merged, so the Release-8 gate (deployment check, CI) covers them.
- **AGENTS.md text** (write exactly; the builder may fix only typos):

```
# AGENTS.md — rules for every agent working in this repo

## 0. Simplicity first
Minimum code. Any overengineering must show at a glance — and must not exist.
- Write the least code that meets the requirement. Nothing "for later" (YAGNI).
- Question every abstraction. Add one only when 2 real call sites exist today.
- Prefer deleting code to adding code. Every change reports LOC added/removed.
- Early returns, flat code. No flag soup, no nested ifs deeper than 2.
- Strict types: full type hints on every new/changed Python function; Pydantic
  models for every request/response; no bare dict/Any across module borders.
- Variants are discriminated unions: a `kind: Literal[...]` field +
  `Field(discriminator="kind")` (Python), a `kind` tag (JS). Never booleans that
  combine into impossible states.
- Ceilings (enforced by lint, can only go down): cyclomatic complexity <= 10,
  branches <= 12, returns <= 6, statements <= 40 per function, depth <= 4,
  60 lines per JS function. Never silence them (no noqa / eslint-disable).

## 1. Protect what is built (the owner's golden rules)
- Small, perfect pockets: one pocket never edits another pocket's files.
- Never break existing behaviour or data. Old code changes only with proof of
  identical output (golden harness, suites, speed). Never a big-bang rewrite.
- Nothing reaches live (billpe.com) except the owner's Republish (never Replace).
- No test data on live or in the KKT company; lab work only on lab DB copies.
- Never stop: decide with these rules, write the decision down, keep going.
- Give your best. Never call unfinished or untested work done.

## 2. Where things are
- Product docs and decisions: memory/product/ (start with FORK_GUIDE.md,
  golden_rules.md, overview.md). Lab rules and traps: FORK_GUIDE §8.
- Tests: backend/tests (pytest, <= 4 workers), static gates incl. ruff.
```

- **golden_rules.md** gets rule 6 (done by the orchestrator).

## SR1: the lint ratchet (first pocket after Release 8 is published; tests/tooling only)
- **Python:** ruff `C901` (max-complexity 10) and `PLR0911`/`PLR0912`/`PLR0915` (returns 6, branches 12, statements 40), plus pyright strict on the touched modules only.
- **JS:** ESLint `complexity` 10, `max-depth` 4, `max-lines-per-function` 60 (skip blanks/comments), and `linterOptions.noInlineConfig`.
- **Baseline ratchet:**
  - a committed baseline file lists today's violations per function (with their counts);
  - a static-gate test fails if any NEW violation appears, or if a baselined function gets WORSE;
  - when a function improves, the baseline shrinks in the same commit.
- **One command:** a single entry point runs the same check in tests and CI.
- **Proof:**
  - 0 runtime file changed;
  - the full suites green;
  - the gate fails on a planted violation and passes without it;
  - the baseline numbers (functions over each ceiling, total LOC, branches) are reported. They are the SP programme's starting map.

## SP: cut old code, one module per pocket (after SR1)
- **Order:** the code we know best and built most recently comes first:
  - SP1 owner-app lane (services/loadshed.py owner-lane part);
  - SP2 routers/owner_app.py;
  - SP3 services/read_models.py;
  - SP4 services/gapless.py.
  Then modules ranked by the SR1 map (biggest violations × most-changed).
- **Each SP pocket:**
  - an abstraction audit (each class/helper/layer: keep, merge or delete, with the reason);
  - a target of 2–4x fewer LOC and branches where it is honestly possible, with no target forced at the cost of clarity or safety;
  - full types + discriminated unions where variants exist;
  - proof of identical behaviour: module tests, KKT harness 384 + FIN 396 with 0 differences, suites sa + rs, speed interleaved ×3 within 3 %, isolation 0 leaks;
  - its own branch, merged with the MG method.
- **Never** two modules in one pocket, and never a change of a public API shape, a DB shape or a report figure.

## Functional requirements
- REQ-1307 [always] The repository shall hold /app/AGENTS.md with the simplicity-first rules, and /app/CLAUDE.md pointing to it.
- REQ-1308 [always] Every new or changed Python function shall carry full type hints, and request/response variants shall be discriminated unions.
- REQ-1309 [event] When SR1 is merged, the static gates shall fail on any new complexity violation and on any baselined function that gets worse.
- REQ-1310 [always] The lint gates shall never be silenced by inline disable comments.
- REQ-1311 [event] When an SP pocket simplifies a module, the system shall keep its outputs byte-identical on the KKT harness and FIN comparisons.
- REQ-1312 [always] Every pocket report shall state the LOC added and removed, and the branches added and removed.

## Quality requirements
```
Q-297  Tag: Simplicity.Ratchet
       Scale: new complexity violations merged after SR1; baselined functions that got worse
       Meter: the SR1 static-gate test on every merge
       Must: 0 / 0
       Plan: 0 / 0
Q-298  Tag: Simplicity.Cut
       Scale: LOC and branch count of each SP module, before vs after, with identical outputs
       Meter: the SR1 map tool + the KKT harness 384 / FIN 396 + suites + speed ×3
       Must: lower than before, with 0 output differences and speed within 3 %
       Plan: 2–4x lower where honest
```

## Journeys
- id: JRN-768
  steps: open /app/AGENTS.md and /app/CLAUDE.md on main after TO is merged
  expected: AGENTS.md holds the exact text above (≤ 60 lines); CLAUDE.md points to it; the commit is docs-only; the Release-8 gate's CI + deployment check include them
- id: JRN-769
  steps: (SR1, after R8) plant a function with complexity 11, run the static gates; remove it, run again
  expected: fails with the function named, then passes; the baseline only shrinks; 0 runtime files changed
- id: JRN-770
  steps: (each SP pocket) compare the module before/after
  expected: an abstraction audit table; LOC and branches lower; harness/FIN 0 differences; suites green; speed within 3 %
