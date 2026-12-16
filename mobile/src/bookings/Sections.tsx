// AP-BL: the booking detail's parts. Figures are the server's paise, shown in full. WP5 ruling B: the server decides
// route by route what this person gets — every figure shows only when its route returned it, and nothing is hidden here.
import { StyleSheet, Text, View } from "react-native";

import { dayText, money } from "../format";
import { Glass } from "../motion";
import { makeStyles, useTheme } from "../theme";
import { billText, type Bill } from "./data";

type Json = Record<string, unknown>;
const n = (v: unknown) => (typeof v === "number" ? v : 0);
const has = (o: unknown, k: string) => typeof (o as Json | null | undefined)?.[k] === "number";

export function StatusPill({ status }: { status: string }) {
  const styles = useStyles();
  const { colors } = useTheme();
  const tone = status === "Active" ? colors.onGlass : status === "Completed" ? colors.success : colors.error;
  return (
    <View style={[styles.pill, { borderColor: tone }]} testID={`status-pill-${status.toLowerCase()}`}>
      <Text style={[styles.pillText, { color: tone }]}>{status}</Text>
    </View>
  );
}

export function Line({ k, v, testID }: { k: string; v: string; testID?: string }) {
  const styles = useStyles();
  return (
    <View style={styles.line}>
      <Text style={styles.k}>{k}</Text>
      <Text style={styles.v} testID={testID}>{v}</Text>
    </View>
  );
}

export function Hero({ b }: { b: Json }) {
  const styles = useStyles();
  const fs = (b.flat_snapshot ?? {}) as Json;
  const t = b.three_totals as Json | undefined;
  const plan = (b.payment_plan_snapshot as Json | undefined)?.name as string | undefined;
  const cx = b.cancellation as Json | null;
  return (
    <Glass style={styles.box} testID="booking-hero">
      <Text style={styles.caps}>{[b.project_name, b.block_name, fs.flat_number].filter(Boolean).join(" · ")}</Text>
      <Text style={styles.big} testID="booking-customer">{String(b.customer_name ?? "")}</Text>
      <View style={styles.row}>
        <StatusPill status={String(b.status)} />
        <Text style={styles.muted}>{`${n(b.construction_percent)}% constructed`}</Text>
      </View>
      <Text style={styles.muted} testID="booking-meta">
        {`${b.booking_number} · ${b.flat_type_name || fs.flat_type_code || ""} · ${plan || "No plan"} · booked ${dayText(b.booking_date as string)}`}
      </Text>
      {has(t, "total_deal_value_paise") && <Line k="Total deal value" v={money(n(t!.total_deal_value_paise))} testID="booking-total-deal" />}
      {has(t, "total_agreement_value_paise") && <Line k="Total agreement value" v={money(n(t!.total_agreement_value_paise))} testID="booking-total-agreement" />}
      {has(t, "total_p5_paise") && <Line k="Total P5 mode" v={money(n(t!.total_p5_paise))} testID="booking-total-p5" />}
      {cx && (
        <Text style={styles.warn} testID="booking-cancellation">
          {`Cancelled ${dayText(String(cx.at ?? "").slice(0, 10))}${has(cx, "refund_paise") ? ` · refund ${money(n(cx.refund_paise))}` : ""}${has(cx, "deduction_paise") ? ` · deduction ${money(n(cx.deduction_paise))}` : ""}`}
        </Text>
      )}
    </Glass>
  );
}

// The website's money strip: Total (before GST), Billed, Received, Balance, and the P5 / Account / Other split when
// the route returns it.
export function Money({ b }: { b: Json }) {
  const styles = useStyles();
  const s = (b.summary ?? {}) as Json;
  const net = n(s.outstanding_paise) - n(s.advance_paise);
  const part = (label: string, paid: number, billed: number) =>
    !billed && !paid ? `no ${label.toLowerCase()} ${label === "Other charges" ? "billed" : "share"}`
      : !paid ? `${label.toLowerCase()} ${money(billed)} unpaid` : `${label} ${money(paid)} of ${money(billed)}`;
  return (
    <Glass style={styles.box} testID="booking-money">
      <Line k="Total (before GST)" v={money(n(b.agreement_value_paise))} testID="booking-money-agreement" />
      <Line k="Billed" v={money(n(s.total_bill_raised_paise))} testID="booking-money-billed" />
      <Line k="Received" v={money(n(s.total_received_paise))} testID="booking-money-received" />
      <Line k="Balance" v={net > 0 ? `Due ${money(net)}` : net < 0 ? `Advance ${money(-net)}` : "Settled"} testID="booking-money-balance" />
      {has(s, "cash_bill_raised_paise") && (
        <Text style={styles.muted} testID="booking-money-split">
          {[
            part("P5 mode", n(s.cash_paid_paise), n(s.cash_bill_raised_paise)),
            part("Account", n(s.account_paid_paise), n(s.account_bill_raised_paise)),
            part("Other charges", n(s.other_charges_paid_paise), n(s.other_charges_demanded_paise)),
          ].join(" · ")}
        </Text>
      )}
    </Glass>
  );
}

export function CashBand({ band }: { band: Json | null }) {
  const styles = useStyles();
  if (!band?.enabled) return null;
  const tone = band.tone === "red" ? "#7F1D1D" : band.tone === "amber" ? "#78350F" : "#064E3B";
  return (
    <View style={[styles.band, { borderColor: tone }]} testID="booking-cash-band">
      <Text style={[styles.bandLine, { color: tone }]}>{String(band.line ?? "")}</Text>
      <View style={styles.track}>
        <View style={[styles.fill, { width: `${Math.min(100, n(band.percent))}%`, backgroundColor: tone }]} />
      </View>
      <Text style={[styles.bandNote, { color: tone }]}>{String(band.note ?? "")}</Text>
    </View>
  );
}

export function Timeline({ rows }: { rows: Json[] }) {
  const styles = useStyles();
  return (
    <Glass style={styles.box} testID="booking-timeline">
      <Text style={styles.title}>Plan timeline</Text>
      {!rows.length && <Text style={styles.muted}>No plan instalments.</Text>}
      {rows.map((r) => (
        <View key={String(r.seq)} style={styles.step} testID={`booking-timeline-${r.seq}`}>
          <View style={styles.line}>
            <Text style={styles.k}>{`${r.seq}. ${r.name} · ${r.percent}%`}</Text>
            {has(r, "amount_paise") && <Text style={styles.v}>{`${r.amount_is_estimate ? "≈ " : ""}${money(n(r.amount_paise))}`}</Text>}
          </View>
          <Text style={styles.muted}>{billText((r.bill ?? { state: "not_billed" }) as Bill)}</Text>
        </View>
      ))}
    </Glass>
  );
}

export function Demands({ items }: { items: Json[] }) {
  const styles = useStyles();
  return (
    <Glass style={styles.box} testID="booking-demands">
      <Text style={styles.title}>Demands</Text>
      {!items.length && <Text style={styles.muted}>No demands yet.</Text>}
      {items.map((d) => (
        <View key={String(d.id)} style={styles.step} testID={`booking-demand-${d.demand_number}`}>
          <View style={styles.line}>
            <Text style={styles.k}>{`${d.demand_number} · ${d.milestone_name ?? d.installment_name ?? ""}`}</Text>
            <Text style={styles.v}>{money(n(d.total_demand_paise))}</Text>
          </View>
          <Text style={styles.muted}>
            {`${d.status} · paid ${money(n(d.paid_paise))} · due ${dayText(d.due_date as string)}`}
          </Text>
          {has(d, "cash_demand_paise") && (
            <Text style={styles.muted}>{`P5 mode ${money(n(d.cash_demand_paise))} · Account ${money(n(d.account_demand_paise))}`}</Text>
          )}
        </View>
      ))}
    </Glass>
  );
}

export function Ledger({ data, note }: { data: Json | null; note: string | null }) {
  const styles = useStyles();
  const rows = (data?.rows as Json[] | undefined) ?? [];
  return (
    <Glass style={styles.box} testID="booking-ledger">
      <Text style={styles.title}>Ledger</Text>
      {note && <Text style={styles.muted} testID="booking-ledger-note">{note}</Text>}
      {!note && !data && <Text style={styles.muted}>Loading…</Text>}
      {data && !rows.length && <Text style={styles.muted}>No ledger lines.</Text>}
      {rows.map((r) => (
        <View key={String(r.id ?? r.seq)} style={styles.step} testID={`booking-ledger-${r.seq}`}>
          <View style={styles.line}>
            <Text style={styles.k}>{`${dayText(r.date as string)} · ${String(r.type ?? "").toLowerCase()}`}</Text>
            <Text style={styles.v}>{money(n(r.amount_paise))}</Text>
          </View>
          <Text style={styles.muted}>{[r.note, r.ref].filter(Boolean).join(" · ")}</Text>
        </View>
      ))}
    </Glass>
  );
}

export const useStyles = makeStyles((c) =>
  StyleSheet.create({
    box: { borderRadius: 20, padding: 16, gap: 8 },
    caps: { color: c.onGlassMuted, fontSize: 12, fontWeight: "800", letterSpacing: 0.6, textTransform: "uppercase" },
    big: { color: c.onGlass, fontSize: 24, fontWeight: "800" },
    title: { color: c.onGlass, fontSize: 17, fontWeight: "800" },
    muted: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    warn: { color: c.error, fontSize: 14, fontWeight: "700" },
    row: { flexDirection: "row", alignItems: "center", gap: 10, flexWrap: "wrap" },
    line: { flexDirection: "row", justifyContent: "space-between", gap: 12 },
    k: { color: c.onGlassMuted, fontSize: 14, fontWeight: "700", flexShrink: 1 },
    v: { color: c.onGlass, fontSize: 14, fontWeight: "800", textAlign: "right" },
    step: { gap: 2, paddingVertical: 6, borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: c.ringTrack },
    pill: { borderWidth: 1.5, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 3 },
    pillText: { fontSize: 12, fontWeight: "800" },
    band: { borderWidth: 1.5, borderRadius: 16, padding: 14, gap: 8, backgroundColor: "#FFFFFF" },
    bandLine: { fontSize: 14, fontWeight: "800" },
    bandNote: { fontSize: 12, fontWeight: "600" },
    track: { height: 6, borderRadius: 3, backgroundColor: "rgba(0,0,0,0.1)", overflow: "hidden" },
    fill: { height: 6 },
  }),
);
