// AP-BL: one booking — the BKA3d detail (demands + payments), plan timeline, ledger (only with the ledger right; a
// 403 says so), cash band (only when the server sends it), actions and the documents. Memory cache per booking.
import { useFocusEffect, useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useRef, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { BAR_SPACE } from "@/src/bar";
import { Actions } from "@/src/bookings/Actions";
import { Charges } from "@/src/bookings/Charges";
import { getAll, textOf } from "@/src/bookings/data";
import { docsOf, Documents } from "@/src/bookings/Docs";
import { CashBand, Demands, Hero, Ledger, Money, Timeline } from "@/src/bookings/Sections";
import { Waivers } from "@/src/bookings/Waivers";
import { Skeleton } from "@/src/kit";
import { LiquidBackground } from "@/src/motion";
import { type Me, useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Header } from "@/src/ui";

type Json = Record<string, unknown>;
type Got = {
  b: Json;
  rows: Json[];
  ledger: Json | null;
  ledgerNote: string | null;
  band: Json | null;
  actions: Record<string, string | null> | null;
  actionsNote: string | null;
  register: Json[];
  registerNote: string | null;
  rights: string[]; // AP-LC: GET /me, read fresh with the booking (the website's can())
  userId?: string | null; // AP-LC-r1: /me.user_id (12.1.2) — the website's own-request rule
  role?: string;
  waivers: Json[] | null;
  waiversNote: string | null;
};

export default function BookingDetail() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { request, memo: cache } = useSession();
  const key = `bk:detail:${id}`;
  const [got, setGot] = useState<Got | null>(() => (cache.get(key) as Got | undefined) ?? null);
  const [note, setNote] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  // AP-DOC: the same screen can be handed another booking (same route, new id): never show the last one's data
  const [shownKey, setShownKey] = useState(key);
  if (shownKey !== key) {
    setShownKey(key);
    setGot((cache.get(key) as Got | undefined) ?? null);
    setNote(null);
  }
  const live = useRef(true);
  const idNow = useRef(id);
  useEffect(() => {
    idNow.current = id;
  }, [id]);
  useEffect(() => () => void (live.current = false), []);

  const load = useCallback(async () => {
    const base = `/sales/bookings/${id}`;
    const [d, t, l, c, a, r, m, w] = await Promise.all([
      getAll<Json>(request, base, ["demands", "payments"]),
      getAll<{ rows: Json[] }>(request, `${base}/plan-timeline`, ["rows"]),
      getAll<Json>(request, `${base}/ledger`, ["rows"]),
      request<Json>(`${base}/cash-band`),
      request<{ actions: Record<string, string | null> }>(`${base}/actions`),
      request<{ items: Json[] }>(`/sales/documents/register?booking_id=${encodeURIComponent(id)}`),
      request<Me>("/me").then(async (me) => {
        // AP-Q1: the waivers read only for a person whose rights show the panel (else the server says 403 for nothing)
        const can = me.ok && (me.data.rights ?? []).includes("finance.waiver.view");
        return [me, can ? await request<{ items: Json[] }>(`/sales/waivers?booking_id=${encodeURIComponent(id)}`) : null] as const;
      }),
    ]).then(([d0, t0, l0, c0, a0, r0, [m0, w0]]) => [d0, t0, l0, c0, a0, r0, m0, w0] as const);
    if (!live.current || idNow.current !== id) return; // an answer for the last booking no longer counts
    setBusy(false);
    if (!d.ok) return setNote(textOf(d.reaction, "This booking could not be opened. Check the connection and pull down to try again."));
    const denied = (x: { ok: boolean; reaction?: { kind: string } }) => !x.ok && x.reaction?.kind === "denied";
    const next: Got = {
      b: d.data,
      rows: t.ok ? t.data.rows : [],
      ledger: l.ok ? l.data : null,
      ledgerNote: l.ok ? null : denied(l) ? "You don't have access to the ledger." : textOf(l.reaction),
      band: c.ok ? c.data : null,
      actions: a.ok ? a.data.actions : null,
      actionsNote: a.ok ? null : textOf(a.reaction),
      register: r.ok ? r.data.items : [],
      registerNote: r.ok ? null : denied(r) ? "You don't have access to the document register." : textOf(r.reaction),
      rights: m.ok ? (m.data.rights ?? []) : [],
      userId: m.ok ? (m.data.user_id ?? null) : null,
      role: m.ok ? m.data.role : "",
      waivers: w?.ok ? w.data.items : null,
      waiversNote: !w || w.ok || denied(w) ? null : textOf(w.reaction),
    };
    setNote(null);
    cache.set(key, next);
    setGot(next);
  }, [id, request, cache, key]);

  // a cached booking shows at once and is refreshed behind it; AP-LC: re-read on every return (after an action)
  useFocusEffect(
    useCallback(() => {
      const t = setTimeout(() => void load(), 0);
      return () => clearTimeout(t);
    }, [load]),
  );
  const life = (k: string, extra: Record<string, string> = {}) =>
    router.push({ pathname: "/life/[bid]", params: { bid: id, k, ...extra } });
  const refresh = () => {
    setBusy(true);
    void load();
  };

  const b = got?.b;
  return (
    <View style={styles.screen} testID="booking-screen">
      <LiquidBackground still />
      <Header
        title={b ? String(b.booking_number) : "Booking"}
        sub={b ? [b.block_name, (b.flat_snapshot as Json | undefined)?.flat_number, b.status].filter(Boolean).join(" · ") : undefined}
        onBack={() => router.back()}
        testID="booking-header"
      />
      <ScrollView
        contentContainerStyle={[styles.body, { paddingBottom: BAR_SPACE + insets.bottom + 16 }]}
        refreshControl={<RefreshControl refreshing={busy} onRefresh={refresh} tintColor="#B79CFF" />}
        testID="booking-scroll"
      >
        {note && <Text style={styles.note} testID="booking-note">{note}</Text>}
        {!got && !note && [140, 120, 200, 160].map((h, i) => <Skeleton key={i} style={[styles.skel, { height: h }]} />)}
        {got && b && (
          <>
            <Hero b={b} />
            <Actions actions={got.actions} b={b} rights={got.rights ?? []} note={got.actionsNote} onRecord={() => router.push({ pathname: "/pay/[bid]", params: { bid: id } })} onAct={(k) => life(k)} />
            <CashBand band={got.band} />
            <Money b={b} />
            <Timeline rows={got.rows} />
            <Demands items={(b.demands as Json[] | undefined) ?? []} />
            <Charges b={b} rights={got.rights ?? []} open={(line) => life("charge", { line })} />
            <Waivers b={b} rights={got.rights ?? []} userId={got.userId ?? null} role={got.role ?? ""} items={got.waivers} note={got.waiversNote} open={(k, wid) => life(k, wid ? { wid } : {})} />
            <Ledger data={got.ledger} note={got.ledgerNote} />
            <Documents key={String(b.id)} docs={docsOf(b, got.register)} registerNote={got.registerNote} />
          </>
        )}
      </ScrollView>
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, gap: 14, maxWidth: 760, width: "100%", alignSelf: "center" },
    note: { color: c.onBg, fontSize: 15, fontWeight: "700" },
    skel: { borderRadius: 20 },
  }),
);

