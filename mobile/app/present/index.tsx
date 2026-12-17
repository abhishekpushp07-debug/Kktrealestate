// AP-PR (P20/P21): Present mode — the customer-safe flat (GET /sales/flats/{id}/present) and the other flats of
// the same tower (ids + numbers from the snapshot; no status or price until a flat is chosen). Only Present routes.
import { useRouter } from "expo-router";
import { memo, useEffect, useState } from "react";
import { Image, Linking, Pressable, ScrollView, StyleSheet, Text, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { WEBSITE } from "@/src/config";
import { money } from "@/src/format";
import { PulseDots } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { type PresentTower, usePresent } from "@/src/present";
import { STATUS } from "@/src/sales/model";
import { PresentBanner, usePresentExit } from "@/src/sales/PresentChrome";
import { useSession } from "@/src/session";
import { makeStyles, useTheme } from "@/src/theme";
import { Button } from "@/src/ui";

type PresentOut = {
  flat_number: string; floor_label?: string | null; tower?: string | null; flat_type?: string | null;
  area_sqft?: number | null; facing?: string | null; is_corner?: boolean | null; status: string;
  list_price_paise?: number | null; photos: { url: string }[];
  media: { hero_images: string[]; video_urls: string[]; virtual_tour_urls: string[] };
};
// "Watch video 2", "Open the virtual tour" — opened outside the app (the system browser).
const linkLabel = (i: number, videos: number, tours: number) =>
  i < videos
    ? `Watch the video${videos > 1 ? ` ${i + 1}` : ""}`
    : `Open the virtual tour${tours > 1 ? ` ${i - videos + 1}` : ""}`;
const abs = (u: string) => (u.startsWith("/") ? `${WEBSITE}${u}` : u);

export default function Present() {
  const router = useRouter();
  const styles = useStyles();
  const insets = useSafeAreaInsets();
  const { request } = useSession();
  const present = usePresent();
  const exit = usePresentExit();
  const [got, setGot] = useState<{ id: string; data?: PresentOut; note?: string } | null>(null);
  const id = present.flatId;
  // Q-1603: the photos and the tower's other flats mount after the opening transition, not inside it.
  const [settled, setSettled] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setSettled(true), 350); // after the screen's opening transition
    return () => clearTimeout(t);
  }, []);
  useEffect(() => {
    if (!id) return;
    void request<PresentOut>(`/sales/flats/${id}/present`).then((r) =>
      setGot(r.ok ? { id, data: r.data } : { id, note: "text" in r.reaction ? r.reaction.text : "Not loaded. Check the connection and try again." }),
    );
  }, [request, id]);
  const data = got?.id === id ? (got.data ?? null) : null; // a new flat shows the loader, never the last one
  const note = got?.id === id ? (got.note ?? null) : null;
  if (!present.on) return <View style={styles.screen} testID="present-off" />;
  const s = data ? (STATUS[data.status] ?? STATUS.Blocked) : null;
  const pics = data ? [...data.photos.map((p) => p.url), ...data.media.hero_images].slice(0, 6) : [];
  const links = data ? [...data.media.video_urls, ...data.media.virtual_tour_urls] : [];
  return (
    <View style={styles.screen} testID="present-screen">
      <LiquidBackground still />
      <PresentBanner onExit={() => void exit.ask()} busy={exit.busy} />
      <ScrollView contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + 32 }]}>
        {note && <Text style={styles.note} testID="present-note">{note}</Text>}
        {!data && !note && <PulseDots color="#B79CFF" testID="present-loading" />}
        {data && (
          <>
            {settled && <Photos urls={pics} />}
            <Glass style={styles.box} testID="present-facts">
              <View style={styles.head}>
                <Text style={styles.title} testID="present-flat-number">{data.flat_number}</Text>
                {s && (
                  <View style={[styles.pill, { backgroundColor: s.color }]}>
                    <Text style={[styles.pillText, { color: s.ink }]} testID="present-status">{data.status}</Text>
                  </View>
                )}
              </View>
              <Row k="Tower" v={data.tower} id="tower" />
              <Row k="Floor" v={data.floor_label} id="floor" />
              <Row k="Type" v={data.flat_type} id="type" />
              <Row k="Area" v={data.area_sqft != null ? `${data.area_sqft} sq ft` : null} id="area" />
              <Row k="Facing" v={data.facing ? `${data.facing}${data.is_corner ? " · corner" : ""}` : null} id="facing" />
              <Row k="Price" v={data.list_price_paise != null ? money(data.list_price_paise) : null} id="price" />
            </Glass>
            <Button label="Show customer" onPress={() => router.push("/present/cost-sheet")} testID="present-show-customer" />
            {links.map((u, i) => (
              <Button key={u} label={linkLabel(i, data.media.video_urls.length, data.media.virtual_tour_urls.length)} kind="quiet" onPress={() => void Linking.openURL(u)} testID={`present-link-${i}`} />
            ))}
          </>
        )}
        {settled && present.tower && <TowerPicker tower={present.tower} current={id} onPick={present.pick} />}
      </ScrollView>
      {exit.sheet}
    </View>
  );
}

// Session-only media: each photo is fetched once into memory (a data URI) and shown from there.
function Photos({ urls }: { urls: string[] }) {
  const styles = useStyles();
  const { media } = usePresent();
  const { width } = useWindowDimensions();
  const [srcs, setSrcs] = useState<(string | null)[]>([]);
  useEffect(() => {
    let live = true;
    void Promise.all(urls.map((u) => media(abs(u)))).then((x) => live && setSrcs(x));
    return () => void (live = false);
  }, [urls.join("|"), media]); // eslint-disable-line react-hooks/exhaustive-deps
  const w = Math.min(width - 32, 720);
  const shown = srcs.filter(Boolean) as string[];
  if (!shown.length) return null;
  return (
    <ScrollView horizontal pagingEnabled showsHorizontalScrollIndicator={false} style={{ width: w }} testID="present-photos">
      {shown.map((src, i) => (
        <Image key={i} source={{ uri: src }} style={[styles.photo, { width: w, height: w * 0.6 }]} resizeMode="cover" />
      ))}
    </ScrollView>
  );
}

const TowerPicker = memo(function TowerPicker({ tower, current, onPick }: {
  tower: PresentTower; current: string | null; onPick: (id: string) => void;
}) {
  const styles = useStyles();
  const { variant } = useTheme();
  const onText = variant === "pearl" ? { color: "#FFFFFF" } : null; // ≥ 7:1 on Pearl's deep ink
  return (
    <View style={styles.picker} testID="present-tower">
      <Text style={styles.label}>{`Other flats in ${tower.name}`}</Text>
      {tower.floors.map((f) => (
        <View key={f.label} style={styles.floor}>
          <Text style={styles.floorLabel}>{f.label}</Text>
          <View style={styles.cells}>
            {f.flats.map((x) => (
              <Pressable key={x.id} onPress={() => onPick(x.id)} style={[styles.cell, x.id === current && styles.cellOn]} testID={`present-flat-${x.flat_number}`}>
                <Text style={[styles.cellText, x.id === current && [styles.cellTextOn, onText]]}>{x.flat_number}</Text>
              </Pressable>
            ))}
          </View>
        </View>
      ))}
    </View>
  );
});

function Row({ k, v, id }: { k: string; v?: string | null; id: string }) {
  const styles = useStyles();
  if (v == null || v === "") return null;
  return (
    <View style={styles.row}>
      <Text style={styles.k}>{k}</Text>
      <Text style={styles.v} testID={`present-${id}`}>{v}</Text>
    </View>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, paddingTop: 16, gap: 14, alignItems: "stretch", maxWidth: 760, width: "100%", alignSelf: "center" },
    note: { color: c.onBgMuted, fontSize: 15, padding: 8 },
    photo: { borderRadius: 22 },
    head: { flexDirection: "row", alignItems: "center", justifyContent: "space-between" },
    title: { color: c.onGlass, fontSize: 30, fontWeight: "800" }, // on glass: ≥ 7:1 in every theme
    pill: { borderRadius: 14, paddingHorizontal: 12, paddingVertical: 6 },
    pillText: { fontSize: 14, fontWeight: "800" },
    box: { borderRadius: 22, padding: 18, gap: 10 },
    row: { flexDirection: "row", justifyContent: "space-between", gap: 12 },
    k: { color: c.onGlassMuted, fontSize: 16, fontWeight: "600" },
    v: { color: c.onGlass, fontSize: 16, fontWeight: "800" },
    picker: { gap: 8, marginTop: 8 },
    label: { color: c.onBg, fontSize: 15, fontWeight: "800" },
    floor: { flexDirection: "row", alignItems: "center", gap: 8 },
    floorLabel: { width: 40, color: c.onBg, fontSize: 12, fontWeight: "700", textAlign: "right" },
    cells: { flex: 1, flexDirection: "row", flexWrap: "wrap", gap: 6 },
    cell: { minWidth: 56, minHeight: 44, borderRadius: 12, borderWidth: 1, borderColor: c.ringTrack, alignItems: "center", justifyContent: "center", paddingHorizontal: 8 },
    cellOn: { backgroundColor: c.onBg },
    cellText: { color: c.onBg, fontSize: 12, fontWeight: "700" },
    cellTextOn: { color: c.meshBase },
  }),
);
