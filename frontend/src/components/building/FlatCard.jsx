import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Link } from "react-router-dom";
import api, { errMsg } from "@/lib/api";
import { inr } from "@/lib/format";
import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";
import { STATUS_META } from "./lenses";

const when = (iso) =>
  iso ? new Date(iso).toLocaleString("en-IN", { dateStyle: "medium", timeStyle: "short" }) : "—";
const FACING = {
  N: "North",
  S: "South",
  E: "East",
  W: "West",
  NE: "North-east",
  NW: "North-west",
  SE: "South-east",
  SW: "South-west",
};

function Row({ k, v, id }) {
  return (
    <div className="flex justify-between gap-3 py-0.5">
      <span className="text-txt-muted">{k}</span>
      <b className="text-right" data-testid={`flat-card-${id}`}>
        {v ?? "—"}
      </b>
    </div>
  );
}

function Body({ c, selected, canChange, onSelect, onChange, onClose }) {
  const d = c.detail;
  const done = c.status === "Booked" || c.status === "Sold";
  const meta = { fill: (STATUS_META[c.status] || [])[0] };
  return (
    <div className="space-y-3 text-sm">
      <div className="flex items-center justify-between">
        <span className="font-display text-xl" data-testid="flat-card-number">
          {c.flat_number}
        </span>
        <span
          className="bv-chip is-on"
          style={{ background: meta.fill }}
          data-testid="flat-card-status"
        >
          {c.status}
        </span>
      </div>
      <div className="text-xs">
        <Row k="Tower · floor" v={`${c.tower} · ${c.floor_label ?? c.floor}`} id="tower" />
        <Row k="Type" v={c.flat_type_code} id="type" />
        <Row
          k="Saleable area"
          v={c.area ? `${Number(c.area).toLocaleString("en-IN")} sq ft` : null}
          id="area"
        />
        <Row k="Facing" v={FACING[c.facing] || c.facing} id="facing" />
        <Row k="Corner" v={c.is_corner ? "Yes" : "No"} id="corner" />
        {c.price_paise != null && <Row k="List price" v={inr(c.price_paise / 100)} id="price" />}
      </div>
      {d && (
        <div className="rounded-xl bg-warm-100 p-2.5 text-xs" data-testid="flat-card-detail">
          {d.by && <Row k={c.status === "Hold" ? "Held by" : "Set by"} v={d.by} id="by" />}
          {c.status === "Hold" && <Row k="For" v={d.for} id="for" />}
          <Row k="Since" v={when(d.since)} id="since" />
          {c.status === "Hold" && <Row k="Expires" v={when(d.expires)} id="expires" />}
          <Row k="Reason" v={d.reason} id="reason" />
        </div>
      )}
      {done && c.booking && (
        <p className="text-xs" data-testid="flat-card-booking">
          Booked under{" "}
          <Link
            className="font-semibold underline"
            to={`/bookings/${c.booking.id}`}
            onClick={onClose}
            data-testid="flat-card-booking-link"
          >
            {c.booking.booking_number}
          </Link>{" "}
          — open the booking to cancel or transfer.
        </p>
      )}
      {!done && (
        <div className="flex justify-end gap-2">
          <Button variant="outline" size="sm" onClick={onSelect} data-testid="flat-card-select">
            {selected ? "Unselect" : "Select"}
          </Button>
          {canChange && (
            <Button size="sm" onClick={onChange} data-testid="flat-card-change-status">
              Change status
            </Button>
          )}
        </div>
      )}
    </div>
  );
}

// A3-r1 REQ-834: tap a tile → its card (popover on desktop, bottom sheet on phone).
export function FlatCard({ at, onClose, ...rest }) {
  const [c, setC] = useState(null);
  const [err, setErr] = useState(null);
  const mobile = window.innerWidth < 640;
  const box = useRef(null);
  const [pos, setPos] = useState(null);
  useEffect(() => {
    if (!at) return undefined;
    const esc = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, [at, onClose]);
  // A3-r2: measured, flipped and clamped so the whole card (Close, Change status) stays inside the viewport
  useLayoutEffect(() => {
    if (!at || mobile || !box.current) return;
    const { width: w, height: h } = box.current.getBoundingClientRect();
    const vw = document.documentElement.clientWidth;
    const vh = window.innerHeight;
    const clamp = (v, max) => Math.max(8, Math.min(v, max - 8));
    const left = at.x + 12 + w > vw - 8 ? at.x - 12 - w : at.x + 12;
    const top = at.y - 40 + h > vh - 8 ? vh - 8 - h : at.y - 40;
    setPos({ left: clamp(left, vw - w), top: clamp(top, vh - h) });
  }, [at, c, err, mobile]);
  useEffect(() => {
    setC(null);
    setErr(null);
    if (at)
      api.get(`/inventory/flat-card/${at.id}`).then(
        (r) => setC(r.data),
        (e) => setErr(errMsg(e)),
      );
  }, [at]);
  if (!at) return null;
  const inner = err ? (
    <p className="text-sm text-red-700" data-testid="flat-card-error">
      {err}
    </p>
  ) : !c ? (
    <div className="h-40 animate-pulse rounded-xl bg-warm-100" data-testid="flat-card-loading" />
  ) : (
    <Body c={c} onClose={onClose} {...rest} />
  );
  if (mobile)
    return (
      <Sheet open onOpenChange={(o) => !o && onClose()}>
        <SheetContent side="bottom" className="rounded-t-2xl" data-testid="flat-card">
          <SheetHeader>
            <SheetTitle className="sr-only">Flat card</SheetTitle>
          </SheetHeader>
          {inner}
        </SheetContent>
      </Sheet>
    );
  return createPortal(
    <>
      <div className="fixed inset-0 z-40" onClick={onClose} data-testid="flat-card-backdrop" />
      <div
        role="dialog"
        aria-label="Flat card"
        className="bv-card fixed z-50 max-h-[calc(100vh-16px)] w-[300px] overflow-y-auto rounded-2xl p-4 shadow-xl"
        ref={box}
        style={pos || { left: -9999, top: 0 }}
        data-testid="flat-card"
      >
        <button
          type="button"
          onClick={onClose}
          className="absolute right-3 top-2 text-lg text-txt-muted"
          aria-label="Close"
          data-testid="flat-card-close"
        >
          ×
        </button>
        <div className="pt-3">{inner}</div>
      </div>
    </>,
    document.body,
  );
}
