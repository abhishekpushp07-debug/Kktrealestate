import { useEffect, useState } from "react";
import { Download } from "lucide-react";
import { toast } from "sonner";
import api from "@/lib/api";
import { Button } from "@/components/ui/button";

// REQ-918: built in the background with progress; the file follows the current filters and the viewer's privacy.
export function HistoryExport({ filters }) {
  const [job, setJob] = useState(null);
  useEffect(() => {
    if (!job || job.status !== "running") return undefined;
    const t = setTimeout(async () => {
      const r = await api.get(`/history/exports/${job.id}`);
      setJob({ ...r.data, format: job.format });
      if (r.data.status === "ready") {
        const f = await api.get(`/history/exports/${job.id}/file`, { responseType: "blob" });
        const url = URL.createObjectURL(f.data);
        const a = document.createElement("a");
        a.href = url;
        a.download = `global-history.${job.format}`;
        a.click();
        URL.revokeObjectURL(url);
        toast.success(`Export ready · ${r.data.rows} rows`);
      }
      if (r.data.status === "stopped")
        toast.error("The export stopped — try again or narrow the filters");
    }, 1200);
    return () => clearTimeout(t);
  }, [job]);
  const start = async (format) => {
    const r = await api.post("/history/exports", { format, filters });
    setJob({ ...r.data, format });
  };
  const busy = job?.status === "running";
  return (
    <div className="flex items-center gap-2" data-testid="history-export">
      {busy && (
        <span className="text-xs text-txt-secondary" data-testid="history-export-progress">
          Preparing… {job.progress}%
        </span>
      )}
      {["xlsx", "pdf"].map((f) => (
        <Button
          key={f}
          variant="outline"
          size="sm"
          disabled={busy}
          onClick={() => start(f)}
          data-testid={`history-export-${f}`}
        >
          <Download className="mr-1.5 h-4 w-4" />
          {f === "xlsx" ? "Excel" : "PDF"}
        </Button>
      ))}
    </div>
  );
}
