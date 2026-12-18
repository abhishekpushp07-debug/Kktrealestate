const MONTHS = [
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec",
];

// Indian grouping: 12791781 → "1,27,91,781".
export function indian(n: number): string {
  const s = String(Math.abs(Math.round(n)));
  const head = s.slice(0, -3).replace(/\B(?=(\d{2})+(?!\d))/g, ",");
  return (n < 0 ? "-" : "") + (head ? `${head},${s.slice(-3)}` : s);
}

// A number exactly as sent, integer part in Indian grouping: 1450.5 → "1,450.5".
export function num(v: number): string {
  const [i, f] = String(Math.abs(v)).split(".");
  return (v < 0 ? "-" : "") + indian(Number(i)) + (f ? `.${f}` : "");
}

// Money comes in paise (contract conventions.money), shown exactly: ₹1,27,91,781 or ₹68,29,341.18.
export function money(paise: number): string {
  const a = Math.abs(Math.trunc(paise));
  const p = a % 100;
  return `${paise < 0 ? "-" : ""}₹${indian((a - p) / 100)}${p ? `.${String(p).padStart(2, "0")}` : ""}`;
}

// The lakh / crore short form for a narrow screen ("₹13.67 Cr"); the full value stays one long-press away.
export function short(paise: number): string | null {
  const r = Math.abs(paise) / 100;
  const sign = paise < 0 ? "-" : "";
  if (r >= 1e7) return `${sign}₹${(r / 1e7).toFixed(2)} Cr`;
  if (r >= 1e5) return `${sign}₹${(r / 1e5).toFixed(2)} L`;
  return null;
}

export const rupees = money;

export type Kind = "money" | "count" | "pct";

export function figure(kind: Kind, v: unknown): string {
  if (typeof v === "string") return v;
  if (typeof v !== "number" || !Number.isFinite(v)) return "—";
  if (kind === "money") return money(v);
  if (kind === "pct") return `${num(v)}%`;
  return num(v);
}

// "2026-12-12" → "12 Dec 2026" (DD MMM YYYY).
export function dayText(iso: string | null | undefined): string {
  if (typeof iso !== "string") return "—";
  const [y, m, d] = iso.split("-").map(Number);
  return y && m && d
    ? `${String(d).padStart(2, "0")} ${MONTHS[m - 1]} ${y}`
    : iso;
}

// The data age: the server's cache age plus the time since this answer came.
export function ageText(
  ageS: number,
  fetched: number,
  now: number = Date.now(),
): string {
  const s = Math.max(0, Math.round(ageS + (now - fetched) / 1000));
  return s < 60
    ? `data ${s} s old`
    : s < 3600
      ? `data ${Math.floor(s / 60)} min old`
      : `data ${Math.floor(s / 3600)} h old`;
}

// "As of 11 Dec 2026, 6:42 pm": the business day from the server + the time of this answer.
export function asOfText(day: string, at: Date): string {
  const [y, m, d] = day.split("-").map(Number);
  const h = at.getHours();
  const mm = String(at.getMinutes()).padStart(2, "0");
  return `As of ${String(d).padStart(2, "0")} ${MONTHS[m - 1]} ${y}, ${h % 12 || 12}:${mm} ${h < 12 ? "am" : "pm"}`;
}

export const toDate = (iso: string): Date => {
  const [y, m, d] = iso.split("-").map(Number);
  return y && m && d ? new Date(y, m - 1, d) : new Date();
};
export const isoOf = (d: Date): string =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
