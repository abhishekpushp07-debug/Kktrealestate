// AP-PR (P20/P21): the Present banner and its PIN-gated exit, shared by /present and /present/cost-sheet.
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { BackHandler, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { toast, useHideBar } from "../kit";
import { usePresent } from "../present";
import { useSession } from "../session";
import { makeStyles } from "../theme";
import { Button } from "../ui";
import { usePinConfirm } from "../write/PinSheet";

// Exit needs the app PIN (checked by the server's /unlock, the cover's own check). Wrong → stay in Present.
export function usePresentExit() {
  const router = useRouter();
  const { writer } = useSession();
  const present = usePresent();
  const { askPin, sheet } = usePinConfirm("leave Present mode");
  const [busy, setBusy] = useState(false);
  const ask = async () => {
    const pin = await askPin(false);
    if (!pin) return;
    setBusy(true);
    const r = await writer.stamp(pin);
    setBusy(false);
    if (r !== "ok") return toast(r === "wrong" ? "Wrong PIN" : "Not checked. Try again.", "alert");
    const back = present.tower?.id;
    const name = present.tower?.name;
    present.exit();
    // Back to the tower it was opened from (the screen under Present in the stack), never a second copy of it.
    if (back) router.dismissTo({ pathname: "/sales/tower/[bid]", params: { bid: back, name } });
    else router.replace("/home");
  };
  return { ask, busy, sheet };
}

export function PresentBanner({ onExit, busy }: { onExit: () => void; busy: boolean }) {
  const styles = useStyles();
  const insets = useSafeAreaInsets();
  const { tower } = usePresent();
  useHideBar(); // the bottom bar is hidden for as long as a Present screen is up
  useEffect(() => {
    const sub = BackHandler.addEventListener("hardwareBackPress", () => {
      onExit();
      return true; // Android back never leaves Present without the PIN
    });
    return () => sub.remove();
  }, [onExit]);
  return (
    <View style={[styles.banner, { paddingTop: insets.top + 8 }]} testID="present-banner">
      <View style={styles.texts}>
        <Text style={styles.title}>Present mode</Text>
        <Text style={styles.sub} numberOfLines={1}>{tower?.name ?? ""}</Text>
      </View>
      <Button label="Exit" kind="quiet" busy={busy} onPress={onExit} testID="present-exit-button" />
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    banner: {
      flexDirection: "row",
      alignItems: "center",
      gap: 12,
      paddingHorizontal: 16,
      paddingBottom: 10,
      backgroundColor: c.meshBase,
      borderBottomWidth: 1,
      borderBottomColor: c.ringTrack,
    },
    texts: { flex: 1 },
    title: { color: c.onBg, fontSize: 16, fontWeight: "800", letterSpacing: 0.3 },
    sub: { color: c.onBgMuted, fontSize: 13, fontWeight: "600" },
  }),
);
