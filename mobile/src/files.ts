// AP-W1-r1: book and document files on the phone (iOS / Android). The web build uses files.web.ts.
// A file is fetched with the device key into the app's PRIVATE cache only — never public storage or Downloads —
// then handed to the system share sheet (Open and Share both use it). Layout:
//   <cache>/files/<savedAtMs>-<endsAtMs>/<name>
// Cleared when the server's file life ends (timer while running, plus every start and return to the app), on
// unlink / Emergency Lock / a locked company (purgeFiles(true) from the session), and for anything older than 24 h.
import { Directory, File, Paths } from "expo-file-system";
import * as Sharing from "expo-sharing";
import { AppState } from "react-native";

export type FileAsk = { url: string; name: string; mime: string; endsAt: number };
export type FileOut = { ok: true; note: string | null } | { ok: false; status: number; code?: string; detail?: string };

const DAY = 24 * 60 * 60 * 1000;
const UTI: Record<string, string> = {
  "application/pdf": "com.adobe.pdf",
  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "org.openxmlformats.spreadsheetml.sheet",
};
const root = () => new Directory(Paths.cache, "files");

export function purgeFiles(all = false): number {
  let gone = 0;
  try {
    const r = root();
    if (!r.exists) return 0;
    const now = Date.now();
    for (const d of r.list()) {
      const [saved, ends] = d.name.split("-").map(Number);
      if (all || !(saved > 0) || !(ends > 0) || now >= ends || now - saved >= DAY) {
        d.delete();
        gone += 1;
      }
    }
  } catch {
    // a file still being read by another app is cleared on the next pass
  }
  return gone;
}

let timer: ReturnType<typeof setTimeout> | null = null;
function wakeAt(endsAt: number) {
  if (timer) clearTimeout(timer);
  timer = setTimeout(() => purgeFiles(), Math.max(1000, Math.min(endsAt - Date.now() + 1000, DAY)));
}

// Once, from the session provider: clear what is old now and on every return to the app.
let started = false;
export function startFileJanitor() {
  if (started) return;
  started = true;
  purgeFiles();
  AppState.addEventListener("change", (s) => s === "active" && purgeFiles());
}

export async function deliverFile(ask: FileAsk, token: string, share: boolean): Promise<FileOut> {
  purgeFiles();
  const now = Date.now();
  const endsAt = Math.min(ask.endsAt, now + DAY);
  if (endsAt <= now) return { ok: false, status: 404 };
  const dir = new Directory(root(), `${now}-${endsAt}`);
  try {
    dir.create({ intermediates: true, idempotent: true });
    const f = await File.downloadFileAsync(ask.url, new File(dir, ask.name), {
      headers: { Authorization: `Bearer ${token}` },
      idempotent: true,
    });
    wakeAt(endsAt);
    if (!(await Sharing.isAvailableAsync())) return { ok: true, note: "Sharing is not available on this phone." };
    await Sharing.shareAsync(f.uri, { mimeType: ask.mime, UTI: UTI[ask.mime], dialogTitle: share ? "Share" : "Open with" });
    return { ok: true, note: null };
  } catch (e) {
    try {
      if (dir.exists) dir.delete();
    } catch {
      // cleared on the next pass
    }
    const m = /status:? (\d{3})/.exec(String((e as Error)?.message ?? e));
    return { ok: false, status: m ? Number(m[1]) : 0 };
  }
}
