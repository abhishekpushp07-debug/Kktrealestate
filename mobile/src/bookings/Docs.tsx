// AP-BL: the booking's documents. Each one: POST /sales/documents/request (the website's PDF for this person; its
// 403 / 404 / TOO_LARGE as is) → the 120 s file route → the AP-W1 open / share (phone: private cache + share sheet).
import { useEffect, useRef, useState } from "react";
import { Share, StyleSheet, Text, View } from "react-native";

import { API } from "../config";
import { deliverFile } from "../files";
import { Glass } from "../motion";
import { postRead } from "../sales/model";
import { useSession } from "../session";
import { makeStyles } from "../theme";
import { Button } from "../ui";
import { useDoneFlash } from "../ui/liquid/Controls";
import { endAction, runWrite, textFor } from "../write/client";

type Json = Record<string, unknown>;
export type Doc = { key: string; label: string; body: Json; file: string; share?: string }; // share: register doc id
const ORIGIN = API.replace(/\/api\/owner-app\/v1$/, "");
const safe = (s: string) => s.replace(/[^A-Za-z0-9]+/g, "-").replace(/^-|-$/g, "");

export function docsOf(b: Json, register: Json[]): Doc[] {
  const id = String(b.id);
  const no = String(b.booking_number);
  const out: Doc[] = [
    { key: "cost_sheet", label: "Cost sheet", body: { kind: "cost_sheet", booking_id: id }, file: `cost-sheet-${no}` },
    { key: "allotment", label: "Allotment letter", body: { kind: "allotment", booking_id: id }, file: `allotment-${no}` },
    { key: "statement", label: "Statement", body: { kind: "statement", booking_id: id }, file: `statement-${no}` },
  ];
  for (const d of (b.demands as Json[] | undefined) ?? [])
    out.push({ key: `demand-${d.id}`, label: `Demand letter ${d.demand_number}`, body: { kind: "demand_letter", booking_id: id, demand_id: d.id }, file: `demand-${d.demand_number}` });
  for (const p of (b.payments as Json[] | undefined) ?? [])
    if (p.receipt_number)
      out.push({ key: `receipt-${p.id}`, label: `Receipt ${p.receipt_number}`, body: { kind: "receipt", payment_id: p.id }, file: `receipt-${p.receipt_number}` });
  for (const r of register)
    out.push({ key: `register-${r.id}`, label: `${r.type_name ?? "Document"} ${r.number ?? ""}`.trim(), share: String(r.id), body: { kind: "register", doc_id: r.id }, file: String(r.filename ?? `document-${r.id}`).replace(/\.pdf$/i, "") });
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

export function DocRow({ d }: { d: Doc }) {
  const styles = useStyles();
  const { writer } = useSession();
  const [busy, setBusy] = useState<"open" | "share" | "send" | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const [expired, setExpired] = useState<"file" | "link" | null>(null);
  const [link, setLink] = useState<{ url: string; until: number } | null>(null);
  const [noShare, setNoShare] = useState<string | null>(null);
  const sending = useRef(false);
  const { done, flash } = useDoneFlash(); // AP-UI7b (REQ-1843)
  const kb = (n: number) => (n >= 1048576 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1024))} KB`);
  const go = async (share: boolean) => {
    setBusy(share ? "share" : "open");
    setNote(null);
    setExpired(null);
    const r = await postRead<{ file: string; bytes: number; expires_in_sec: number }>(writer, "/sales/documents/request", d.body);
    if (!r.ok) {
      setBusy(null);
      return setNote(
        r.code === "PERMISSION_DENIED" ? "You don't have access to this document."
          : r.code === "TOO_LARGE" ? "This file is too large for the phone. Open it on the website." : r.text,
      );
    }
    const size = `PDF · ${kb(r.data.bytes)}`;
    setNote(`${size} · ${share ? "sharing" : "opening"}…`); // the size shows before the file opens
    const token = writer.token();
    if (!token) return setBusy(null);
    const out = await deliverFile(
      { url: `${ORIGIN}${r.data.file}`, name: `${safe(d.file)}.pdf`, mime: "application/pdf", endsAt: Date.now() + r.data.expires_in_sec * 1000 },
      token,
      share,
    );
    setBusy(null);
    if (out.ok) {
      void flash(share ? "share" : "open"); // the file is open / shared: a short ✓ on its button
      return setNote(`${out.note} · ${size}`);
    }
    if (out.status === 404 || out.status === 410) {
      setNote("This copy expired");
      return setExpired("file");
    }
    setNote(out.status ? textFor(out.code ?? "", out.detail) : "Not opened. Check the connection and try again.");
  };
  // AP-DOC: Send to customer — the website's 900 s docgen link on the writer lane: one Idempotency-Key per tap (kept
  // through drops), no PIN; a second tap while it runs does nothing. The share sheet gets the link text only.
  const send = async () => {
    if (!d.share || sending.current) return;
    if (link && Date.now() < link.until) {
      // the link is still alive: send the same one again, no second link
      Share.share({ message: link.url }).catch(() => {});
      return;
    }
    sending.current = true;
    setBusy("send");
    setNote(null);
    const out = await runWrite<{ url: string; expires_at: number; expires_in_sec: number }>(
      { id: `share-${d.share}`, path: `/sales/documents/${d.share}/share`, body: {} },
      { writer },
    );
    sending.current = false;
    setBusy(null);
    if (out.ok || out.kind !== "unknown") endAction(`share-${d.share}`); // answered: a fresh copy later gets a new key
    if (!out.ok) {
      if (out.code === "PERMISSION_DENIED") return setNoShare("Sending to customers needs the document share right.");
      return setNote(out.text);
    }
    const until = (out.data.expires_at > 1e12 ? out.data.expires_at : out.data.expires_at * 1000) || Date.now() + out.data.expires_in_sec * 1000;
    const url = `${ORIGIN}${out.data.url}`;
    setLink({ url, until });
    setExpired(null);
    await flash("send"); // the link is made: ✓, then the same share sheet as before
    try {
      await Share.share({ message: url });
    } catch {
      // the sheet was dismissed; the link stays shown with its expiry
    }
  };
  useEffect(() => {
    if (!link) return;
    const t = setTimeout(() => setExpired("link"), Math.max(0, link.until - Date.now()));
    return () => clearTimeout(t);
  }, [link]);
  const time = (ms: number) => new Date(ms).toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });
  return (
    <View style={styles.row} testID={`booking-doc-${d.key}`}>
      <Text style={styles.k}>{d.label}</Text>
      <View style={styles.btns}>
        <Button label="Open" kind="quiet" busy={busy === "open"} done={done === "open"} onPress={() => void go(false)} testID={`booking-doc-${d.key}-open`} />
        <Button label="Share" kind="quiet" busy={busy === "share"} done={done === "share"} onPress={() => void go(true)} testID={`booking-doc-${d.key}-share`} />
        {d.share && !noShare && <Button label="Send to customer" kind="quiet" busy={busy === "send"} done={done === "send"} onPress={() => void send()} testID={`booking-doc-${d.key}-send`} />}
      </View>
      {noShare && <Text style={styles.muted} testID={`booking-doc-${d.key}-no-share`}>{noShare}</Text>}
      {link && expired !== "link" && <Text style={styles.muted} testID={`booking-doc-${d.key}-link`}>{`Customer link valid until ${time(link.until)}`}</Text>}
      {expired && (
        <>
          {expired === "link" && <Text style={styles.muted} testID={`booking-doc-${d.key}-link-expired`}>This copy expired</Text>}
          <Button label="Get a fresh copy" kind="quiet" onPress={() => void (expired === "link" ? send() : go(false))} testID={`booking-doc-${d.key}-fresh`} />
        </>
      )}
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
    btns: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  }),
);
