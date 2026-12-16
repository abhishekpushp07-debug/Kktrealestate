// AP-BL: the booking's documents. Each one: POST /sales/documents/request (the website's PDF for this person; its
// 403 / 404 / TOO_LARGE as is) → the 120 s file route → the AP-W1 open / share (phone: private cache + share sheet).
import { useState } from "react";
import { StyleSheet, Text, View } from "react-native";

import { API } from "../config";
import { deliverFile } from "../files";
import { Glass } from "../motion";
import { isP5Payment, shownDemands } from "./data";
import { postRead } from "../sales/model";
import { useSession } from "../session";
import { makeStyles } from "../theme";
import { Button } from "../ui";
import { textFor } from "../write/client";

type Json = Record<string, unknown>;
export type Doc = { key: string; label: string; body: Json; file: string };
const ORIGIN = API.replace(/\/api\/owner-app\/v1$/, "");
const safe = (s: string) => s.replace(/[^A-Za-z0-9]+/g, "-").replace(/^-|-$/g, "");

export function docsOf(b: Json, register: Json[], p5: boolean): Doc[] {
  const id = String(b.id);
  const no = String(b.booking_number);
  const out: Doc[] = [
    { key: "cost_sheet", label: "Cost sheet", body: { kind: "cost_sheet", booking_id: id }, file: `cost-sheet-${no}` },
    { key: "allotment", label: "Allotment letter", body: { kind: "allotment", booking_id: id }, file: `allotment-${no}` },
    { key: "statement", label: "Statement", body: { kind: "statement", booking_id: id }, file: `statement-${no}` },
  ];
  const hidden = new Set(((b.demands as Json[] | undefined) ?? []).map((d) => d.demand_number));
  for (const d of shownDemands(b, p5)) hidden.delete(d.demand_number);
  for (const d of shownDemands(b, p5))
    out.push({ key: `demand-${d.id}`, label: `Demand letter ${d.demand_number}`, body: { kind: "demand_letter", booking_id: id, demand_id: d.id }, file: `demand-${d.demand_number}` });
  for (const p of (b.payments as Json[] | undefined) ?? [])
    if (p.receipt_number && (p5 || !isP5Payment(p)))
      out.push({ key: `receipt-${p.id}`, label: `Receipt ${p.receipt_number}`, body: { kind: "receipt", payment_id: p.id }, file: `receipt-${p.receipt_number}` });
  for (const r of register.filter((x) => !hidden.has(x.number)))
    out.push({ key: `register-${r.id}`, label: `${r.type_name ?? "Document"} ${r.number ?? ""}`.trim(), body: { kind: "register", doc_id: r.id }, file: String(r.filename ?? `document-${r.id}`).replace(/\.pdf$/i, "") });
  return out;
}

export function Documents({ docs, registerNote }: { docs: Doc[]; registerNote: string | null }) {
  const styles = useStyles();
  return (
    <Glass style={styles.box} testID="booking-documents">
      <Text style={styles.title}>Documents</Text>
      {docs.map((d) => <DocRow key={d.key} d={d} />)}
      {registerNote && <Text style={styles.muted} testID="booking-register-note">{registerNote}</Text>}
    </Glass>
  );
}

function DocRow({ d }: { d: Doc }) {
  const styles = useStyles();
  const { writer } = useSession();
  const [busy, setBusy] = useState<"open" | "share" | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const go = async (share: boolean) => {
    setBusy(share ? "share" : "open");
    setNote(null);
    const r = await postRead<{ file: string; expires_in_sec: number }>(writer, "/sales/documents/request", d.body);
    if (!r.ok) {
      setBusy(null);
      return setNote(r.code === "PERMISSION_DENIED" ? "You don't have access to this document." : r.text);
    }
    const token = writer.token();
    if (!token) return setBusy(null);
    const out = await deliverFile(
      { url: `${ORIGIN}${r.data.file}`, name: `${safe(d.file)}.pdf`, mime: "application/pdf", endsAt: Date.now() + r.data.expires_in_sec * 1000 },
      token,
      share,
    );
    setBusy(null);
    if (out.ok) return setNote(out.note);
    setNote(out.status === 404 ? "This file is no longer available. Try again." : out.status ? textFor(out.code ?? "", out.detail) : "Not opened. Check the connection and try again.");
  };
  return (
    <View style={styles.row} testID={`booking-doc-${d.key}`}>
      <Text style={styles.k}>{d.label}</Text>
      <View style={styles.btns}>
        <Button label="Open" kind="quiet" busy={busy === "open"} onPress={() => void go(false)} testID={`booking-doc-${d.key}-open`} />
        <Button label="Share" kind="quiet" busy={busy === "share"} onPress={() => void go(true)} testID={`booking-doc-${d.key}-share`} />
      </View>
      {note && <Text style={styles.muted} testID={`booking-doc-${d.key}-note`}>{note}</Text>}
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    box: { borderRadius: 20, padding: 16, gap: 8 },
    title: { color: c.onGlass, fontSize: 17, fontWeight: "800" },
    muted: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    row: { gap: 8, paddingVertical: 8, borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: c.ringTrack },
    k: { color: c.onGlass, fontSize: 14, fontWeight: "700" },
    btns: { flexDirection: "row", gap: 8 },
  }),
);
