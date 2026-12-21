// AP-LC: the transfer pickers. Flat: the AP-PR building grid (project → tower → floors), only Available flats other
// than this booking's own can be tapped (the website's list: GET /flats status=Available, minus the booking's flat).
// Swap: the website's own list of other Active bookings (GET /sales/bookings status=Active), searchable.
import { useEffect, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, useWindowDimensions, View } from "react-native";

import { money } from "../format";
import { PulseDots } from "../kit";
import { Floor } from "../sales/Floor";
import { type Grid, type GridFlat, loadGrid } from "../sales/model";
import { useSession } from "../session";
import { makeStyles } from "../theme";
import { Chip } from "../ui";
import { GlassSearch } from "../ui/liquid/Controls";

type Json = Record<string, unknown>;
type Item = { id: string; name: string };

export function FlatPicker({ b, chosen, onPick }: { b: Json; chosen: string | null; onPick: (f: GridFlat) => void }) {
  const styles = useStyles();
  const { request } = useSession();
  const { width } = useWindowDimensions();
  const [projects, setProjects] = useState<Item[]>([]);
  const [towers, setTowers] = useState<Item[]>([]);
  const [pid, setPid] = useState(String(b.project_id));
  const [bid, setBid] = useState(String(b.block_id));
  const [grid, setGrid] = useState<Grid | null>(null);
  const [note, setNote] = useState<string | null>(null);
  useEffect(() => {
    void request<{ items: Item[] }>("/sales/projects?page_size=100").then((r) => r.ok && setProjects(r.data.items));
  }, [request]);
  useEffect(() => {
    void request<{ items: Item[] }>(`/sales/projects/${pid}/towers?page_size=100`).then((r) => {
      if (!r.ok) return;
      setTowers(r.data.items);
      setBid((cur) => (r.data.items.some((t) => t.id === cur) ? cur : (r.data.items[0]?.id ?? "")));
    });
  }, [request, pid]);
  useEffect(() => {
    if (!bid) return;
    void loadGrid(request, bid).then((r) => (r.ok ? setGrid(r.grid) : setNote(r.text)));
  }, [request, bid]);
  // AP-Q3 (Q-1680): a tower's floors mount a few per frame, so opening the form never stalls on one long render
  const [upTo, setUpTo] = useState(4);
  useEffect(() => {
    if (!grid || upTo >= grid.floors.length) return;
    const f = requestAnimationFrame(() => setUpTo((n) => n + 4));
    return () => cancelAnimationFrame(f);
  }, [grid, upTo]);
  const cols = grid?.positions.length ?? 1;
  const cell = Math.max(52, Math.min(80, (Math.min(width, 760) - 32 - 52 - cols * 6) / cols));
  const can = (f: GridFlat) => f.status === "Available" && f.id !== b.flat_id;
  const picked = grid?.floors.flatMap((x) => x.flats).find((x) => x.id === chosen);
  return (
    <View style={styles.wrap} testID="life-flat-picker">
      {projects.length > 1 && (
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips}>
          {projects.map((x) => <Chip key={x.id} label={x.name} active={pid === x.id} onPress={() => { setGrid(null); setNote(null); setUpTo(4); setPid(x.id); }} testID={`life-project-${x.id}`} />)}
        </ScrollView>
      )}
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips}>
        {towers.map((x) => <Chip key={x.id} label={x.name} active={bid === x.id} onPress={() => { setGrid(null); setNote(null); setUpTo(4); setBid(x.id); }} testID={`life-tower-${x.id}`} />)}
      </ScrollView>
      {note && <Text style={styles.muted} testID="life-grid-note">{note}</Text>}
      {!bid && <Text style={styles.muted} testID="life-grid-empty">No towers to pick a flat from.</Text>}
      {!grid && !note && !!bid && <PulseDots color="#B79CFF" testID="life-grid-loading" />}
      {grid && (
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          <View style={styles.tower} testID="life-grid">
            {grid.floors.slice(0, upTo).map((fl) => (
              <Floor key={fl.floor} fl={fl} positions={grid.positions} cell={cell} type={null} onFlat={onPick} can={can} chosen={chosen} />
            ))}
          </View>
        </ScrollView>
      )}
      <Text style={styles.label} testID="life-flat-chosen">
        {picked ? `New unit ${picked.flat_number} · ${picked.flat_type_code ?? ""} · ${picked.price_paise != null ? money(picked.price_paise) : "no price"}`
          : chosen ? "New unit picked" : "Tap an Available flat (green)"}
      </Text>
    </View>
  );
}

export function SwapPicker({ b, chosen, onPick }: { b: Json; chosen: Json | null; onPick: (o: Json) => void }) {
  const styles = useStyles();
  const { request } = useSession();
  const [q, setQ] = useState("");
  const [items, setItems] = useState<Json[] | null>(null);
  useEffect(() => {
    const t = setTimeout(() => {
      const p = new URLSearchParams({ status: "Active", view: "compact", sort: "-booking_date", limit: "24" });
      if (q.trim()) p.set("search", q.trim());
      void request<{ items: Json[] }>(`/sales/bookings?${p}`).then((r) => setItems(r.ok ? r.data.items.filter((x) => x.id !== b.id) : []));
    }, 400);
    return () => clearTimeout(t);
  }, [request, q, b.id]);
  return (
    <View style={styles.wrap} testID="life-swap-picker">
      <GlassSearch value={q} onChangeText={setQ} placeholder="Search a booking, customer or flat" placeholderTextColor="#6B7280" style={styles.input} whiteField testID="life-swap-search" />
      {!items && <PulseDots color="#B79CFF" testID="life-swap-loading" />}
      {items?.length === 0 && <Text style={styles.muted}>No other active booking found.</Text>}
      {items?.map((x) => {
        const fs = (x.flat_snapshot ?? {}) as Json;
        const on = chosen?.id === x.id;
        return (
          <Pressable key={String(x.id)} onPress={() => onPick(x)} style={({ pressed }) => [styles.pick, on && styles.pickOn, pressed && styles.pressed]} testID={`life-swap-${x.booking_number}`}>
            <Text style={styles.pickText}>{`${x.booking_number} · ${x.customer_name} · ${fs.flat_number ?? ""}`}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    wrap: { gap: 10 },
    chips: { gap: 8 },
    tower: { gap: 6, paddingVertical: 4 },
    label: { color: c.onBg, fontSize: 14, fontWeight: "800" },
    muted: { color: c.onBgMuted, fontSize: 13, fontWeight: "600" },
    input: { minHeight: 48, borderRadius: 14, borderWidth: 1, borderColor: c.ringTrack, paddingHorizontal: 14, color: "#0B1030", backgroundColor: "#FFFFFF", fontSize: 16 },
    pick: { minHeight: 48, justifyContent: "center", paddingHorizontal: 14, borderRadius: 14, borderWidth: 1, borderColor: c.ringTrack },
    pickOn: { borderWidth: 2, borderColor: c.onBg },
    pressed: { opacity: 0.7 },
    pickText: { color: c.onBg, fontSize: 14, fontWeight: "700" },
  }),
);
