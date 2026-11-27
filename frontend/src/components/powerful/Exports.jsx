import { useState } from "react";
import { FileSpreadsheet, FileText, Loader2 } from "lucide-react";
import { toast } from "sonner";
import api from "@/lib/api";
import { secOf } from "./theme";

const FORMATS = [
  ["pdf", "PDF", FileText],
  ["xlsx", "Excel", FileSpreadsheet],
];

export function Exports({ code, filters }) {
  const [busy, setBusy] = useState(null);
  const get = async (fmt) => {
    setBusy(fmt);
    try {
      const r = await api.post(
        `/powerful/${secOf(code)}/${code}/export/${fmt}`,
        { filters },
        { responseType: "blob" },
      );
      const name =
        (r.headers["content-disposition"] || "").match(/filename="([^"]+)"/)?.[1] ||
        `${code}.${fmt}`;
      const a = document.createElement("a");
      a.href = URL.createObjectURL(r.data);
      a.download = name;
      a.click();
      URL.revokeObjectURL(a.href);
    } catch {
      toast.error("Could not build the file — please try again");
    } finally {
      setBusy(null);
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
    </div>
  );
}
