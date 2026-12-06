import { useRef, useState } from "react";
import { UploadCloud, RotateCcw } from "lucide-react";
import api, { errMsg } from "../../lib/api";
import { toast } from "sonner";
import { useRowKeys } from "@/hooks/useRowKeys";
import { useFetch } from "@/hooks/useList";
import * as tus from "tus-js-client";
import { checkUpload, withRetry, RETRYING } from "../../lib/upload";

const PART = 5 * 1024 * 1024;
const fp = (f) => `kkt.upload.${f.name}.${f.size}.${f.lastModified}`;

async function sha256Hex(buf) {
  const h = await crypto.subtle.digest("SHA-256", buf);
  return [...new Uint8Array(h)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

const DOWN = "Storage unavailable — try again";

function putWithProgress(url, file, type, onPct) {
  return new Promise((resolve, reject) => {
    const x = new XMLHttpRequest();
    x.open("PUT", url);
    x.setRequestHeader("Content-Type", type);
    x.upload.onprogress = (e) => e.lengthComputable && onPct(Math.round((e.loaded * 99) / e.total));
    x.onload = () =>
      x.status < 300 ? resolve() : reject(new Error(x.status === 413 ? "File is too large" : DOWN));
    x.onerror = () => reject(new Error(DOWN));
    x.send(file);
  });
}

function tusUpload(file, s, onPct) {
  return new Promise((resolve, reject) => {
    const up = new tus.Upload(file, {
      endpoint: s.tus_endpoint,
      chunkSize: s.chunk_size,
      retryDelays: [0, 1000, 3000, 5000, 10000, 20000],
      uploadDataDuringCreation: true,
      removeFingerprintOnSuccess: true,
      headers: { "x-signature": s.token, "x-upsert": "true" },
      metadata: {
        bucketName: s.bucket,
        objectName: s.object_name,
        contentType: s.content_type,
        cacheControl: "31536000",
      },
      onProgress: (a, b) => onPct(Math.round((a * 99) / b)),
      onError: () => reject(new Error(DOWN)),
      onSuccess: resolve,
    });
    up.findPreviousUploads()
      .then((prev) => {
        if (prev.length) up.resumeFromPreviousUpload(prev[0]);
        up.start();
      })
      .catch(reject);
  });
}

/** 3SB: straight to Supabase on a signed URL (TUS over 6 MB), then our server confirms. null → server path. */
export async function uploadDirect(file, meta, onProgress) {
  const sha256 = await sha256Hex(await file.arrayBuffer());
  const s = (
    await api.post("/media/uploads/sign", { filename: file.name, size: file.size, sha256, ...meta })
  ).data;
  if (s.mode === "server") return null;
  const pct = (n) => onProgress?.(n, 1, 1);
  if (s.mode === "signed") await putWithProgress(s.signed_url, file, s.content_type, pct);
  if (s.mode === "tus") await tusUpload(file, s, pct);
  const res = (await api.post(`/media/uploads/${s.upload_id}/confirm`)).data;
  pct(100);
  return res;
}

/** REQ-731/732: checked before sending (one plain message), then retried on a dropped connection / failing storage. */
export async function uploadChecked(file, meta, onProgress, { surface, maxBytes, onRetry } = {}) {
  const bad = await checkUpload(file, surface || "files", maxBytes);
  if (bad) throw new Error(bad);
  return withRetry(() => uploadResumable(file, meta, onProgress), onRetry);
}

export async function uploadResumable(file, meta, onProgress) {
  const direct = await uploadDirect(file, meta, onProgress);
  if (direct) return direct;
  let up = null;
  // localStorage: resumable upload id per file fingerprint — non-sensitive (CR-7)
  const saved = localStorage.getItem(fp(file));
  if (saved) {
    try {
      up = (await api.get(`/uploads/${saved}`)).data;
    } catch {
      localStorage.removeItem(fp(file));
    }
  }
  if (!up || up.state !== "uploading") {
    up = (await api.post("/uploads/init", { filename: file.name, size: file.size, ...meta })).data;
    localStorage.setItem(fp(file), up.id);
  }
  const have = new Set(up.received_parts || []);
  for (let i = 1; i <= up.parts; i++) {
    if (!have.has(i)) {
      const buf = await file.slice((i - 1) * PART, i * PART).arrayBuffer();
      await api.put(`/uploads/${up.id}/parts/${i}`, buf, {
        headers: {
          "Content-Type": "application/octet-stream",
          "X-Part-Sha256": await sha256Hex(buf),
        },
      });
      have.add(i);
    }
    onProgress?.(Math.round((have.size / up.parts) * 100), i, up.parts);
  }
  const res = await api.post(`/uploads/${up.id}/complete`);
  localStorage.removeItem(fp(file));
  return res.data;
}

export function ResumableUpload({
  meta,
  accept = "image/*,.heic,.heif,.pdf,.docx,.xlsx,.mp4",
  multiple = true,
  onDone,
  label = "Upload",
  testId = "resumable-upload",
}) {
  const ref = useRef();
  const [rows, setRows] = useState([]);
  const keyedRows = useRowKeys(rows);
  const { data: lim } = useFetch("/media/limits");
  const isKyc = String(meta?.kind || "").startsWith("kyc");
  const run = async (files) => {
    const list = [...files];
    setRows(list.map((f) => ({ name: f.name, pct: 0, state: "uploading" })));
    for (let k = 0; k < list.length; k++) {
      const f = list[k];
      const set = (patch) => setRows((r) => r.map((x, i) => (i === k ? { ...x, ...patch } : x)));
      try {
        await uploadChecked(f, meta, (pct) => set({ pct }), {
          surface: isKyc ? "kyc" : "files",
          maxBytes: lim && (isKyc ? lim.kyc_max_bytes : lim.max_bytes),
          onRetry: () => set({ state: "retrying" }),
        });
        setRows((r) => r.map((x, i) => (i === k ? { ...x, pct: 100, state: "done" } : x)));
      } catch (e) {
        setRows((r) =>
          r.map((x, i) => (i === k ? { ...x, state: "failed", error: errMsg(e), file: f } : x)),
        );
        toast.error(`${f.name}: ${errMsg(e)}`);
      }
    }
    onDone?.();
  };
  const retry = (row) => row.file && run([row.file]);
  return (
    <div data-testid={testId}>
      <input
        ref={ref}
        type="file"
        className="hidden"
        accept={accept}
        multiple={multiple}
        data-testid={`${testId}-input`}
        onChange={(e) => {
          if (e.target.files.length) run(e.target.files);
          e.target.value = "";
        }}
      />
      <button
        type="button"
        className="btn-secondary h-9 gap-2 text-sm"
        data-testid={`${testId}-button`}
        onClick={() => ref.current?.click()}
      >
        <UploadCloud className="h-4 w-4" />
        {label}
      </button>
      {lim && (
        <p className="mt-1 text-xs text-txt-muted" data-testid={`${testId}-limit`}>
          Up to {Math.round((isKyc ? lim.kyc_max_bytes : lim.max_bytes) / 1048576)} MB per file
        </p>
      )}
      {rows.length > 0 && (
        <ul className="mt-3 space-y-1.5" data-testid={`${testId}-progress`}>
          {keyedRows.map(({ k, row: r }, i) => (
            <li key={k} className="text-xs" data-testid={`${testId}-row-${i}`} data-state={r.state}>
              <div className="flex items-center justify-between gap-2">
                <span className="truncate">{r.name}</span>
                <span className="tabular-nums">
                  {r.state === "failed"
                    ? "failed"
                    : r.state === "retrying"
                      ? RETRYING
                      : `${r.pct}%`}
                </span>
                {r.state === "failed" && (
                  <button
                    type="button"
                    className="inline-flex items-center gap-1 text-gold"
                    onClick={() => retry(r)}
                    data-testid={`${testId}-resume-${i}`}
                  >
                    <RotateCcw className="h-3 w-3" />
                    Resume
                  </button>
                )}
              </div>
              <div className="mt-1 h-1.5 w-full overflow-hidden rounded bg-ink-100">
                <div
                  className={`h-full transition-[width] duration-200 ${r.state === "failed" ? "bg-brick" : "bg-gold"}`}
                  style={{ width: `${r.pct}%` }}
                />
              </div>
              {r.error && <p className="mt-0.5 text-brick">{r.error}</p>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
