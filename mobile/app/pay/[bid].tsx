// AP-PY (P26): Record payment — the website's PostPayment form on the BKA5a owner-app routes.
// mode (GET /sales/payment-modes) · bank + reference for non-cash (GET /sales/bank-accounts) · amount in paise · date
// (≥ booking date, ≤ today; wheel) · allocation preview (POST /payments/allocation-preview, debounced, one in flight)
// or manual (against + share / other-charge line, the website's room check) → summary → PIN → ONE key
// (POST /payments) → "Received ✓" + receipt number + the receipt PDF. Everything shown is what the routes return
// (WP5 ruling B); the form is component state only, so a lock (screen removed) or leaving wipes it.
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useRef, useState } from "react";
import { KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { parsePaise } from "@/src/book/money";
import { Documents } from "@/src/bookings/Docs";
import { WheelSheet } from "@/src/filters";
import { money } from "@/src/format";
import { PulseDots, useHideBar } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { postRead } from "@/src/sales/model";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Button, Chip, Header } from "@/src/ui";
import { runWrite, type Status } from "@/src/write/client";
import { usePinConfirm } from "@/src/write/PinSheet";

type Json = Record<string, unknown>;
type Mode = { id: string; name: string; code: string; requires_reference?: boolean };
type Bank = { id: string; bank_name: string; account_number_masked?: string; is_default?: boolean };
type Alloc = { kind: string; name?: string; demand_number?: string; line_id?: string; demand_id?: string; amount_paise: number };
type Preview = { allocations: Alloc[]; open_total_paise?: number };
const INST = ["CHEQUE", "DD", "NEFT", "RTGS", "IMPS", "UPI"];
const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const n = (v: unknown) => (typeof v === "number" ? v : 0);
const shareLabel = (c: string) => (c === "Cash" ? "P5 mode" : c); // the website's own words (lib/format.js)

export default function RecordPayment() {
  const { bid } = useLocalSearchParams<{ bid: string }>();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { request, writer } = useSession();
  const { askPin, sheet } = usePinConfirm("record this payment");
  useHideBar();
  const [b, setB] = useState<Json | null>(null);
  const [modes, setModes] = useState<Mode[]>([]);
  const [banks, setBanks] = useState<Bank[]>([]);
  const [note, setNote] = useState<string | null>(null);
  const [f, setF] = useState({ modeId: "", bankId: "", number: "", instBank: "", amount: "", date: iso(new Date()), remarks: "", against: "FLAT_VALUE", category: "Cash", line: "" });
  const [manual, setManual] = useState(false);
  const [wheel, setWheel] = useState(false);
  const [preview, setPreview] = useState<Preview | null>(null);
  const [step, setStep] = useState<"form" | "summary" | "done">("form");
  const [status, setStatus] = useState<Status | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [done, setDone] = useState<Json | null>(null);
  const flight = useRef<{ busy: boolean; next: string | null }>({ busy: false, next: null });
  const set = (p: Partial<typeof f>) => setF((o) => ({ ...o, ...p }));

  useEffect(() => {
    void request<Json>(`/sales/bookings/${bid}`).then((r) => (r.ok ? setB(r.data) : setNote("text" in r.reaction ? r.reaction.text : "Not loaded. Check the connection and try again.")));
    void request<{ items: Mode[] }>("/sales/payment-modes?page_size=100").then((r) => r.ok && setModes(r.data.items));
    void request<{ items: Bank[] }>("/sales/bank-accounts?page_size=100").then((r) => {
      if (!r.ok) return;
      setBanks(r.data.items);
      const def = r.data.items.find((x) => x.is_default) ?? r.data.items[0];
      if (def) setF((o) => (o.bankId ? o : { ...o, bankId: def.id }));
    });
  }, [bid, request]);

  const mode = modes.find((m) => m.id === f.modeId);
  const isCash = mode?.code === "CASH";
  const needsInst = !!mode && !isCash && (!!mode.requires_reference || INST.includes(mode.code));
  const s = ((b?.summary ?? {}) as Json);
  const paise = parsePaise(f.amount) ?? 0;

  // the website's auto rule: the mode picks the share, and the open due fills the amount
  const pickMode = (m: Mode) => {
    const cat = m.code === "CASH" ? "Cash" : "Account";
    const due = Math.max(cat === "Cash" ? n(s.cash_due) : n(s.account_due) + n(s.other_charges_due), 0);
    setF((o) => ({ ...o, modeId: m.id, against: manual ? o.against : "FLAT_VALUE", category: manual ? o.category : cat,
      amount: !manual && (o.category !== cat || !o.amount) && due ? String(due) : o.amount }));
  };

  // the preview: debounced 400 ms, one request in flight (a newer input waits for it, then goes)
  const ask = (body: string) => {
    if (flight.current.busy) return void (flight.current.next = body);
    flight.current.busy = true;
    void postRead<Preview>(writer, "/sales/payments/allocation-preview", JSON.parse(body)).then((r) => {
      flight.current.busy = false;
      const next = flight.current.next;
      flight.current.next = null;
      if (next && next !== body) return ask(next);
      setPreview(r.ok ? r.data : null);
    });
  };
  useEffect(() => {
    if (manual || !b || !f.modeId || !paise) return;
    const body = JSON.stringify({ booking_id: bid, amount: paise / 100, payment_mode_id: f.modeId });
    const t = setTimeout(() => ask(body), 400);
    return () => clearTimeout(t);
  }, [manual, b, bid, f.modeId, paise]); // eslint-disable-line react-hooks/exhaustive-deps
  const shownPreview = manual || !f.modeId || !paise ? null : preview;

  const lines = ((b?.other_charges as Json[] | undefined) ?? []);
  const cap = (() => {
    if (!b) return null;
    if (f.against === "OTHER_CHARGE") {
      const l = lines.find((x) => x.line_id === f.line);
      return l ? { room: n(l.total) - n(l.paid), label: String(l.name) } : null;
    }
    const agreed = f.category === "Cash" ? n(b.cash_agreed) : n(b.account_agreed);
    const got = f.category === "Cash" ? n(s.cash_paid) : n(s.account_paid);
    return { room: agreed - got, label: `${shareLabel(f.category)} share` };
  })();
  const over = manual && !!cap && paise / 100 > cap.room;
  const bookedOn = String(b?.booking_date ?? "");
  const why = !f.modeId ? "Choose how the money came in" : !paise ? "Enter the amount"
    : over ? "The amount is more than what is open on this booking"
      : manual && f.against === "OTHER_CHARGE" && !f.line ? "Pick the other charge"
        : !isCash && !f.bankId ? "Pick the bank account the money went into"
          : mode?.requires_reference && !f.number.trim() ? `Enter the ${mode.name || "instrument"} reference number`
            : bookedOn && f.date < bookedOn ? "The date can't be before the booking date"
              : f.date > iso(new Date()) ? "The date can't be in the future" : null;

  const body = {
    booking_id: bid, against: f.against, payment_category: f.against === "FLAT_VALUE" ? f.category : null,
    other_charge_line_id: f.against === "OTHER_CHARGE" ? f.line : null, allocation: manual ? "manual" : "auto",
    amount: paise / 100, payment_date: f.date, payment_mode_id: f.modeId, bank_account_id: isCash ? null : f.bankId || null,
    remarks: f.remarks.trim() || null, instrument: isCash ? null : { number: f.number.trim() || null, date: null, bank_name: f.instBank.trim() || null },
  };
  const inFlight = useRef(false);
  const save = async () => {
    if (inFlight.current) return; // no double submit: a second tap while the PIN or the send is open does nothing
    inFlight.current = true;
    setErr(null);
    const out = await runWrite<Json>({ id: `pay-${bid}`, path: "/sales/payments", body, pin: true }, { writer, askPin, onStatus: setStatus });
    inFlight.current = false;
    setStatus(null);
    if (out.ok) {
      setDone(out.data);
      setStep("done");
    } else if (out.kind !== "pin-cancelled") setErr(out.text);
  };

  return (
    <KeyboardAvoidingView style={styles.screen} behavior={Platform.OS === "ios" ? "padding" : "height"} testID="pay-screen">
      <LiquidBackground still />
      <Header title={step === "done" ? "Received" : "Record payment"} sub={b ? `${b.booking_number} · ${b.customer_name}` : undefined}
        onBack={() => (step === "summary" ? setStep("form") : router.back())} testID="pay-header" />
      <ScrollView contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + 32 }]} keyboardShouldPersistTaps="handled">
        {note && <Text style={styles.note} testID="pay-note">{note}</Text>}
        {!b && !note && <PulseDots color="#B79CFF" testID="pay-loading" />}
        {step === "form" && b && (
          <>
            <View style={styles.form} testID="pay-form">
              <Text style={styles.formLabel}>How the money came in</Text>
              <View style={styles.row}>
                {modes.map((m) => <Chip key={m.id} label={m.name} active={f.modeId === m.id} onPress={() => pickMode(m)} testID={`pay-mode-${m.code}`} />)}
              </View>
              {!modes.length && <Text style={styles.note} testID="pay-modes-empty">Reading the payment modes… If none appear, they are not set up on the website yet.</Text>}
              {!!mode && !isCash && (
                <>
                  <Text style={styles.formLabel}>Bank account</Text>
                  <View style={styles.row}>
                    {banks.map((x) => <Chip key={x.id} label={`${x.bank_name} ${x.account_number_masked ?? ""}`.trim()} active={f.bankId === x.id} onPress={() => set({ bankId: x.id })} testID={`pay-bank-${x.id}`} />)}
                  </View>
                </>
              )}
              {needsInst && (
                <>
                  <TextInput value={f.number} onChangeText={(v) => set({ number: v })} placeholder={`${mode?.name} reference number`} placeholderTextColor="#6B7280" style={styles.input} testID="pay-reference" />
                  <TextInput value={f.instBank} onChangeText={(v) => set({ instBank: v })} placeholder="Drawn on bank (optional)" placeholderTextColor="#6B7280" style={styles.input} testID="pay-inst-bank" />
                </>
              )}
              <Text style={styles.formLabel}>Amount (₹)</Text>
              <TextInput value={f.amount} onChangeText={(v) => set({ amount: v })} keyboardType="decimal-pad" placeholder="0" placeholderTextColor="#6B7280" style={styles.input} testID="pay-amount" />
              <Button label={`Payment date ${f.date}`} kind="quiet" onPress={() => setWheel(true)} testID="pay-date" />
              <TextInput value={f.remarks} onChangeText={(v) => set({ remarks: v })} placeholder="Note (optional)" placeholderTextColor="#6B7280" style={styles.input} testID="pay-remarks" />
            </View>
            <Glass style={styles.box} testID="pay-allocation">
              <View style={styles.row}>
                <Chip label="Auto (server)" active={!manual} onPress={() => setManual(false)} testID="pay-auto" />
                <Chip label="Manual" active={manual} onPress={() => setManual(true)} testID="pay-manual" />
              </View>
              {manual ? (
                <>
                  <View style={styles.row}>
                    <Chip label="Flat value" active={f.against === "FLAT_VALUE"} onPress={() => set({ against: "FLAT_VALUE" })} testID="pay-against-flat" />
                    {lines.length > 0 && <Chip label="Other charge" active={f.against === "OTHER_CHARGE"} onPress={() => set({ against: "OTHER_CHARGE" })} testID="pay-against-other" />}
                  </View>
                  <View style={styles.row}>
                    {f.against === "FLAT_VALUE"
                      ? ["Cash", "Account"].filter((c) => c === "Account" || typeof b.cash_agreed === "number").map((c) => (
                          <Chip key={c} label={shareLabel(c)} active={f.category === c} onPress={() => set({ category: c })} testID={`pay-share-${c.toLowerCase()}`} />
                        ))
                      : lines.map((l) => <Chip key={String(l.line_id)} label={String(l.name)} active={f.line === l.line_id} onPress={() => set({ line: String(l.line_id) })} testID={`pay-line-${l.line_id}`} />)}
                  </View>
                  {cap && <Text style={styles.muted} testID="pay-room">{`${cap.label}: ${money(Math.round(cap.room * 100))} open`}</Text>}
                </>
              ) : shownPreview ? (
                <View testID="pay-preview">
                  {shownPreview.allocations.map((a, i) => (
                    <View key={`${a.demand_id ?? a.line_id ?? a.kind}-${i}`} style={styles.line} testID={`pay-preview-${i}`}>
                      <Text style={styles.k}>{`${a.demand_number ? `${a.demand_number} · ` : ""}${a.name ?? a.kind}`}</Text>
                      <Text style={styles.v}>{money(a.amount_paise)}</Text>
                    </View>
                  ))}
                  {typeof shownPreview.open_total_paise === "number" && <Text style={styles.muted} testID="pay-preview-open">{`Open on this booking ${money(shownPreview.open_total_paise)}`}</Text>}
                </View>
              ) : <Text style={styles.muted}>Pick the mode and amount to see where it goes.</Text>}
            </Glass>
            {why && <Text style={styles.note} testID="pay-why">{why}</Text>}
            <Button label="Review" kind={why ? "quiet" : "primary"} onPress={() => !why && setStep("summary")} testID="pay-review" />
          </>
        )}
        {step === "summary" && b && (
          <Glass style={styles.box} testID="pay-summary">
            {[["Booking", String(b.booking_number)], ["Mode", mode?.name ?? ""], ["Amount", money(paise)], ["Date", f.date],
              ["Allocation", manual ? (f.against === "FLAT_VALUE" ? `Manual · ${shareLabel(f.category)} share` : `Manual · ${cap?.label ?? ""}`) : "Auto (server)"],
              ...(isCash ? [] : [["Bank", banks.find((x) => x.id === f.bankId)?.bank_name ?? ""], ["Reference", f.number || "—"]])].map(([k, v]) => (
              <View key={k} style={styles.line}><Text style={styles.k}>{k}</Text><Text style={styles.v}>{v}</Text></View>
            ))}
            {status?.kind === "checking" && <Text style={styles.muted} testID="pay-checking">Checking…</Text>}
            {status?.kind === "busy" && <Text style={styles.muted} testID="pay-busy">{status.text}</Text>}
            {err && <Text style={styles.err} testID="pay-error">{err}</Text>}
            <Button label="Record with PIN" busy={!!status} onPress={() => void save()} testID="pay-confirm" />
          </Glass>
        )}
        {step === "done" && done && (
          <>
            <Glass style={styles.box} testID="pay-done">
              <Text style={styles.big}>Received ✓</Text>
              <Text style={styles.v} testID="pay-receipt-number">{String(done.receipt_number ?? "")}</Text>
              <Text style={styles.muted}>{`${money(paise)} · ${f.date} · ${String(done.status ?? "")}`}</Text>
            </Glass>
            <Documents docs={[{ key: `receipt-${done.id}`, label: `Receipt ${done.receipt_number}`, body: { kind: "receipt", payment_id: done.id }, file: `receipt-${done.receipt_number}` }]} registerNote={null} />
            <Button label="Back to the booking" kind="quiet" onPress={() => router.back()} testID="pay-back" />
          </>
        )}
      </ScrollView>
      {wheel && <WheelSheet label="Payment date" value={f.date} onClose={() => setWheel(false)} onPick={(v) => { set({ date: v }); setWheel(false); }} testID="pay-date-wheel" />}
      {sheet}
    </KeyboardAvoidingView>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, gap: 14, maxWidth: 760, width: "100%", alignSelf: "center" },
    box: { borderRadius: 20, padding: 16, gap: 10 },
    label: { color: c.onGlass, fontSize: 15, fontWeight: "800" },
    form: { gap: 10 }, // inputs sit on the page, not on the glass (as in the AP-BK price step)
    formLabel: { color: c.onBg, fontSize: 15, fontWeight: "800" },
    row: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
    input: { minHeight: 48, borderRadius: 14, borderWidth: 1, borderColor: c.ringTrack, paddingHorizontal: 14, color: "#0B1030", backgroundColor: "#FFFFFF", fontSize: 16 },
    muted: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    note: { color: c.onBg, fontSize: 14, fontWeight: "700" },
    err: { color: c.error, fontSize: 14, fontWeight: "700" },
    line: { flexDirection: "row", justifyContent: "space-between", gap: 12, paddingVertical: 4 },
    k: { color: c.onGlassMuted, fontSize: 14, fontWeight: "700", flexShrink: 1 },
    v: { color: c.onGlass, fontSize: 14, fontWeight: "800", textAlign: "right" },
    big: { color: c.onGlass, fontSize: 24, fontWeight: "800" },
  }),
);
