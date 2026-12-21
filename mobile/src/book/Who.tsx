// AP-BK step 1 (P22) "Who": search, the duplicate check while typing, a new customer, co-applicants.
import { useEffect, useRef, useState } from "react";
import { Pressable, StyleSheet, Text, TextInput, View } from "react-native";

import { Glass } from "../motion";
import { useSession } from "../session";
import { makeStyles } from "../theme";
import { Button, Chip } from "../ui";
import { runWrite } from "../write/client";
import { KycBlock } from "./Kyc";
import type { Draft, Who } from "./draft";
import { GlassSearch } from "../ui/liquid/Controls";

type Cust = { id: string; full_name: string; phone?: string | null };

export function WhoStep({ d, set, askPin }: { d: Draft; set: (p: Partial<Draft>) => void; askPin: (again: boolean) => Promise<string | null> }) {
  const styles = useStyles();
  const { request, writer } = useSession();
  const [q, setQ] = useState("");
  const [hits, setHits] = useState<Cust[]>([]);
  const [form, setForm] = useState(false);
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [dup, setDup] = useState<Cust | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  // AP-Q5 (REQ-1788/1789): the server's own customer search (`?q=`, the website search). One search in flight: a
  // newer term typed meanwhile waits, the older answer is dropped and the newest term is asked next.
  const [answer, setAnswer] = useState<{ term: string; fail: string | null } | null>(null);
  const wanted = useRef("");
  const flying = useRef(false);
  useEffect(() => {
    const t = setTimeout(() => {
      wanted.current = q.trim().length < 2 ? "" : q.trim();
      if (!wanted.current) {
        setHits([]);
        return setAnswer(null);
      }
      void pump();
    }, 300);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q]);
  const pump = async () => {
    if (flying.current) return; // the search in flight asks the newest term when it lands
    flying.current = true;
    let term = wanted.current;
    while (term) {
      const r = await request<{ items: Cust[] }>(`/sales/customers?q=${encodeURIComponent(term)}&page_size=8`);
      if (term === wanted.current) {
        setHits(r.ok ? r.data.items : []);
        setAnswer({ term, fail: r.ok ? null : r.reaction.kind === "offline" ? "No internet. Search again when you are back online." : "The search did not work. Try again." });
        break;
      }
      term = wanted.current; // a stale answer: ignored
    }
    flying.current = false;
  };
  useEffect(() => {
    const digits = phone.replace(/\D/g, "");
    const t = setTimeout(() => {
      if (digits.length < 10) return setDup(null);
      void request<{ phone: Cust | null }>(`/sales/customers/check-duplicate?phone=${digits}`).then((r) =>
        setDup(r.ok ? r.data.phone : null),
      );
    }, 400);
    return () => clearTimeout(t);
  }, [phone, request]);
  const pick = (c: Cust) => set({ who: { id: c.id, name: c.full_name, phone: c.phone ?? null } as Who });
  const create = async () => {
    setBusy(true);
    setNote(null);
    const body = { full_name: name.trim(), phone: phone.replace(/\D/g, ""), ...(email.trim() ? { email: email.trim() } : {}) };
    const out = await runWrite<Cust>({ id: `customer-${body.phone}`, path: "/sales/customers", body }, { writer, askPin });
    setBusy(false);
    if (!out.ok) return setNote(out.text);
    pick(out.data);
    setForm(false);
  };
  const co = d.co;
  return (
    <View style={styles.wrap}>
      {d.who && (
        <Glass style={styles.box} testID="book-who-picked">
          <Text style={styles.big}>{d.who.name}</Text>
          {!!d.who.phone && <Text style={styles.muted}>{d.who.phone}</Text>}
          <Button label="Change" kind="quiet" onPress={() => set({ who: null })} testID="book-who-change" />
        </Glass>
      )}
      {d.who && <KycBlock customerId={d.who.id} />}
      {!d.who && !form && (
        <>
          <GlassSearch value={q} onChangeText={setQ} placeholder="Search name or phone" placeholderTextColor="#8A8FA8" style={styles.input} whiteField testID="book-who-search" />
          {hits.map((c) => (
            <Pressable key={c.id} onPress={() => pick(c)} style={styles.hit} testID={`book-who-hit-${c.id}`}>
              <Text style={styles.hitName}>{c.full_name}</Text>
              <Text style={styles.muted}>{c.phone ?? ""}</Text>
            </Pressable>
          ))}
          {answer && answer.term === q.trim() && (answer.fail || !hits.length) && (
            <Text style={styles.label} testID="book-who-empty">{answer.fail ?? "No customer found"}</Text>
          )}
          <Button label="New customer" kind="quiet" onPress={() => setForm(true)} testID="book-who-new" />
        </>
      )}
      {!d.who && form && (
        <Glass style={styles.box} testID="book-who-form">
          <TextInput value={name} onChangeText={setName} placeholder="Full name" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-new-name" />
          <TextInput value={phone} onChangeText={setPhone} placeholder="Phone (10 digits)" keyboardType="phone-pad" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-new-phone" />
          {dup && (
            <View style={styles.dup} testID="book-new-duplicate">
              <Text style={styles.dupText}>{`Already a customer: ${dup.full_name}`}</Text>
              <Button label="Use this one" kind="quiet" onPress={() => pick(dup)} testID="book-new-use-existing" />
            </View>
          )}
          <TextInput value={email} onChangeText={setEmail} placeholder="Email (optional)" keyboardType="email-address" autoCapitalize="none" placeholderTextColor="#8A8FA8" style={styles.input} testID="book-new-email" />
          <Text style={styles.muted}>KYC: add co-applicants, then upload their documents from this step.</Text>
          {note && <Text style={styles.note} testID="book-new-note">{note}</Text>}
          <View style={styles.row}>
            <Button label="Cancel" kind="quiet" onPress={() => setForm(false)} testID="book-new-cancel" />
            <Button label="Add customer" busy={busy} onPress={() => name.trim().length >= 2 && phone.replace(/\D/g, "").length === 10 && !dup && void create()} testID="book-new-save" />
          </View>
        </Glass>
      )}
      <Text style={styles.label}>Co-applicants</Text>
      {co.map((c, i) => (
        <Glass key={i} style={styles.box} testID={`book-co-${i}`}>
          <TextInput value={c.name} onChangeText={(v) => set({ co: co.map((x, j) => (j === i ? { ...x, name: v } : x)) })} placeholder="Name" placeholderTextColor="#8A8FA8" style={styles.input} testID={`book-co-${i}-name`} />
          <View style={styles.row}>
            {["Spouse", "Parent", "Child", "Sibling", "Other"].map((r) => (
              <Chip key={r} label={r} active={c.relation === r} onPress={() => set({ co: co.map((x, j) => (j === i ? { ...x, relation: r } : x)) })} testID={`book-co-${i}-rel-${r}`} />
            ))}
          </View>
          <TextInput value={c.phone} onChangeText={(v) => set({ co: co.map((x, j) => (j === i ? { ...x, phone: v } : x)) })} placeholder="Phone (optional)" keyboardType="phone-pad" placeholderTextColor="#8A8FA8" style={styles.input} testID={`book-co-${i}-phone`} />
          <Button label="Remove" kind="quiet" onPress={() => set({ co: co.filter((_, j) => j !== i) })} testID={`book-co-${i}-remove`} />
        </Glass>
      ))}
      <Button label="Add co-applicant" kind="quiet" onPress={() => set({ co: [...co, { name: "", relation: "Spouse", phone: "" }] })} testID="book-co-add" />
    </View>
  );
}

export const useStyles = makeStyles((c) =>
  StyleSheet.create({
    wrap: { gap: 12 },
    box: { borderRadius: 20, padding: 16, gap: 10 },
    big: { color: c.onGlass, fontSize: 20, fontWeight: "800" },
    muted: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    label: { color: c.onBg, fontSize: 15, fontWeight: "800", marginTop: 4 },
    glassLabel: { color: c.onGlass, fontSize: 15, fontWeight: "800" },
    why: { color: c.onBg, fontSize: 14, fontWeight: "700" },
    input: { minHeight: 48, borderRadius: 14, borderWidth: 1, borderColor: c.ringTrack, paddingHorizontal: 14, color: "#0B1030", backgroundColor: "#FFFFFF", fontSize: 16 }, // a white field in every theme
    hit: { minHeight: 48, borderRadius: 14, padding: 12, backgroundColor: "rgba(255,255,255,0.9)" },
    hitName: { color: "#0B1030", fontSize: 15, fontWeight: "800" }, // on the white search rows
    value: { color: c.onGlass, fontSize: 15, fontWeight: "800" },
    dup: { borderRadius: 14, padding: 12, gap: 8, backgroundColor: "#FFF4D6" },
    dupText: { color: "#4A3200", fontSize: 14, fontWeight: "700" },
    note: { color: c.onGlass, fontSize: 14, fontWeight: "700" },
    row: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  }),
);
