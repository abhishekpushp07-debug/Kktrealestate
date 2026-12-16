import { useEffect, useState } from "react";
import { toast } from "sonner";
import api, { errMsg } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { NativeSelect } from "@/components/common/EliteInputs";
import { STATUS_META } from "./lenses";

const TARGETS = ["Available", "Hold", "Blocked", "Not for sale"];
const PRESETS = [1, 3, 7, 15, 30];

function useMasters(open) {
  const [m, setM] = useState({ reasons: [], customers: [] });
  useEffect(() => {
    if (!open) return;
    Promise.all([
      api.get("/master/hold-reasons").catch(() => ({ data: { items: [] } })),
      api.get("/customers", { params: { page_size: 50 } }).catch(() => ({ data: { items: [] } })),
    ]).then(([r, c]) => setM({ reasons: r.data.items || [], customers: c.data.items || [] }));
  }, [open]);
  return m;
}

export async function undoChange(token, onDone) {
  try {
    const r = await api.post("/inventory/status/undo", { token });
    toast.success(
      `Undone · ${r.data.restored.length} restored${r.data.skipped.length ? `, ${r.data.skipped.length} changed since` : ""}`,
    );
    onDone?.();
  } catch (e) {
    toast.error(errMsg(e));
  }
}

// Shared Change-status panel (REQ-845): Building view, drawer and booking picker all use it.
export function StatusPanel({
  flats,
  open,
  onClose,
  onDone,
  initial = "Hold",
  customerId = "",
  customerName = "",
}) {
  const { can } = useAuth();
  const m = useMasters(open);
  const mobile = typeof window !== "undefined" && window.innerWidth < 640;
  const [f, setF] = useState({});
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  useEffect(() => {
    if (open) {
      setF({
        status: initial,
        days: 7,
        custom: "",
        reason_id: "",
        note: "",
        reason: "",
        for_customer_id: customerId,
      });
      setResult(null);
    }
  }, [open, initial, customerId]);
  const set = (k) => (e) => setF((x) => ({ ...x, [k]: e.target?.value ?? e }));
  const allowed = TARGETS.filter((t) =>
    t === "Hold"
      ? can("inventory.hold.create")
      : t === "Available"
        ? can("inventory.hold.release") || can("inventory.block.set")
        : can("inventory.block.set"),
  );
  const other =
    m.reasons.find((r) => r.id === f.reason_id)?.name === "Other" || f.reason_id === "other";
  const submit = async () => {
    setBusy(true);
    try {
      const body = {
        flat_ids: flats.map((x) => x.id),
        status: f.status,
        versions: Object.fromEntries(flats.filter((x) => x.version).map((x) => [x.id, x.version])),
      };
      if (f.status === "Hold") {
        Object.assign(body, {
          hold_days: Number(f.custom || f.days),
          note: f.note || undefined,
          for_customer_id: f.for_customer_id || undefined,
        });
        if (f.reason_id && f.reason_id !== "other") body.reason_id = f.reason_id;
      } else body.reason = f.reason || f.note || undefined;
      const r = await api.post("/inventory/status", body);
      setResult(r.data);
      onDone?.();
      if (r.data.undo_token)
        toast.success(
          `${r.data.changed.length} changed${r.data.skipped.length ? ` · ${r.data.skipped.length} skipped` : ""}`,
          {
            duration: 15000,
            action: { label: "Undo", onClick: () => undoChange(r.data.undo_token, onDone) },
          },
        );
    } catch (e) {
      toast.error(errMsg(e));
    } finally {
      setBusy(false);
    }
  };
  return (
    <Sheet open={open} onOpenChange={(o) => !o && onClose()}>
      <SheetContent
        side={mobile ? "bottom" : "right"}
        className="max-h-[90vh] overflow-y-auto sm:max-w-[420px]"
        data-testid="status-panel"
      >
        <SheetHeader>
          <SheetTitle>Change status · {flats.length} unit(s)</SheetTitle>
        </SheetHeader>
        <p className="mt-1 truncate text-xs text-txt-muted" data-testid="status-panel-units">
          {flats.map((x) => x.flat_number).join(", ")}
        </p>
        {result ? (
          <Result result={result} onClose={onClose} onDone={onDone} />
        ) : (
          <>
            <div className="mt-4 flex flex-wrap gap-1.5">
              {allowed.map((t) => (
                <button
                  key={t}
                  type="button"
                  onClick={() => setF((x) => ({ ...x, status: t }))}
                  className={`bv-chip${f.status === t ? " is-on" : ""}`}
                  data-testid={`status-target-${t.toLowerCase().replace(/ /g, "-")}`}
                >
                  <span style={{ color: STATUS_META[t][0] }}>{STATUS_META[t][1]}</span> {t}
                </button>
              ))}
            </div>
            <Fields
              f={f}
              set={set}
              setF={setF}
              m={m}
              other={other}
              customer={[customerId, customerName]}
            />
            <div className="mt-6 flex justify-end gap-2">
              <Button variant="outline" onClick={onClose} data-testid="status-panel-cancel">
                Cancel
              </Button>
              <Button
                onClick={submit}
                why={
                  !busy && !allowed.includes(f.status) ? "You may not set this status" : undefined
                }
                disabled={busy || !allowed.includes(f.status)}
                data-testid="status-panel-apply"
              >
                {busy ? "Applying…" : "Apply"}
              </Button>
            </div>
          </>
        )}
      </SheetContent>
    </Sheet>
  );
}

function Fields({ f, set, setF, m, other, customer: [customerId, customerName] }) {
  if (f.status === "Hold")
    return (
      <div className="mt-4 space-y-3 text-sm">
        <div>
          <span className="label-xs">Hold for</span>
          <div className="mt-1 flex flex-wrap gap-1.5">
            {PRESETS.map((d) => (
              <button
                key={d}
                type="button"
                onClick={() => setF((x) => ({ ...x, days: d, custom: "" }))}
                className={`bv-chip${!f.custom && f.days === d ? " is-on" : ""}`}
                data-testid={`hold-preset-${d}`}
              >
                {d} {d === 1 ? "day" : "days"}
              </button>
            ))}
            <Input
              type="number"
              min="1"
              max="365"
              placeholder="Custom"
              value={f.custom}
              onChange={set("custom")}
              className="h-8 w-24"
              data-testid="hold-custom-days"
            />
          </div>
        </div>
        <label className="block">
          <span className="label-xs">Reason *</span>
          <NativeSelect
            className="input mt-1 h-9 w-full"
            value={f.reason_id}
            onChange={set("reason_id")}
            data-testid="hold-reason"
          >
            <option value="">Select…</option>
            {m.reasons.map((r) => (
              <option key={r.id} value={r.id}>
                {r.name}
              </option>
            ))}
            {!m.reasons.some((r) => r.name === "Other") && <option value="other">Other</option>}
          </NativeSelect>
        </label>
        <label className="block">
          <span className="label-xs">Note{other ? " *" : ""}</span>
          <Input
            value={f.note}
            onChange={set("note")}
            className="mt-1 h-9"
            data-testid="hold-note"
          />
        </label>
        <label className="block">
          <span className="label-xs">For customer</span>
          <NativeSelect
            className="input mt-1 h-9 w-full"
            value={f.for_customer_id}
            onChange={set("for_customer_id")}
            data-testid="hold-customer"
          >
            <option value="">—</option>
            {customerId && !m.customers.some((c) => c.id === customerId) && (
              <option value={customerId}>{customerName || "This customer"}</option>
            )}
            {m.customers.map((c) => (
              <option key={c.id} value={c.id}>
                {c.full_name}
              </option>
            ))}
          </NativeSelect>
        </label>
      </div>
    );
  return (
    <label className="mt-4 block text-sm">
      <span className="label-xs">Reason{f.status === "Available" ? "" : " *"}</span>
      <Input
        value={f.reason}
        onChange={set("reason")}
        className="mt-1 h-9"
        data-testid="status-reason"
      />
    </label>
  );
}

function Result({ result, onClose, onDone }) {
  return (
    <div className="mt-4 space-y-3 text-sm" data-testid="status-result">
      <p className="font-semibold" data-testid="status-result-changed">
        {result.changed.length} changed · {result.skipped.length} skipped
      </p>
      {result.skipped.length > 0 && (
        <ul className="space-y-1 text-xs text-txt-secondary" data-testid="status-result-skipped">
          {result.skipped.map((s) => (
            <li key={s.flat_id}>
              <b>{s.flat_number}</b>: {s.reason}
            </li>
          ))}
        </ul>
      )}
      <div className="flex justify-end gap-2">
        {result.undo_token && (
          <Button
            variant="outline"
            onClick={() => undoChange(result.undo_token, onDone).then(onClose)}
            data-testid="status-result-undo"
          >
            Undo
          </Button>
        )}
        <Button onClick={onClose} data-testid="status-result-close">
          Done
        </Button>
      </div>
    </div>
  );
}
