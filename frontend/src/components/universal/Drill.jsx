import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { toast } from "sonner";
import api from "@/lib/api";
import { inr } from "@/lib/format";
import { useRoyalClass } from "@/components/royal";
import { cn } from "@/lib/utils";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";

const rs = (p) => inr((p || 0) / 100);

/** The rows behind one money KPI card; the rows add up to the card and open the booking. */
export function Drill({ kpi, f, onClose }) {
  const [d, setD] = useState(null);
  useEffect(() => {
    if (!kpi) return;
    setD(null);
    api
      .post("/universal/drill", { kpi, filters: f || {} })
      .then((r) => setD(r.data))
      .catch(() => toast.error("Could not open the rows behind this figure"));
  }, [kpi, f]);
  const books = d?.kind === "bookings";
  return (
    <Dialog open={!!kpi} onOpenChange={(o) => !o && onClose()}>
      <DialogContent
        className={cn(useRoyalClass("r-glass r-glass-dialog"), "max-w-3xl")}
        data-testid="u-drill"
      >
        <DialogHeader>
          <DialogTitle data-testid="u-drill-title">
            {d ? `${d.label} · ${rs(d.value)}` : "Loading…"}
          </DialogTitle>
        </DialogHeader>
        {d && (
          <>
            <p className="text-xs opacity-70">
              {d.scope} · {d.rows.length} rows ·{" "}
              <span data-testid="u-drill-sum">sum {rs(d.sum)}</span>
              {d.sum === d.value ? " = card ✓" : " ≠ card"}
            </p>
            <div className="max-h-[60vh] overflow-auto">
              <table className="u-table" data-testid="u-drill-table">
                <thead>
                  <tr>
                    {(books ? ["Booking", "Customer", "Flat", "Type"] : ["Date", "Tower"]).map(
                      (h) => (
                        <th key={h}>{h}</th>
                      ),
                    )}
                    <th>{d.label}</th>
                  </tr>
                </thead>
                <tbody>
                  {d.rows.map((r, i) => (
                    <tr key={r.booking_id || `${r.date}-${i}`}>
                      {books ? (
                        <>
                          <td className="l">
                            <Link
                              to={`/bookings/${r.booking_id}`}
                              className="underline decoration-dotted"
                              data-testid={`u-drill-row-${r.booking_number}`}
                            >
                              {r.booking_number}
                            </Link>
                          </td>
                          <td className="l">{r.customer_name}</td>
                          <td>
                            {r.tower} {r.flat}
                          </td>
                          <td>{r.customer_type}</td>
                        </>
                      ) : (
                        <>
                          <td className="l">{r.date}</td>
                          <td className="l">{r.tower}</td>
                        </>
                      )}
                      <td>{rs(r.value)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </DialogContent>
    </Dialog>
  );
}
