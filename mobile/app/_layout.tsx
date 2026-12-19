import { Stack } from "expo-router";
import {
  allowScreenCaptureAsync,
  preventScreenCaptureAsync,
} from "expo-screen-capture";
import { StatusBar } from "expo-status-bar";
import { useEffect, useRef, useState } from "react";
import { LogBox, Platform, StyleSheet, Text, View } from "react-native";
import Animated, { FadeIn, FadeOut } from "react-native-reanimated";
import { GestureHandlerRootView } from "react-native-gesture-handler";
import { SafeAreaProvider } from "react-native-safe-area-context";

import { ErrorBoundary } from "@/src/components/error-boundary";
import { BottomBar } from "@/src/bar";
import { Cover } from "@/src/cover";
import { VARIANT } from "@/src/config";
import { DonePill, ToastHost } from "@/src/kit";
import { StoreShield } from "@/src/store";
import { LiquidBackground } from "@/src/motion";
import { useTheme } from "@/src/theme";
import { PresentGuard, PresentProvider, usePresent } from "@/src/present";
import { SessionProvider, useSession } from "@/src/session";
import { loadThemePref } from "@/src/theme";

LogBox.ignoreAllLogs(true);

export default function RootLayout() {
  useEffect(() => {
    void loadThemePref(); // AP-UI: the remembered System / Light / Dark
  }, []);
  return (
    <GestureHandlerRootView style={styles.root}>
      <ErrorBoundary>
        <SafeAreaProvider>
          <SessionProvider>
            <PresentProvider>
              <Routes />
            </PresentProvider>
          </SessionProvider>
        </SafeAreaProvider>
      </ErrorBoundary>
    </GestureHandlerRootView>
  );
}

function Routes() {
  const { phase, shield } = useSession();
  const { variant } = useTheme();
  const inside = phase === "inside";
  const presenting = usePresent().on; // AP-PR: Present mode hides the bottom bar
  // v4 "Done ✓": when the owner's approval arrives (pending → linked), a 1.2 s pill shows before the quiet cover.
  const prev = useRef(phase);
  const [approved, setApproved] = useState(false);
  useEffect(() => {
    if (prev.current === "pending" && phase === "linked") setApproved(true);
    prev.current = phase;
  }, [phase]);
  useEffect(() => {
    if (!approved) return;
    const t = setTimeout(() => setApproved(false), 1200);
    return () => clearTimeout(t);
  }, [approved]);
  useEffect(() => {
    if (!inside || Platform.OS === "web") return; // README §8: FLAG_SECURE on every window after the PIN
    void preventScreenCaptureAsync("inside");
    return () => {
      void allowScreenCaptureAsync("inside");
    };
  }, [inside]);
  return (
    <View style={styles.root}>
      <StatusBar style={variant === "night" ? "light" : "dark"} />
      <Stack
        screenOptions={{
          headerShown: false,
          title: VARIANT === "store" ? "KKT Owner" : "Hindu", // AP-DOC (JRN-1084): no cover wording in a store build's page title
          animation: "fade",
        }}
      >
        <Stack.Protected guard={!inside}>
          <Stack.Screen name="index" />
        </Stack.Protected>
        <Stack.Protected guard={phase === "unlinked" || phase === "pending"}>
          <Stack.Screen name="link" />
        </Stack.Protected>
        <Stack.Protected guard={inside}>
          <Stack.Screen name="home" />
          <Stack.Screen name="settings" />
          <Stack.Screen name="report/[id]" />
          <Stack.Screen name="universal" />
          <Stack.Screen name="bookings/index" />
          <Stack.Screen name="bookings/[id]" />
          {/* AP-W1-r2: these were outside the guard, so a reload on them drew the screen before the PIN */}
          <Stack.Screen name="downloads" />
          <Stack.Screen name="sales/index" />
          <Stack.Screen name="sales/[pid]" />
          <Stack.Screen name="sales/tower/[bid]" />
          <Stack.Screen name="book/[fid]" />
          <Stack.Screen name="pay/[bid]" />
          <Stack.Screen name="life/[bid]" />
          <Stack.Screen name="cheques" />
          <Stack.Screen name="present/index" options={{ gestureEnabled: false }} />
          <Stack.Screen name="present/cost-sheet" options={{ gestureEnabled: false }} />
        </Stack.Protected>
      </Stack>
      {inside && !presenting && <BottomBar />}
      {inside && <PresentGuard />}
      <ToastHost />
      {approved && <Approved />}
      {shield && (
        <View style={StyleSheet.absoluteFill} testID="app-shield">
          {VARIANT === "store" ? <StoreShield /> : <Cover mode="shield" />}
        </View>
      )}
    </View>
  );
}

function Approved() {
  const { colors } = useTheme();
  return (
    <Animated.View
      entering={FadeIn.duration(180)}
      exiting={FadeOut.duration(220)}
      style={[StyleSheet.absoluteFill, styles.approved]}
      testID="link-approved"
    >
      <LiquidBackground still />
      <DonePill label="Done" testID="link-done-pill" />
      <Text style={[styles.approvedText, { color: colors.onBg }]}>
        This phone is linked
      </Text>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  approved: { alignItems: "center", justifyContent: "center", gap: 14 },
  approvedText: { fontSize: 16, fontWeight: "700" },
});
