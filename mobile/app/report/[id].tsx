import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Text, View } from "react-native";
import { GestureDetector } from "react-native-gesture-handler";
import Animated from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { RANGE_FILTER, type Reaction } from "@/src/api";
import { sectionOf, useAccent } from "@/src/accents";
import { BAR_SPACE } from "@/src/bar";
import { BulgeDrop, useBulge } from "@/src/bulge";
import { ActiveChips, FilterBar } from "@/src/filters";
import {
  Segmented,
  PulseDots,
  Skeleton,
  StepTrack,
  Stepper,
  toast,
  WaveBars,
} from "@/src/kit";
import { ageText, dayText, isoOf, toDate } from "@/src/format";
import { LiquidBackground, slideIn, useCalm } from "@/src/motion";
import { Fold, HERO, Insights, Row, Tiles } from "@/src/report-view";
import {
  type Answer,
  asOfOf,
  dateValue,
  headLists,
  headline,
  insightsOf,
  type Json,
  LEVEL_LISTS,
  LEVEL_NAMES,
  levelRows,
  listTitle,
  modeWord,
  type Option,
  query,
} from "@/src/reports";
import { useSession } from "@/src/session";
import { makeStyles, useTheme } from "@/src/theme";
import { Button, Header } from "@/src/ui";

const PAGE = 30; // rows per page; page.next continues (REQ-1414)
type Store = { pages: Answer[]; at: number };
type Item =
  | { t: "list"; path: string; n: number }
  | { t: "row"; row: Json; i: number }
  | { t: "pick"; opt: Option };
const EMPTY: Store = { pages: [], at: 0 };

// The one generic report screen, driven by the catalog entry (filters, dates, levels) and LEVEL_LISTS.
export default function ReportScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { inside, request, memo } = useSession();
  const router = useRouter();
  const styles = useStyles();
  const { colors } = useTheme();
  const calm = useCalm();
  const rep = inside.catalog?.reports.find((r) => r.id === id);
  const options = useMemo(
    () => inside.catalog?.options ?? {},
    [inside.catalog],
  );
  const word = modeWord(options);
  const [level, setLevel] = useState("company");
  const [filters, setFilters] = useState<Record<string, string[]>>({});
  const [dates, setDates] = useState<Record<string, string>>({});
  const key = JSON.stringify([id, level, filters, dates]);
  const [store, setStore] = useState<Store>(EMPTY);
  const [busy, setBusy] = useState<"first" | "more" | null>(null);
  const [problem, setProblem] = useState<Reaction | null>(null);
  const [offline, setOffline] = useState(false);
  const [waiting, setWaiting] = useState(false);
  useEffect(() => {
    if (waiting) toast("Server is busy — retrying once in a moment", "wait"); // the 429 wait, as a glass toast too
  }, [waiting]);
  const [now, setNow] = useState(Date.now());
  const current = useRef(key);
  current.current = key;

  const load = useCallback(
    async (cursor: string | null) => {
      if (!rep) return;
      const k = key;
      setBusy(cursor ? "more" : "first");
      const q = query(rep, options, {
        level,
        filters,
        dates,
        cursor,
        size: PAGE,
      });
      const r = await request<Answer>(`/reports/${rep.id}?${q}`, setWaiting);
      if (current.current !== k) return;
      setBusy(null);
      if (!r.ok) {
        if (r.reaction.kind === "offline") {
          setOffline(true); // REQ-1418: keep the last answer
          toast("No network — check the connection", "close");
        } else
          setProblem(
            // AP-Q6: Cash day book has only From/To, so its BAD_FILTER is always about the range
            r.reaction.kind === "bad-filter" && rep.id === "cash-day" ? RANGE_FILTER : r.reaction,
          );
        return;
      }
      setProblem(null);
      setOffline(false);
      // AP-UI3: the website check is the small pill under the as-of line (never a toast over the figures).
      setStore((prev) => {
        const next = cursor
          ? { pages: [...prev.pages, r.data], at: prev.at }
          : { pages: [r.data], at: Date.now() };
        memo.set(k, next);
        return next;
      });
    },
    [rep, key, options, level, filters, dates, request, memo],
  );

  useEffect(() => {
    setStore((memo.get(key) as Store | undefined) ?? EMPTY);
    setProblem(null);
    void load(null);
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps -- one fetch per request key

  useEffect(() => {
    const t = setInterval(() => setNow(Date.now()), 15000);
    return () => clearInterval(t);
  }, []);

  const first = store.pages[0];
  const last = store.pages[store.pages.length - 1];
  const next = last?.page.next ?? null;
  const more = () => next && !busy && !offline && void load(next);
  const levels = rep?.levels ?? [];
  const stepDay = (d: number) => {
    const cur = toDate(
      dateValue("date_to", dates, first) || inside.catalog?.as_of || "",
    );
    cur.setDate(cur.getDate() + d);
    const iso = isoOf(cur);
    setDates((s) => ({ ...s, date_from: iso, date_to: iso }));
  };
  const nextLevel = levels[levels.indexOf(level) + 1];

  // Down one level (company → project → tower → …): the picked project / tower becomes the filter.
  const drillTo = (kind: "projects" | "towers", oid: unknown) => {
    if (
      !nextLevel ||
      typeof oid !== "string" ||
      !(options[kind] ?? []).some((o) => o.id === oid)
    )
      return undefined;
    return () => {
      setFilters((f) => ({ ...f, [kind]: [oid] }));
      setLevel(nextLevel);
    };
  };
  // AP-BL (REQ-1672): a drill row that names a booking (BKA3d booking_id) opens that booking.
  const tapRow = (row: Json) =>
    typeof row.booking_id === "string" && row.booking_id
      ? () => router.push({ pathname: "/bookings/[id]", params: { id: row.booking_id as string } })
      : level === "project"
      ? drillTo("projects", row.project_id)
      : level === "tower"
        ? drillTo("towers", row.tower_id)
        : undefined;

  const items: Item[] = useMemo(() => {
    const lists = levelRows(id, level, store.pages);
    const out: Item[] = lists.flatMap((l) =>
      l.rows.length
        ? [
            { t: "list", path: l.path, n: l.rows.length } as Item,
            ...l.rows.map((row, i) => ({ t: "row", row, i }) as Item),
          ]
        : [],
    );
    const headOnly = (LEVEL_LISTS[id]?.[level] ?? []).length === 0;
    if (headOnly && (level === "project" || level === "tower") && first) {
      const kind = level === "project" ? "projects" : "towers";
      const picked = filters.projects ?? [];
      const opts = (options[kind] ?? []).filter(
        (o) =>
          kind === "projects" ||
          !picked.length ||
          picked.includes(o.project_id ?? ""),
      );
      return opts.map((opt) => ({ t: "pick", opt }) as Item);
    }
    return out;
  }, [id, level, store.pages, first, filters.projects, options]);

  const bulge = useBulge(() => void load(null)); // pull = the same first-page reload as "Try again"
  const acc = useAccent(sectionOf(id)); // AP-UI3: the report wears its section's accent
  const insets = useSafeAreaInsets();
  if (!rep) return <Gone onBack={() => router.back()} />;
  const dirty =
    Object.values(filters).some((v) => v.length) ||
    Object.keys(dates).length > 0;
  const head = (
    <View>
      <Header
        title={rep.name}
        sub={`${rep.code} · ${rep.meaning}`}
        onBack={() => router.back()}
        testID="report-header"
      />
      {first && (
        <View style={styles.meta} testID="report-meta">
          <Text style={styles.metaText} testID="report-as-of">
            {`As of ${dayText(asOfOf(first, inside.catalog?.as_of))} · ${ageText(first.cache.age_s, store.at, now)}`}
          </Text>
          <Text
            style={[
              styles.pill,
              first.matches_website.ok ? styles.ok : styles.bad,
            ]}
            testID="report-matches"
          >
            {first.matches_website.ok
              ? "✓ Matches website"
              : "✗ Does not match the website — tell the office"}
          </Text>
        </View>
      )}
      {waiting && (
        <Text style={styles.quiet} testID="report-waiting">
          Please wait…
        </Text>
      )}
      {offline && (
        <Text
          style={styles.offline}
          onPress={() => void load(null)}
          testID="report-offline-band"
        >
          {first
            ? `Offline · last answer, as of ${dayText(asOfOf(first, inside.catalog?.as_of))}`
            : "Offline — no network"}
        </Text>
      )}
      <FilterBar
        filters={rep.filters}
        dates={rep.dates}
        options={options}
        picked={filters}
        dateValues={(d) => dateValue(d, dates, first)}
        datePicked={(d) => !!dates[d]}
        onPick={(kind, ids) => setFilters((f) => ({ ...f, [kind]: ids }))}
        onDate={(d, v) => setDates((s) => ({ ...s, [d]: v }))}
        onReset={() => {
          setFilters({});
          setDates({});
        }}
        dirty={dirty}
      />
      <ActiveChips filters={filters} options={options} onChange={setFilters} />
      {id === "cash-day" && (
        <Stepper
          value={dayText(
            dateValue("date_to", dates, first) || inside.catalog?.as_of,
          )}
          onMinus={() => stepDay(-1)}
          onPlus={() => stepDay(1)}
          minusName="Previous day"
          plusName="Next day"
          plusDisabled={
            (dateValue("date_to", dates, first) || "") >=
            (inside.catalog?.as_of ?? "")
          }
          testID="cashday-stepper"
        />
      )}
      <Segmented
        items={levels.map((l) => ({ id: l, label: LEVEL_NAMES[l] ?? l }))}
        value={level}
        onChange={setLevel}
        tint={acc.a}
        testID="report-level"
      />
      {problem && (
        <Problem
          r={problem}
          onRetry={() => void load(null)}
          onReset={() => {
            setFilters({});
            setDates({});
          }}
        />
      )}
      {!problem && !first && busy && (
        <View style={styles.skels}>
          {[0, 1, 2, 3].map((i) => (
            <Skeleton key={i} style={styles.skel} />
          ))}
          {/* AP-UI7 (REQ-1840): three breathing dots under the glass skeleton */}
          <View style={styles.skelDots} testID="report-loading-dots">
            <PulseDots color={colors.onBgMuted} testID="report-loading-pulse" />
          </View>
        </View>
      )}
      {!problem && first && (
        <>
          <Tiles
            figures={headline(id, first.data, word)}
            hero={HERO[id]}
            tint={acc.pair}
            blend={acc.glass ? acc.blend : undefined}
          />
          {id === "fin-3" && Array.isArray(first.data.bands) && (
            <WaveBars
              tint={acc.a}
              values={(first.data.bands as Json[]).map((b) =>
                typeof b.amount === "number" ? b.amount : 0,
              )}
              labels={(first.data.bands as Json[]).map((b) =>
                String(b.band ?? ""),
              )}
            />
          )}
          {id === "history" && (
            <StepTrack
              pages={store.pages.length}
              more={!!next}
              testID="history-step-track"
            />
          )}
          <Insights lines={insightsOf(first.data)} />
          {headLists(id, level, first.data).map((l) => (
            <Fold
              key={l.path}
              rid={id}
              path={l.path}
              rows={l.rows}
              word={word}
            />
          ))}
          {!!items.length && (
            <Text style={styles.listHead} testID="report-list-head">
              {items[0].t === "pick"
                ? `Pick a ${LEVEL_NAMES[level]?.toLowerCase()} · ${items.length}`
                : `${LEVEL_NAMES[level]} list · ${last?.page.total ?? 0} rows`}
            </Text>
          )}
        </>
      )}
    </View>
  );
  return (
    <View style={styles.screen}>
      <LiquidBackground still />
      <BulgeDrop pull={bulge.pull} top={insets.top + 2} />
      <GestureDetector gesture={bulge.gesture}>
        <Animated.FlatList
          onScroll={bulge.onScroll}
          scrollEventThrottle={16}
          data={problem ? [] : items}
          keyExtractor={(it, i) =>
            `${level}-${it.t === "pick" ? it.opt.id : `${it.t}-${i}`}`
          }
          ListHeaderComponent={head}
          renderItem={({ item, index }) => (
            // AP-UI: the first rows of a level slide in (fade only with reduced motion); later pages just appear.
            <Animated.View
              entering={
                index < 12 ? slideIn(calm, Math.min(index, 8) * 25) : undefined
              }
            >
              {item.t === "list" ? (
                <Text
                  style={styles.section}
                >{`${listTitle(item.path)} · ${item.n}`}</Text>
              ) : item.t === "pick" ? (
                <Row
                  rid={id}
                  row={{ name: item.opt.name, code: item.opt.code ?? "" }}
                  word={word}
                  onPress={drillTo(
                    level === "project" ? "projects" : "towers",
                    item.opt.id,
                  )}
                  testID={`report-pick-${index}`}
                />
              ) : (
                <Row
                  rid={id}
                  row={item.row}
                  word={word}
                  onPress={tapRow(item.row)}
                  testID={`report-row-${index}`}
                />
              )}
            </Animated.View>
          )}
          onEndReached={more}
          onEndReachedThreshold={0.4}
          ListFooterComponent={
            first && !problem ? (
              <Footer
                next={!!next}
                busy={busy === "more"}
                empty={!items.length}
                headOnly={!(LEVEL_LISTS[id]?.[level] ?? []).length}
                onMore={more}
                tint={acc.glass ? undefined : acc.pair}
                onTint={acc.on}
              />
            ) : undefined
          }
          contentContainerStyle={[
            styles.content,
            { paddingBottom: BAR_SPACE + insets.bottom + 16 },
          ]}
          testID="report-list"
        />
      </GestureDetector>
    </View>
  );
}

function Footer(p: {
  next: boolean;
  busy: boolean;
  empty: boolean;
  headOnly: boolean;
  onMore: () => void;
  tint?: [string, string];
  onTint: string;
}) {
  const styles = useStyles();
  if (p.headOnly) return null; // this level is the head only (contract level_lists)
  if (p.next)
    return (
      <View style={styles.footer}>
        <Button
          tint={p.tint}
          onTint={p.onTint}
          label="Show more"
          onPress={p.onMore}
          busy={p.busy}
          testID="report-more-button"
        />
      </View>
    );
  return (
    <Text style={styles.end} testID="report-end">
      {p.empty ? "Nothing for these filters" : "That's all"}
    </Text>
  );
}

// README §10 / AP2: one map of what the screen says (403, 422, 404, 429 after the one retry, other).
function Problem({
  r,
  onRetry,
  onReset,
}: {
  r: Reaction;
  onRetry: () => void;
  onReset: () => void;
}) {
  const styles = useStyles();
  const text = "text" in r ? r.text : "Something went wrong — try again";
  return (
    <View style={styles.problem} testID={`report-problem-${r.kind}`}>
      <Text style={styles.problemText}>{text}</Text>
      {r.kind === "bad-filter" && (
        <Button
          label={r.range ? "Reset dates" : "Reset"}
          onPress={onReset}
          testID="report-problem-reset-button"
        />
      )}
      {(r.kind === "retry" || r.kind === "message") && (
        <Button
          kind="quiet"
          label="Try again"
          onPress={onRetry}
          testID="report-problem-retry-button"
        />
      )}
    </View>
  );
}

function Gone({ onBack }: { onBack: () => void }) {
  const styles = useStyles();
  return (
    <View style={styles.screen}>
      <Header title="Report" onBack={onBack} testID="report-header" />
      <Text style={styles.problemText}>This report is not available</Text>
    </View>
  );
}

const useStyles = makeStyles((c) => ({
  screen: { flex: 1, backgroundColor: c.surface },
  content: {
    paddingBottom: BAR_SPACE + 24,
    width: "100%",
    maxWidth: 760,
    alignSelf: "center",
  },
  meta: { paddingHorizontal: 16, paddingTop: 12, gap: 4 },
  metaText: { color: c.onBgMuted, fontSize: 13 },
  pill: {
    alignSelf: "flex-start",
    fontSize: 12,
    fontWeight: "800",
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12,
    overflow: "hidden",
    marginTop: 6,
  },
  ok: { color: c.success, backgroundColor: c.successSoft },
  bad: { color: c.error, backgroundColor: c.errorSoft },
  quiet: {
    color: c.onBgMuted,
    fontSize: 13,
    paddingHorizontal: 16,
    paddingTop: 8,
    fontStyle: "italic",
  },
  offline: {
    backgroundColor: c.offline,
    color: c.onOffline,
    fontSize: 13,
    paddingVertical: 8,
    paddingHorizontal: 16,
    marginTop: 8,
  },
  levels: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
    paddingHorizontal: 16,
    paddingBottom: 12,
  },
  spin: { marginTop: 40 },
  listHead: {
    color: c.onSurface,
    fontSize: 16,
    fontWeight: "700",
    paddingHorizontal: 16,
    paddingTop: 20,
    paddingBottom: 8,
  },
  section: {
    color: c.onBgMuted,
    fontSize: 12,
    fontWeight: "700",
    paddingHorizontal: 16,
    paddingVertical: 8,
    textTransform: "uppercase",
  },
  footer: { paddingHorizontal: 16, paddingTop: 8 },
  end: {
    color: c.onBgMuted,
    fontSize: 13,
    textAlign: "center",
    paddingVertical: 20,
  },
  skels: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 10,
    paddingHorizontal: 16,
  },
  skel: { flexBasis: "45%", flexGrow: 1, height: 84 },
  skelDots: { flexBasis: "100%", alignItems: "center", paddingTop: 6 },
  problem: {
    margin: 16,
    marginRight: 48,
    padding: 18,
    borderRadius: 22,
    borderBottomLeftRadius: 6, // a chat-message bubble (v2 Message)
    backgroundColor: c.surfaceSecondary,
    borderWidth: 1,
    borderColor: c.border,
    gap: 12,
  },
  problemText: {
    color: c.onSurface,
    fontSize: 16,
    fontWeight: "600",
    lineHeight: 23,
    padding: 16,
  },
}));
