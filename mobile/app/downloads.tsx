// AP-W1 (P19): the Downloads screen on the OA-BK routes (REQ-1636, JRN-1030..1036).
// GET /books/kinds → choose a kind and a format → Prepare (POST /books through the one write client: a key per
// tap, no PIN, 429 waits shown as "Busy, trying again in N s") → poll GET /books/{id} → Open / Share the file
// (GET /books/{id}/file). Reads go through the session's request, so 409 LOCKED shows the curtain as on reports.
import { useRouter } from "expo-router";
import { memo, useCallback, useEffect, useRef, useState } from "react";
import { FlatList, Platform, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccent } from "@/src/accents";
import { ApiFail } from "@/src/api";
import { BAR_SPACE } from "@/src/bar";
import { API } from "@/src/config";
import { PulseDots, Spring } from "@/src/kit";
import { Glass, LiquidBackground } from "@/src/motion";
import { useSession } from "@/src/session";
import { makeStyles } from "@/src/theme";
import { Button, Header } from "@/src/ui";
import { runWrite, type Status, textFor } from "@/src/write/client";

type Kind = { id: string; code: string; title: string; section: string; formats: string[] };
type Book = { id: string; kind: string; format: string; status: string; progress?: number; bytes?: number };
type Active = { kind: Kind; format: string; book?: Book; status?: Status; error?: string };

export const POLL_MS = 1500;
const FORMAT: Record<string, string> = { pdf: "PDF", xlsx: "Excel" };

export default function Downloads() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const styles = useStyles();
  const { request, writer } = useSession();
  const [kinds, setKinds] = useState<Kind[] | null>(null);
  const [note, setNote] = useState<string | null>(null);
  const [active, setActive] = useState<Active | null>(null);
  const alive = useRef(true);
  useEffect(() => () => void (alive.current = false), []);
  useEffect(() => {
    void request<{ kinds: Kind[] }>("/books/kinds").then((r) => {
      if (!alive.current) return;
      if (r.ok) setKinds(r.data.kinds);
      else setNote("text" in r.reaction ? r.reaction.text : "Not loaded. Pull down or try again.");
    });
  }, [request]);
  const building = !!active && !active.error && active.book?.status !== "ready" && active.book?.status !== "failed";

  const inFlight = useRef(false); // a fast double tap sends one start
  const prepare = useCallback(
    async (kind: Kind, format: string) => {
      if (inFlight.current) return;
      inFlight.current = true;
      setActive({ kind, format, status: { kind: "sending" } });
      const out = await runWrite<{ book_id: string; status: string }>(
        { id: "book-start", path: "/books", body: { kind: kind.id, format }, replays: false },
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
  const onPrepare = useCallback((k: Kind, f: string) => {
    if (!busy.current) void prepare(k, f);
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
        data={kinds ?? []}
        keyExtractor={(k) => k.id}
        renderItem={({ item }) => <KindRow k={item} onPrepare={onPrepare} />}
        initialNumToRender={5}
        maxToRenderPerBatch={4}
        windowSize={5}
        contentContainerStyle={[styles.body, { paddingBottom: BAR_SPACE + insets.bottom + 16 }]}
        ListHeaderComponent={
          <View style={styles.head}>
            {active && <Progress a={active} onClear={() => setActive(null)} />}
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
  if (s?.kind === "busy") return `Busy, trying again in ${s.seconds} s. One book at a time on this phone.`;
  if (s?.kind === "checking") return "Checking…";
  if (s?.kind === "sending") return "Sending…";
  if (a.book?.status === "ready") return "Ready";
  if (a.book?.status === "failed") return "This book could not be built. Prepare it again.";
  return `Preparing… ${a.book?.progress ?? 0}%`;
}

function Progress({ a, onClear }: { a: Active; onClear: () => void }) {
  const styles = useStyles();
  const acc = useAccent("universal");
  const { writer } = useSession();
  const [fileNote, setFileNote] = useState<string | null>(null);
  const ready = a.book?.status === "ready";
  const pct = ready ? 100 : (a.book?.progress ?? 0);
  const file = async (share: boolean) => {
    setFileNote(null);
    const ext = a.format === "xlsx" ? "xlsx" : "pdf";
    const r = await getFile(a.book!.id, writer, `${a.kind.code}-${a.kind.title.replace(/[^A-Za-z0-9]+/g, "-")}.${ext}`);
    if (typeof r === "string") return setFileNote(r);
    setFileNote(await deliver(r, share));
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
          <Button label="Open" onPress={() => void file(false)} testID="downloads-open-button" />
          <Button label="Share" kind="quiet" onPress={() => void file(true)} testID="downloads-share-button" />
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

type Got = { blob: Blob; name: string };
// GET /books/{id}/file with the device key. 409 → the session's lock reaction (the curtain); 404 → its short life is over.
async function getFile(
  id: string,
  writer: ReturnType<typeof useSession>["writer"],
  fallback: string,
): Promise<Got | string> {
  const token = writer.token();
  if (!token) return textFor("LINK_REVOKED");
  try {
    const res = await fetch(`${API}/books/${id}/file`, { headers: { Authorization: `Bearer ${token}` } });
    if (!res.ok) {
      const b = (await res.json().catch(() => ({}))) as { code?: string; detail?: string };
      if (b.code === "LOCKED" || b.code === "LINK_REVOKED") writer.react(new ApiFail(res.status, b.code, ""));
      return res.status === 404 ? "This file is no longer available. Prepare it again." : textFor(b.code ?? "", b.detail);
    }
    const cd = res.headers.get("content-disposition") ?? "";
    const name = /filename="?([^";]+)"?/.exec(cd)?.[1] ?? fallback; // web: the header is not exposed to the page
    return { blob: await res.blob(), name };
  } catch {
    return "Not loaded. Check the connection and try again.";
  }
}

// Open / Share. On the web build: a browser tab or the share sheet. On a phone build this needs a file module the
// app does not have yet (expo-file-system / expo-sharing are not in package.json): said plainly, never faked.
async function deliver({ blob, name }: Got, share: boolean): Promise<string | null> {
  if (Platform.OS !== "web") return "Open and Share on the phone arrive with the next app update.";
  const f = new File([blob], name, { type: blob.type });
  const nav = globalThis.navigator as Navigator & { canShare?: (d: object) => boolean };
  if (share && nav.canShare?.({ files: [f] })) {
    await nav.share({ files: [f], title: name }).catch(() => undefined);
    return null;
  }
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  if (!share) link.target = "_blank";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
  return `Saved as ${name}`;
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
  }),
);
