import { useMemo, useState } from "react";
import {
  FlatList,
  Modal,
  Pressable,
  ScrollView,
  Text,
  View,
} from "react-native";

import Animated, {
  interpolate,
  type SharedValue,
  useAnimatedScrollHandler,
  useAnimatedStyle,
  useSharedValue,
} from "react-native-reanimated";

import { DateField } from "./datefield";
import { dayText, isoOf, toDate } from "./format";
import { ChipX, GlowButton, Sheet, useHideBar } from "./kit";
import { DATE_NAMES, FILTER_NAMES, type Option } from "./reports";
import { makeStyles, useTheme } from "./theme";
import { Button, Chip } from "./ui";
import { GlassSheen } from "./motion";
import { GlassCheck, GlassSearch, useBand, useDoneFlash } from "./ui/liquid/Controls";

type Props = {
  filters: string[]; // only the kinds this report's contract lists (REQ-1413)
  dates: string[];
  options: Record<string, Option[]>;
  picked: Record<string, string[]>;
  dateValues: (key: string) => string;
  datePicked: (key: string) => boolean;
  onPick: (kind: string, ids: string[]) => void;
  onDate: (key: string, iso: string) => void;
  onReset: () => void;
  dirty: boolean;
};

// Towers narrow to the picked projects (README §3).
function choices(
  kind: string,
  options: Record<string, Option[]>,
  picked: Record<string, string[]>,
): Option[] {
  const list = options[kind] ?? [];
  const projects = picked.projects ?? [];
  return kind === "towers" && projects.length
    ? list.filter((o) => projects.includes(o.project_id ?? ""))
    : list;
}

export function FilterBar(p: Props) {
  const styles = useStyles();
  const [open, setOpen] = useState<string | null>(null);
  const [wheel, setWheel] = useState<string | null>(null);
  return (
    <View>
      <ScrollView
        horizontal
        showsHorizontalScrollIndicator={false}
        contentContainerStyle={styles.bar}
        testID="report-filter-bar"
      >
        {p.dates.map((d) => (
          <Chip
            key={d}
            label={`${DATE_NAMES[d] ?? d}: ${p.dateValues(d) ? dayText(p.dateValues(d)) : "any"}`}
            active={p.datePicked(d)}
            onPress={() => setWheel(d)}
            testID={`report-date-${d}`}
          />
        ))}
        {p.filters.map((f) => {
          const n = (p.picked[f] ?? []).length;
          return (
            <Chip
              key={f}
              label={`${FILTER_NAMES[f] ?? f}${n ? ` · ${n}` : ""}`}
              active={n > 0}
              onPress={() => setOpen(f)}
              testID={`report-filter-${f}`}
            />
          );
        })}
        {p.dirty && (
          <Chip
            label="Reset"
            onPress={p.onReset}
            testID="report-filter-reset"
          />
        )}
      </ScrollView>
      {wheel && (
        <WheelSheet
          label={DATE_NAMES[wheel] ?? wheel}
          value={p.dateValues(wheel)}
          onClose={() => setWheel(null)}
          onPick={(v) => {
            p.onDate(wheel, v);
            setWheel(null);
          }}
          testID={`report-date-${wheel}`}
        />
      )}
      {open && (
        <Picker
          title={FILTER_NAMES[open] ?? open}
          list={choices(open, p.options, p.picked)}
          initial={p.picked[open] ?? []}
          onClose={() => setOpen(null)}
          onDone={(ids) => {
            p.onPick(open, ids);
            setOpen(null);
          }}
        />
      )}
    </View>
  );
}

// A multi-select over the company's full list: search, "Select all", "Clear", Done.
function Picker(p: {
  title: string;
  list: Option[];
  initial: string[];
  onClose: () => void;
  onDone: (ids: string[]) => void;
}) {
  const styles = useStyles();
  const { colors } = useTheme();
  const band = useBand(); // AP-UI7b (JRN-1227): the pressed option sits on a glass band
  const { done, flash } = useDoneFlash();
  const [q, setQ] = useState("");
  const [sel, setSel] = useState<string[]>(p.initial);
  useHideBar(); // the bar hides while this sheet is open
  const shown = useMemo(() => {
    const s = q.trim().toLowerCase();
    return s
      ? p.list.filter((o) =>
          `${o.name} ${o.code ?? ""}`.toLowerCase().includes(s),
        )
      : p.list;
  }, [q, p.list]);
  const toggle = (id: string) =>
    setSel((v) => (v.includes(id) ? v.filter((x) => x !== id) : [...v, id]));
  return (
    <Modal transparent animationType="slide" onRequestClose={p.onClose}>
      <View style={styles.scrim}>
        <View style={styles.sheet} testID="filter-sheet">
          <GlassSheen radius={20} />
          <Text style={styles.title}>{p.title}</Text>
          <View>
            <GlassSearch
              value={q}
              onChangeText={setQ}
              placeholder="Search"
              placeholderTextColor={colors.muted}
              style={styles.search}
              testID="filter-search-input"
              clearTestID="filter-search-clear"
            />
          </View>
          <View style={styles.row}>
            <Chip
              label="Select all"
              onPress={() => setSel(p.list.map((o) => o.id))}
              testID="filter-select-all"
            />
            <Chip
              label="Clear"
              onPress={() => setSel([])}
              testID="filter-clear"
            />
          </View>
          <FlatList
            data={shown}
            keyExtractor={(o) => o.id}
            style={styles.list}
            renderItem={({ item, index }) => {
              const on = sel.includes(item.id);
              return (
                <Pressable
                  onPress={() => toggle(item.id)}
                  style={({ pressed }) => [styles.option, pressed && band]}
                  accessibilityRole="checkbox"
                  accessibilityState={{ checked: on }}
                  testID={`filter-option-${index}`}
                >
                  <GlassCheck on={on} testID={`filter-option-${index}-check`} />
                  <Text style={styles.optionText}>
                    {item.code ? `${item.name} (${item.code})` : item.name}
                  </Text>
                </Pressable>
              );
            }}
          />
          <View style={styles.row}>
            <Button
              kind="quiet"
              label="Cancel"
              onPress={p.onClose}
              testID="filter-cancel-button"
            />
            <Button
              label={`Done${sel.length ? ` · ${sel.length}` : ""}`}
              onPress={() => {
                if (done) return;
                void flash("done").then(() => p.onDone(sel)); // AP-UI7b (REQ-1843): ✓, then the same apply
              }}
              done={done === "done"}
              testID="filter-done-button"
            />
          </View>
        </View>
      </View>
    </Modal>
  );
}

const useStyles = makeStyles((c) => ({
  active: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
    paddingHorizontal: 16,
    paddingBottom: 10,
  },
  wheelTitle: {
    color: c.heading,
    fontSize: 20,
    fontWeight: "800",
    paddingHorizontal: 20,
  },
  wheelBox: {
    marginHorizontal: 20,
    marginVertical: 12,
    borderRadius: 20,
    backgroundColor: c.surfaceSecondary,
    borderWidth: 1,
    borderColor: c.glassBorder,
    overflow: "hidden",
  },
  wheelBand: {
    position: "absolute",
    left: 8,
    right: 8,
    top: ROW * 2,
    height: ROW,
    borderRadius: 12,
    backgroundColor: c.surfaceTertiary,
    borderWidth: 1,
    borderColor: c.glow,
  },
  wheelRow: {
    height: ROW,
    lineHeight: ROW,
    textAlign: "center",
    color: c.onSurface,
    fontSize: 18,
    fontWeight: "700",
  },
  wheelActions: {
    flexDirection: "row",
    gap: 10,
    justifyContent: "space-between",
    alignItems: "center",
    paddingHorizontal: 20,
    flexWrap: "wrap",
  },
  bar: { gap: 8, paddingHorizontal: 16, paddingVertical: 12 },
  scrim: { flex: 1, backgroundColor: c.scrim, justifyContent: "flex-end" },
  sheet: {
    backgroundColor: c.surfaceSecondary, // opaque under the glass skin: no report text shows through
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    padding: 20,
    gap: 12,
    maxHeight: "85%",
    width: "100%",
    maxWidth: 640,
    alignSelf: "center",
    overflow: "hidden",
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  title: { color: c.onSurface, fontSize: 20, fontWeight: "700" },
  searchX: {
    position: "absolute",
    right: 10,
    top: 0,
    bottom: 0,
    marginVertical: "auto",
    width: 28,
    height: 28,
    borderRadius: 14,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.glass,
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  searchXText: {
    color: c.onSurface,
    fontSize: 16,
    fontWeight: "700",
    lineHeight: 18,
  },
  search: {
    position: "relative", // web: above the sheet's absolute glass layers
    minHeight: 44,
    borderRadius: 10,
    borderWidth: 1,
    borderColor: c.border,
    backgroundColor: c.surfaceTertiary,
    paddingHorizontal: 12,
    fontSize: 15,
    color: c.onSurface,
  },
  row: {
    flexDirection: "row",
    gap: 8,
    justifyContent: "flex-end",
    flexWrap: "wrap",
  },
  list: { flexGrow: 0 },
  option: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
    minHeight: 48,
    paddingHorizontal: 8,
    marginHorizontal: -8,
    borderBottomWidth: 1,
    borderBottomColor: c.divider,
  },
  box: {
    width: 22,
    height: 22,
    borderRadius: 6,
    borderWidth: 2,
    borderColor: c.borderStrong,
    alignItems: "center",
    justifyContent: "center",
  },
  boxOn: { backgroundColor: c.brandPrimary, borderColor: c.brandPrimary },
  tick: { color: c.onBrandPrimary, fontSize: 13, fontWeight: "800" },
  optionText: { color: c.onSurface, fontSize: 15, flex: 1 },
}));

// The active filters as removable chips (× drops one id), the rest as "+N more".
export function ActiveChips(p: {
  filters: Record<string, string[]>;
  options: Record<string, Option[]>;
  onChange: (f: Record<string, string[]>) => void;
}) {
  const styles = useStyles();
  const all = Object.entries(p.filters).flatMap(([k, ids]) =>
    ids.map((id) => ({
      k,
      id,
      name: (p.options[k] ?? []).find((o) => o.id === id)?.name ?? id,
    })),
  );
  if (!all.length) return null;
  const drop = (k: string, id: string) =>
    p.onChange({
      ...p.filters,
      [k]: (p.filters[k] ?? []).filter((x) => x !== id),
    });
  return (
    <View style={styles.active} testID="report-active-chips">
      {all.slice(0, 3).map((c, i) => (
        <ChipX
          key={`${c.k}-${c.id}`}
          label={c.name}
          onRemove={() => drop(c.k, c.id)}
          testID={`report-chip-${i}`}
        />
      ))}
      {all.length > 3 && (
        <ChipX label={`+${all.length - 3} more`} testID="report-chip-more" />
      )}
    </View>
  );
}

// The cylindrical wheel date picker (v3) in a sheet; the phone's own calendar stays as the fallback below it.
const ROW = 44;
export function WheelSheet(p: {
  label: string;
  value: string;
  onClose: () => void;
  onPick: (iso: string) => void;
  testID: string;
}) {
  const styles = useStyles();
  const base = toDate(p.value);
  const today = new Date();
  const days = useMemo(
    () =>
      Array.from({ length: 731 }, (_, i) => {
        const d = new Date(today);
        d.setDate(d.getDate() - i);
        return isoOf(d);
      }),
    [],
  ); // eslint-disable-line react-hooks/exhaustive-deps
  const start = Math.max(0, days.indexOf(isoOf(base)));
  const [sel, setSel] = useState(start);
  const y = useSharedValue(start * ROW);
  const onScroll = useAnimatedScrollHandler((e) => {
    y.value = e.contentOffset.y;
  });
  return (
    <Sheet onClose={p.onClose} testID={`${p.testID}-wheel`}>
      <Text style={styles.wheelTitle}>{p.label}</Text>
      <View style={styles.wheelBox}>
        <View style={styles.wheelBand} />
        <Animated.ScrollView
          style={{ height: ROW * 5 }}
          contentContainerStyle={{ paddingVertical: ROW * 2 }}
          snapToInterval={ROW}
          decelerationRate="fast"
          contentOffset={{ x: 0, y: start * ROW }}
          onScroll={onScroll}
          scrollEventThrottle={16}
          onMomentumScrollEnd={(e) =>
            setSel(Math.round(e.nativeEvent.contentOffset.y / ROW))
          }
          onScrollEndDrag={(e) =>
            setSel(Math.round(e.nativeEvent.contentOffset.y / ROW))
          }
          showsVerticalScrollIndicator={false}
          testID={`${p.testID}-wheel-list`}
        >
          {days.map((d, i) => (
            <WheelRow key={d} i={i} y={y} text={dayText(d)} />
          ))}
        </Animated.ScrollView>
      </View>
      <View style={styles.wheelActions}>
        <DateField
          label="Calendar"
          value={p.value}
          picked={false}
          onChange={p.onPick}
          testID={p.testID}
        />
        <GlowButton
          label={`Done ✓  ${dayText(days[sel] ?? "")}`}
          onPress={() => p.onPick(days[sel])}
          testID={`${p.testID}-done`}
        />
      </View>
    </Sheet>
  );
}
function WheelRow({
  i,
  y,
  text,
}: {
  i: number;
  y: SharedValue<number>;
  text: string;
}) {
  const styles = useStyles();
  const a = useAnimatedStyle(() => {
    const d = interpolate(
      y.value,
      [(i - 2) * ROW, i * ROW, (i + 2) * ROW],
      [-2, 0, 2],
      "clamp",
    );
    return {
      opacity: 1 - Math.abs(d) * 0.35,
      transform: [
        { perspective: 400 },
        { rotateX: `${d * 28}deg` },
        { scale: 1 - Math.abs(d) * 0.08 },
      ],
    };
  });
  return <Animated.Text style={[styles.wheelRow, a]}>{text}</Animated.Text>;
}
