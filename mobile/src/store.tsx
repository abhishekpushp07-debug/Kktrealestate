// AP-V Store opening screens (REQ-1467/1468): an honest KKT login with "Link this phone", a visible 6-box PIN
// pad once linked, and the navy monogram shield. They call the very same session functions as the private
// cover (link → /link, unlock → POST /unlock); attempt limits and the lock/wipe answers stay on the server/session.
import { useEffect, useRef, useState } from "react";
import { Pressable, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlowButton, PinBoxes } from "./kit";
import { Monogram } from "./monogram";
import { GlassSheen, LiquidBackground } from "./motion";
import { makeStyles } from "./theme";

export function StoreLogin({ onLink }: { onLink: () => void }) {
  const styles = useStyles();
  const insets = useSafeAreaInsets();
  return (
    <View style={[styles.screen, { paddingTop: insets.top + 48 }]} testID="store-login">
      <LiquidBackground still />
      <Monogram size={112} />
      <Text style={styles.brand}>KKT Owner</Text>
      <Text style={styles.sub}>
        The owner app of KKT Constructions. Link this phone once; the office approves it.
      </Text>
      <View style={styles.cta}>
        <GlowButton label="Link this phone" onPress={onLink} testID="link-this-phone-button" />
      </View>
    </View>
  );
}

const KEYS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "", "0", "⌫"];

export function StorePin({ onPin }: { onPin: (pin: string) => unknown }) {
  const styles = useStyles();
  const insets = useSafeAreaInsets();
  const [pin, setPin] = useState("");
  const [busy, setBusy] = useState(false);
  const [wrong, setWrong] = useState(false);
  const alive = useRef(true);
  useEffect(
    () => () => {
      alive.current = false;
    },
    [],
  );
  // Six digits → the same unlock call as the private hidden PIN. Still here afterwards → it was not accepted.
  const submit = async (p: string) => {
    setBusy(true);
    await Promise.resolve(onPin(p));
    await new Promise((r) => setTimeout(r, 200)); // let an accepted PIN move the session inside first
    if (!alive.current) return; // accepted: the session moved inside (or a lock answer moved it away)
    setBusy(false);
    setPin("");
    setWrong(true);
  };
  const press = (k: string) => {
    if (busy || !k) return;
    setWrong(false);
    if (k === "⌫") return setPin((v) => v.slice(0, -1));
    const next = (pin + k).slice(0, 6);
    setPin(next);
    if (next.length === 6) void submit(next);
  };
  return (
    <View style={[styles.screen, { paddingTop: insets.top + 32 }]} testID="store-pin">
      <LiquidBackground still />
      <Monogram size={72} />
      <Text style={styles.title}>Enter your PIN</Text>
      <View style={styles.card}>
        <GlassSheen radius={24} />
        <PinBoxes value={pin} onChange={(v) => !busy && setPin(v.replace(/\D/g, "").slice(0, 6))} testID="store-pin-boxes" />
        <Text style={wrong ? styles.wrong : styles.hint} testID="store-pin-message">
          {wrong ? "Wrong PIN" : busy ? "Checking…" : "6 digits"}
        </Text>
      </View>
      <View style={styles.pad} testID="store-pin-pad">
        {KEYS.map((k, i) => (
          <Pressable
            key={i}
            disabled={!k || busy}
            onPress={() => press(k)}
            style={({ pressed }) => [styles.key, !k && styles.keyBlank, pressed && styles.keyDown]}
            accessibilityLabel={k === "⌫" ? "Delete" : k}
            testID={k ? `store-pin-key-${k === "⌫" ? "del" : k}` : undefined}
          >
            <GlassSheen />
            <Text style={styles.keyText}>{k}</Text>
          </Pressable>
        ))}
      </View>
    </View>
  );
}

// The background/recents shield in Store: plain navy with the monogram (never a deity).
export function StoreShield() {
  const styles = useStyles();
  return (
    <View style={[styles.screen, styles.shield]} testID="store-shield">
      <Monogram size={120} />
    </View>
  );
}

const useStyles = makeStyles((c) => ({
  screen: { flex: 1, alignItems: "center", paddingHorizontal: 24, gap: 14, backgroundColor: "#0B1030" },
  shield: { justifyContent: "center" },
  brand: { color: "#FFFFFF", fontSize: 30, fontWeight: "800", marginTop: 12 },
  sub: { color: "#C9CCF2", fontSize: 15, textAlign: "center", lineHeight: 22, maxWidth: 320 },
  cta: { marginTop: 28, alignSelf: "stretch", maxWidth: 420, width: "100%" },
  title: { color: "#FFFFFF", fontSize: 24, fontWeight: "800", marginTop: 6 },
  card: {
    alignSelf: "stretch",
    maxWidth: 420,
    width: "100%",
    padding: 18,
    gap: 10,
    borderRadius: 24,
    overflow: "hidden",
    backgroundColor: c.glassSolid,
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  hint: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600", textAlign: "center" },
  wrong: { color: c.error, fontSize: 14, fontWeight: "800", textAlign: "center" },
  pad: { flexDirection: "row", flexWrap: "wrap", justifyContent: "center", gap: 14, maxWidth: 300, marginTop: 8 },
  key: {
    width: 76,
    height: 60,
    borderRadius: 22,
    overflow: "hidden",
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.glassSolid,
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  keyBlank: { opacity: 0 },
  keyDown: { transform: [{ scale: 0.96 }], opacity: 0.85 },
  keyText: { color: c.onGlass, fontSize: 24, fontWeight: "800" },
}));
