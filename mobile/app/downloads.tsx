// AP-W1 (P19): the Downloads screen on the OA-BK routes (REQ-1636, JRN-1030..1036).
// GET /books/kinds → choose a kind and a format → Prepare (POST /books through the one write client: a key per
// tap, no PIN, 429 waits shown as "Busy, trying again in N s") → poll GET /books/{id} → Open / Share the file
// (GET /books/{id}/file). Reads go through the session's request, so 409 LOCKED shows the curtain as on reports.
// AP-W1-r2 (server 12.0.1, OABK-I1): POST /books replays by Idempotency-Key, so a lost answer is resent with the
// same key ("Checking…") and shows the true book; GET /books lists this phone's books of the last 24 h, so a book
// started before an app restart is found again on open.
import { useRouter } from "expo-router";
import { memo, useCallback, useEffect, useRef, useState } from "react";
import { FlatList, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccent } from "@/src/accents";
import { ApiFail } from "@/src/api";
import { BAR_SPACE } from "@/src/bar";
import { API } from "@/src/config";
import { PulseDots, Spring } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { deliverFile } from "@/src/files";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Button, Header } from "@/src/ui";
import { useDoneFlash } from "@/src/ui/liquid/Controls";
import { runWrite, type Status, textFor } from "@/src/write/client";

type Kind = { id: string; code: string; title: string; section: string; formats: string[] };
type Book = { id: string; kind: string; format: string; status: string; progress?: number; bytes?: number; ready_at?: string };
const BOOK_LIFE_MS = 24 * 60 * 60 * 1000;
const MIME: Record<string, string> = {
  pdf: "application/pdf",
  xlsx: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
};
type Active = { kind: Kind; format: string; book?: Book; status?: Status; error?: string };

export const POLL_MS = 1500;
const FORMAT: Record<string, string> = { pdf: "PDF", xlsx: "Excel" };
const RECENT: Record<string, string> = { ready: "Ready", building: "Preparing", failed: "Not built" };

export default function Downloads() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { request, writer } = useSession();
  const [kinds, setKinds] = useState<Kind[] | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const [active, setActive] = useState<Active | null>(null);
  const [recent, setRecent] = useState<{ kind: Kind; book: Book }[]>([]);
  const alive = useRef(true);
  useEffect(() => () => void (alive.current = false), []);
  const loadRecent = useCallback(
    async (list: Kind[], resume: boolean) => {
      const r = await request<{ books: Book[] }>("/books");
      if (!alive.current || !r.ok) return;
      const kindOf = (b: Book) => list.find((k) => k.id === b.kind || k.code.toLowerCase() === b.kind);
      const mine = r.data.books.flatMap((b) => {
        const kind = kindOf(b);
        return kind ? [{ kind, book: b }] : [];
      });
      setRecent(mine);
      const run = mine.find((m) => m.book.status === "building"); // started before a restart: pick it up again
      if (resume && run) setActive((a) => a ?? { kind: run.kind, format: run.book.format, book: run.book });
    },
    [request],
  );
  useEffect(() => {
    void request<{ kinds: Kind[] }>("/books/kinds").then((r) => {
      if (!alive.current) return;
      if (r.ok) {
        setKinds(r.data.kinds);
        void loadRecent(r.data.kinds, true);
      } else setNote("text" in r.reaction ? r.reaction.text : "Not loaded. Pull down or try again.");
    });
  }, [request, loadRecent]);
  const building = !!active && !active.error && active.book?.status !== "ready" && active.book?.status !== "failed";

  const inFlight = useRef(false); // a fast double tap sends one start
  const prepare = useCallback(
    async (kind: Kind, format: string) => {
      if (inFlight.current) return;
      inFlight.current = true;
      setActive({ kind, format, status: { kind: "sending" } });
      const out = await runWrite<{ book_id: string; status: string }>(
        { id: "book-start", path: "/books", body: { kind: kind.id, format } },
        { writer, onStatus: (s) => alive.current && setActive((a) => (a ? { ...a, status: s } : a)) },
      );
      inFlight.current = false;
      if (!alive.current) return;
      if (!out.ok) return setActive((a) => (a ? { ...a, error: out.text, status: undefined } : a));
      setActive((a) =>
        a ? { ...a, status: undefined, book: { id: out.data.book_id, kind: kind.id, format, status: out.data.status } } : a,
      );
    },
    [writer],
  );
  const busy = useRef(false);
  useEffect(() => {
    busy.current = building; // one book at a time from this screen too
  }, [building]);
  // AP-FIX1 (BUG-3): a second Prepare while a book runs is answered in words, never dropped silently.
  const [wait, setWait] = useState(false);
  const list = useRef<FlatList<Kind>>(null);
  const onPrepare = useCallback((k: Kind, f: string) => {
    if (busy.current || inFlight.current) {
      setWait(true);
      list.current?.scrollToOffset({ offset: 0, animated: true }); // the running book and the words are at the top
      return;
    }
    setWait(false);
    void prepare(k, f);
  }, [prepare]);

  // Poll the book while it builds (a read: 409 → the curtain, as on reports).
  const bookId = active?.book?.id;
  const bookStatus = active?.book?.status;
  useEffect(() => {
    if (!bookId || bookStatus === "ready" || bookStatus === "failed") return;
    const t = setTimeout(async () => {
      const r = await request<Book>(`/books/${bookId}`);
      if (!alive.current) return;
      setActive((a) =>
        a?.book?.id !== bookId
          ? a
          : r.ok
            ? { ...a, book: r.data }
            : { ...a, error: "text" in r.reaction ? r.reaction.text : textFor("NOT_FOUND") },
      );
    }, POLL_MS);
    return () => clearTimeout(t);
  }, [bookId, bookStatus, active?.book?.progress, request]);

  return (
    <View style={styles.screen} testID="downloads-screen">
      <LiquidBackground still />
      <Header
        title="Downloads"
        sub="Report books as PDF or Excel, the same files as the website"
        onBack={() => router.back()}
        testID="downloads-header"
      />
      <FlatList
        ref={list}
        data={kinds ?? []}
        keyExtractor={(k) => k.id}
        renderItem={({ item }) => <KindRow k={item} onPrepare={onPrepare} />}
        initialNumToRender={5}
        maxToRenderPerBatch={4}
        windowSize={5}
        contentContainerStyle={[styles.body, { paddingBottom: BAR_SPACE + insets.bottom + 16 }]}
        ListHeaderComponent={
          <View style={styles.head}>
            {active && (
              <Progress
                a={active}
                onClear={() => {
                  setActive(null);
                  if (kinds) void loadRecent(kinds, false);
                }}
              />
            )}
            {!active && recent.length > 0 && (
              <View style={styles.recent} testID="downloads-recent">
                <Text style={styles.note}>Your books from the last 24 hours</Text>
                {recent.slice(0, 5).map((m) => (
                  <Spring
                    key={m.book.id}
                    onPress={() => setActive({ kind: m.kind, format: m.book.format, book: m.book })}
                    style={styles.clear}
                    testID={`downloads-recent-${m.book.id}`}
                  >
                    <Text style={styles.recentText}>
                      {`${m.kind.code} · ${FORMAT[m.book.format] ?? m.book.format} · ${RECENT[m.book.status] ?? m.book.status}`}
                    </Text>
                  </Spring>
                ))}
              </View>
            )}
            {wait && building && (
              <Text style={styles.note} testID="downloads-one-at-a-time">One book at a time. Wait for the current one to finish.</Text>
            )}
            {note && <Text style={styles.note} testID="downloads-note">{note}</Text>}
            {!kinds && !note && <PulseDots color="#B79CFF" testID="downloads-loading" />}
          </View>
        }
      />
    </View>
  );
}

// One kind card. Memoised and windowed by the FlatList, so opening the screen mounts only the first few glass
// cards (Q-1583); the press handler is stable, so a progress tick never re-renders the list.
const KindRow = memo(function KindRow({ k, onPrepare }: { k: Kind; onPrepare: (k: Kind, f: string) => void }) {
  const styles = useStyles();
  return (
    <Glass style={styles.kind} testID={`downloads-kind-${k.id}`}>
      <View style={styles.kindHead}>
        <Text style={styles.code}>{k.code}</Text>
        <Text style={styles.section}>{k.section}</Text>
      </View>
      <Text style={styles.title}>{k.title}</Text>
      <View style={styles.formats}>
        {k.formats.map((f) => (
          <Button
            key={f}
            label={`Prepare ${FORMAT[f] ?? f.toUpperCase()}`}
            kind="quiet"
            onPress={() => onPrepare(k, f)}
            testID={`downloads-prepare-${k.id}-${f}`}
          />
        ))}
      </View>
    </Glass>
  );
});

function statusText(a: Active): string {
  if (a.error) return a.error;
  const s = a.status;
  if (s?.kind === "busy") return `Busy, trying again in ${s.seconds} s. ${/[.!?]$/.test(s.text) ? s.text : `${s.text}.`}`;
  if (s?.kind === "checking") return "Checking…";
  if (s?.kind === "sending") return "Sending…";
  if (a.book?.status === "ready") return "Ready";
  if (a.book?.status === "failed") return "This book could not be built. Prepare it again.";
  return `Preparing… ${a.book?.progress ?? 0}%`;
}

function Progress({ a, onClear }: { a: Active; onClear: () => void }) {
  const styles = useStyles();
  const acc = useAccent("universal");
  const { writer, request } = useSession();
  const [fileNote, setFileNote] = useState<string | null>(null);
  const { done, flash } = useDoneFlash(); // AP-UI7b (REQ-1843)
  const ready = a.book?.status === "ready";
  const pct = ready ? 100 : (a.book?.progress ?? 0);
  // GET /books/{id}/file with the device key → the phone's private cache → the share sheet (web: the browser).
  const file = async (share: boolean) => {
    setFileNote(null);
    const token = writer.token();
    if (!token) return setFileNote(textFor("LINK_REVOKED"));
    const ext = a.format === "xlsx" ? "xlsx" : "pdf";
    const id = a.book!.id;
    const out = await deliverFile(
      {
        url: `${API}/books/${id}/file`,
        name: `${a.kind.code}-${a.kind.title.replace(/[^A-Za-z0-9]+/g, "-")}.${ext}`,
        mime: MIME[ext],
        endsAt: (Date.parse(a.book?.ready_at ?? "") || Date.now()) + BOOK_LIFE_MS, // the server keeps books 24 h
      },
      token,
      share,
    );
    if (out.ok) {
      void flash(share ? "share" : "open"); // opened / shared: a short ✓ on its button
      return setFileNote(out.note);
    }
    // 409 / 401: the session's own reaction (curtain / link again). The phone build does not see the code, so
    // it asks the book's status, which carries it.
    if (out.status === 409 || out.status === 401) {
      if (out.code) writer.react(new ApiFail(out.status, out.code, ""));
      else void request(`/books/${id}`);
    }
    setFileNote(
      out.status === 404
        ? "This file is no longer available. Prepare it again."
        : out.status
          ? textFor(out.code ?? "", out.detail)
          : "Not loaded. Check the connection and try again.",
    );
  };
  return (
    <Glass style={styles.hero} blend={acc.blend} testID="downloads-active">
      <Text style={styles.code}>{`${a.kind.code} · ${FORMAT[a.format] ?? a.format}`}</Text>
      <Text style={styles.title}>{a.kind.title}</Text>
      <View style={styles.track}>
        <View style={[styles.fill, { width: `${pct}%`, backgroundColor: acc.a }]} />
      </View>
      <Text style={a.error ? styles.error : styles.state} testID="downloads-status">
        {statusText(a)}
      </Text>
      {ready && (
        <View style={styles.formats}>
          <Button label="Open" done={done === "open"} onPress={() => void file(false)} testID="downloads-open-button" />
          <Button label="Share" kind="quiet" done={done === "share"} onPress={() => void file(true)} testID="downloads-share-button" />
        </View>
      )}
      {fileNote && <Text style={styles.state} testID="downloads-file-note">{fileNote}</Text>}
      {(ready || a.error || a.book?.status === "failed") && (
        <Spring onPress={onClear} testID="downloads-clear-button" style={styles.clear}>
          <Text style={styles.link}>Prepare another book</Text>
        </Spring>
      )}
    </Glass>
  );
}

const useStyles = makeStyles((c) =>
  StyleSheet.create({
    screen: { flex: 1, backgroundColor: c.meshBase },
    body: { paddingHorizontal: 16, paddingTop: 8, gap: 12 },
    head: { gap: 12 },
    note: { color: c.onBgMuted, fontSize: 14, padding: 8 },
    kind: { borderRadius: 20, padding: 16, gap: 6 },
    hero: { borderRadius: 24, padding: 18, gap: 8 },
    kindHead: { flexDirection: "row", justifyContent: "space-between", gap: 8 },
    code: { color: c.onGlassMuted, fontSize: 12, fontWeight: "800", letterSpacing: 0.6 },
    section: { color: c.onGlassMuted, fontSize: 12, fontWeight: "600" },
    title: { color: c.onGlass, fontSize: 17, fontWeight: "800" },
    formats: { flexDirection: "row", gap: 10, flexWrap: "wrap", marginTop: 6 },
    track: { height: 8, borderRadius: 4, backgroundColor: c.ringTrack, overflow: "hidden", marginTop: 4 },
    fill: { height: 8, borderRadius: 4 },
    state: { color: c.onGlass, fontSize: 14, fontWeight: "600" },
    error: { color: c.error, fontSize: 14, fontWeight: "700" },
    clear: { minHeight: 44, justifyContent: "center" },
    link: { color: c.onGlass, fontSize: 14, fontWeight: "800", textDecorationLine: "underline" },
    recent: { gap: 2 },
    recentText: { color: c.onBg, fontSize: 15, fontWeight: "700", textDecorationLine: "underline" },
  }),
);
