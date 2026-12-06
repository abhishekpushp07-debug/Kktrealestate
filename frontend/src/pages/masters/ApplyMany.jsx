import { useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { inr } from "@/lib/format";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";

/** REQ-395/422 — same cost lines on many flats (by tower, floor or flat type); preview first; booked flats skipped. */
export function ApplyMany({ flats, onDone }) {
  const [open, setOpen] = useState(false);
  const [floors, setFloors] = useState("");
  const [type, setType] = useState("");
  const [rate, setRate] = useState("");
  const [maint, setMaint] = useState("");
  const [pv, setPv] = useState(null);
  const [lo, hi] = floors.split("-").map((x) => (x === "" || x == null ? null : Number(x)));
  const picked = flats.filter(
    (f) =>
      (lo == null || f.floor >= lo) &&
      (hi == null ? lo == null || f.floor <= lo : f.floor <= hi) &&
      (!type || f.flat_type_code === type),
  );
  const body = (confirm) => ({
    flat_ids: picked.map((f) => f.id),
    cost: {
      flat: { mode: "per_sqft", rate: Number(rate) || 0 },
      maintenance: maint ? { mode: "per_sqft", rate: Number(maint) } : null,
      others: [],
    },
    confirm,
  });
  const run = async (confirm) => {
    try {
      const r = await api.post("/flat-cost/apply-many", body(confirm));
      setPv(r.data);
      if (confirm) {
        toast.success(
          `Cost set on ${r.data.count} flats${r.data.skipped_note ? ` · ${r.data.skipped_note}` : ""}`,
        );
        setOpen(false);
        setPv(null);
        onDone();
      }
    } catch (e) {
      toast.error(errMsg(e));
    }
  };
  const types = [...new Set(flats.map((f) => f.flat_type_code).filter(Boolean))];
  return (
    <>
      <Button
        size="compact"
        variant="quiet"
        className="mb-2 w-full"
        onClick={() => setOpen(true)}
        data-testid="fc-apply-many"
      >
        Apply to many flats
      </Button>
      <Dialog open={open} onOpenChange={setOpen}>
        <DialogContent className="max-w-2xl" data-testid="fc-apply-dialog">
          <DialogHeader>
            <DialogTitle>Apply to many flats</DialogTitle>
          </DialogHeader>
          <div className="flex flex-wrap gap-2">
            <Input
              className="w-32"
              placeholder="Floors e.g. 2-5"
              value={floors}
              onChange={(e) => {
                setFloors(e.target.value);
                setPv(null);
              }}
              data-testid="fc-apply-floors"
            />
            <select
              className="input w-36"
              value={type}
              onChange={(e) => {
                setType(e.target.value);
                setPv(null);
              }}
              data-testid="fc-apply-type"
            >
              <option value="">All flat types</option>
              {types.map((t) => (
                <option key={t}>{t}</option>
              ))}
            </select>
            <Input
              className="w-36"
              type="number"
              placeholder="Rate ₹/sq ft"
              value={rate}
              onChange={(e) => {
                setRate(e.target.value);
                setPv(null);
              }}
              data-testid="fc-apply-rate"
            />
            <Input
              className="w-40"
              type="number"
              placeholder="Maintenance ₹/sq ft"
              value={maint}
              onChange={(e) => {
                setMaint(e.target.value);
                setPv(null);
              }}
              data-testid="fc-apply-maint"
            />
          </div>
          <p className="text-sm text-txt-secondary" data-testid="fc-apply-count">
            {picked.length} flats selected
          </p>
          {pv && (
            <div className="max-h-64 overflow-y-auto text-sm" data-testid="fc-apply-preview">
              {pv.skipped_note && (
                <p className="text-brick" data-testid="fc-apply-skipped">
                  {pv.skipped_note}
                </p>
              )}
              {pv.items.map((r) => (
                <div key={r.id} className="flex justify-between border-t border-line py-1">
                  <span>
                    {r.flat_number} · {r.saleable_sqft || "no area"} sq ft
                  </span>
                  <span className="font-mono">
                    {r.totals ? inr(r.totals.total) : "Add the saleable area first"}
                  </span>
                </div>
              ))}
            </div>
          )}
          <div className="flex justify-end gap-2">
            <Button
              variant="quiet"
              why={
                !picked.length ? "Pick at least one flat" : !rate ? "Enter the amount" : undefined
              }
              disabled={!picked.length || !rate}
              onClick={() => run(false)}
              data-testid="fc-apply-preview-btn"
            >
              Preview
            </Button>
            <Button
              why={!pv ? "Preview the change first" : undefined}
              disabled={!pv}
              onClick={() => run(true)}
              data-testid="fc-apply-confirm"
            >
              Confirm
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
}
