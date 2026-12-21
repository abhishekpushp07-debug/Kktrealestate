// AP-PR (P20/P21): the staff Sales view and Present mode share these shapes and helpers.
// Colours and symbols are the website's building view (frontend components/building/lenses.js).
import { ApiFail, call } from "../api";
import type { Writer } from "../session";
import { textFor } from "../write/client";

// `ink`: the cell's text colour, chosen for ≥ 4.5:1 on its fill.
export const STATUS: Record<string, { color: string; mark: string; ink: string }> = {
  Available: { color: "#2bb57c", mark: "●", ink: "#06131F" }, // AP-UI7: ≥ 4.5:1 under the cell gloss
  Hold: { color: "#d99a1e", mark: "◐", ink: "#06131F" },
  Booked: { color: "#2457b8", mark: "■", ink: "#FFFFFF" },
  Sold: { color: "#7a4cc2", mark: "★", ink: "#FFFFFF" },
  Blocked: { color: "#7b8794", mark: "✕", ink: "#06131F" },
  "Not for sale": { color: "#475467", mark: "⊘", ink: "#FFFFFF" },
};
export const LEGEND = ["Available", "Hold", "Booked", "Sold", "Blocked", "Not for sale"];

export type GridFlat = {
  id: string;
  flat_number: string;
  position: number | null;
  status: string;
  flat_type_code?: string | null;
  facing?: string | null;
  saleable_sqft?: number | null;
  price_paise?: number | null;
  version?: number;
};
export type GridFloor = { floor: number; label: string; kind: string; flats: GridFlat[] };
export type Grid = {
  block: { id: string; name: string; code?: string; project_id: string };
  positions: number[];
  floors: GridFloor[];
  counts: Record<string, number>;
  next_floor_cursor: number | null;
};

// The whole tower: the route sends floors in pages (next_floor_cursor) — the app joins them, as one website grid.
type Req = <T>(path: string) => Promise<{ ok: true; data: T } | { ok: false; reaction: { kind: string; text?: string } }>;
export async function loadGrid(
  request: Req,
  blockId: string,
): Promise<{ ok: true; grid: Grid } | { ok: false; text: string }> {
  let cursor: number | null = 0;
  let grid: Grid | null = null;
  while (cursor !== null) {
    type Got = { ok: true; data: Grid } | { ok: false; reaction: { kind: string; text?: string } };
    const r: Got = await request<Grid>(`/sales/towers/${blockId}/grid?floor_cursor=${cursor}`);
    if (!r.ok) return { ok: false, text: r.reaction.text ?? textFor("NOT_FOUND") };
    grid = grid ? { ...r.data, floors: [...grid.floors, ...r.data.floors] } : r.data;
    cursor = r.data.next_floor_cursor;
  }
  return { ok: true, grid: grid! };
}

// A POST that only reads (price, cost sheet): the device key, and the session's reactions on 409 / 401.
export async function postRead<T>(
  writer: Writer,
  path: string,
  body: object,
): Promise<{ ok: true; data: T } | { ok: false; code: string; text: string }> {
  const token = writer.token();
  if (!token) return { ok: false, code: "LINK_REVOKED", text: textFor("LINK_REVOKED") };
  try {
    return { ok: true, data: await call<T>(path, { method: "POST", token, body }) };
  } catch (e) {
    const r = writer.react(e);
    const code = e instanceof ApiFail ? e.code : "";
    if (r.kind === "offline") return { ok: false, code: "OFFLINE", text: "Not loaded. Check the connection and try again." };
    return { ok: false, code, text: textFor(code, e instanceof ApiFail ? e.detail : "") };
  }
}

export const rupeesOf = (rupees: number) => Math.round(rupees * 100); // the price route answers in rupees
