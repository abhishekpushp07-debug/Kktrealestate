// AP-PR: the staff Sales view, step 1 — the projects this person can see (GET /sales/projects).
import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { FlatList, Pressable, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { BAR_SPACE } from "@/src/bar";
import { PulseDots } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { STATUS } from "@/src/sales/model";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Header } from "@/src/ui";

type Project = { id: string; name: string; code?: string; inventory_summary?: { counters?: Record<string, number> } };

export default function SalesProjects() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { request } = useSession();
  const [items, setItems] = useState<Project[] | null>(null);
  const [note, setNote] = useState<string | null>(null);
  useEffect(() => {
    void request<{ items: Project[] }>("/sales/projects?page_size=100").then((r) =>
      r.ok ? setItems(r.data.items) : setNote("text" in r.reaction ? r.reaction.text : "Not loaded. Check the connection and try again."),
    );
  }, [request]);
  return (
    <View style={styles.screen} testID="sales-projects-screen">
      <LiquidBackground still />
      <Header title="Flats" sub="Projects, towers and the building view" onBack={() => router.back()} testID="sales-header" />
      <FlatList
        data={items ?? []}
        keyExtractor={(p) => p.id}
        contentContainerStyle={[styles.body, { paddingBottom: BAR_SPACE + insets.bottom + 16 }]}
        ListHeaderComponent={
          <View>
            {note && <Text style={styles.note} testID="sales-projects-note">{note}</Text>}
            {!items && !note && <PulseDots color="#B79CFF" testID="sales-projects-loading" />}
            {items?.length === 0 && <Text style={styles.note} testID="sales-projects-empty">No projects to show yet.</Text>}
          </View>
        }
        renderItem={({ item }) => (
          <Pressable
            onPress={() => router.push({ pathname: "/sales/[pid]", params: { pid: item.id, name: item.name } })}
            testID={`sales-project-${item.id}`}
          >
            <Glass style={styles.card}>
              <Text style={styles.title}>{item.name}</Text>
              <Counts c={item.inventory_summary?.counters} />
            </Glass>
          </Pressable>
        )}
      />
    </View>
  );
}

export function Counts({ c }: { c?: Record<string, number> }) {
  const styles = useStyles();
  if (!c) return null;
  return (
    <View style={styles.counts}>
      {(
        [
          ["Available", "available"],
          ["Hold", "held"],
          ["Booked", "booked"],
          ["Sold", "sold"],
        ] as const
      ).map(([k, key]) => (
        <View key={k} style={styles.count}>
          <View style={[styles.dot, { backgroundColor: STATUS[k].color }]} />
          <Text style={styles.countText}>{`${k} ${c[key] ?? 0}`}</Text>
        </View>
      ))}
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, paddingTop: 8, gap: 12 },
    note: { color: c.onBgMuted, fontSize: 14, padding: 8 },
    card: { borderRadius: 22, padding: 18, gap: 10, minHeight: 44 },
    title: { color: c.onGlass, fontSize: 18, fontWeight: "800" },
    counts: { flexDirection: "row", flexWrap: "wrap", gap: 12 },
    count: { flexDirection: "row", alignItems: "center", gap: 6 },
    dot: { width: 10, height: 10, borderRadius: 5 },
    countText: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
  }),
);
