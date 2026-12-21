// AP-PR (P21, staff side): one flat's card. GET /card (the website's flat card for this person), POST /price
// (the website's booking price at P5 = 0: its P5 rows appear only when the server returns them to this person),
// Hold / Release / Undo through the write client (one Idempotency-Key per tap; the PIN sheet if the server wants a
// stamp), "Book this flat" shown but not yet available, and the way into Present mode for this tower.
import { useRouter } from "expo-router";
import { useCallback, useEffect, useState } from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";

import { useAccent } from "../accents";
import { money } from "../format";
import { PulseDots, Sheet } from "../kit";
import { Glass } from "../motion";
import { usePresent } from "../present";
import { useSession } from "../session";
import { makeStyles } from "../theme";
import { Button, Chip } from "../ui";
import { useDoneFlash } from "../ui/liquid/Controls";
import { runWrite } from "../write/client";
import { usePinConfirm } from "../write/PinSheet";
import { type Grid, type GridFlat, postRead, rupeesOf, STATUS } from "./model";

type Card = {
  id: string; flat_number: string; floor_label?: string; tower?: string; flat_type_code?: string; facing?: string;
  is_corner?: boolean; status: string; version?: number; area?: number; price_paise?: number;
};
type Price = Record<string, unknown>;
type Undo = { token: string; until: number };
const PRICE_ROWS: [string, string][] = [
  ["flat_after_discount", "Flat value"],
  ["others_total", "Other charges"],
  ["total_before_gst", "Total before GST"],
  ["p5", "P5 mode"],
  ["account", "Account"],
  ["total_gst", "GST"],
  ["total_agreement_value", "Agreement value"],
  ["total_p5", "P5 total"],
  ["total_deal_value", "Total deal value"],
];
const DAYS = [1, 3, 7];

export function FlatSheet({ flat, grid, onClose, onChanged }: {
  flat: GridFlat; grid: Grid; onClose: () => void; onChanged: () => void;
}) {
  const styles = useStyles();
  const router = useRouter();
  const acc = useAccent("sales");
  const present = usePresent();
  const { request, writer } = useSession();
  const { askPin, sheet } = usePinConfirm("confirm this change");
  const [card, setCard] = useState<Card | null>(null);
  const [price, setPrice] = useState<Price | null>(null);
  const [priceNote, setPriceNote] = useState<string | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const [form, setForm] = useState(false);
  const [reasons, setReasons] = useState<{ id: string; name: string }[]>([]);
  const [reason, setReason] = useState<string | null>(null);
  const [days, setDays] = useState(3);
  const [busy, setBusy] = useState(false);
  const { done, flash } = useDoneFlash(); // AP-UI7b (REQ-1843)
  const [undo, setUndo] = useState<Undo | null>(null);
  // Q-1603: the answers mount after the sheet's opening spring, not in the middle of it.
  const [settled, setSettled] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setSettled(true), 320);
    return () => clearTimeout(t);
  }, []);
  const loadCard = useCallback(async () => {
    const r = await request<Card>(`/sales/flats/${flat.id}/card`);
    if (r.ok) setCard(r.data);
    else setNote("text" in r.reaction ? r.reaction.text : "Not loaded. Check the connection and try again.");
  }, [request, flat.id]);
  useEffect(() => {
    void request<Card>(`/sales/flats/${flat.id}/card`).then((r) =>
      r.ok ? setCard(r.data) : setNote("text" in r.reaction ? r.reaction.text : "Not loaded. Check the connection and try again."),
    );
    void postRead<Price>(writer, `/sales/flats/${flat.id}/price`, { p5: 0 }).then((r) =>
      r.ok ? setPrice(r.data) : setPriceNote(r.text),
    );
  }, [request, writer, flat.id]);
  useEffect(() => {
    if (!undo) return;
    const t = setTimeout(() => setUndo(null), Math.max(0, undo.until - Date.now())); // the website's undo window
    return () => clearTimeout(t);
  }, [undo]);
  const openForm = async () => {
    setForm(true);
    const r = await request<{ items: { id: string; name: string }[] }>("/sales/hold-reasons?page_size=100");
    if (r.ok) {
      setReasons(r.data.items);
      setReason((x) => x ?? r.data.items[0]?.id ?? null);
    }
  };
  const write = async (verb: "hold" | "release" | "undo", body: object) => {
    setBusy(true);
    setNote(null);
    const out = await runWrite<{ undo_token?: string; undo_expires_at?: string }>(
      { id: `${verb}-${flat.id}`, path: `/sales/flats/${flat.id}/${verb}`, body },
      { writer, askPin },
    );
    setBusy(false);
    if (!out.ok) return setNote(out.text);
    await flash(verb); // the server said yes: a short ✓ on the pressed button, then the same next step
    setForm(false);
    const t = out.data.undo_token;
    setUndo(verb !== "undo" && t ? { token: t, until: Date.parse(out.data.undo_expires_at ?? "") || Date.now() + 60000 } : null);
    setNote(verb === "hold" ? "Held." : verb === "release" ? "Released." : "Undone.");
    await loadCard();
    onChanged();
  };
  const s = STATUS[card?.status ?? flat.status] ?? STATUS.Blocked;
  const toPresent = () => {
    present.enter(
      {
        id: grid.block.id,
        name: grid.block.name,
        positions: grid.positions,
        floors: grid.floors.map((f) => ({
          label: f.label,
          flats: f.flats.map((x) => ({ id: x.id, flat_number: x.flat_number, position: x.position })),
        })),
      },
      flat.id,
    );
    onClose();
    router.push("/present");
  };
  return (
    <Sheet onClose={onClose} testID="sales-flat-sheet">
      <ScrollView contentContainerStyle={styles.body}>
        <View style={styles.head}>
          <Text style={styles.title} testID="sales-flat-number">{card?.flat_number ?? flat.flat_number}</Text>
          <View style={[styles.pill, { backgroundColor: s.color }]}>
            <Text style={[styles.pillText, { color: s.ink }]} testID="sales-flat-status">{card?.status ?? flat.status}</Text>
          </View>
        </View>
        {(!card || !settled) && !note && <PulseDots color="#B79CFF" testID="sales-flat-loading" />}
        {card && settled && (
          <Glass style={styles.box} testID="sales-flat-facts">
            <Fact k="Tower" v={card.tower} id="tower" />
            <Fact k="Floor" v={card.floor_label} id="floor" />
            <Fact k="Type" v={card.flat_type_code} id="type" />
            <Fact k="Area" v={card.area != null ? `${card.area} sq ft` : null} id="area" />
            <Fact k="Facing" v={card.facing ? `${card.facing}${card.is_corner ? " · corner" : ""}` : null} id="facing" />
            <Fact k="List price" v={card.price_paise != null ? money(card.price_paise) : null} id="list-price" />
          </Glass>
        )}
        {price && settled && (
          <Glass style={styles.box} testID="sales-flat-price">
            {PRICE_ROWS.filter(([k]) => typeof price[k] === "number").map(([k, label]) => (
              <Fact key={k} k={label} v={money(rupeesOf(price[k] as number))} id={`price-${k.replace(/_/g, "-")}`} />
            ))}
          </Glass>
        )}
        {priceNote && <Text style={styles.note} testID="sales-flat-price-note">{priceNote}</Text>}
        {note && <Text style={styles.note} testID="sales-flat-note">{note}</Text>}
        {form && (
          <Glass style={styles.box} testID="sales-hold-form">
            <Text style={styles.label}>Reason</Text>
            <View style={styles.chips}>
              {reasons.map((r) => (
                <Chip key={r.id} label={r.name} active={reason === r.id} onPress={() => setReason(r.id)} testID={`sales-hold-reason-${r.id}`} />
              ))}
            </View>
            <Text style={styles.label}>Hold for</Text>
            <View style={styles.chips}>
              {DAYS.map((d) => (
                <Chip key={d} label={`${d} day${d > 1 ? "s" : ""}`} active={days === d} onPress={() => setDays(d)} testID={`sales-hold-days-${d}`} />
              ))}
            </View>
            <Button label="Confirm hold" tint={[acc.a, acc.a]} busy={busy} done={done === "hold"} onPress={() => void write("hold", { reason_id: reason, hold_days: days, version: card?.version })} testID="sales-hold-confirm" />
          </Glass>
        )}
        <View style={styles.actions}>
          {card?.status === "Available" && !form && (
            <Button label="Hold" kind="quiet" onPress={() => void openForm()} testID="sales-hold-button" />
          )}
          {card?.status === "Hold" && (
            <Button label="Release" kind="quiet" busy={busy} done={done === "release"} onPress={() => void write("release", { version: card.version })} testID="sales-release-button" />
          )}
          {undo && (
            <Button label="Undo" kind="quiet" busy={busy} done={done === "undo"} onPress={() => void write("undo", { token: undo.token })} testID="sales-undo-button" />
          )}
          <Button label="Present to customer" onPress={toPresent} testID="sales-present-button" />
        </View>
        {/* AP-BK: the wizard; the server decides who may book (a refusal shows its own plain message). */}
        {card?.status === "Available" && price && (
          <Button
            label="Book this flat"
            onPress={() => {
              onClose();
              router.push({ pathname: "/book/[fid]", params: { fid: flat.id, number: card.flat_number } });
            }}
            testID="sales-book-button"
          />
        )}
      </ScrollView>
      {sheet}
    </Sheet>
  );
}

function Fact({ k, v, id }: { k: string; v?: string | null; id: string }) {
  const styles = useStyles();
  if (v == null || v === "") return null;
  return (
    <View style={styles.fact}>
      <Text style={styles.factK}>{k}</Text>
      <Text style={styles.factV} testID={`sales-flat-${id}`}>{v}</Text>
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    body: { paddingHorizontal: 20, paddingBottom: 24, gap: 12 },
    head: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 12 },
    title: { color: c.onGlass, fontSize: 24, fontWeight: "800" },
    pill: { borderRadius: 14, paddingHorizontal: 12, paddingVertical: 6 },
    pillText: { fontSize: 13, fontWeight: "800" },
    box: { borderRadius: 20, padding: 16, gap: 8 },
    fact: { flexDirection: "row", justifyContent: "space-between", gap: 12 },
    factK: { color: c.onGlassMuted, fontSize: 14, fontWeight: "600" },
    factV: { color: c.onGlass, fontSize: 14, fontWeight: "800", flexShrink: 1, textAlign: "right" },
    note: { color: c.onGlass, fontSize: 14, fontWeight: "600" },
    label: { color: c.onGlassMuted, fontSize: 13, fontWeight: "700" },
    chips: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
    actions: { flexDirection: "row", flexWrap: "wrap", gap: 10 },
    soon: { borderRadius: 18, padding: 14, minHeight: 48, borderWidth: 1, borderStyle: "dashed", borderColor: c.ringTrack },
    soonTitle: { color: c.onGlass, fontSize: 15, fontWeight: "800" },
    soonSub: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
  }),
);
