import { useLocalSearchParams, useRouter } from "expo-router";
import { StatusBar } from "expo-status-bar";
import {
  type ComponentRef,
  memo,
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import {
  useWindowDimensions,
  RefreshControl,
  ScrollView,
  Text,
  View,
} from "react-native";
import { GestureDetector } from "react-native-gesture-handler";
import Animated, { FadeInDown } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import {
  ORB_ACCENTS,
  SECTIONS,
  type SectionId,
  useAccent,
} from "@/src/accents";
import { BAR_SPACE } from "@/src/bar";
import { BULGE, BulgeDrop, useBulge, useLean } from "@/src/bulge";
import { HEADLINES, type Report } from "@/src/cards";
import { Fit } from "@/src/fit";
import { figure, short } from "@/src/format";
import {
  GlassDisc,
  Icon,
  LiveDot,
  type Origin,
  PulseDots,
  Ring,
  Sheet,
  Skeleton,
  Spring,
} from "@/src/kit";
import { LiquidOrb, orbOf, tick, useNameTip } from "@/src/ui/liquid/Orb";
import { LinearGradient } from "expo-linear-gradient";
import { GlassSheen, LiquidBackground, useCalm } from "@/src/motion";
import { modeWord } from "@/src/reports";
import { useSession } from "@/src/session";
import { flipNight, makeStyles, useTheme } from "@/src/theme";
import { Button } from "@/src/ui";
import { LiquidSwitch } from "@/src/ui/liquid/LiquidSwitch";

// The catalog's cards in four folders (a report not listed here lands in "Other").
type Folder = { id: SectionId; name: string; icon: string; cards: Report[] };
const num = (v: unknown) =>
  typeof v === "number" && Number.isFinite(v) ? v : null;

// A-UI5-r1 (performance only): the folder layer below owns the open state and the route params, and the
// heavy Home body is memoized, so a tab press or a tile tap that opens a sheet no longer re-renders the grid,
// the rings and the background under it. Same folders, same params, same sheet, same actions.
function useFolders(): Folder[] {
  const { inside } = useSession();
  const { catalog, figures } = inside;
  return useMemo(() => {
    const cards = (catalog?.reports ?? []).filter(
      (r) => figures[r.id]?.kind !== "hidden",
    );
    // AP-UI3: the 2×3 grid (Money, Cash, Sales, Stock, Books, Universal); a tile shows only with something inside.
    const known = new Set(SECTIONS.flatMap((f) => f.reports));
    return [
      ...SECTIONS.map((f) => ({
        ...f,
        cards: f.reports.flatMap((id) => cards.filter((c) => c.id === id)),
      })),
      {
        id: "other" as const,
        name: "Other",
        icon: "grid",
        cards: cards.filter((c) => !known.has(c.id)),
      },
    ].filter((f) => f.cards.length || f.id === "sales") as Folder[]; // AP-BL: Sales also holds Flats + Bookings
  }, [catalog, figures]);
}

export default function Home() {
  const router = useRouter();
  const { width } = useWindowDimensions();
  const cardW = (Math.min(width, 760) - 32 - 12) / 2; // two equal columns, full width, one 12 gap
  const styles = useStyles();
  const folders = useFolders();
  const { folder: param, t: nonce } = useLocalSearchParams<{
    folder?: string;
    t?: string;
  }>();
  const [open, setOpen] = useState<string | null>(param ? param : null);
  const [from, setFrom] = useState<Origin | null>(null);
  // The bottom bar's Money / Sales tabs open a folder. Applied while rendering (React's derived-state update),
  // so a tab press commits once instead of twice; same rule as before: every new param/nonce sets the folder.
  const key = `${param ?? ""}|${nonce ?? ""}`;
  const [seen, setSeen] = useState(key);
  if (seen !== key) {
    setSeen(key);
    setFrom(null);
    setOpen(param ? param : null);
  }
  const openFolder = useCallback((id: string, o: Origin | null) => {
    setFrom(o);
    setOpen(id);
  }, []);
  const folder = folders.find((f) => f.id === open);
  const { more } = useSession();
  const shownIds = folder?.cards.map((r) => r.id).join(",") ?? "";
  useEffect(() => {
    if (shownIds) more(shownIds.split(",")); // AP-Q1: this folder's own figures, asked when it opens
  }, [shownIds, more]);
  const toReport = (id: string) =>
    router.push({ pathname: "/report/[id]", params: { id } });
  return (
    <View style={styles.screen}>
      <HomeBody openFolder={openFolder} />
      {folder && (
        <Sheet
          onClose={() => setOpen(null)}
          from={from}
          testID={`home-folder-open-${folder.id}`}
        >
          <Text style={styles.sheetTitle}>{folder.name}</Text>
          {folder.id === "sales" && (
            <View style={styles.sheetAction}>
              <Button
                label="Flats and towers"
                onPress={() => {
                  setOpen(null);
                  router.push("/sales");
                }}
                testID="home-sales-flats-button"
              />
              <Button
                label="Bookings"
                kind="quiet"
                onPress={() => {
                  setOpen(null);
                  router.push("/bookings");
                }}
                testID="home-sales-bookings-button"
              />
              <Button
                label="Cheques in hand"
                kind="quiet"
                onPress={() => {
                  setOpen(null);
                  router.push("/cheques");
                }}
                testID="home-sales-cheques-button"
              />
            </View>
          )}
          <ScrollView contentContainerStyle={styles.sheetGrid}>
            {folder.cards.map((r) => (
              <Card
                key={r.id}
                section={folder.id}
                report={r}
                width={cardW - 1}
                onPress={() => {
                  setOpen(null);
                  toReport(r.id);
                }}
              />
            ))}
          </ScrollView>
        </Sheet>
      )}
    </View>
  );
}

const HomeBody = memo(function HomeBody({
  openFolder,
}: {
  openFolder: (id: string, o: Origin | null) => void;
}) {
  const { inside, reload } = useSession();
  const router = useRouter();
  const settingsTip = useNameTip("Settings", "right"); // AP-UI7b (REQ-1847)
  const { width } = useWindowDimensions();
  const ring = Math.min(76, Math.floor((width - 56) / 4)); // 4 rings always fit
  const cardW = (Math.min(width, 760) - 32 - 12) / 2; // two equal columns, full width, one 12 gap
  const styles = useStyles();
  const { colors, scheme } = useTheme();
  const insets = useSafeAreaInsets();
  const calm = useCalm();
  const { catalog, at, figures, me } = { ...inside, me: inside.me };
  const cards = (catalog?.reports ?? []).filter(
    (r) => figures[r.id]?.kind !== "hidden",
  );
  const folders = useFolders();
  const value = (id: string) =>
    figures[id]?.kind === "value"
      ? (figures[id] as { value: unknown }).value
      : undefined;
  const hour = (at ?? new Date()).getHours();
  const hello =
    hour < 12 ? "Good morning" : hour < 17 ? "Good afternoon" : "Good evening";
  const first = me?.name.split(" ")[0] ?? "";
  const updated = at
    ? `Updated ${String(at.getHours()).padStart(2, "0")}:${String(at.getMinutes()).padStart(2, "0")}`
    : "Updating…";
  const toReport = (id: string) =>
    router.push({ pathname: "/report/[id]", params: { id } });
  // The 4 ring orbs: a ring only when the ratio is real (server % or two loaded figures); else a full ring + figure.
  const due = num(value("fin-1"));
  const overdue = num(value("fin-3"));
  const sold = num(value("prj-1"));
  const orbs = [
    {
      id: "fin-2",
      label: "Collected",
      pct: null,
      text: figure("money", value("fin-2")),
      shortText: short(num(value("fin-2")) ?? 0),
    },
    {
      id: "prj-1",
      label: "Flats sold",
      pct: sold,
      text: figure("pct", value("prj-1")),
      shortText: null,
    },
    {
      id: "fin-3",
      label: "Overdue of due",
      pct:
        due && overdue !== null && overdue <= due
          ? (overdue / due) * 100
          : null,
      text:
        due && overdue !== null && overdue <= due
          ? `${((overdue / due) * 100).toFixed(1)}%`
          : figure("money", value("fin-3")),
      shortText: null,
    },
    {
      id: "sal-1",
      label: "Booked this month",
      pct: null,
      text: figure("count", value("sal-1")),
      shortText: null,
    },
  ].filter((o) => cards.some((c) => c.id === o.id));
  const bulge = useBulge(reload);
  const lean = useLean(bulge.pull);
  // v1 stagger: the Home sections fade and rise in turn on first show (off under reduced motion).
  const enter = (i: number) =>
    calm ? undefined : FadeInDown.delay(80 + i * 90).duration(380);
  return (
    <>
      <StatusBar style={scheme === "dark" ? "light" : "dark"} />
      <LiquidBackground />
      <BulgeDrop pull={bulge.pull} top={insets.top + 2} />
      <GestureDetector gesture={bulge.gesture}>
        <Animated.ScrollView
          onScroll={bulge.onScroll}
          scrollEventThrottle={16}
          contentContainerStyle={[
            styles.content,
            {
              paddingTop: insets.top + 12,
              paddingBottom: BAR_SPACE + insets.bottom + 16,
            },
          ]}
          refreshControl={
            BULGE ? undefined : (
              <RefreshControl
                refreshing={inside.loading && !!catalog}
                onRefresh={reload}
                tintColor={colors.glow}
              />
            )
          }
          testID="home-cards"
        >
          <Animated.View style={[styles.stack, lean]}>
            <Animated.View
              entering={enter(0)}
              style={styles.header}
              testID="home-header"
            >
              <View style={styles.headerText}>
                <Animated.Text
                  entering={calm ? undefined : FadeInDown.duration(380)}
                  style={styles.hello}
                  testID="home-greeting"
                >{`${hello}${first ? `, ${first}` : ""}`}</Animated.Text>
                <Text
                  style={styles.company}
                  numberOfLines={2}
                  testID="home-header-title"
                >
                  {catalog?.company.name ?? " "}
                </Text>
                <View style={styles.liveRow}>
                  <LiveDot stale={inside.offline} />
                  <Text style={styles.updated} testID="home-header-sub">
                    {inside.offline
                      ? `Offline · ${updated.toLowerCase()}`
                      : updated}
                  </Text>
                </View>
              </View>
              <View style={styles.cord}>
                <LiquidSwitch
                  kind="theme"
                  on={scheme === "dark"}
                  onChange={flipNight}
                  width={66}
                  height={34}
                  label="Night theme"
                  testID="home-theme-switch"
                />
              </View>
              <Spring
                onPress={() => router.push("/settings")}
                style={styles.profile}
                label="Settings"
                tip={settingsTip}
                testID="home-settings-button"
              >
                <Icon name="person" size={22} color={colors.heading} />
              </Spring>
            </Animated.View>
            {!catalog ? (
              <View style={styles.grid}>
                {[0, 1, 2, 3].map((i) => (
                  <Skeleton key={i} style={[styles.skel, { width: cardW }]} />
                ))}
              </View>
            ) : (
              <>
                <Animated.View
                  entering={enter(1)}
                  style={styles.orbs}
                  testID="home-orbs"
                >
                  {orbs.map((o) => (
                    <Spring
                      key={o.id}
                      onPress={() => toReport(o.id)}
                      style={styles.orbCell}
                      testID={`home-orb-${o.id}`}
                    >
                      <Ring
                        pct={o.pct}
                        size={ring}
                        tint={scheme === "dark" ? ORB_ACCENTS[o.id] : undefined}
                      >
                        <GlassDisc size={ring - 14}>
                          <View style={styles.orbFace}>
                            <Fit
                              text={o.text}
                              short={o.shortText}
                              size={12}
                              style={styles.orbText}
                              testID={`home-orb-${o.id}-figure`}
                            />
                          </View>
                        </GlassDisc>
                      </Ring>
                      <Text style={styles.orbLabel} numberOfLines={2}>
                        {o.label}
                      </Text>
                    </Spring>
                  ))}
                </Animated.View>
                <Animated.Text entering={enter(2)} style={styles.section}>
                  Explore
                </Animated.Text>
                <Animated.View entering={enter(3)} style={styles.grid}>
                  {folders.map((f, i) => (
                    <FolderCard
                      key={f.id}
                      folder={f}
                      // REQ-1453: an odd last tile spans the full width
                      width={
                        i === folders.length - 1 && folders.length % 2
                          ? cardW * 2 + 12
                          : cardW
                      }
                      onPress={(o) =>
                        f.id === "universal"
                          ? router.push("/downloads")
                          : (tick(), openFolder(f.id, o)) // AP-UI7 (REQ-1845): one light haptic tick
                      }
                    />
                  ))}
                </Animated.View>
              </>
            )}
          </Animated.View>
        </Animated.ScrollView>
      </GestureDetector>
    </>
  );
});

function useFigure(report: Report | undefined) {
  const { inside } = useSession();
  const h = report ? HEADLINES[report.id] : undefined;
  const f = report ? inside.figures[report.id] : undefined;
  const text =
    f?.kind === "value" && h ? figure(h.kind, f.value) : f ? "—" : null;
  const shortText =
    h?.kind === "money" && f?.kind === "value" && typeof f.value === "number"
      ? short(f.value)
      : null;
  const label = h
    ? h.label.replace("{mode}", modeWord(inside.catalog?.options))
    : (report?.section ?? "");
  return { text, shortText, label };
}

function FolderCard({
  folder,
  width,
  onPress,
}: {
  folder: Folder;
  width: number;
  onPress: (from: Origin | null) => void;
}) {
  const styles = useStyles();
  const { colors } = useTheme();
  const lead = useFigure(folder.cards[0]);
  const acc = useAccent(folder.id);
  // AP-BL-r1: the Sales folder can have no report cards (sales-only people): it then holds just Flats + Bookings.
  const hub = folder.id === "universal" || !folder.cards.length;
  const sales = !folder.cards.length;
  const box = useRef<ComponentRef<typeof View>>(null);
  // The card's place on screen, so the folder sheet can unfold out of it.
  const press = () => {
    const v = box.current;
    if (!v?.measureInWindow) return onPress(null);
    v.measureInWindow((x, y, w, h) => onPress(w ? { x, y, w, h } : null));
  };
  return (
    <View ref={box} collapsable={false} style={{ width }}>
      <Spring
        onPress={hub && !sales ? () => onPress(null) : press}
        style={[styles.folder, { shadowColor: acc.a }]}
        testID={`home-folder-${folder.id}`}
      >
        <GlassSheen radius={24} blend={acc.blend} accent={acc.a} />
        {!acc.glass && <TopGlow tint={[acc.a, acc.b]} />}
        <View style={styles.folderTop}>
          {/* AP-UI6 (REQ-1825): the folder's liquid orb, its own colour, the white line-icon in the liquid */}
          <LiquidOrb
            size={66}
            tint={orbOf(folder.id)}
            animate
            icon={<Icon name={folder.icon} size={20} color="#FFFFFF" />}
            testID={`home-folder-${folder.id}-orb`}
          />
          {!sales && (
            <View style={[styles.badge, { backgroundColor: "#FFFFFF" }]}>
              <Text style={[styles.badgeText, { color: "#1E1B4B" }]}>
                {folder.cards.length}
              </Text>
            </View>
          )}
        </View>
        <Text style={styles.folderName}>{folder.name}</Text>
        <Text style={[styles.folderCount, { color: acc.ink }]}>
          {sales
            ? "Flats and bookings"
            : hub
              ? "Report books · PDF and Excel"
              : `${folder.cards.length} report${folder.cards.length === 1 ? "" : "s"}`}
        </Text>
        <View style={{ flex: 1 }} />
        <View style={styles.folderFig} pointerEvents="none">
          {hub ? (
            <Text
              style={[styles.figureText, { fontSize: 17 }]}
              testID={sales ? "home-sales-open" : "home-downloads-open"} // AP-UI7 (REQ-1850): the whole line, may wrap
            >
              {sales ? "Open Sales" : "Prepare a book"}
            </Text>
          ) : lead.text === null ? (
            <View style={styles.dots}>
              <PulseDots
                color={colors.glow}
                testID={`home-folder-${folder.id}-loading`}
              />
            </View>
          ) : (
            <Fit
              text={lead.text}
              short={lead.shortText}
              size={22}
              style={styles.figureText}
              testID={`home-folder-${folder.id}-figure`}
            />
          )}
          <Icon name="chevron" size={16} color={colors.muted} />
        </View>
        <Text style={styles.folderSub} numberOfLines={2}>
          {sales ? "Flats, holds and bookings" : hub ? "The same files as the website" : lead.label}
        </Text>
      </Spring>
    </View>
  );
}

// The tile's top-edge glow in its section accent (AP-UI3).
function TopGlow({ tint }: { tint: [string, string] }) {
  const styles = useStyles();
  return (
    <LinearGradient
      colors={tint}
      start={{ x: 0, y: 0 }}
      end={{ x: 1, y: 0 }}
      style={styles.topGlow}
      pointerEvents="none"
    />
  );
}

function Card({
  report,
  section,
  width,
  onPress,
}: {
  report: Report;
  section: SectionId;
  width: number;
  onPress: () => void;
}) {
  const styles = useStyles();
  const { text, shortText, label } = useFigure(report);
  const acc = useAccent(section);
  return (
    <Spring
      onPress={onPress}
      style={[styles.card, { width, shadowColor: acc.a }]}
      testID={`home-card-${report.id}`}
    >
      <GlassSheen radius={20} blend={acc.blend} accent={acc.a} />
      {!acc.glass && <TopGlow tint={[acc.a, acc.b]} />}
      <Text
        style={[styles.code, { color: acc.ink, backgroundColor: `${acc.a}26` }]}
      >
        {report.code}
      </Text>
      <View style={styles.cardFig} pointerEvents="none">
        {text === null ? (
          <Skeleton style={styles.skelLine} />
        ) : (
          <Fit
            text={text}
            short={shortText}
            size={20}
            style={styles.figureText}
            testID={`home-card-${report.id}-figure`}
          />
        )}
      </View>
      <Text style={styles.folderSub} numberOfLines={1}>
        {label}
      </Text>
      <Text
        style={styles.cardName}
        numberOfLines={2}
        testID={`home-card-${report.id}-name`}
      >
        {report.name}
      </Text>
    </Spring>
  );
}

const pane = (c: {
  glassSolid: string;
  glassBorder: string;
  glassShadow: string;
}) => ({
  backgroundColor: c.glassSolid,
  borderWidth: 1,
  borderColor: c.glassBorder,
  borderRadius: 24,
  shadowColor: c.glassShadow,
  shadowOpacity: 0.14,
  shadowRadius: 16,
  shadowOffset: { width: 0, height: 8 },
  elevation: 3,
});
const useStyles = makeStyles((c) => ({
  screen: { flex: 1, backgroundColor: c.surface },
  content: {
    paddingHorizontal: 16,
    width: "100%",
    maxWidth: 760,
    alignSelf: "center",
  },
  stack: { gap: 18 },
  header: { flexDirection: "row", alignItems: "center", gap: 10 },
  headerText: { flex: 1, gap: 2 },
  hello: { color: c.onBgMuted, fontSize: 15, fontWeight: "600" },
  company: {
    color: c.onBg,
    fontSize: 24,
    fontWeight: "800",
    letterSpacing: -0.4,
  },
  liveRow: { flexDirection: "row", alignItems: "center", gap: 8, marginTop: 4 },
  updated: { color: c.onBgMuted, fontSize: 12, fontWeight: "600" },
  cord: { justifyContent: "center", marginRight: 10 }, // AP-UI5: the Liquid Switch replaces the pull cord
  profile: {
    width: 48,
    height: 48,
    alignItems: "center",
    justifyContent: "center",
    ...pane(c),
    borderRadius: 24,
  },
  orbs: { flexDirection: "row", justifyContent: "space-between", gap: 6 },
  orbCell: { alignItems: "center", gap: 6, flex: 1 },
  orbFace: { alignSelf: "stretch", paddingHorizontal: 6 },
  orbText: { color: c.onDisc, textAlign: "center" },
  orbLabel: {
    color: c.onBgMuted,
    fontSize: 11,
    fontWeight: "600",
    textAlign: "center",
  },
  section: { color: c.onBg, fontSize: 20, fontWeight: "800" },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 12 },
  skel: { height: 232 },
  dots: { height: 22, justifyContent: "center" },
  skelLine: { height: 20, width: "70%" },
  folder: {
    flex: 1,
    minHeight: 232, // "thicker": about 1.35× the AP-UI2 tile
    padding: 16,
    paddingTop: 18,
    gap: 3,
    overflow: "hidden",
    ...pane(c),
    shadowOpacity: 0.22,
  },
  topGlow: { position: "absolute", top: 0, left: 0, right: 0, height: 4 },
  folderCount: { fontSize: 12, fontWeight: "800" },
  folderTop: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "flex-start",
    marginBottom: 10,
  },
  badge: {
    minWidth: 22,
    height: 22,
    borderRadius: 11,
    paddingHorizontal: 6,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: c.pillA,
  },
  badgeText: { color: "#111827", fontSize: 11, fontWeight: "800" },
  folderName: { color: c.onGlass, fontSize: 18, fontWeight: "800" },
  folderSub: { color: c.onGlassMuted, fontSize: 12, fontWeight: "600" },
  folderFig: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
    marginTop: 8,
  },
  figureText: { color: c.onGlass, fontWeight: "800", flexShrink: 1 },
  sheetAction: { paddingHorizontal: 20, paddingBottom: 12, gap: 10 },
  sheetTitle: {
    color: c.heading,
    fontSize: 22,
    fontWeight: "800",
    paddingHorizontal: 20,
    paddingBottom: 8,
  },
  sheetGrid: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 12,
    paddingHorizontal: 16,
    paddingBottom: 16,
  },
  card: {
    minHeight: 150,
    padding: 16,
    paddingTop: 18,
    overflow: "hidden",
    shadowOpacity: 0.18,
    shadowRadius: 14,
    shadowOffset: { width: 0, height: 6 },
    elevation: 3,
    backgroundColor: c.surfaceSecondary,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: c.glassBorder,
  },
  code: {
    alignSelf: "flex-start",
    color: c.onBrandTertiary,
    backgroundColor: c.brandTertiary,
    fontSize: 11,
    fontWeight: "700",
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    overflow: "hidden",
  },
  cardFig: { marginTop: 12 },
  cardName: {
    color: c.onSurfaceSecondary,
    fontSize: 13,
    fontWeight: "700",
    marginTop: 8,
  },
}));
