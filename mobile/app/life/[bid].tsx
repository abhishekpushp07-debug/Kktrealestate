// AP-LC (P28): one booking lifecycle action — form (the website's fields) → summary → PIN when the route takes a stamp
// → ONE Idempotency-Key per attempt (AP-W1 runWrite: drops say "Checking…" and resend the same key; 429 waits; a lock
// goes to the curtain) → the server's answer and number → the booking re-read. Opened from the booking's Actions
// (allowed by /actions), its waivers panel or its other charges (allowed by /me rights, the website's conditions).
// The form is component state only: a lock (the screen is removed) or leaving wipes it; a refusal keeps it.
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useRef, useState } from "react";
import { KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { parsePaise, rupees } from "@/src/book/money";
import { getAll } from "@/src/bookings/data";
import { WheelSheet } from "@/src/filters";
import { PulseDots, useHideBar } from "@/src/kit";
import { Done } from "@/src/life/Done";
import { Fields } from "@/src/life/Fields";
import { type Bank, type Ctx, type F, initial, type Kind, KINDS, type Mode, planOf, TITLE, today } from "@/src/life/plan";
import { Glass, LiquidBackground } from "@/src/motion";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Button, Header } from "@/src/ui";
import { runWrite, type Status } from "@/src/write/client";
import { usePinConfirm } from "@/src/write/PinSheet";

type Json = Record<string, unknown>;
type Q = { bid: string; k: string; wid?: string; line?: string };

export default function LifecycleRoute() {
  const q = useLocalSearchParams<Q>();
  const k = (KINDS as string[]).includes(q.k) ? (q.k as Kind) : null;
  if (!k) return null;
  return <Life key={`${q.bid}-${k}-${q.wid ?? ""}-${q.line ?? ""}`} bid={q.bid} k={k} wid={q.wid} lineId={q.line} />;
}

function Life({ bid, k, wid, lineId }: { bid: string; k: Kind; wid?: string; lineId?: string }) {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { request, writer, inside } = useSession();
  useHideBar();
  const [c, setC] = useState<Ctx | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const [f, setF] = useState<F | null>(null);
  const [preview, setPreview] = useState<Json | null>(null);
  const [wheel, setWheel] = useState<string | null>(null);
  const [step, setStep] = useState<"form" | "summary" | "done">("form");
  const [status, setStatus] = useState<Status | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [done, setDone] = useState<{ data: Json; after: Json | null; refund: Json | null; letters: Json[]; payRefund: boolean } | null>(null);
  const plan = c && f ? planOf(k, c, f) : null;
  const { askPin, sheet } = usePinConfirm(plan?.verb ?? "confirm");
  const set = (p: Partial<F>) => setF((o) => (o ? ({ ...o, ...p } as F) : o));
  const base = `/sales/bookings/${bid}`;

  useEffect(() => {
    void (async () => {
      const b = await request<Json>(base);
      if (!b.ok) return setNote("text" in b.reaction ? b.reaction.text : "This booking could not be opened. Check the connection and try again.");
      const [rf, md, bk, wv] = await Promise.all([
        k === "pay_refund" ? getAll<{ items: Json[] }>(request, `${base}/refunds`, ["items"]) : null,
        k === "pay_refund" ? request<{ items: Mode[] }>("/sales/payment-modes?page_size=100") : null,
        k === "pay_refund" ? request<{ items: Bank[] }>("/sales/bank-accounts?page_size=100") : null,
        k.startsWith("waiver_") && wid ? request<{ items: Json[] }>(`/sales/waivers?booking_id=${encodeURIComponent(bid)}`) : null,
      ]);
      const ctx: Ctx = {
        b: b.data, role: inside.me?.role ?? "",
        refunds: rf?.ok ? rf.data.items : [], modes: md?.ok ? md.data.items : [], banks: bk?.ok ? bk.data.items : [],
        waiver: wv?.ok ? (wv.data.items.find((x) => x.id === wid) ?? null) : null,
        line: ((b.data.other_charges as Json[] | undefined) ?? []).find((l) => l.line_id === lineId) ?? null,
        flat: null, other: null,
      };
      setC(ctx);
      setF(initial(k, ctx));
    })();
  }, [request, base, bid, k, wid, lineId, inside.me?.role]);

  // the website's live cancellation preview: 250 ms after the deduction changes (blank = the project policy)
  const deduction = f?.deduction ?? "";
  useEffect(() => {
    if (k !== "cancel" || !c) return;
    const d = parsePaise(deduction);
    if (deduction.trim() && d == null) return;
    const t = setTimeout(() => {
      void request<Json>(`${base}/cancellation-preview${deduction.trim() && d != null ? `?deduction=${rupees(d)}` : ""}`).then((r) => setPreview(r.ok ? r.data : null));
    }, 250);
    return () => clearTimeout(t);
  }, [k, c, deduction, base, request]);

  const inFlight = useRef(false);
  const save = async () => {
    if (!plan || inFlight.current) return; // a second tap while the PIN or the send is open does nothing
    inFlight.current = true;
    setErr(null);
    const id = `life-${k}-${wid ?? lineId ?? bid}`;
    const out = await runWrite<Json>({ id, path: plan.path, body: plan.body, pin: plan.pin }, { writer, askPin, onStatus: setStatus });
    inFlight.current = false;
    setStatus(null);
    if (!out.ok) return void (out.kind !== "pin-cancelled" && setErr(out.text));
    const money = k === "cancel" || k === "pay_refund";
    const [after, rf, ac, rg] = await Promise.all([
      request<Json>(base),
      k === "cancel" ? getAll<{ items: Json[] }>(request, `${base}/refunds`, ["items"]) : null,
      k === "cancel" ? request<{ actions: Record<string, string | null> }>(`${base}/actions`) : null,
      money ? request<{ items: Json[] }>(`/sales/documents/register?booking_id=${encodeURIComponent(bid)}`) : null,
    ]);
    const refund = rf?.ok ? (rf.data.items.find((x) => !x.parent_refund_id) ?? null) : null;
    // the website's next step after a cancel / refund: its Cancellation / Refund letter (a register document)
    const letters = rg?.ok ? rg.data.items.filter((x) => String(x.type_name ?? "").startsWith("Cancellation")) : [];
    setDone({ data: out.data, after: after.ok ? after.data : null, refund, letters, payRefund: !!ac?.ok && ac.data.actions.pay_refund === null });
    setStep("done");
  };

  const b = c?.b;
  return (
    <KeyboardAvoidingView style={styles.screen} behavior={Platform.OS === "ios" ? "padding" : "height"} testID="life-screen">
      <LiquidBackground still />
      <Header title={TITLE[k]} sub={b ? `${b.booking_number} · ${b.customer_name}` : undefined}
        onBack={() => (step === "summary" ? setStep("form") : router.back())} testID="life-header" />
      <ScrollView contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + 32 }]} keyboardShouldPersistTaps="handled" testID="life-scroll">
        {note && <Text style={styles.note} testID="life-note">{note}</Text>}
        {!c && !note && <PulseDots color="#B79CFF" testID="life-loading" />}
        {step === "form" && c && f && plan && (
          <View style={styles.form} testID={`life-form-${k}`}>
            <Fields k={k} c={c} f={f} set={set} wheel={setWheel} preview={preview} pick={(x) => setC((o) => (o ? { ...o, ...x } : o))} />
            {plan.why && <Text style={styles.note} testID="life-why">{plan.why}</Text>}
            {err && <Text style={styles.err} testID="life-form-error">{err}</Text>}
            <Button label="Review" kind={plan.why ? "quiet" : "primary"} onPress={() => !plan.why && setStep("summary")} testID="life-review" />
          </View>
        )}
        {step === "summary" && plan && (
          <Glass style={styles.box} testID={`life-summary-${k}`}>
            {plan.rows.map(([a, v]) => (
              <View key={a} style={styles.line}><Text style={styles.k}>{a}</Text><Text style={styles.v} testID={`life-summary-${a.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`}>{v}</Text></View>
            ))}
            {status?.kind === "checking" && <Text style={styles.muted} testID="life-checking">Checking…</Text>}
            {status?.kind === "busy" && <Text style={styles.muted} testID="life-busy">{`${status.text} (${status.seconds} s)`}</Text>}
            {err && <Text style={styles.err} testID="life-error">{err}</Text>}
            <Button label={plan.button} busy={!!status} onPress={() => void save()} testID="life-confirm" />
            {err && <Button label="Change the details" kind="quiet" onPress={() => setStep("form")} testID="life-edit" />}
          </Glass>
        )}
        {step === "done" && done && (
          <Done k={k} data={done.data} after={done.after} refund={done.refund} letters={done.letters} lineId={lineId} canPayRefund={done.payRefund}
            onPayRefund={() => router.replace({ pathname: "/life/[bid]", params: { bid, k: "pay_refund" } })} onBack={() => router.back()} />
        )}
      </ScrollView>
      {wheel && f && (
        <WheelSheet label={k === "pay_refund" ? "Paid on" : "Signed on"} value={f[wheel] || today()} onClose={() => setWheel(null)}
          onPick={(v) => { set({ [wheel]: v }); setWheel(null); }} testID="life-date" />
      )}
      {sheet}
    </KeyboardAvoidingView>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, gap: 14, maxWidth: 760, width: "100%", alignSelf: "center" },
    form: { gap: 12 },
    box: { borderRadius: 20, padding: 16, gap: 10 },
    note: { color: c.onBg, fontSize: 14, fontWeight: "700" },
    err: { color: c.error, fontSize: 14, fontWeight: "700" },
    muted: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    line: { flexDirection: "row", justifyContent: "space-between", gap: 12, paddingVertical: 4 },
    k: { color: c.onGlassMuted, fontSize: 14, fontWeight: "700", flexShrink: 1 },
    v: { color: c.onGlass, fontSize: 14, fontWeight: "800", textAlign: "right", flexShrink: 1 },
  }),
);
