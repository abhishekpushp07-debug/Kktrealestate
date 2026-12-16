// AP-BK: the wizard's draft — memory only (never stored), wiped by remounting the wizard (see app/book/[fid].tsx).
export type Who = { id: string; name: string; phone: string | null };
export type Co = { name: string; relation: string; phone: string };
export type Draft = {
  who: Who | null;
  co: Co[];
  agreed: string; // the agreed flat value, typed (rupees text → paise)
  p5: string; // only used when the server returns P5 figures to this person
  reason: string;
  planId: string | null;
  noPlans?: boolean; // AP-FIX1: the flat has no plans to pick (or they were refused): as on the website, none is needed
  slots: string[];
  salesUserId: string | null;
  broker: string;
  date: string; // YYYY-MM-DD, ≤ today
  remarks: string;
};
export const todayIso = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};
export const emptyDraft = (): Draft => ({
  who: null, co: [], agreed: "", p5: "0", reason: "", planId: null, slots: [], salesUserId: null, broker: "", date: todayIso(), remarks: "",
});
