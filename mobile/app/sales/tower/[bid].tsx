// AP-PR: the staff Sales view, step 3 — the building grid (GET /sales/towers/{id}/grid, all floor pages joined),
// coloured like the website's building view; tap a flat → its card (FlatSheet).
import { useLocalSearchParams, useRouter } from "expo-router";
import { memo, useCallback, useEffect, useMemo, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { BAR_SPACE } from "@/src/bar";
import { PulseDots } from "@/src/kit";
import { LiquidBackground } from "@/src/motion";
import { FlatSheet } from "@/src/sales/FlatSheet";
import { type Grid, type GridFlat, LEGEND, loadGrid, STATUS } from "@/src/sales/model";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Chip, Header } from "@/src/ui";

export default function TowerGrid() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { width } = useWindowDimensions();
  const { bid, name } = useLocalSearchParams<{ bid: string; name?: string }>();
  const { request } = useSession();
  const [grid, setGrid] = useState<Grid | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const [type, setType] = useState<string | null>(null);
  const [open, setOpen] = useState<GridFlat | null>(null);
  const load = useCallback(() => {
    void loadGrid(request, bid).then((r) => (r.ok ? setGrid(r.grid) : setNote(r.text)));
  }, [request, bid]);
  useEffect(load, [load]);
  const types = useMemo(
    () => [...new Set(grid?.floors.flatMap((f) => f.flats.map((x) => x.flat_type_code ?? "")).filter(Boolean))].sort(),
    [grid],
  );
  const cols = grid?.positions.length ?? 1;
  const cell = Math.max(56, Math.min(92, (width - 32 - 52 - cols * 6) / cols));
  const onFlat = useCallback((f: GridFlat) => setOpen(f), []);
  return (
    <View style={styles.screen} testID="sales-grid-screen">
      <LiquidBackground still />
      <Header title={name ?? grid?.block.name ?? "Tower"} sub="Building view" onBack={() => router.back()} testID="sales-grid-header" />
      <ScrollView contentContainerStyle={[styles.body, { paddingBottom: BAR_SPACE + insets.bottom + 16 }]}>
        {note && <Text style={styles.note} testID="sales-grid-note">{note}</Text>}
        {!grid && !note && <PulseDots color="#B79CFF" testID="sales-grid-loading" />}
        {grid && (
          <>
            <View style={styles.legend} testID="sales-grid-legend">
              {LEGEND.filter((k) => (grid.counts[k] ?? 0) > 0 || k === "Available").map((k) => (
                <View key={k} style={styles.legendItem} testID={`sales-grid-legend-${k.toLowerCase().replace(/ /g, "-")}`}>
                  <View style={[styles.dot, { backgroundColor: STATUS[k].color }]} />
                  <Text style={styles.legendText}>{`${k} ${grid.counts[k] ?? 0}`}</Text>
                </View>
              ))}
            </View>
            {types.length > 1 && (
              <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips}>
                <Chip label="All types" active={!type} onPress={() => setType(null)} testID="sales-grid-type-all" />
                {types.map((t) => (
                  <Chip key={t} label={t} active={type === t} onPress={() => setType(t)} testID={`sales-grid-type-${t}`} />
                ))}
              </ScrollView>
            )}
            <ScrollView horizontal showsHorizontalScrollIndicator={false}>
              <View style={styles.tower} testID="sales-grid">
                {grid.floors.map((fl) => (
                  <Floor key={fl.floor} fl={fl} positions={grid.positions} cell={cell} type={type} onFlat={onFlat} />
                ))}
              </View>
            </ScrollView>
          </>
        )}
      </ScrollView>
      {open && grid && (
        <FlatSheet
          flat={open}
          grid={grid}
          onClose={() => setOpen(null)}
          onChanged={load}
        />
      )}
    </View>
  );
}

const Floor = memo(function Floor({
  fl,
  positions,
  cell,
  type,
  onFlat,
}: {
  fl: Grid["floors"][number];
  positions: number[];
  cell: number;
  type: string | null;
  onFlat: (f: GridFlat) => void;
}) {
  const styles = useStyles();
  const at = new Map(fl.flats.map((f) => [f.position, f]));
  return (
    <View style={styles.floor} testID={`sales-grid-floor-${fl.label}`}>
      <Text style={styles.floorLabel}>{fl.label}</Text>
      {positions.map((p) => {
        const f = at.get(p);
        if (!f) return <View key={p} style={[styles.cell, styles.empty, { width: cell }]} />;
        const s = STATUS[f.status] ?? STATUS.Blocked;
        const dim = !!type && f.flat_type_code !== type;
        return (
          <Pressable
            key={p}
            onPress={() => onFlat(f)}
            style={[styles.cell, { width: cell, backgroundColor: s.color, opacity: dim ? 0.25 : 1 }]}
            accessibilityLabel={`${f.flat_number} ${f.status}`}
            testID={`sales-grid-flat-${f.flat_number}`}
          >
            <Text style={[styles.cellText, { color: s.ink }]} numberOfLines={1}>{f.flat_number}</Text>
            <Text style={[styles.cellMark, { color: s.ink }]}>{s.mark}</Text>
          </Pressable>
        );
      })}
    </View>
  );
});

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, paddingTop: 8, gap: 14 },
    note: { color: c.onBgMuted, fontSize: 14, padding: 8 },
    legend: { flexDirection: "row", flexWrap: "wrap", gap: 12 },
    legendItem: { flexDirection: "row", alignItems: "center", gap: 6 },
    dot: { width: 12, height: 12, borderRadius: 6 },
    legendText: { color: c.onBg, fontSize: 13, fontWeight: "700" },
    chips: { gap: 8 },
    tower: { gap: 6, paddingVertical: 4 },
    floor: { flexDirection: "row", alignItems: "center", gap: 6 },
    floorLabel: { width: 46, color: c.onBgMuted, fontSize: 12, fontWeight: "700", textAlign: "right" },
    cell: { height: 48, borderRadius: 12, alignItems: "center", justifyContent: "center" },
    empty: { backgroundColor: "transparent", borderWidth: 1, borderColor: c.ringTrack, borderStyle: "dashed" },
    cellText: { fontSize: 12, fontWeight: "800" },
    cellMark: { fontSize: 10 },
  }),
);
