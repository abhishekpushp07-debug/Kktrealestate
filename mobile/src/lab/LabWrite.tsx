// AP-W1 test harness (development bundles only: app/lab-write.tsx requires it under __DEV__, so release bundles drop it). It drives the real write client and
// the real Confirm-with-PIN sheet against the preview server WITHOUT writing business data:
// - a "dry" payment: a well-formed POST /sales/payments for a booking id that does not exist, so the server runs
//   its PIN check and then refuses with 404 (nothing written);
// - book prepares (a book is a file row, not business data).
// A fetch wrapper can drop the answer after the request was sent (the forced network drop of Q-1580) or hold a
// send back (to let the PIN stamp run out, JRN-1034). Results are on window.__lab for the browser harness.
import { useEffect, useRef } from "react";
import { Text, View } from "react-native";

import { useSession } from "@/src/session";
import { runWrite } from "@/src/write/client";
import { usePinConfirm } from "@/src/write/PinSheet";

type Lab = {
  dropNext: number; // answers to throw away after send
  holdMs: number; // delay before the next payment send
  pin: string | null; // auto PIN for bulk runs (null = use the sheet)
  sent: { path: string; key: string | null; at: number }[];
  pay: (uiPin: boolean) => Promise<unknown>;
  book: (kind: string, format: string) => Promise<unknown>;
};

const isDev = typeof __DEV__ !== "undefined" && __DEV__;

export default function LabWrite() {
  const { writer, request } = useSession();
  const { askPin, sheet } = usePinConfirm("send the test payment");
  const lab = useRef<Lab | null>(null);
  useEffect(() => {
    if (!isDev) return;
    const L: Lab = { dropNext: 0, holdMs: 0, pin: null, sent: [], pay: async () => null, book: async () => null };
    const fetcher: typeof fetch = async (input, init) => {
      const h = (init?.headers ?? {}) as Record<string, string>;
      const path = String(input).split("/owner-app/v1")[1] ?? String(input);
      if (L.holdMs && path.startsWith("/sales/payments")) {
        const ms = L.holdMs;
        L.holdMs = 0;
        await new Promise((r) => setTimeout(r, ms));
      }
      L.sent.push({ path, key: h["Idempotency-Key"] ?? null, at: Date.now() });
      const res = await fetch(input, init);
      if (L.dropNext > 0) {
        L.dropNext--;
        throw new TypeError("lab: answer dropped after send");
      }
      return res;
    };
    L.pay = async (uiPin: boolean) => {
      const modes = await request<{ items: { id: string }[] }>("/sales/payment-modes");
      const mode = modes.ok ? modes.data.items[0]?.id : undefined;
      const body = {
        booking_id: "00000000-0000-4000-8000-0000000a0001", // no such booking: refused after the PIN check
        amount: 1,
        payment_date: new Date().toISOString().slice(0, 10),
        payment_mode_id: mode,
      };
      return runWrite(
        { id: "lab-pay", path: "/sales/payments", body, pin: true },
        { writer, fetcher, askPin: uiPin ? askPin : async () => L.pin },
      );
    };
    L.book = (kind: string, format: string) =>
      runWrite({ id: "lab-book", path: "/books", body: { kind, format }, replays: false }, { writer, fetcher });
    lab.current = L;
    (globalThis as { __lab?: Lab }).__lab = L;
  }, [writer, request, askPin]);
  if (!isDev) return null;
  return (
    <View style={{ flex: 1, padding: 24, paddingTop: 80, backgroundColor: "#0B1030" }} testID="lab-write">
      <Text style={{ color: "#FFFFFF", fontSize: 18, fontWeight: "800" }}>Write harness (dev only)</Text>
      {sheet}
    </View>
  );
}
