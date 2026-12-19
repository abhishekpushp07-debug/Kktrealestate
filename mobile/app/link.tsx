import { useRouter } from "expo-router";
import { useState } from "react";
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  Text,
  TextInput,
  View,
} from "react-native";

import { LINK_BY_PHONE_LAB } from "@/src/config";
import { PinBoxes, ScanRing } from "@/src/kit";
import { GlassSheen, LiquidBackground } from "@/src/motion";
import { useSession } from "@/src/session";
import { makeStyles, useTheme } from "@/src/theme";
import { Button, Header } from "@/src/ui";

// README §4 + AP-UL (REQ-1816): company code + email + PIN → POST /link → "waiting" while GET /link polls every 15 s.
export default function LinkScreen() {
  const { phase } = useSession();
  const router = useRouter();
  const styles = useStyles();
  const back = () => (router.canGoBack() ? router.back() : router.replace("/"));
  return (
    <KeyboardAvoidingView
      style={styles.screen}
      behavior={Platform.OS === "ios" ? "padding" : "height"}
    >
      <LiquidBackground still />
      <Header title="Link this phone" onBack={back} testID="link-header" />
      <ScrollView
        contentContainerStyle={styles.body}
        keyboardShouldPersistTaps="handled"
      >
        {phase === "pending" ? <Waiting /> : <LinkFormCard />}
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

function LinkFormCard() {
  const { link } = useSession();
  const styles = useStyles();
  const { colors } = useTheme();
  const [form, setForm] = useState({ code: "", email: "", phone: "", pin: "" });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const set = (k: keyof typeof form) => (v: string) =>
    setForm((f) => ({ ...f, [k]: v }));
  const submit = async () => {
    const who = LINK_BY_PHONE_LAB ? form.phone.trim() : form.email.trim();
    if (!form.code.trim() || !who || form.pin.length < 4)
      return setError("Fill in all three.");
    if (!LINK_BY_PHONE_LAB && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(who))
      return setError("Check the email address.");
    setBusy(true);
    setError(await link(form));
    setBusy(false);
  };
  const field = {
    placeholderTextColor: colors.muted,
    style: styles.input,
    autoCorrect: false,
  };
  return (
    <View style={styles.card} testID="link-form">
      <GlassSheen radius={26} />
      <Text style={styles.lead}>
        Use your own website staff login: the company code, your{" "}
        {LINK_BY_PHONE_LAB ? "phone number" : "email"} and your PIN. You are asked
        this only once on this phone.
      </Text>
      <Text style={styles.label}>Company code</Text>
      <TextInput
        {...field}
        testID="link-company-code-input"
        value={form.code}
        onChangeText={set("code")}
        autoCapitalize="characters"
        placeholder="e.g. KK0001"
        maxLength={12}
      />
      {LINK_BY_PHONE_LAB ? (
        <>
          <Text style={styles.label}>Phone number</Text>
          <TextInput
            {...field}
            testID="link-phone-input"
            value={form.phone}
            onChangeText={set("phone")}
            keyboardType="phone-pad"
            placeholder="10-digit mobile number"
            maxLength={20}
          />
        </>
      ) : (
        <>
          <Text style={styles.label}>Email</Text>
          <TextInput
            {...field}
            testID="link-email-input"
            value={form.email}
            onChangeText={set("email")}
            keyboardType="email-address"
            autoCapitalize="none"
            autoComplete="email"
            textContentType="emailAddress"
            placeholder="you@example.com"
            maxLength={120}
          />
        </>
      )}
      <Text style={styles.label}>PIN</Text>
      <PinBoxes
        value={form.pin}
        onChange={set("pin")}
        testID="link-pin-input"
      />
      {!!error && (
        <Text style={styles.error} testID="link-error-text">
          {error}
        </Text>
      )}
      <Button
        label="Send request"
        onPress={submit}
        busy={busy}
        testID="link-submit-button"
      />
    </View>
  );
}

function Waiting() {
  const { restartLink } = useSession();
  const styles = useStyles();
  const { colors } = useTheme();
  return (
    <View style={styles.card} testID="link-waiting">
      <GlassSheen radius={26} />
      <ScanRing />
      <Text style={styles.waitTitle} testID="link-waiting-text">
        Waiting for the owner to approve…
      </Text>
      <Text style={styles.lead}>
        The Owner approves it in Settings → Owner app → Pending. This screen
        checks every 15 seconds and opens by itself once approved.
      </Text>
      <Button
        kind="quiet"
        label="Start again"
        onPress={restartLink}
        testID="link-start-again-button"
      />
    </View>
  );
}

const useStyles = makeStyles((c) => ({
  screen: { flex: 1, backgroundColor: c.surface },
  body: {
    padding: 20,
    paddingBottom: 48,
    width: "100%",
    maxWidth: 560,
    alignSelf: "center",
  },
  card: {
    backgroundColor: c.glassSolid,
    borderRadius: 26,
    padding: 22,
    gap: 8,
    borderWidth: 1,
    borderColor: c.glassBorder,
    shadowColor: c.glassShadow,
    shadowOpacity: 0.16,
    shadowRadius: 22,
    shadowOffset: { width: 0, height: 10 },
    elevation: 4,
  },
  lead: {
    color: c.onSurfaceTertiary,
    fontSize: 14,
    lineHeight: 21,
    marginBottom: 8,
  },
  label: {
    color: c.onSurfaceSecondary,
    fontSize: 13,
    fontWeight: "600",
    marginTop: 8,
  },
  input: {
    minHeight: 52,
    borderRadius: 16,
    borderWidth: 1,
    borderColor: c.borderStrong, // AP-UI5: a visible recessed rim
    position: "relative", // web: paint above the pane's absolute glass layers (native already does)
    backgroundColor: c.glass,
    paddingHorizontal: 14,
    fontSize: 16,
    color: c.onSurface,
    marginBottom: 4,
  },
  error: { color: c.error, fontSize: 14, lineHeight: 20, marginVertical: 8 },
  waitTitle: {
    color: c.heading,
    fontSize: 18,
    fontWeight: "700",
    lineHeight: 26,
    textAlign: "center",
    marginTop: 12,
  },
}));
