// AP-PR: one floor of the building grid, coloured like the website's building view. AP-LC: the same row is the
// transfer picker — `can` says which flats may be tapped (others are dimmed), `chosen` rings the picked flat.
import { memo } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";

import { makeStyles } from "../theme";
import { type Grid, type GridFlat, STATUS } from "./model";

export const Floor = memo(function Floor({
  fl,
  positions,
  cell,
  type,
  onFlat,
  can,
  chosen,
}: {
  fl: Grid["floors"][number];
  positions: number[];
  cell: number;
  type: string | null;
  onFlat: (f: GridFlat) => void;
  can?: (f: GridFlat) => boolean;
  chosen?: string | null;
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
        const off = can ? !can(f) : false;
        const dim = off || (!!type && f.flat_type_code !== type);
        return (
          <Pressable
            key={p}
            onPress={() => onFlat(f)}
            disabled={off}
            style={[styles.cell, { width: cell, backgroundColor: s.color, opacity: dim ? 0.25 : 1 }, chosen === f.id && styles.chosen]}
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
    floor: { flexDirection: "row", alignItems: "center", gap: 6 },
    floorLabel: { width: 46, color: c.onBg, fontSize: 12, fontWeight: "700", textAlign: "right" },
    cell: { height: 48, borderRadius: 12, alignItems: "center", justifyContent: "center" },
    empty: { backgroundColor: "transparent", borderWidth: 1, borderColor: c.ringTrack, borderStyle: "dashed" },
    cellText: { fontSize: 12, fontWeight: "800" },
    cellMark: { fontSize: 10 },
    chosen: { borderWidth: 3, borderColor: c.onBg },
  }),
);
