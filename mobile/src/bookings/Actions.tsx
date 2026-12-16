// AP-BL: the actions menu — GET /sales/bookings/{id}/actions: each action is allowed (null) or carries the website's
// refusal reason, shown in its own words. Nothing runs in this pocket: allowed actions say "Coming soon"
// ("Coming soon (P26)" for Record payment).
import { useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";

import { Sheet, toast } from "../kit";
import { makeStyles } from "../theme";
import { Button } from "../ui";
import { actionName } from "./data";

const soon = (k: string) =>
  k === "record_payment" ? "Coming soon (P26)" : "Coming soon";

export function Actions({
  actions,
  note,
  onRecord,
}: {
  actions: Record<string, string | null> | null;
  note: string | null;
  onRecord: () => void;
}) {
  const styles = useStyles();
  const [open, setOpen] = useState(false);
  const list = Object.entries(actions ?? {});
  return (
    <View style={styles.wrap}>
      <Button
        label="Actions"
        kind="quiet"
        onPress={() => setOpen(true)}
        testID="booking-actions-button"
      />
      {note && (
        <Text style={styles.note} testID="booking-actions-note">
          {note}
        </Text>
      )}
      {open && (
        <Sheet onClose={() => setOpen(false)} testID="booking-actions-sheet">
          <ScrollView contentContainerStyle={styles.sheet}>
            <Text style={styles.title}>Actions</Text>
            {!list.length && (
              <Text style={styles.why}>
                {note ?? "No actions for this booking."}
              </Text>
            )}
            {list.map(([k, why]) => (
              <Pressable
                key={k}
                disabled={!!why}
                onPress={() => {
                if (k !== "record_payment") return toast(soon(k), "check");
                setOpen(false);
                onRecord(); // AP-PY: allowed by /actions → the payment form
              }}
                style={({ pressed }) => [styles.row, pressed && styles.pressed]}
                testID={`booking-action-${k}`}
              >
                <Text style={[styles.name, !!why && styles.off]}>
                  {actionName(k)}
                </Text>
                <Text style={styles.why} testID={`booking-action-${k}-state`}>
                  {why ?? soon(k)}
                </Text>
              </Pressable>
            ))}
          </ScrollView>
        </Sheet>
      )}
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    wrap: { gap: 8 },
    sheet: { paddingHorizontal: 20, paddingBottom: 24 },
    title: {
      color: c.onGlass,
      fontSize: 20,
      fontWeight: "800",
      marginBottom: 8,
    },
    row: {
      minHeight: 56,
      paddingVertical: 10,
      gap: 2,
      borderTopWidth: StyleSheet.hairlineWidth,
      borderTopColor: c.ringTrack,
    },
    pressed: { opacity: 0.7 },
    name: { color: c.onGlass, fontSize: 16, fontWeight: "800" },
    off: { color: c.onGlassMuted },
    why: { color: c.onGlassMuted, fontSize: 14, fontWeight: "600" },
    note: { color: c.onBg, fontSize: 14, fontWeight: "700" },
  }),
);
