import { useState } from "react";
import { FileSpreadsheet, FileText, Loader2 } from "lucide-react";
import { toast } from "sonner";
import api from "@/lib/api";
import { secOf } from "./theme";

const FORMATS = [
  ["pdf", "PDF", FileText],
  ["xlsx", "Excel", FileSpreadsheet],
];
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));

const save = (r, fallback) => {
  const name =
    (r.headers["content-disposition"] || "").match(/filename="([^"]+)"/)?.[1] || fallback;
  const a = document.createElement("a");
  a.href = URL.createObjectURL(r.data);
  a.download = name;
  a.click();
  URL.revokeObjectURL(a.href);
};

// REQ-784: a big Statement Book answers 202 + a job; poll its progress, then fetch the file
async function follow(job, setNote) {
  for (;;) {
    setNote(`${job.message || "Preparing…"} ${job.progress || 0}%`);
    if (job.status === "done") break;
    if (job.status === "stopped") throw new Error("stopped");
    await wait(1500);
    job = (await api.get(`/powerful/books/${job.id}`)).data;
  }
  return api.get(`/powerful/books/${job.id}/file`, { responseType: "blob" });
}

export function Exports({ code, filters }) {
  const [busy, setBusy] = useState(null);
  const [note, setNote] = useState("");
  const get = async (fmt) => {
    setBusy(fmt);
    try {
      let r = await api.post(
        `/powerful/${secOf(code)}/${code}/export/${fmt}`,
        { filters },
        { responseType: "blob" },
      );
      if (r.status === 202) r = await follow(JSON.parse(await r.data.text()), setNote);
      save(r, `${code}.${fmt}`);
    } catch {
      toast.error("Could not build the file — please try again");
    } finally {
      setBusy(null);
      setNote("");
    }
  };
  return (
    <div className="pw-exports" data-testid="pw-exports">
      {FORMATS.map(([fmt, label, Icon]) => (
        <button
          key={fmt}
          type="button"
          className="pw-chip"
          disabled={!!busy}
          onClick={() => get(fmt)}
          data-testid={`pw-export-${fmt}`}
        >
          {busy === fmt ? <Loader2 size={14} className="spin" /> : <Icon size={14} />} {label}
        </button>
      ))}
      {note && (
        <span className="sub" data-testid="pw-export-progress">
          {note}
        </span>
      )}
    </div>
  );
}
