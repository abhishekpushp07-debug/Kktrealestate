// AP-LC: the success state — the server's answer and its number (RF / WV / CN / the billed charge), then the booking as
// re-read from the server. A credit note opens through the BKA5b documents route (AP-W1 open / share).
import { StyleSheet, Text } from "react-native";

import { Documents } from "../bookings/Docs";
import { money } from "../format";
import { Glass } from "../motion";
import { makeStyles } from "../theme";
import { Button } from "../ui";
import type { Kind } from "./plan";

type Json = Record<string, unknown>;
const s = (v: unknown) => (v == null ? "" : String(v));

function headline(k: Kind, d: Json, refund: Json | null): [string, string] {
  const acc = (d.plan_acceptance ?? {}) as Json;
  switch (k) {
    case "agreement_signed": return ["Agreement signed ✓", `${s(acc.accepted_on)} · ${s(acc.mode)}`];
    case "correct_signed": return ["Signed date corrected ✓", `${s(acc.accepted_on)} · ${s(acc.mode)}`];
    case "cancel": return ["Booking cancelled ✓", refund ? `${s(refund.refund_number)} · ${money(Number(refund.amount_total_paise ?? refund.amount_paise ?? 0))} · ${s(refund.status)}` : "No refund is due"];
    case "transfer": {
      const t = d.transfer as Json | undefined;
      return t ? ["Transferred ✓", `${s(t.from_flat)} → ${s(t.to_flat)} · ${Number((d.rebind as Json | undefined)?.rebound ?? 0)} bills re-bound`] : ["Units swapped ✓", "Between the two bookings"];
    }
    case "handover": return ["Handover complete ✓", "The flat is marked Sold"];
    case "pay_refund": return ["Refund paid ✓", `${s(d.refund_number)} · ${s(d.status)} · ${s(d.paid_date)} · ${s(d.mode)} ${s(d.reference)}`.trim()];
    case "waiver_request":
      return d.status === "Approved" ? ["Waiver approved ✓", `${s(d.waiver_number)} approved (self) · ${s(d.cn_number)}`]
        : ["Waiver requested ✓", `${s(d.waiver_number)} sent for approval — no money moves until approved`];
    case "waiver_approve": return ["Waiver approved ✓", `${s(d.waiver_number)} · ${s(d.cn_number)}`];
    case "waiver_reject": return ["Waiver rejected ✓", `${s(d.waiver_number)} · requester notified`];
    case "waiver_cancel": return ["Waiver cancelled ✓", `${s(d.waiver_number)} · ${s(d.cn_number)} marked Cancelled`];
    case "charge": return ["Charge billed ✓", ""];
  }
}

export function Done(p: { k: Kind; data: Json; after: Json | null; refund: Json | null; letters: Json[]; lineId?: string; canPayRefund: boolean; onPayRefund: () => void; onBack: () => void }) {
  const styles = useStyles();
  const [big, sub] = headline(p.k, p.data, p.refund);
  const line = p.k === "charge" ? ((p.data.other_charges as Json[] | undefined) ?? []).find((l) => l.line_id === p.lineId) : null;
  const fs = ((p.after?.flat_snapshot ?? {}) as Json);
  const cn = p.k.startsWith("waiver") && p.data.cn_number && p.k !== "waiver_cancel" ? p.data : null;
  return (
    <>
      <Glass style={styles.box} testID="life-done">
        <Text style={styles.big} testID="life-done-title">{big}</Text>
        {!!sub && <Text style={styles.v} testID="life-done-number">{sub}</Text>}
        {line && <Text style={styles.v} testID="life-done-line">{`${s(line.name)} · billed ${money(Number(line.demanded_paise ?? 0))}`}</Text>}
        {p.after && (
          <Text style={styles.muted} testID="life-done-after">
            {`Now: ${s(p.after.booking_number)} · ${s(p.after.status)} · ${s(p.after.block_name)} ${s(fs.flat_number)}`}
          </Text>
        )}
      </Glass>
      {cn && (
        <Documents docs={[{ key: `cn-${cn.id}`, label: `Credit note ${s(cn.cn_number)}`, body: { kind: "credit_note", waiver_id: cn.id }, file: `credit-note-${s(cn.cn_number)}` }]} registerNote={null} />
      )}
      {p.letters.length > 0 && (
        <Documents docs={p.letters.map((r) => ({ key: `register-${s(r.id)}`, label: `${s(r.type_name)}`, share: s(r.id), body: { kind: "register", doc_id: r.id }, file: s(r.filename ?? `document-${s(r.id)}`).replace(/\.pdf$/i, "") }))} registerNote={null} />
      )}
      {p.k === "cancel" && p.canPayRefund && <Button label="Pay refund" onPress={p.onPayRefund} testID="life-done-pay-refund" />}
      <Button label="Back to the booking" kind="quiet" onPress={p.onBack} testID="life-done-back" />
    </>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    box: { borderRadius: 20, padding: 16, gap: 8 },
    big: { color: c.onGlass, fontSize: 24, fontWeight: "800" },
    v: { color: c.onGlass, fontSize: 15, fontWeight: "800" },
    muted: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    note: { color: c.onBg, fontSize: 13, fontWeight: "600" },
  }),
);
