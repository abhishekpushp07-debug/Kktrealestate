// AP-BL: the bookings list — GET /sales/bookings (the website's search, status and project filters, compact view,
// newest first), page after page by the server's cursor, each page's parts joined. Memory cache per filter.
import { useRouter } from "expo-router";
import { memo, useCallback, useEffect, useRef, useState } from "react";
import {
  FlatList,
  Pressable,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { BAR_SPACE } from "@/src/bar";
import {
  dues,
  flatLine,
  getAll,
  type Page,
  type Row,
  STATUSES,
  textOf,
} from "@/src/bookings/data";
import { StatusPill } from "@/src/bookings/Sections";
import { dayText } from "@/src/format";
import { PulseDots, Skeleton } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Chip, Header } from "@/src/ui";
import { GlassSearch } from "@/src/ui/liquid/Controls";

type State = {
  items: Row[];
  cursor: string | null;
  counts?: Record<string, number>;
  done: boolean;
};
type Project = { id: string; name: string };
const LIMIT = 24;

export default function Bookings() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { request, memo: cache } = useSession();
  const [status, setStatus] = useState<string>("Active"); // the website opens on Active
  const [project, setProject] = useState<string | null>(null);
  const [typed, setTyped] = useState("");
  const [search, setSearch] = useState("");
  const [projects, setProjects] = useState<Project[]>([]);
  const key = `bk:list:${status}|${project ?? ""}|${search}`;
  const [st, setSt] = useState<State | null>(
    () => (cache.get(key) as State | undefined) ?? null,
  );
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState<string | null>(null);
  const seq = useRef(0);
  const inflight = useRef(false);
  // A new filter: its cached list at once (if any), else skeletons (React's derived-state update while rendering).
  const [shown, setShown] = useState(key);
  if (shown !== key) {
    setShown(key);
    setSt((cache.get(key) as State | undefined) ?? null);
    setBusy(false);
    setNote(null);
  }

  useEffect(() => {
    const t = setTimeout(() => setSearch(typed.trim()), 400);
    return () => clearTimeout(t);
  }, [typed]);
  useEffect(() => {
    void request<{ items: Project[] }>("/sales/projects?page_size=100").then(
      (r) => r.ok && setProjects(r.data.items),
    );
  }, [request]);

  const load = useCallback(
    async (from: State | null) => {
      const my = ++seq.current;
      inflight.current = true;
      const q = new URLSearchParams({
        view: "compact",
        sort: "-booking_date",
        limit: String(LIMIT),
      });
      if (status) q.set("status", status);
      if (project) q.set("project_id", project);
      if (search) q.set("search", search);
      if (from?.cursor) q.set("cursor", from.cursor);
      const r = await getAll<Page>(request, `/sales/bookings?${q}`, ["items"]);
      if (my !== seq.current) return;
      inflight.current = false;
      setBusy(false);
      setNote(r.ok ? null : textOf(r.reaction));
      if (!r.ok) return;
      const next: State = {
        items: [...(from?.items ?? []), ...r.data.items],
        cursor: r.data.next_cursor ?? null,
        counts: r.data.status_counts ?? from?.counts,
        done: !r.data.next_cursor,
      };
      cache.set(key, next);
      setSt(next);
    },
    [request, cache, key, status, project, search],
  );

  // ...and the first page when nothing is cached; an answer for the last filter no longer counts.
  useEffect(() => {
    seq.current++;
    inflight.current = false;
    if (cache.get(key)) return;
    const t = setTimeout(() => void load(null), 0);
    return () => clearTimeout(t);
  }, [key, cache, load]);

  const more = () => st && !st.done && !inflight.current && void load(st);
  const refresh = () => {
    setBusy(true);
    void load(null);
  };
  const total = st?.counts
    ? Object.values(st.counts).reduce((a, n) => a + n, 0)
    : null;
  const sub = st?.counts
    ? `${st.counts.Active ?? 0} active · ${st.counts.Completed ?? 0} completed · ${st.counts.Cancelled ?? 0} cancelled`
    : "Search, filter and open a booking";
  const open = useCallback(
    (id: string) => router.push({ pathname: "/bookings/[id]", params: { id } }),
    [router],
  );

  return (
    <View style={styles.screen} testID="bookings-screen">
      <LiquidBackground still />
      <Header
        title="Bookings"
        sub={sub}
        onBack={() => router.back()}
        testID="bookings-header"
      />
      {/* the search and filters stay put (the field keeps focus); each filter gets its own list from the top */}
      <View style={styles.bar}>
        <View style={styles.tools}>
          <GlassSearch
            value={typed}
            onChangeText={setTyped}
            placeholder="Search customer, booking or flat"
            placeholderTextColor="#6B7280"
            style={styles.input}
            autoCorrect={false}
            whiteField
            testID="bookings-search"
          />
          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            contentContainerStyle={styles.chips}
          >
            {STATUSES.map((s) => (
              <Chip
                key={s || "all"}
                label={`${s || "All"}${st?.counts ? ` ${s ? (st.counts[s] ?? 0) : (total ?? 0)}` : ""}`}
                active={status === s}
                onPress={() => setStatus(s)}
                testID={`bookings-status-${(s || "all").toLowerCase()}`}
              />
            ))}
          </ScrollView>
          {projects.length > 1 && (
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={styles.chips}
            >
              <Chip
                label="All projects"
                active={!project}
                onPress={() => setProject(null)}
                testID="bookings-project-all"
              />
              {projects.map((p) => (
                <Chip
                  key={p.id}
                  label={p.name}
                  active={project === p.id}
                  onPress={() => setProject(p.id)}
                  testID={`bookings-project-${p.id}`}
                />
              ))}
            </ScrollView>
          )}
        </View>
      </View>
      <FlatList
        key={key}
        data={st?.items ?? []}
        keyExtractor={(b) => b.id}
        renderItem={({ item }) => <BookingRow b={item} onOpen={open} />}
        onEndReached={more}
        onEndReachedThreshold={0.6}
        initialNumToRender={8}
        windowSize={7}
        refreshControl={
          <RefreshControl
            refreshing={busy}
            onRefresh={refresh}
            tintColor="#B79CFF"
          />
        }
        contentContainerStyle={[
          styles.body,
          { paddingBottom: BAR_SPACE + insets.bottom + 16 },
        ]}
        ListHeaderComponent={
          <View style={styles.tools}>
            {note && (
              <Text style={styles.note} testID="bookings-note">
                {note}
              </Text>
            )}
            {!st &&
              !note &&
              [0, 1, 2, 3].map((i) => <Skeleton key={i} style={styles.skel} />)}
            {st && !st.items.length && (
              <Text style={styles.note} testID="bookings-empty">
                No bookings match.
              </Text>
            )}
          </View>
        }
        ListFooterComponent={
          st && !st.done ? (
            <PulseDots color="#B79CFF" testID="bookings-more" />
          ) : undefined
        }
      />
    </View>
  );
}

// The dues line shows when the route returned the card's balance (WP5 ruling B: the server decides).
const BookingRow = memo(function BookingRow({
  b,
  onOpen,
}: {
  b: Row;
  onOpen: (id: string) => void;
}) {
  const styles = useStyles();
  return (
    <Pressable
      onPress={() => onOpen(b.id)}
      testID={`bookings-row-${b.booking_number}`}
    >
      <Glass style={styles.card}>
        <View style={styles.top}>
          <View style={styles.grow}>
            <Text style={styles.name} numberOfLines={1}>
              {b.customer_name}
            </Text>
            <Text
              style={styles.muted}
              numberOfLines={1}
            >{`${b.booking_number} · ${dayText(b.booking_date)}`}</Text>
          </View>
          <StatusPill status={b.status} />
        </View>
        <Text style={styles.caps} numberOfLines={1}>
          {flatLine(b)}
        </Text>
        {!!b.card?.balance && (
          <Text
            style={styles.dues}
            testID={`bookings-dues-${b.booking_number}`}
          >
            {dues(b.card?.balance)}
          </Text>
        )}
      </Glass>
    </Pressable>
  );
});

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: {
      paddingHorizontal: 16,
      gap: 12,
      maxWidth: 760,
      width: "100%",
      alignSelf: "center",
    },
    tools: { gap: 12, marginBottom: 4 },
    bar: {
      paddingHorizontal: 16,
      paddingBottom: 12,
      maxWidth: 760,
      width: "100%",
      alignSelf: "center",
    },
    input: {
      minHeight: 48,
      borderRadius: 14,
      borderWidth: 1,
      borderColor: c.ringTrack,
      paddingHorizontal: 14,
      color: "#0B1030",
      backgroundColor: "#FFFFFF",
      fontSize: 16,
    },
    chips: { gap: 8, paddingRight: 16 },
    note: { color: c.onBg, fontSize: 14, fontWeight: "700" },
    skel: { height: 96, borderRadius: 20 },
    card: { borderRadius: 20, padding: 16, gap: 6 },
    top: { flexDirection: "row", alignItems: "flex-start", gap: 10 },
    grow: { flex: 1, minWidth: 0 },
    name: { color: c.onGlass, fontSize: 17, fontWeight: "800" },
    muted: { color: c.onGlassMuted, fontSize: 13, fontWeight: "600" },
    caps: {
      color: c.onGlassMuted,
      fontSize: 12,
      fontWeight: "800",
      letterSpacing: 0.6,
      textTransform: "uppercase",
    },
    dues: { color: c.onGlass, fontSize: 14, fontWeight: "700" },
  }),
);
