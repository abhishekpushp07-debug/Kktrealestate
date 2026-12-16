// AP-BK: money in paise (integers) inside the app; rupees only at the server boundary, built from the digits.
export function parsePaise(s: string): number | null {
  const t = s.replace(/[,\s₹]/g, "");
  if (!/^\d+(\.\d{0,2})?$/.test(t)) return null;
  const [w, f = ""] = t.split(".");
  return Number(w) * 100 + Number(f.padEnd(2, "0"));
}
// The server speaks rupees with up to 2 decimals: "4751300.50" → 4751300.5 (decimal text, never paise / 100).
export const rupees = (p: number): number =>
  Number(`${p < 0 ? "-" : ""}${Math.trunc(Math.abs(p) / 100)}.${String(Math.abs(p) % 100).padStart(2, "0")}`);
// …and back: the server's rupee figure to paise, via its decimal text.
export function fromRupees(r: number): number {
  const [w, f = ""] = String(Math.abs(r)).split(".");
  return (r < 0 ? -1 : 1) * (Number(w) * 100 + Number(f.padEnd(2, "0").slice(0, 2)));
}
