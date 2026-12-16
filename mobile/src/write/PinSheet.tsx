// AP-W1: the "Confirm with PIN" glass sheet (REQ-1631), in the A-UI5 material (the kit Sheet carries the liquid
// skin, the blur and the reduce-motion fade). The PIN lives only in this component until it is handed to the
// write client, which spends it on one server stamp; it is never stored.
import { useCallback, useRef, useState } from "react";
import { StyleSheet, Text, View } from "react-native";

import { PinBoxes, Sheet } from "../kit";
import { makeStyles } from "../theme";
import { Button } from "../ui";

export function usePinConfirm(action: string) {
  const styles = useStyles();
  const [open, setOpen] = useState(false);
  const [again, setAgain] = useState(false);
  const [pin, setPin] = useState("");
  const done = useRef<((p: string | null) => void) | null>(null);
  const askPin = useCallback(
    (re: boolean) =>
      new Promise<string | null>((resolve) => {
        done.current = resolve;
        setAgain(re);
        setPin("");
        setOpen(true);
      }),
    [],
  );
  const finish = (v: string | null) => {
    const r = done.current;
    done.current = null;
    setOpen(false);
    r?.(v);
  };
  const sheet = open ? (
    <Sheet onClose={() => finish(null)} testID="pin-sheet">
      <View style={styles.body}>
        <Text style={styles.title} testID="pin-sheet-title">
          Confirm with PIN
        </Text>
        <Text style={styles.sub} testID="pin-sheet-sub">
          {again
            ? "The confirmation ran out. Enter your PIN once more."
            : `Enter your 6-digit PIN to ${action}.`}
        </Text>
        <PinBoxes
          value={pin}
          onChange={(v) => {
            setPin(v);
            if (v.length === 6) finish(v);
          }}
          testID="pin-sheet-input"
        />
        <Button
          label="Cancel"
          kind="quiet"
          onPress={() => finish(null)}
          testID="pin-sheet-cancel-button"
        />
      </View>
    </Sheet>
  ) : null;
  return { askPin, sheet };
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    body: { paddingHorizontal: 20, paddingBottom: 8, gap: 14 },
    title: { color: c.onGlass, fontSize: 22, fontWeight: "800" },
    sub: { color: c.onGlassMuted, fontSize: 14, lineHeight: 20 },
  }),
);
