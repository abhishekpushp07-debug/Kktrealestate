// AP-LC: the form of each lifecycle action — the website dialog's fields, inputs on the page (as AP-PY), read-only
// server figures on glass. `wheel(field)` opens the date wheel for that field.
import { StyleSheet, Text, TextInput, View } from "react-native";

import { money } from "../format";
import { Glass } from "../motion";
import { makeStyles } from "../theme";
import { Button, Chip } from "../ui";
import { FlatPicker, SwapPicker } from "./Pickers";
import { type Ctx, type F, type Kind, pendingRefunds, refundModes, SIGN_MODES, waiverTargets } from "./plan";

type Json = Record<string, unknown>;
type P = { k: Kind; c: Ctx; f: F; set: (p: Partial<F>) => void; wheel: (field: string) => void; preview: Json | null;
  pick: (x: { flat?: Ctx["flat"]; other?: Ctx["other"] }) => void };
const HOLD_DAYS = [1, 3, 7];

export function Fields(p: P) {
  const styles = useStyles();
  const { k, c, f, set } = p;
  const input = (key: string, ph: string, extra: object = {}) => (
    <TextInput value={f[key]} onChangeText={(v) => set({ [key]: v })} placeholder={ph} placeholderTextColor="#6B7280"
      style={styles.input} testID={`life-${key}`} {...extra} />
  );
  const reason = (ph = "Reason") => input("reason", ph, { multiline: true });
  const acc = (c.b.plan_acceptance ?? {}) as Json;
  switch (k) {
    case "agreement_signed":
      return (
        <View style={styles.form}>
          <Text style={styles.label}>How it was signed</Text>
          <View style={styles.row}>{SIGN_MODES.map((m) => <Chip key={m} label={m} active={f.mode === m} onPress={() => set({ mode: m })} testID={`life-sign-mode-${m.replace(/ /g, "-")}`} />)}</View>
          <Button label={`Signed on ${f.on}`} kind="quiet" onPress={() => p.wheel("on")} testID="life-on" />
        </View>
      );
    case "correct_signed":
      return (
        <View style={styles.form}>
          <Text style={styles.muted} testID="life-signed-was">{`Marked signed on ${acc.accepted_on ?? "—"} · ${acc.mode ?? ""}`}</Text>
          <Button label={`New date ${f.on || "—"}`} kind="quiet" onPress={() => p.wheel("on")} testID="life-on" />
          {reason("Why the date is being corrected")}
        </View>
      );
    case "cancel":
      return (
        <View style={styles.form}>
          {reason("Why the booking is cancelled")}
          <Text style={styles.label}>Deduction ₹ (blank = project cancellation policy)</Text>
          {input("deduction", "Blank = policy", { keyboardType: "decimal-pad" })}
          <CancelPreview pv={p.preview} />
        </View>
      );
    case "transfer":
      return (
        <View style={styles.form}>
          <View style={styles.row}>
            <Chip label="Move to an available unit" active={f.how === "transfer"} onPress={() => set({ how: "transfer" })} testID="life-transfer-mode-transfer" />
            <Chip label="Swap with another booking" active={f.how === "swap"} onPress={() => set({ how: "swap" })} testID="life-transfer-mode-swap" />
          </View>
          {f.how === "swap" ? <SwapPicker b={c.b} chosen={c.other} onPick={(o) => p.pick({ other: o })} /> : <TransferBits {...p} />}
          {reason("Why the booking moves")}
        </View>
      );
    case "handover":
      return <Text style={styles.label} testID="life-handover-note">Hands the flat over to the customer. The flat is then marked Sold.</Text>;
    case "pay_refund":
      return <RefundBits {...p} input={input} />;
    case "waiver_request":
      return (
        <View style={styles.form}>
          <Text style={styles.label}>Waive from</Text>
          <View style={styles.row}>
            {waiverTargets(c.b).map((o) => <Chip key={o.value} label={`${o.label} · open ${money(o.open)}`} active={f.target === o.value} onPress={() => set({ target: o.value })} testID={`life-target-${o.value.replace(":", "-")}`} />)}
          </View>
          {!waiverTargets(c.b).length && <Text style={styles.muted}>Nothing is open on this booking.</Text>}
          {input("amount", "Amount (₹)", { keyboardType: "decimal-pad" })}
          {f.target === "share:Account" && <Text style={styles.muted} testID="life-gst-hint">The GST on agreement for this amount is credited too, at the booking&apos;s GST rate.</Text>}
          {reason("e.g. Delay compensation")}
        </View>
      );
    case "waiver_reject":
      return <View style={styles.form}>{reason("Why it is rejected")}</View>;
    case "waiver_cancel":
      return (
        <View style={styles.form}>
          <Text style={styles.muted}>Posts exact reversing entries today; the numbers are kept, marked Cancelled.</Text>
          {reason("Why the waiver is cancelled")}
        </View>
      );
    default:
      return null; // approve and charge: nothing to fill, the summary says it all
  }
}

function TransferBits(p: P) {
  const styles = useStyles();
  const { f, set } = p;
  return (
    <>
      <FlatPicker b={p.c.b} chosen={p.c.flat?.id ?? null} onPick={(x) => p.pick({ flat: x })} />
      <Text style={styles.label}>Price handling</Text>
      <View style={styles.row}>
        <Chip label="Revise agreement to new unit price" active={f.price === "revise_agreement"} onPress={() => set({ price: "revise_agreement" })} testID="life-price-revise" />
        <Chip label="Keep current agreement" active={f.price === "keep_agreement"} onPress={() => set({ price: "keep_agreement" })} testID="life-price-keep" />
      </View>
      {f.price === "revise_agreement" && (
        <TextInput value={f.pct} onChangeText={(v) => set({ pct: v })} placeholder="P5 mode % (blank = keep the current split)" placeholderTextColor="#6B7280" keyboardType="decimal-pad" style={styles.input} testID="life-pct" />
      )}
      <Text style={styles.label}>Old unit becomes</Text>
      <View style={styles.row}>
        {["Available", "Hold"].map((o) => <Chip key={o} label={o} active={f.old === o} onPress={() => set({ old: o, hold: "", holdDays: "" })} testID={`life-old-${o}`} />)}
      </View>
      {f.old === "Hold" && (
        <View style={styles.row}>
          {HOLD_DAYS.map((d) => (
            <Chip key={d} label={`Hold ${d} day${d > 1 ? "s" : ""}`} active={f.holdDays === String(d)} testID={`life-hold-${d}`}
              onPress={() => set({ holdDays: String(d), hold: new Date(Date.now() + d * 86400000).toISOString() })} />
          ))}
        </View>
      )}
    </>
  );
}

function RefundBits(p: P & { input: (key: string, ph: string, extra?: object) => React.ReactNode }) {
  const styles = useStyles();
  const { c, f, set } = p;
  const list = pendingRefunds(c.refunds);
  return (
    <View style={styles.form}>
      {list.length > 1 && (
        <View style={styles.row}>{list.map((r) => <Chip key={String(r.id)} label={String(r.refund_number)} active={f.refund === r.id} onPress={() => set({ refund: String(r.id) })} testID={`life-refund-${r.refund_number}`} />)}</View>
      )}
      {list.map((r) => r.id === f.refund && (
        <Glass key={String(r.id)} style={styles.box} testID="life-refund-row">
          {([["Refund", String(r.refund_number)], ["Received", money(Number(r.received_paise ?? 0))], ["Deduction", money(Number(r.deduction_paise ?? 0))],
            ["Payable", money(Number(r.amount_total_paise ?? r.amount_paise ?? 0))], ["Due by", String(r.due_by ?? "—")]] as const).map(([a, v]) => (
            <View key={a} style={styles.line}><Text style={styles.k}>{a}</Text><Text style={styles.v}>{v}</Text></View>
          ))}
        </Glass>
      ))}
      <Button label={`Paid on ${f.on}`} kind="quiet" onPress={() => p.wheel("on")} testID="life-on" />
      <Text style={styles.label}>Mode</Text>
      <View style={styles.row}>{refundModes(c.modes).map((m) => <Chip key={m.code} label={m.name} active={f.mode === m.code} onPress={() => set({ mode: m.code })} testID={`life-mode-${m.code}`} />)}</View>
      {f.mode !== "CASH" && (
        <>
          <Text style={styles.label}>From bank account</Text>
          <View style={styles.row}>{c.banks.map((x) => <Chip key={x.id} label={`${x.bank_name}${x.account_name ? ` · ${x.account_name}` : ""}`} active={f.bank === x.id} onPress={() => set({ bank: x.id })} testID={`life-bank-${x.id}`} />)}</View>
        </>
      )}
      {p.input("reference", "Reference / UTR")}
    </View>
  );
}

export function CancelPreview({ pv }: { pv: Json | null }) {
  const styles = useStyles();
  if (!pv) return <Text style={styles.muted} testID="life-preview-loading">Reading the refund formula…</Text>;
  const pol = (pv.policy ?? {}) as Json;
  const base = pol.deduction_base === "received" ? "% of received" : pol.deduction_base === "fixed" ? "fixed" : "% of agreement";
  return (
    <Glass style={styles.box} testID="life-cancel-preview">
      <Text style={styles.boxTitle}>{`Refund formula (${base} policy)`}</Text>
      {((pv.lines as Json[] | undefined) ?? []).map((l, i) => (
        <View key={`${l.label}`} style={styles.line} testID={`life-cancel-line-${i}`}>
          <Text style={[styles.k, !!l.info && styles.info, String(l.label).startsWith("=") && styles.total]}>{String(l.label)}</Text>
          <Text style={[styles.v, !!l.info && styles.info]}>{money(Number(l.amount_paise ?? 0))}</Text>
        </View>
      ))}
      <Text style={styles.gmuted} testID="life-cancel-after">
        {Number(pv.refund_paise ?? 0) > 0
          ? "A refund record (Pending) is created for Accounts to pay; the payout posts contra ledger rows and a Roznamcha P5 payout."
          : "Nothing refundable → a forfeiture record is created; no payout."}
      </Text>
    </Glass>
  );
}

export const useStyles = makeStyles((c) =>
  StyleSheet.create({
    form: { gap: 10 },
    label: { color: c.onBg, fontSize: 15, fontWeight: "800" },
    row: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
    input: { minHeight: 48, borderRadius: 14, borderWidth: 1, borderColor: c.ringTrack, paddingHorizontal: 14, paddingVertical: 10, color: "#0B1030", backgroundColor: "#FFFFFF", fontSize: 16 },
    muted: { color: c.onBgMuted, fontSize: 13, fontWeight: "600" },
    gmuted: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    box: { borderRadius: 20, padding: 16, gap: 6 },
    boxTitle: { color: c.onGlass, fontSize: 15, fontWeight: "800" },
    line: { flexDirection: "row", justifyContent: "space-between", gap: 12, paddingVertical: 3 },
    k: { color: c.onGlassMuted, fontSize: 13, fontWeight: "700", flexShrink: 1 },
    v: { color: c.onGlass, fontSize: 13, fontWeight: "800", textAlign: "right", flexShrink: 0 },
    info: { opacity: 0.7, fontWeight: "600" },
    total: { color: c.onGlass, fontWeight: "800" },
  }),
);
