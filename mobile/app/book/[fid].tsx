// AP-BK (P22–P24): the booking wizard — Who → Price & Plan → Confirm. The draft is memory only and is wiped (the
// wizard remounts empty) on lock / unlink / any end of "inside", after > 5 min in the background, or on leaving.
import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useRef, useState } from "react";
import { AppState, KeyboardAvoidingView, Platform, ScrollView, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { emptyDraft, type Draft } from "@/src/book/draft";
import { fromRupees, parsePaise } from "@/src/book/money";
import { type Price, priceBody, PriceStep } from "@/src/book/Price";
import { useStyles as useWhoStyles, WhoStep } from "@/src/book/Who";
import { WEBSITE } from "@/src/config";
import { deliverFile } from "@/src/files";
import { money } from "@/src/format";
import { PulseDots, useHideBar } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { postRead } from "@/src/sales/model";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Button, Header } from "@/src/ui";
import { runWrite, type Status as WriteStatus } from "@/src/write/client";
import { usePinConfirm } from "@/src/write/PinSheet";

const AWAY_MS = 5 * 60 * 1000;
const STEPS = ["Who", "Price & Plan", "Confirm"];

export default function BookRoute() {
  const { phase } = useSession();
  const { fid } = useLocalSearchParams<{ fid: string }>();
  const [epoch, setEpoch] = useState(0);
  const away = useRef<number | null>(null);
  const [seen, setSeen] = useState(phase);
  if (seen !== phase) {
    setSeen(phase);
    if (phase !== "inside") setEpoch((e) => e + 1); // lock / unlink / cover: the draft goes
  }
  useEffect(() => {
    const sub = AppState.addEventListener("change", (s) => {
      if (s !== "active") away.current = Date.now();
      else if (away.current && Date.now() - away.current > AWAY_MS) setEpoch((e) => e + 1);
    });
    return () => sub.remove();
  }, []);
  return <Wizard key={`${fid}-${epoch}`} />; // AP-FIX1: another flat on the same screen starts a fresh wizard
}

function Wizard() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const ws = useWhoStyles();
  const { fid, number } = useLocalSearchParams<{ fid: string; number?: string }>();
  const { writer, request } = useSession();
  const { askPin, sheet } = usePinConfirm("confirm this booking");
  // AP-Q2 (REQ-1745): opened by a direct link (no flat number from the grid) → the flat's own read names it
  const [readNo, setReadNo] = useState<string | null>(null);
  useEffect(() => {
    if (number) return;
    void request<{ flat_number?: string }>(`/sales/flats/${fid}/card`).then((r) => r.ok && setReadNo(r.data.flat_number ?? null));
  }, [fid, number, request]);
  useHideBar(); // no tab can pull the screen away mid-booking
  const [step, setStep] = useState(0);
  const [d, setD] = useState<Draft>(emptyDraft);
  const set = useCallback((p: Partial<Draft>) => setD((x) => ({ ...x, ...p })), []);
  const [price, setPriceState] = useState<Price | null>(null);
  const [priceNote, setPriceNote] = useState<string | null>(null);
  const setPrice = useCallback((p: Price | null, n?: string) => {
    setPriceState(p);
    setPriceNote(n ?? null);
  }, []);
  const [status, setStatus] = useState<WriteStatus | null>(null);
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState<{ id: string; booking_number: string } | null>(null);
  const [err, setErr] = useState<{ text: string; taken: boolean } | null>(null);
  const [fileNote, setFileNote] = useState<string | null>(null);
  const tapped = useRef(false);
  const agreed = parsePaise(d.agreed);
  // Below list → a reason is needed, judged from the typed value at once (not from the next preview answer).
  const below = !!price?.flat && agreed != null && agreed < fromRupees(price.flat.value);
  const why =
    step === 0
      ? !d.who ? "Pick or add the customer" : null
      : step === 1
        ? !price ? priceNote ?? "Waiting for the price" : agreed == null ? "Enter the agreed flat value"
          : below && d.reason.trim().length < 2 ? "Enter the discount reason"
          : !d.planId && !d.noPlans ? "Pick the payment plan" : null
        : null;
  const confirm = async () => {
    if (tapped.current || !d.who || !price) return; // REQ-1661: a second tap does nothing
    tapped.current = true;
    setBusy(true);
    setErr(null);
    const body = {
      flat_id: fid,
      customer_id: d.who.id,
      booking_date: d.date,
      payment_plan_id: d.planId,
      sales_user_id: d.salesUserId,
      discount_reason: below ? d.reason.trim() : null,
      broker_name: d.broker.trim() || null,
      remarks: d.remarks.trim() || null,
      parking_slot_ids: d.slots,
      co_applicants: d.co.filter((c) => c.name.trim()).map((c) => ({ name: c.name.trim(), relation: c.relation, phone: c.phone.replace(/\D/g, "") || null })),
      price: priceBody(d, price.flat ? fromRupees(price.flat.value) : null, price, "p5" in price),
    };
    const out = await runWrite<{ id: string; booking_number: string }>(
      { id: `booking-${fid}`, path: "/sales/bookings", body, pin: true },
      { writer, askPin, onStatus: setStatus },
    );
    setBusy(false);
    setStatus(null);
    tapped.current = false;
    if (out.ok) return setDone(out.data);
    const code = "code" in out ? (out.code ?? "") : "";
    const taken = ["FLAT_NOT_AVAILABLE", "BOOKING_BUSY", "FLAT_HELD_BY_OTHER", "CONFLICT_RETRY"].includes(code) || ("status" in out && out.status === 409);
    setErr({ text: code === "FLAT_NOT_AVAILABLE" || ("status" in out && out.status === 409 && code !== "FLAT_HELD_BY_OTHER") ? "This flat was just taken." : out.text, taken });
  };
  const allotment = async () => {
    setFileNote(null);
    const r = await postRead<{ file: string }>(writer, "/sales/documents/request", { kind: "allotment", booking_id: done!.id });
    if (!r.ok) return setFileNote(r.text);
    const token = writer.token();
    if (!token) return;
    const o = await deliverFile({ url: `${WEBSITE}${r.data.file}`, name: `Allotment-${done!.booking_number}.pdf`, mime: "application/pdf", endsAt: Date.now() + 120000 }, token, false);
    setFileNote(o.ok ? o.note : "The PDF could not be opened. Try again.");
  };
  return (
    <View style={styles.screen} testID="book-screen">
      <LiquidBackground still />
      {/* AP-Q5 (REQ-1790): a direct link names the flat from the same flat read as the Confirm "Flat" line */}
      <Header title={done ? "Booked" : `Book ${number ?? readNo ?? ""}`.trim()} sub={done ? undefined : `Step ${step + 1} of 3 · ${STEPS[step]}`} onBack={() => (done || step === 0 ? router.back() : setStep(step - 1))} testID="book-header" />
      <KeyboardAvoidingView behavior={Platform.OS === "ios" ? "padding" : "height"} style={{ flex: 1 }}>
        <ScrollView contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + 120 }]} keyboardShouldPersistTaps="handled">
          {done ? (
            <Glass style={ws.box} testID="book-done">
              <Text style={styles.done}>Booked ✓</Text>
              <Text style={ws.big} testID="book-done-number">{done.booking_number}</Text>
              <Button label="Open allotment PDF" onPress={() => void allotment()} testID="book-done-allotment" />
              {fileNote && <Text style={ws.note} testID="book-done-file-note">{fileNote}</Text>}
              <Button label="Done" kind="quiet" onPress={() => router.back()} testID="book-done-close" />
            </Glass>
          ) : (
            <>
              {step === 0 && <WhoStep d={d} set={set} askPin={askPin} />}
              {step === 1 && <PriceStep fid={fid} d={d} set={set} price={price} setPrice={setPrice} />}
              {step === 2 && price && (
                <Glass style={ws.box} testID="book-summary">
                  <Line k="Flat" v={number ?? readNo ?? ""} testID="book-sum-flat" />
                  <Line k="Customer" v={d.who?.name ?? ""} />
                  {d.co.filter((c) => c.name.trim()).map((c, i) => <Line key={i} k={`Co-applicant (${c.relation})`} v={c.name} />)}
                  {/* AP-FIX1: the website's Confirm figures, from the 3j-v2 price answer (total_before_gst, total_gst, total_deal_value) */}
                  <Line k="Total (before GST)" v={money(fromRupees(Number(price.total_before_gst ?? 0)))} testID="book-sum-total-before-gst" />
                  <Line k="GST" v={money(fromRupees(Number(price.total_gst ?? 0)))} testID="book-sum-gst" />
                  <Line k="Total final value" v={money(fromRupees(Number(price.total_deal_value ?? 0)))} testID="book-sum-total-final" />
                  <Line k="Booking date" v={d.date} />
                  {status?.kind === "checking" && <Text style={ws.note} testID="book-checking">Checking…</Text>}
                  {status?.kind === "busy" && <Text style={ws.note}>{`Busy, trying again in ${status.seconds} s.`}</Text>}
                  {busy && <PulseDots color="#B79CFF" testID="book-busy" />}
                  {err && <Text style={ws.note} testID="book-error">{err.text}</Text>}
                  {err?.taken ? (
                    <Button label="Back to the building" onPress={() => router.back()} testID="book-back-grid" />
                  ) : (
                    <Button label="Confirm with PIN" busy={busy} onPress={() => void confirm()} testID="book-confirm" />
                  )}
                </Glass>
              )}
              {why && <Text style={ws.why} testID="book-why">{why}</Text>}
              {step < 2 && <Button label="Next" onPress={() => !why && setStep(step + 1)} testID="book-next" />}
            </>
          )}
        </ScrollView>
      </KeyboardAvoidingView>
      {sheet}
    </View>
  );
}

function Line({ k, v, testID }: { k: string; v: string; testID?: string }) {
  const ws = useWhoStyles();
  return (
    <View style={ws.row}>
      <Text style={[ws.muted, { flex: 1 }]}>{k}</Text>
      <Text style={ws.value} testID={testID}>{v}</Text>
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, paddingTop: 8, gap: 14, maxWidth: 760, width: "100%", alignSelf: "center" },
    done: { color: c.onGlass, fontSize: 28, fontWeight: "800" },
  }),
);
