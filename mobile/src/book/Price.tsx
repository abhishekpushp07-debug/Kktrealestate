// AP-BK step 2 (P23) "Price & Plan": the price route as the live breakdown (debounced 400 ms, one request in flight,
// the last inputs win), agreed price + discount reason, plan + schedule, parking, sales person, broker, date, remarks.
// P5 field and rows appear only when the server's answer carries P5 figures for this person.
import { useEffect, useRef, useState } from "react";
import { Text, TextInput, View } from "react-native";

import { WheelSheet } from "../filters";
import { money } from "../format";
import { PulseDots } from "../kit";
import { Glass } from "../motion";
import { postRead } from "../sales/model";
import { useSession } from "../session";
import { Button, Chip } from "../ui";
import type { Draft } from "./draft";
import { fromRupees, parsePaise, rupees } from "./money";
import { useStyles } from "./Who";

// The server's discount: { mode, rate, amount } in rupees (0 / absent = none).
export const discountOf = (p: Price | null): number =>
  p && typeof p.discount === "object" && p.discount ? Number((p.discount as { amount?: number }).amount ?? 0) : 0;
export type Price = Record<string, unknown> & {
  flat?: { value: number }; parking?: { value: number }; maintenance?: { value: number }; others_total?: number;
};
type Plan = { id: string; name: string; installments: { seq: number; name: string; percent: number | null }[] };
const ROWS: [string, string][] = [
  ["flat_after_discount", "Flat value"], ["others_total", "Other charges"],
  ["total_before_gst", "Total before GST"], ["p5", "P5 mode"], ["account", "Account"], ["total_gst", "GST"],
  ["total_agreement_value", "Agreement value"], ["total_p5", "P5 total"], ["total_deal_value", "Total deal value"],
];

// The PriceIn the server prices (and later books) with. List value comes from the server; discount = list − agreed.
export function priceBody(d: Draft, list: number | null, base: Price | null, p5On: boolean) {
  const agreed = parsePaise(d.agreed);
  const disc = list != null && agreed != null && agreed < list ? list - agreed : 0;
  return {
    discount_mode: "total",
    discount_total: rupees(disc),
    p5: p5On ? rupees(parsePaise(d.p5) ?? 0) : 0,
    ...(base?.flat
      ? { locked: { flat_value: base.flat.value, parking: base.parking?.value ?? 0, maintenance: base.maintenance?.value ?? 0, others_total: base.others_total ?? 0 } }
      : {}),
  };
}

export function PriceStep({ fid, d, set, price, setPrice }: {
  fid: string; d: Draft; set: (p: Partial<Draft>) => void; price: Price | null; setPrice: (p: Price | null, note?: string) => void;
}) {
  const styles = useStyles();
  const { request, writer } = useSession();
  const [base, setBase] = useState<Price | null>(null);
  const [plans, setPlans] = useState<Plan[]>([]);
  const [slots, setSlots] = useState<{ id: string; number: string; status?: string }[]>([]);
  const [users, setUsers] = useState<{ id: string; name: string }[]>([]);
  const [wheel, setWheel] = useState(false);
  const [note, setNote] = useState<string | null>(null);
  const flight = useRef<Promise<unknown> | null>(null);
  const want = useRef(0);
  useEffect(() => {
    void postRead<Price>(writer, `/sales/flats/${fid}/price`, { p5: 0 }).then((r) => (r.ok ? setBase(r.data) : setNote(r.text)));
    void request<{ items: Plan[] }>(`/sales/flats/${fid}/plans`).then((r) => r.ok && setPlans(r.data.items));
    void request<{ items: { id: string; number: string; status?: string }[] }>(`/sales/parking?flat_id=${fid}`).then((r) => r.ok && setSlots(r.data.items));
    void request<{ items: { id: string; name: string }[] }>("/sales/sales-users").then((r) => r.ok && setUsers(r.data.items));
  }, [fid, request, writer]);
  const list = base?.flat ? fromRupees(base.flat.value) : null;
  const p5On = !!base && "p5" in base;
  const body = JSON.stringify(priceBody(d, list, base, p5On));
  // Live breakdown: wait 400 ms after the last change; never two requests at once; a stale answer is dropped.
  useEffect(() => {
    if (!base) return;
    const n = ++want.current;
    const t = setTimeout(async () => {
      while (flight.current) await flight.current;
      if (n !== want.current) return;
      const p = postRead<Price>(writer, `/sales/flats/${fid}/price`, JSON.parse(body));
      flight.current = p;
      const r = await p;
      flight.current = null;
      if (n === want.current) setPrice(r.ok ? r.data : null, r.ok ? undefined : r.text);
    }, 400);
    return () => clearTimeout(t);
  }, [body, base, fid, writer, setPrice]);
  const agreed = parsePaise(d.agreed);
  const below = list != null && agreed != null && agreed < list;
  const plan = plans.find((p) => p.id === d.planId);
  return (
    <View style={styles.wrap}>
      {!base && !note && <PulseDots color="#B79CFF" testID="book-price-loading" />}
      {note && <Text style={styles.note} testID="book-price-note">{note}</Text>}
      {list != null && (
        <Glass style={styles.box} testID="book-price-inputs">
          <Text style={styles.muted}>{`List flat value ${money(list)}`}</Text>
          <TextInput value={d.agreed} onChangeText={(v) => set({ agreed: v })} placeholder={`Agreed flat value (${money(list)})`} keyboardType="decimal-pad" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-agreed" />
          {below && (
            <TextInput value={d.reason} onChangeText={(v) => set({ reason: v })} placeholder="Discount reason (required)" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-discount-reason" />
          )}
          {p5On && (
            <TextInput value={d.p5} onChangeText={(v) => set({ p5: v })} placeholder="P5 mode amount" keyboardType="decimal-pad" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-p5" />
          )}
        </Glass>
      )}
      {price && (
        <Glass style={styles.box} testID="book-breakdown">
          {discountOf(price) > 0 && (
            <View style={styles.row}>
              <Text style={[styles.muted, { flex: 1 }]}>Discount</Text>
              <Text style={styles.value} testID="book-bd-discount">{money(fromRupees(discountOf(price)))}</Text>
            </View>
          )}
          {ROWS.filter(([k]) => typeof price[k] === "number").map(([k, label]) => (
            <View key={k} style={styles.row}>
              <Text style={[styles.muted, { flex: 1 }]}>{label}</Text>
              <Text style={styles.value} testID={`book-bd-${k.replace(/_/g, "-")}`}>{money(fromRupees(price[k] as number))}</Text>
            </View>
          ))}
        </Glass>
      )}
      <Glass style={styles.box} testID="book-choices">
      <Text style={styles.glassLabel}>Payment plan</Text>
      <View style={styles.row}>
        {plans.map((p) => (
          <Chip key={p.id} label={p.name} active={d.planId === p.id} onPress={() => set({ planId: p.id })} testID={`book-plan-${p.id}`} />
        ))}
      </View>
      {plan && (
        <View style={styles.wrap} testID="book-schedule">
          {plan.installments.map((x) => (
            <View key={x.seq} style={styles.row}>
              <Text style={[styles.muted, { flex: 1 }]}>{x.name}</Text>
              <Text style={styles.value}>{x.percent != null ? `${x.percent}%` : ""}</Text>
            </View>
          ))}
        </View>
      )}
      {slots.length > 0 && <Text style={styles.glassLabel}>Parking</Text>}
      <View style={styles.row}>
        {slots.map((s) => (
          <Chip key={s.id} label={s.number} active={d.slots.includes(s.id)} onPress={() => set({ slots: d.slots.includes(s.id) ? d.slots.filter((x) => x !== s.id) : [...d.slots, s.id] })} testID={`book-slot-${s.number}`} />
        ))}
      </View>
      <Text style={styles.glassLabel}>Sales person</Text>
      <View style={styles.row}>
        {users.map((u) => (
          <Chip key={u.id} label={u.name} active={d.salesUserId === u.id} onPress={() => set({ salesUserId: u.id })} testID={`book-sales-${u.id}`} />
        ))}
      </View>
      </Glass>
      <TextInput value={d.broker} onChangeText={(v) => set({ broker: v })} placeholder="Broker (optional)" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-broker" />
      <Button label={`Booking date ${d.date}`} kind="quiet" onPress={() => setWheel(true)} testID="book-date" />
      <TextInput value={d.remarks} onChangeText={(v) => set({ remarks: v })} placeholder="Remarks (optional)" placeholderTextColor="#8A8FA8" style={styles.input} multiline testID="book-remarks" />
      {wheel && <WheelSheet label="Booking date" value={d.date} onClose={() => setWheel(false)} onPick={(v) => { set({ date: v }); setWheel(false); }} testID="book-date-wheel" />}
    </View>
  );
}
