# Iteration 12 — AP-PR
- Staff: /sales → /sales/[pid] → /sales/tower/[bid] (grid via loadGrid joining floor pages) → FlatSheet (card, price p5=0, Hold/Release/Undo via runWrite, Book disabled, Present).
- Present: PresentProvider in _layout inside SessionProvider; PresentGuard replaces non-/present routes; bar hidden via `!presenting` + useHideBar; exit via usePresentExit (PinSheet + writer.stamp) → router.dismissTo tower.
- Media: data URIs in a Map (max 24), cleared on exit / phase != inside; dev-only globalThis.__presentMedia().
- Settled gates (320–350 ms) keep fetched content out of opening transitions (Q-1603).
- Harness scripts: /tmp/h_present.py (LBL, TID, W, SHOTS), /tmp/h_frames.py. Test flats Tower C C-1001 / C-1004.
- No flat-level cost-sheet PDF route on server (cost_sheet doc needs booking_id).
