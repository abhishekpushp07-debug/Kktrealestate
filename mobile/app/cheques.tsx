// AP-PY (P26): Cheques in hand — GET /payments/cheques-in-hand (the website's pending instruments, parts joined) →
// Clear / Bounce (reason) / Reverse (reason), each through the write client with a fresh PIN and one key. The row then
// shows the state the server answered. Routes decide who sees and does what (403 → plain words).
import { useRouter } from "expo-router";
import { useCallback, useEffect, useState } from "react";
import { FlatList, RefreshControl, StyleSheet, Text, TextInput, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { getAll, textOf } from "@/src/bookings/data";
import { dayText, money } from "@/src/format";
import { Skeleton } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Button, Header } from "@/src/ui";
import { runWrite, type Status } from "@/src/write/client";
import { usePinConfirm } from "@/src/write/PinSheet";

type Json = Record<string, unknown>;
type Act = "clear" | "bounce" | "reverse";
const DONE: Record<Act, string> = { clear: "Cleared", bounce: "Bounced", reverse: "Reversed" };

export default function Cheques() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { request } = useSession();
  const [items, setItems] = useState<Json[] | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const load = useCallback(async () => {
    const r = await getAll<{ items: Json[] }>(request, "/sales/payments/cheques-in-hand", ["items"]);
    setBusy(false);
    if (r.ok) {
      setItems(r.data.items);
      setNote(null);
    } else setNote(r.reaction.kind === "denied" ? "You don't have access to cheques in hand." : textOf(r.reaction));
  }, [request]);
  useEffect(() => {
    const t = setTimeout(() => void load(), 0);
    return () => clearTimeout(t);
  }, [load]);
  return (
    <View style={styles.screen} testID="cheques-screen">
      <LiquidBackground still />
      <Header title="Cheques in hand" sub={items ? `${items.length} pending` : undefined} onBack={() => router.back()} testID="cheques-header" />
      <FlatList
        data={items ?? []}
        keyExtractor={(p) => String(p.id)}
        renderItem={({ item }) => <ChequeRow p={item} />}
        refreshControl={<RefreshControl refreshing={busy} onRefresh={() => { setBusy(true); void load(); }} tintColor="#B79CFF" />}
        contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + 32 }]}
        ListHeaderComponent={
          <View style={styles.gap}>
            {note && <Text style={styles.note} testID="cheques-note">{note}</Text>}
            {!items && !note && [0, 1, 2].map((i) => <Skeleton key={i} style={styles.skel} />)}
            {items && !items.length && <Text style={styles.note} testID="cheques-empty">No cheques in hand.</Text>}
          </View>
        }
      />
    </View>
  );
}

function ChequeRow({ p }: { p: Json }) {
  const styles = useStyles();
  const { writer } = useSession();
  const { askPin, sheet } = usePinConfirm("change this cheque");
  const [why, setWhy] = useState<Act | null>(null);
  const [reason, setReason] = useState("");
  const [status, setStatus] = useState<Status | null>(null);
  const [state, setState] = useState(String(p.status ?? "Pending"));
  const [msg, setMsg] = useState<string | null>(null);
  const inst = (p.instrument ?? {}) as Json;
  const go = async (a: Act) => {
    if (status) return;
    if (a !== "clear" && reason.trim().length < 3) return setMsg("Give a reason (at least 3 letters).");
    setMsg(null);
    const out = await runWrite<Json>(
      { id: `cheque-${a}-${p.id}`, path: `/sales/payments/${p.id}/${a}`, body: a === "clear" ? {} : { reason: reason.trim() }, pin: true },
      { writer, askPin, onStatus: setStatus },
    );
    setStatus(null);
    if (out.ok) {
      setState(String(out.data.status ?? DONE[a]));
      setWhy(null);
    } else if (out.kind !== "pin-cancelled") setMsg(out.text);
  };
  const id = String(p.receipt_number ?? p.id);
  return (
    <Glass style={styles.card} testID={`cheque-${id}`}>
      <View style={styles.line}>
        <Text style={styles.name} numberOfLines={1}>{String(p.customer_name ?? p.booking_number ?? "")}</Text>
        <Text style={styles.v}>{money(Number(p.amount_paise ?? 0))}</Text>
      </View>
      <Text style={styles.muted}>{[p.receipt_number, p.booking_number, p.payment_mode_name, inst.number, inst.bank_name, dayText(p.payment_date as string)].filter(Boolean).join(" · ")}</Text>
      <Text style={styles.state} testID={`cheque-${id}-state`}>{state}</Text>
      {state === "Pending" && (
        <>
          <View style={styles.row}>
            <Button label="Clear" kind="quiet" busy={!!status && !why} onPress={() => void go("clear")} testID={`cheque-${id}-clear`} />
            <Button label="Bounce" kind="quiet" onPress={() => setWhy(why === "bounce" ? null : "bounce")} testID={`cheque-${id}-bounce`} />
            <Button label="Reverse" kind="quiet" onPress={() => setWhy(why === "reverse" ? null : "reverse")} testID={`cheque-${id}-reverse`} />
          </View>
          {why && (
            <>
              <TextInput value={reason} onChangeText={setReason} placeholder={`Why ${why === "bounce" ? "it bounced" : "reverse it"}`} placeholderTextColor="#6B7280" style={styles.input} testID={`cheque-${id}-reason`} />
              <Button label={why === "bounce" ? "Bounce with PIN" : "Reverse with PIN"} kind="danger" busy={!!status} onPress={() => void go(why)} testID={`cheque-${id}-confirm`} />
            </>
          )}
        </>
      )}
      {status?.kind === "checking" && <Text style={styles.muted} testID={`cheque-${id}-checking`}>Checking…</Text>}
      {msg && <Text style={styles.err} testID={`cheque-${id}-error`}>{msg}</Text>}
      {sheet}
    </Glass>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, gap: 12, maxWidth: 760, width: "100%", alignSelf: "center" },
    gap: { gap: 12 },
    note: { color: c.onBg, fontSize: 14, fontWeight: "700" },
    skel: { height: 120, borderRadius: 20 },
    card: { borderRadius: 20, padding: 16, gap: 8 },
    line: { flexDirection: "row", justifyContent: "space-between", gap: 12 },
    name: { color: c.onGlass, fontSize: 17, fontWeight: "800", flexShrink: 1 },
    v: { color: c.onGlass, fontSize: 16, fontWeight: "800" },
    muted: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    state: { color: c.onGlass, fontSize: 14, fontWeight: "800" },
    row: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
    input: { minHeight: 48, borderRadius: 14, borderWidth: 1, borderColor: c.ringTrack, paddingHorizontal: 14, color: "#0B1030", backgroundColor: "#FFFFFF", fontSize: 16 },
    err: { color: c.error, fontSize: 14, fontWeight: "700" },
  }),
);
