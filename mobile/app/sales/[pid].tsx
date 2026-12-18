// AP-PR: the staff Sales view, step 2 — a project's towers (GET /sales/projects/{id}/towers).
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { FlatList, Pressable, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { BAR_SPACE } from "@/src/bar";
import { PulseDots } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Header } from "@/src/ui";

type Tower = { id: string; name: string; floors?: number; flats_per_floor?: number; block_type_name?: string };

export default function SalesTowers() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { pid, name } = useLocalSearchParams<{ pid: string; name?: string }>();
  const { request } = useSession();
  const [items, setItems] = useState<Tower[] | null>(null);
  const [note, setNote] = useState<string | null>(null);
  useEffect(() => {
    void request<{ items: Tower[] }>(`/sales/projects/${pid}/towers?page_size=100`).then((r) =>
      r.ok ? setItems(r.data.items) : setNote("text" in r.reaction ? r.reaction.text : "Not loaded. Check the connection and try again."),
    );
  }, [request, pid]);
  return (
    <View style={styles.screen} testID="sales-towers-screen">
      <LiquidBackground still />
      <Header title={name ?? "Towers"} sub="Choose a tower" onBack={() => router.back()} testID="sales-towers-header" />
      <FlatList
        data={items ?? []}
        keyExtractor={(t) => t.id}
        contentContainerStyle={[styles.body, { paddingBottom: BAR_SPACE + insets.bottom + 16 }]}
        ListHeaderComponent={
          <View>
            {note && <Text style={styles.note} testID="sales-towers-note">{note}</Text>}
            {!items && !note && <PulseDots color="#B79CFF" testID="sales-towers-loading" />}
            {items?.length === 0 && <Text style={styles.note} testID="sales-towers-empty">No towers in this project yet.</Text>}
          </View>
        }
        renderItem={({ item }) => (
          <Pressable
            onPress={() => router.push({ pathname: "/sales/tower/[bid]", params: { bid: item.id, name: item.name } })}
            testID={`sales-tower-${item.id}`}
          >
            <Glass style={styles.card}>
              <Text style={styles.title}>{item.name}</Text>
              <Text style={styles.sub}>
                {[item.block_type_name, item.floors ? `${item.floors} floors` : null].filter(Boolean).join(" · ")}
              </Text>
            </Glass>
          </Pressable>
        )}
      />
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, paddingTop: 8, gap: 12 },
    note: { color: c.onBgMuted, fontSize: 14, padding: 8 },
    card: { borderRadius: 22, padding: 18, gap: 6, minHeight: 44 },
    title: { color: c.onGlass, fontSize: 18, fontWeight: "800" },
    sub: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
  }),
);
