// AP-PR (P21): "Show customer" — the full-screen customer cost sheet (POST /sales/flats/{id}/present/cost-sheet:
// the website's breakdown at the list price, its charges + GST and the chosen applicable plan's schedule; P5-free).
// No PDF: the server has no flat-level customer cost-sheet PDF (its cost_sheet document needs a booking), and the
// app never makes PDFs itself.
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { money } from "@/src/format";
import { PulseDots } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { usePresent } from "@/src/present";
import { postRead } from "@/src/sales/model";
import { PresentBanner, usePresentExit } from "@/src/sales/PresentChrome";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Button, Chip } from "@/src/ui";

type Line = { name: string | null; base: string | null; amount_paise: number; gst_percent: number | null; gst_paise: number; total_paise: number };
type Sheet = {
  flat_number: string; list_price_paise: number; agreement_value_paise: number; agreement_gst_percent: number | null;
  agreement_gst_paise: number; charges: Line[]; additional_charges_total_paise: number; gst_total_paise: number;
  total_final_value_paise: number;
  plan: { id: string; name: string | null; installments: { seq: number | null; name: string | null; percent: number | null; trigger_label: string | null }[] } | null;
  plans: { id: string; name: string | null }[];
};

export default function CostSheet() {
  const router = useRouter();
  const styles = useStyles();
  const insets = useSafeAreaInsets();
  const { writer } = useSession();
  const present = usePresent();
  const exit = usePresentExit();
  const [plan, setPlan] = useState<string | null>(null);
  const [got, setGot] = useState<{ key: string; data?: Sheet; note?: string } | null>(null);
  const id = present.flatId;
  const [settled, setSettled] = useState(false); // Q-1603: the sheet mounts after the opening transition
  useEffect(() => {
    const t = setTimeout(() => setSettled(true), 320);
    return () => clearTimeout(t);
  }, []);
  const key = `${id}|${plan ?? ""}`;
  useEffect(() => {
    if (!id) return;
    void postRead<Sheet>(writer, `/sales/flats/${id}/present/cost-sheet`, plan ? { payment_plan_id: plan } : {}).then((r) =>
      setGot(
        r.ok
          ? { key, data: r.data }
          : { key, note: r.code === "COST_NOT_SET" ? "The price for this flat is not ready yet. Please ask the sales team." : r.text },
      ),
    );
  }, [writer, id, plan, key]);
  const data = settled && got?.key === key ? (got.data ?? null) : null;
  const note = got?.key === key ? (got.note ?? null) : null;
  if (!present.on) return <View style={styles.screen} testID="present-off" />;
  return (
    <View style={styles.screen} testID="present-cost-sheet-screen">
      <LiquidBackground still />
      <PresentBanner onExit={() => void exit.ask()} busy={exit.busy} />
      <ScrollView contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + 32 }]}>
        <Button label="Back to the flat" kind="quiet" onPress={() => (router.canGoBack() ? router.back() : router.replace("/present"))} testID="present-cost-back" />
        {note && <Text style={styles.note} testID="present-cost-note">{note}</Text>}
        {!data && !note && <PulseDots color="#B79CFF" testID="present-cost-loading" />}
        {data && (
          <>
            <Text style={styles.title} testID="present-cost-flat">{`Flat ${data.flat_number}`}</Text>
            <Glass style={styles.box} testID="present-cost-price">
              <Row k="Agreement value" v={data.agreement_value_paise} id="agreement" />
              <Row k={`GST on agreement${data.agreement_gst_percent != null ? ` (${data.agreement_gst_percent}%)` : ""}`} v={data.agreement_gst_paise} id="agreement-gst" />
              {data.charges.map((c, i) => (
                <Row key={i} k={c.name ?? "Charge"} sub={[c.base, c.gst_percent != null ? `GST ${c.gst_percent}%` : null].filter(Boolean).join(" · ")} v={c.total_paise} id={`charge-${i}`} />
              ))}
              <Row k="Total GST" v={data.gst_total_paise} id="gst-total" />
              <View style={styles.rule} />
              <Row k="Total" v={data.total_final_value_paise} id="total" big />
            </Glass>
            {data.plans.length > 1 && (
              <View style={styles.chips}>
                {data.plans.map((p) => (
                  <Chip key={p.id} label={p.name ?? "Plan"} active={(plan ?? data.plan?.id) === p.id} onPress={() => setPlan(p.id)} testID={`present-plan-${p.id}`} />
                ))}
              </View>
            )}
            {data.plan && (
              <Glass style={styles.box} testID="present-cost-schedule">
                <Text style={styles.label}>{data.plan.name ?? "Payment plan"}</Text>
                {data.plan.installments.map((x, i) => (
                  <View key={i} style={styles.row}>
                    <Text style={styles.k}>{`${x.name ?? ""}${x.trigger_label ? ` · ${x.trigger_label}` : ""}`}</Text>
                    <Text style={styles.v}>{x.percent != null ? `${x.percent}%` : ""}</Text>
                  </View>
                ))}
              </Glass>
            )}
          </>
        )}
      </ScrollView>
      {exit.sheet}
    </View>
  );
}

function Row({ k, v, id, sub, big }: { k: string; v: number; id: string; sub?: string; big?: boolean }) {
  const styles = useStyles();
  return (
    <View style={styles.row}>
      <View style={styles.kBox}>
        <Text style={[styles.k, big && styles.big]}>{k}</Text>
        {!!sub && <Text style={styles.sub}>{sub}</Text>}
      </View>
      <Text style={[styles.v, big && styles.big]} testID={`present-cost-${id}`}>{money(v)}</Text>
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, paddingTop: 16, gap: 14, maxWidth: 760, width: "100%", alignSelf: "center" },
    note: { color: c.onBg, fontSize: 17, fontWeight: "600", padding: 8 },
    title: { color: c.onBg, fontSize: 30, fontWeight: "800" },
    box: { borderRadius: 22, padding: 20, gap: 12 },
    row: { flexDirection: "row", justifyContent: "space-between", alignItems: "flex-start", gap: 12 },
    kBox: { flex: 1 },
    k: { color: c.onGlass, fontSize: 17, fontWeight: "600" },
    sub: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    v: { color: c.onGlass, fontSize: 17, fontWeight: "800" },
    big: { fontSize: 22, fontWeight: "800" },
    rule: { height: 1, backgroundColor: c.ringTrack },
    label: { color: c.onGlass, fontSize: 17, fontWeight: "800" },
    chips: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  }),
);
