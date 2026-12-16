# MC4 wording map (company profile `wording`)

| Profile | Who | Effect |
|---|---|---|
| `kkt_classic` | the home company (KKT) | exactly today's words; nothing in the layer runs (byte-identical) |
| `standard_english` | every other company (set at signup; a company without the field reads as Standard English) | the map below |

## Standard English map (one table: `backend/services/wording.py` `_STD`, mirrored in `frontend/src/lib/wording.js` `RULES`)
| KKT classic | Standard English |
|---|---|
| Day book — Roznamcha | Cash Day Book |
| P5 mode vs Account | Cash vs Account |
| P5 mode / P5-mode | Cash |
| P5 counter / P5 desk | Cash desk |
| P5 day book | Cash Day Book |
| Roznamcha | Cash Day Book |
| Counter | Cash desk |
| P5 (P5 receipt, P5 amount, P5 left …) | Cash (Cash receipt, Cash amount, Cash left …) |
| p5 inside a sentence ("p5 share") | cash |
| KKT / KKT Constructions / KKT Builders / KKT Real Estate (Pvt Ltd) | the company's own name (brand, else name) |
| Account | Account (unchanged) |

For Standard English the KKT-only "cash → P5 mode" relabel (REQ-441, `services/p5_label.py`) is **not** applied: "cash" stays "cash".

## Where the layer sits (one layer, every surface)
- **API / screens' data:** `P5JSONResponse` → `wording.json_bytes`: every string except stored codes is mapped.
  - Stored codes keep their value (REQ-1060): keys ending id / key / code / value / slug / path / url / route / refs / type / kind / status / mode / category / number / seq / series / prefix / email / phone / filename …, and `[code, label]` pairs keep the code.
- **Screens' own text:** `frontend/src/lib/wording.js` `applyWording(user)` (from AuthContext) maps text nodes and placeholder / title / aria-label / alt for a Standard English user. Inputs, textareas and code blocks are left alone.
- **PDFs:** ReportLab `Paragraph`, `Canvas.draw*String`, text objects and PDF title / subject / author.
- **Excel:** openpyxl cell values and write-only rows.
- **Emails / messages:** built through `p5()` (`services/p5_label.py`), which hands Standard English text to `wording.std`.
- **Numbering:** a Standard English company's new cash receipts default to `{PREFIX}/CR/{FY}/{SEQ}` (KKT keeps `P5/{FY}/{SEQ}`). Numbers already issued never change.
- **Hindi customer-message templates** stay (deliberate language choice); the scan allows Devanagari only under Hindi template keys.

## Other KKT-only terms found
- None outside the table so far. Anything the wording scan (`tools/lab/mc4_wording_scan.py`) finds is added here.
