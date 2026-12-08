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
