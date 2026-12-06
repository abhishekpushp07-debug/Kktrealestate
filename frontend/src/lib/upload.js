// 3V-D REQ-731/732: one client-side check per upload surface (type by magic bytes + the server's own size limit),
// and one retry wrapper (network / 5xx: 3 retries with backoff, then "nothing was saved").
import { toast } from "sonner";

const MB = 1048576;
const NAMES = {
  pdf: "PDF",
  jpg: "JPG",
  png: "PNG",
  webp: "WEBP",
  heic: "HEIC",
  svg: "SVG",
  ico: "ICO",
};
const list = (t) => {
  const n = t.map((x) => NAMES[x] || x.toUpperCase());
  return n.length > 1 ? `${n.slice(0, -1).join(", ")} or ${n[n.length - 1]}` : n[0];
};

export const SURFACES = {
  documents: { max: 15 * MB, types: ["pdf", "jpg", "png", "webp"] },
  cms: { max: 15 * MB, types: ["jpg", "png", "webp", "svg", "ico", "pdf"] },
  projectPhoto: { max: 15 * MB, types: ["jpg", "png", "webp", "heic"] },
  construction: { max: 10 * MB, types: ["jpg", "png", "webp", "heic"] },
  kyc: { max: 10 * MB, types: ["pdf", "jpg", "png", "heic"] },
  logo: { max: 500 * MB, types: ["jpg", "png", "webp"] },
  files: { max: 500 * MB, types: ["jpg", "png", "webp", "pdf", "heic", "mp4", "docx", "xlsx"] },
};

const EXT = {
  jpeg: "jpg",
  jpg: "jpg",
  png: "png",
  webp: "webp",
  pdf: "pdf",
  heic: "heic",
  heif: "heic",
};
/** Phone photos: HEIC/HEIF is often not covered by "image/*" on desktop pickers. */
export const PHOTO_ACCEPT = "image/*,.heic,.heif";
const EXT_EXTRA = { svg: "svg", ico: "ico", mp4: "mp4", docx: "docx", xlsx: "xlsx" };

function magic(b, name) {
  const s = (a, z) => String.fromCharCode(...b.slice(a, z));
  const ext = (name.split(".").pop() || "").toLowerCase();
  if (b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) return "jpg";
  if (b[0] === 0x89 && s(1, 4) === "PNG") return "png";
  if (s(0, 4) === "RIFF" && s(8, 12) === "WEBP") return "webp";
  if (s(0, 4) === "%PDF") return "pdf";
  if (b[0] === 0 && b[1] === 0 && b[2] === 1 && b[3] === 0) return "ico";
  if (s(4, 8) === "ftyp") return ext === "mp4" ? "mp4" : "heic";
  if (s(0, 2) === "PK") return ext === "xlsx" ? "xlsx" : "docx";
  if (/<svg[\s>]/i.test(s(0, Math.min(b.length, 1024)))) return "svg";
  return null;
}

const mbText = (n) => `${Number((n / MB).toFixed(1))} MB`;

/** null when the file may be sent; otherwise the one plain message for this surface. */
export async function checkUpload(file, surface, maxBytes) {
  const rule = SURFACES[surface] || SURFACES.files;
  const max = maxBytes || rule.max;
  const bad = `Only ${list(rule.types)} can be added here.`;
  if (!file?.size) return bad;
  const head = new Uint8Array(await file.slice(0, 1024).arrayBuffer());
  const kind = magic(head, file.name || "");
  const ext = (file.name.split(".").pop() || "").toLowerCase();
  const byExt = EXT[ext] || EXT_EXTRA[ext];
  if (!kind || !rule.types.includes(kind) || (byExt && byExt !== kind)) return bad;
  if (file.size > max)
    return `This file is ${mbText(file.size)}. The limit here is ${mbText(max)}.`;
  return null;
}

export const RETRYING = "Uploading… retrying";
export const FAILED = "Upload failed — nothing was saved. Try again.";
const retryable = (e) => {
  const st = e?.response?.status;
  return !e?.response
    ? !(e?.message || "").includes("too large")
    : st >= 500 || st === 408 || st === 429;
};

/** Network drop / slow or failing storage: retried 3× with backoff; a real answer (4xx) is shown as it is.
 * `onRetry` is a callback, or a toast id: "Uploading… retrying" is shown under that id and cleared at the end. */
export async function withRetry(fn, onRetry, delays = [1000, 3000, 6000]) {
  const note =
    typeof onRetry === "string" ? () => toast.message(RETRYING, { id: onRetry }) : onRetry;
  try {
    for (let i = 0; ; i++) {
      try {
        return await fn();
      } catch (e) {
        if (!retryable(e)) throw e;
        if (i >= delays.length) throw new Error(FAILED);
        note?.(i + 1);
        await new Promise((r) => setTimeout(r, delays[i]));
      }
    }
  } finally {
    if (typeof onRetry === "string") toast.dismiss(onRetry);
  }
}
