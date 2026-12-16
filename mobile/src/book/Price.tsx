// AP-BK step 2 (P23) "Price & Plan": the price route as the live breakdown (debounced 400 ms, one request in flight,
// the last inputs win), agreed price + discount reason, plan + schedule, parking, sales person, broker, date, remarks.
// P5 field and rows appear only when the server's answer carries P5 figures for this person.
// AP-FIX1 (BUG-2): the website's rule (BookingWizard.jsx: is3j = !!flatCost?.ready). A cost-ready flat is priced by
// the 3j-v2 price route (/flat-cost/{id}/price; here /sales/flats/{fid}/price) and only by it: Total (before GST),
// Total GST, Total deal value. breakdown-preview (legacy Club / Maintenance(adv)) is the website's not-cost-ready
// branch, which its wizard never reaches (step 0 needs flatCost.ready); the app never calls it. A flat without a
// cost gets the server's COST_NOT_SET in plain words and cannot go on, as on the website.
import { memo, useEffect, useRef, useState } from "react";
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
  ["total_before_gst", "Total (before GST)"], ["p5", "P5 mode"], ["account", "Account"], ["total_gst", "Total GST"],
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
  const [plansNote, setPlansNote] = useState<string | null>(null);
  const [slots, setSlots] = useState<{ id: string; number: string; status?: string }[]>([]);
  const [users, setUsers] = useState<{ id: string; name: string }[]>([]);
  const [wheel, setWheel] = useState(false);
  const [note, setNote] = useState<string | null>(null);
  const flight = useRef<Promise<unknown> | null>(null);
  const want = useRef(0);
  useEffect(() => {
    void postRead<Price>(writer, `/sales/flats/${fid}/price`, { p5: 0 }).then((r) => {
      if (r.ok) return setBase(r.data);
      setNote(r.text);
      setPrice(null, r.text); // the step's reason is the server's words (e.g. COST_NOT_SET), not "Waiting for the price"
    });
    void request<{ items: Plan[] }>(`/sales/flats/${fid}/plans`).then((r) => {
      set({ noPlans: !r.ok || r.data.items.length === 0 }); // the website: (!plans?.length || !!planId)
      if (r.ok) return setPlans(r.data.items);
      // a refusal says so in plain words instead of an empty row (AP-BL-r1)
      setPlansNote(r.reaction.kind === "denied" ? "You don't have access to payment plans." : "text" in r.reaction ? r.reaction.text : "Plans not loaded.");
    });
    void request<{ items: { id: string; number: string; status?: string }[] }>(`/sales/parking?flat_id=${fid}`).then((r) => r.ok && setSlots(r.data.items.filter((x) => !x.status || x.status === "Available")));
    void request<{ items: { id: string; name: string }[] }>("/sales/sales-users").then((r) => r.ok && setUsers(r.data.items));
  }, [fid, request, writer, set, setPrice]);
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
  const [settled, setSettled] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setSettled(true), 450); // after the step's opening spring
    return () => clearTimeout(t);
  }, []);
  return (
    <View style={styles.wrap}>
      {!base && !note && <PulseDots color="#B79CFF" testID="book-price-loading" />}
      {note && <Text style={styles.note} testID="book-price-note">{note}</Text>}
      {list != null && (
        <View style={styles.wrap} testID="book-price-inputs">
          <Text style={styles.why}>{`List flat value ${money(list)}`}</Text>
          <TextInput value={d.agreed} onChangeText={(v) => set({ agreed: v })} placeholder={`Agreed flat value (${money(list)})`} keyboardType="decimal-pad" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-agreed" />
          {below && (
            <TextInput value={d.reason} onChangeText={(v) => set({ reason: v })} placeholder="Discount reason (required)" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-discount-reason" />
          )}
          {p5On && (
            <TextInput value={d.p5} onChangeText={(v) => set({ p5: v })} placeholder="P5 mode amount" keyboardType="decimal-pad" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-p5" />
          )}
        </View>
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
      {settled && (
        <Choices plans={plans} plansNote={plansNote} slots={slots} users={users} planId={d.planId} picked={d.slots} salesUserId={d.salesUserId} set={set} />
      )}
      <TextInput value={d.broker} onChangeText={(v) => set({ broker: v })} placeholder="Broker (optional)" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-broker" />
      <Button label={`Booking date ${d.date}`} kind="quiet" onPress={() => setWheel(true)} testID="book-date" />
      <TextInput value={d.remarks} onChangeText={(v) => set({ remarks: v })} placeholder="Remarks (optional)" placeholderTextColor="#8A8FA8" style={styles.input} multiline testID="book-remarks" />
      {wheel && <WheelSheet label="Booking date" value={d.date} onClose={() => setWheel(false)} onPick={(v) => { set({ date: v }); setWheel(false); }} testID="book-date-wheel" />}
    </View>
  );
}

// Q-1614: the plan / parking / sales-person chips are one memoised block, mounted after the step opens, so typing
// the agreed price (and each live preview) never re-renders them.
type Slot = { id: string; number: string; status?: string };
const Choices = memo(function Choices({ plans, plansNote, slots, users, planId, picked, salesUserId, set }: {
  plans: Plan[]; plansNote: string | null; slots: Slot[]; users: { id: string; name: string }[]; planId: string | null; picked: string[];
  salesUserId: string | null; set: (p: Partial<Draft>) => void;
}) {
  const styles = useStyles();
  const [all, setAll] = useState(false);
  const [allUsers, setAllUsers] = useState(false);
  const plan = plans.find((p) => p.id === planId);
  return (
      <Glass style={styles.box} testID="book-choices">
      <Text style={styles.glassLabel}>Payment plan</Text>
      <View style={styles.row}>
        {plans.map((p) => (
          <Chip key={p.id} label={p.name} active={planId === p.id} onPress={() => set({ planId: p.id })} testID={`book-plan-${p.id}`} />
        ))}
      </View>
      {plansNote && <Text style={styles.glassLabel} testID="book-plans-note">{plansNote}</Text>}
      {!plansNote && plans.length === 0 && <Text style={styles.glassLabel} testID="book-plans-none">No payment plans for this flat. You can book without one.</Text>}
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
        {(all ? slots : slots.slice(0, 6)).map((s) => (
          <Chip key={s.id} label={s.number} active={picked.includes(s.id)} onPress={() => set({ slots: picked.includes(s.id) ? picked.filter((x) => x !== s.id) : [...picked, s.id] })} testID={`book-slot-${s.number}`} />
        ))}
      </View>
      {slots.length > 6 && !all && <Button label={`Show all ${slots.length} slots`} kind="quiet" onPress={() => setAll(true)} testID="book-slots-all" />}
      <Text style={styles.glassLabel}>Sales person</Text>
      <View style={styles.row}>
        {(allUsers ? users : users.slice(0, 6)).map((u) => (
          <Chip key={u.id} label={u.name} active={salesUserId === u.id} onPress={() => set({ salesUserId: u.id })} testID={`book-sales-${u.id}`} />
        ))}
      </View>
      {users.length > 6 && !allUsers && <Button label={`Show all ${users.length} people`} kind="quiet" onPress={() => setAllUsers(true)} testID="book-sales-all" />}
      </Glass>
  );
});
