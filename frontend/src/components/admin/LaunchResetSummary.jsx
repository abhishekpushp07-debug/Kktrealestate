import { useState } from "react";
import { toast } from "sonner";
import { FileDown } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { Button } from "@/components/ui/button";

// LR2c: the one-page Launch reset summary (letterhead PDF); the Owner only.
export function LaunchResetSummary({ auditId, testId = "launch-reset-summary-pdf" }) {
  const [busy, setBusy] = useState(false);
  const open = async () => {
    setBusy(true);
    try {
      const r = await api.get("/admin/launch-reset/summary.pdf", {
        params: auditId ? { audit_id: auditId } : {},
        responseType: "blob",
      });
      const url = URL.createObjectURL(new Blob([r.data], { type: "application/pdf" }));
      window.open(url, "_blank", "noopener");
      setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <Button variant="outline" size="sm" onClick={open} disabled={busy} data-testid={testId}>
      <FileDown className="mr-1.5 h-4 w-4" />
      {busy ? "Preparing…" : "Summary PDF"}
    </Button>
  );
}
