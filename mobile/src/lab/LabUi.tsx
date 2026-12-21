// AP-UI7b component demo (development bundles only, see app/lab-ui.tsx). No network at all: every "success" here
// is MOCKED with a timer, so the ✓ morph of write buttons can be shown without writing anything on the server.
import { useState } from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { ChipX, Segmented, Stepper, Toggle, toast } from "@/src/kit";
import { LiquidBackground } from "@/src/motion";
import { makeStyles } from "@/src/theme";
import { Button, Chip, Header } from "@/src/ui";
import { GlassCheck, GlassSearch, useDoneFlash } from "@/src/ui/liquid/Controls";

export default function LabUi() {
  const styles = useStyles();
  const insets = useSafeAreaInsets();
  const { done, flash } = useDoneFlash();
  const [busy, setBusy] = useState<string | null>(null);
  const [q, setQ] = useState("Tower C");
  const [seg, setSeg] = useState("week");
  const [on, setOn] = useState(true);
  const [checks, setChecks] = useState([true, false]);
  const [day, setDay] = useState(3);
  // a mocked write: "sending" for 0.6 s, then the success the real screen already knows → ✓ → next step
  const mock = (key: string) => {
    if (busy || done) return;
    setBusy(key);
    setTimeout(() => {
      setBusy(null);
      void flash(key).then(() => toast(`Next step after "${key}" (mocked)`));
    }, 600);
  };
  return (
    <View style={styles.page} testID="lab-ui">
      <LiquidBackground still />
      <ScrollView contentContainerStyle={[styles.body, { paddingTop: insets.top + 8 }]}>
        <Header title="Controls demo" sub="Development only · successes are mocked, nothing is sent" testID="lab-ui-header" />
        <Text style={styles.h}>✓ morph (mocked success)</Text>
        <Button label="Record with PIN" busy={busy === "pay"} done={done === "pay"} onPress={() => mock("pay")} testID="lab-ui-primary" />
        <Button label="Release" kind="quiet" busy={busy === "release"} done={done === "release"} onPress={() => mock("release")} testID="lab-ui-quiet" />
        <Text style={styles.h}>Search with a glass ✕</Text>
        <GlassSearch value={q} onChangeText={setQ} placeholder="Search customer, booking or flat" style={styles.input} whiteField testID="lab-ui-search" />
        <Text style={styles.h}>Segmented and switch</Text>
        <Segmented
          items={[
            { id: "day", label: "Day" },
            { id: "week", label: "Week" },
            { id: "month", label: "Month" },
            { id: "year", label: "Year" },
          ]}
          value={seg}
          onChange={setSeg}
          testID="lab-ui-seg"
        />
        <View style={styles.row}>
          <Text style={styles.t}>Reduce motion in app</Text>
          <Toggle on={on} onChange={setOn} testID="lab-ui-toggle" label="Reduce motion in app" />
        </View>
        <Text style={styles.h}>Glass checkboxes</Text>
        {["Tower A", "Tower C"].map((n, i) => (
          <View key={n} style={styles.row}>
            <Text style={styles.t} onPress={() => setChecks(checks.map((c, j) => (j === i ? !c : c)))} testID={`lab-ui-check-${i}`}>
              {n}
            </Text>
            <GlassCheck on={checks[i]} />
          </View>
        ))}
        <Text style={styles.h}>Pills, chips, stepper</Text>
        <View style={styles.row}>
          <Chip label="All" active onPress={() => undefined} testID="lab-ui-chip-on" />
          <Chip label="Booked" onPress={() => undefined} testID="lab-ui-chip" />
          <ChipX label="Tower C" onRemove={() => undefined} testID="lab-ui-chipx" />
        </View>
        <Stepper value={`${day} Dec`} onMinus={() => setDay(day - 1)} onPlus={() => setDay(day + 1)} minusName="Previous day" plusName="Next day" testID="lab-ui-stepper" />
      </ScrollView>
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    page: { flex: 1 },
    body: { paddingHorizontal: 20, paddingBottom: 140, gap: 12 },
    h: { color: c.onBg, fontSize: 15, fontWeight: "800", marginTop: 12 },
    row: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 8, flexWrap: "wrap" },
    t: { color: c.onBg, fontSize: 15, fontWeight: "600" },
    input: { minHeight: 48, borderRadius: 14, borderWidth: 1, borderColor: c.ringTrack, paddingHorizontal: 14, color: "#0B1030", backgroundColor: "#FFFFFF", fontSize: 16 },
  }),
);
