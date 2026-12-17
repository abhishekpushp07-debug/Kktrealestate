// AP-LC: the booking's waivers & credit notes — the website's WaiversPanel on GET /sales/waivers?booking_id, shown and
// buttoned by the person's /me rights exactly as its can() conditions: the panel with finance.waiver.view; Request with
// finance.waiver.request on an Active booking; Approve / Reject on Pending with finance.waiver.approve; Cancel on
// Approved with finance.waiver.cancel. The server still decides (e.g. SELF_APPROVAL). Each opens /life/[bid].
import { StyleSheet, Text, View } from "react-native";

import { money } from "../format";
import { Glass } from "../motion";
import { makeStyles } from "../theme";
import { Button } from "../ui";
import { DocRow } from "./Docs";

type Json = Record<string, unknown>;
const s = (v: unknown) => (v == null ? "" : String(v));

export function Waivers(p: { b: Json; rights: string[]; items: Json[] | null; note: string | null; open: (k: string, wid?: string) => void }) {
  const styles = useStyles();
  const can = (r: string) => p.rights.includes(r);
  if (!can("finance.waiver.view")) return null;
  return (
    <Glass style={styles.box} testID="booking-waivers">
      <View style={styles.head}>
        <Text style={styles.title}>Waivers & credit notes</Text>
        {can("finance.waiver.request") && p.b.status === "Active" && (
          <Button label="Request waiver" kind="quiet" onPress={() => p.open("waiver_request")} testID="booking-waiver-request" />
        )}
      </View>
      {p.note && <Text style={styles.muted} testID="booking-waivers-note">{p.note}</Text>}
      {!p.note && !p.items?.length && <Text style={styles.muted} testID="booking-waivers-empty">No waivers on this booking.</Text>}
      {p.items?.map((w) => {
        const no = s(w.waiver_number);
        return (
          <View key={s(w.id)} style={styles.row} testID={`booking-waiver-${no}`}>
            <Text style={styles.k}>{`${no} · ${s(w.status)}`}</Text>
            <Text style={styles.v}>{`${money(Number(w.amount_paise ?? 0))} · ${s(w.target_label)} · ${s(w.reason)}`}</Text>
            {Number((w.gst_note as Json | undefined)?.gst_paise ?? 0) > 0 && <Text style={styles.muted}>{s((w.gst_note as Json).text)}</Text>}
            {((w.settles as Json[] | undefined) ?? []).length > 0 && (
              <Text style={styles.muted}>{`settles ${((w.settles as Json[]) ?? []).map((x) => `${s(x.demand_number)} ${money(Number(x.amount_paise ?? 0))}`).join(", ")}`}</Text>
            )}
            <Text style={styles.muted}>
              {`${s(w.requested_by_name)} · ${s(w.requested_on)}${w.self_approved ? " · self-approved" : ""}${w.reject_reason ? ` · rejected: ${s(w.reject_reason)}` : ""}`}
            </Text>
            <View style={styles.btns}>
              {w.status === "Pending" && can("finance.waiver.approve") && (
                <>
                  <Button label="Approve" onPress={() => p.open("waiver_approve", s(w.id))} testID={`booking-waiver-approve-${no}`} />
                  <Button label="Reject" kind="quiet" onPress={() => p.open("waiver_reject", s(w.id))} testID={`booking-waiver-reject-${no}`} />
                </>
              )}
              {w.status === "Approved" && can("finance.waiver.cancel") && (
                <Button label="Cancel" kind="quiet" onPress={() => p.open("waiver_cancel", s(w.id))} testID={`booking-waiver-cancel-${no}`} />
              )}
            </View>
            {!!w.cn_number && (
              <DocRow d={{ key: `cn-${s(w.id)}`, label: `Credit note ${s(w.cn_number)}`, body: { kind: "credit_note", waiver_id: w.id }, file: `credit-note-${s(w.cn_number)}` }} />
            )}
          </View>
        );
      })}
    </Glass>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    box: { borderRadius: 20, padding: 16, gap: 8 },
    head: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", justifyContent: "space-between", gap: 8 },
    title: { color: c.onGlass, fontSize: 17, fontWeight: "800" },
    row: { gap: 4, paddingVertical: 8, borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: c.ringTrack },
    k: { color: c.onGlass, fontSize: 14, fontWeight: "800" },
    v: { color: c.onGlass, fontSize: 13, fontWeight: "700" },
    muted: { color: c.onGlassMuted, fontSize: 12, fontWeight: "600" },
    btns: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  }),
);
