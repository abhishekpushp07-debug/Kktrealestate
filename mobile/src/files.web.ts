// AP-W1-r1: the web build keeps the browser path from AP-W1 (nothing is cached by the app; the browser owns the
// download). Same shape as files.ts so screens do not care which build they run in.
export type FileAsk = { url: string; name: string; mime: string; endsAt: number };
export type FileOut = { ok: true; note: string | null } | { ok: false; status: number; code?: string; detail?: string };

export function purgeFiles(_all = false): number {
  return 0;
}

export function startFileJanitor() {}

export async function deliverFile(ask: FileAsk, token: string, share: boolean): Promise<FileOut> {
  let res: Response;
  try {
    res = await fetch(ask.url, { headers: { Authorization: `Bearer ${token}` } });
  } catch {
    return { ok: false, status: 0 };
  }
  if (!res.ok) {
    const b = (await res.json().catch(() => ({}))) as { code?: string; detail?: string };
    return { ok: false, status: res.status, code: b.code, detail: b.detail };
  }
  const cd = res.headers.get("content-disposition") ?? "";
  // AP-W1-r2: the server exposes Content-Disposition (12.0.1), so the browser saves the website's own file name.
  const star = /filename\*=(?:UTF-8'')?([^;]+)/i.exec(cd)?.[1];
  const name = (star ? decodeURIComponent(star.replace(/"/g, "")) : /filename="?([^";]+)"?/i.exec(cd)?.[1]) ?? ask.name;
  const blob = await res.blob();
  const f = new File([blob], name, { type: blob.type || ask.mime });
  const nav = globalThis.navigator as Navigator & { canShare?: (d: object) => boolean };
  if (share && nav.canShare?.({ files: [f] })) {
    await nav.share({ files: [f], title: name }).catch(() => undefined);
    return { ok: true, note: null };
  }
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  if (!share) link.target = "_blank";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
  return { ok: true, note: `Saved as ${name}` };
}
