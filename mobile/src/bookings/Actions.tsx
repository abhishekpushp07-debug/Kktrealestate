// AP-BL: the actions menu — GET /sales/bookings/{id}/actions: each action is allowed (null) or carries the website's
// refusal reason, shown in its own words with no button. AP-LC (P28): an allowed lifecycle action opens its form;
// record_payment = AP-PY; print = the Documents below; revise / change_plan stay on the website. The agreement items
// follow the website's More menu: "Mark agreement signed" only while not signed, "Correct signed date" only once
// signed (a p5_first booking then answers the website's own 422: the signed paper is needed).
import { useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";

import { Sheet } from "../kit";
import { makeStyles } from "../theme";
import { Button } from "../ui";
import { useBand } from "../ui/liquid/Controls";
import { actionName } from "./data";

type Json = Record<string, unknown>;
const WEBSITE = new Set(["revise", "change_plan"]);
const LIFE = new Set(["agreement_signed", "correct_signed", "cancel", "transfer", "handover", "pay_refund"]);

const num = (v: unknown) => (typeof v === "number" ? v : 0);
// What the row says when the action is allowed, or null = it opens a form. Handover and refund pay also carry the
// website's own button conditions (BookingDetail canComplete; RefundsTab canPay), on the server's figures.
function allowedText(k: string, b: Json, rights: string[]): string | null {
  const s = (b.summary ?? {}) as Json;
  if (WEBSITE.has(k)) return "Use the website for this";
  if (k === "print") return "In Documents on this screen";
  if (k === "handover" && !(num(b.construction_percent) >= 100 && num(s.due) <= 0 && num(s.other_charges_due) <= 0))
    return "Needs 100% construction and nothing due";
  if (k === "pay_refund" && !rights.includes("finance.refund.pay")) return "Paying a refund needs the refund pay right";
  return LIFE.has(k) || k === "record_payment" ? null : "Use the website for this";
}

export function Actions({ actions, b, rights, note, onRecord, onAct }: {
  actions: Record<string, string | null> | null;
  b: Json;
  rights: string[];
  note: string | null;
  onRecord: () => void;
  onAct: (k: string) => void;
}) {
  const styles = useStyles();
  const band = useBand(); // AP-UI7b (JRN-1227): the pressed action sits on a glass band
  const [open, setOpen] = useState(false);
  const signed = !!(b.plan_acceptance as Json | undefined)?.marked_at;
  const list = Object.entries(actions ?? {}).filter(([k]) => (k === "agreement_signed" ? !signed : k === "correct_signed" ? signed : true));
  return (
    <View style={styles.wrap}>
      <Button label="Actions" kind="quiet" onPress={() => setOpen(true)} testID="booking-actions-button" />
      {note && <Text style={styles.note} testID="booking-actions-note">{note}</Text>}
      {open && (
        <Sheet onClose={() => setOpen(false)} testID="booking-actions-sheet">
          <ScrollView contentContainerStyle={styles.sheet}>
            <Text style={styles.title}>Actions</Text>
            {!list.length && <Text style={styles.why}>{note ?? "No actions for this booking."}</Text>}
            {list.map(([k, why]) => {
              const say = why ?? allowedText(k, b, rights);
              const opens = !why && !say;
              return (
                <Pressable
                  key={k}
                  disabled={!opens && k !== "print"}
                  onPress={() => {
                    setOpen(false);
                    if (k === "print") return;
                    if (k === "record_payment") return onRecord(); // AP-PY
                    onAct(k);
                  }}
                  style={({ pressed }) => [styles.row, pressed && band]}
                  testID={`booking-action-${k}`}
                >
                  <Text style={[styles.name, !opens && styles.off]}>{actionName(k)}</Text>
                  <Text style={styles.why} testID={`booking-action-${k}-state`}>{say ?? "Open"}</Text>
                </Pressable>
              );
            })}
          </ScrollView>
        </Sheet>
      )}
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    wrap: { gap: 8 },
    sheet: { paddingHorizontal: 20, paddingBottom: 24 },
    title: { color: c.onGlass, fontSize: 20, fontWeight: "800", marginBottom: 8 },
    row: { minHeight: 56, paddingVertical: 10, paddingHorizontal: 12, marginHorizontal: -12, gap: 2, borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: c.ringTrack },
    pressed: { opacity: 0.7 },
    name: { color: c.onGlass, fontSize: 16, fontWeight: "800" },
    off: { color: c.onGlassMuted },
    why: { color: c.onGlassMuted, fontSize: 14, fontWeight: "600" },
    note: { color: c.onBg, fontSize: 14, fontWeight: "700" },
  }),
);
