import { useEffect, useState } from "react";
import { Lock } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { inr, num2 } from "@/lib/format";
import { AmountInput } from "@/components/common/AmountInput";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { lineTotal, roundedNote } from "@/pages/masters/CostLine";

/** Phase 3J v2 — the booking price card. Every figure comes from the server (`POST /flat-cost/{id}/price`); locked
 * lines are the flat's saved cost; only the discount, the P5 mode / Account split and the GST settings are editable. */
export const EMPTY_PRICE = {
  discount_mode: "per_sqft",
  discount_rate: "",
  discount_total: "",
  p5: "",
  gst_account_percent: null,
  gst_parking: null,
  gst_maintenance: null,
  gst_others: [],
};

const n = (v) => (v === "" || v == null ? null : Number(v));

export function priceBody(px, cost) {
  const t = cost?.totals || {};
  return {
    discount_mode: px.discount_mode,
    discount_rate: px.discount_mode === "per_sqft" ? n(px.discount_rate) || 0 : null,
    discount_total: px.discount_mode === "total" ? n(px.discount_total) || 0 : null,
    p5: n(px.p5),
    gst_account_percent: n(px.gst_account_percent),
    gst_parking: px.gst_parking,
    gst_maintenance: px.gst_maintenance,
    gst_others: (cost?.cost?.others || []).map((_, i) => px.gst_others[i] ?? null),
    locked: {
      flat_value: t.flat,
      parking: t.parking,
      maintenance: t.maintenance,
      others_total: t.others_total,
    },
  };
}

function Row({ label, value, locked, strong, testId, sub }) {
  return (
    <div
      className={cn("flex items-baseline justify-between gap-3 py-1.5", strong && "font-semibold")}
      data-testid={testId}
    >
      <span className="flex items-center gap-1.5 text-sm text-txt-secondary">
        {locked && <Lock className="h-3 w-3" data-testid={`${testId}-lock`} />}
        {label}
        {sub && <span className="text-xs text-txt-muted">{sub}</span>}
      </span>
      <span className="font-mono text-sm text-ink-950" data-testid={`${testId}-value`}>
        {inr(value)}
      </span>
    </div>
  );
}

function Rate({ value, source, onChange, testId }) {
  return (
    <span className="inline-flex items-center gap-1.5">
      <Input
        type="number"
        min="0"
        max="28"
        step="0.5"
        className="!h-7 w-16 text-right text-sm"
        value={value ?? ""}
        onChange={(e) => onChange(e.target.value === "" ? null : Number(e.target.value))}
        data-testid={testId}
      />
      <span className="text-xs text-txt-muted">%</span>
      {source === "set" ? (
        <button
          type="button"
          className="text-xs text-[var(--accent)] underline"
          onClick={() => onChange(null)}
          data-testid={`${testId}-use-auto`}
        >
          set by you · use auto
        </button>
      ) : (
        <span className="text-xs text-txt-muted" data-testid={`${testId}-auto`}>
          auto
        </span>
      )}
    </span>
  );
}

/** One optional GST (parking / maintenance / other cost): switch + rate, starting from the server's resolved state. */
function OptGst({ label, g, onChange, testId }) {
  if (!g) return null;
  return (
    <div className="flex flex-wrap items-center justify-between gap-2 py-1.5" data-testid={testId}>
      <label className="flex items-center gap-2 text-sm text-txt-secondary">
        <input
          type="checkbox"
          checked={!!g.on}
          onChange={(e) =>
            onChange({ on: e.target.checked, percent: g.source === "set" ? g.percent : null })
          }
          data-testid={`${testId}-switch`}
        />
        GST on {label}
      </label>
      {g.on && (
        <Rate
          value={g.percent}
          source={g.source}
          onChange={(v) => onChange({ on: true, percent: v })}
          testId={`${testId}-rate`}
        />
      )}
      <span className="font-mono text-sm" data-testid={`${testId}-value`}>
        {g.on ? inr(g.amount) : "off"}
      </span>
    </div>
  );
}

function usePrice(flatId, cost, px) {
  const [res, setRes] = useState(null);
  const [err, setErr] = useState(null);
  useEffect(() => {
    if (!flatId || !cost?.ready) return;
    const body = priceBody(px, cost);
    const t = setTimeout(() => {
      api
        .post(`/flat-cost/${flatId}/price`, { ...body, p5: body.p5 ?? 0 })
        .then((r) => {
          setRes(r.data);
          setErr(
            body.p5 == null
              ? { code: "P5_MISSING", message: "Type the P5 mode amount (0 is allowed)" }
              : null,
          );
        })
        .catch((e) => {
          setErr({ code: e?.response?.data?.code, message: errMsg(e) });
          if (e?.response?.data?.code === "ACCOUNT_ZERO") setRes(null);
        });
    }, 180);
    return () => clearTimeout(t);
  }, [flatId, cost, px]);
  return { res, err };
}

export function PriceCard3J({ flatId, cost, px, setPx, discReason, setDiscReason, onResult }) {
  const { res, err } = usePrice(flatId, cost, px);
  useEffect(() => onResult?.(res, err), [res, err, onResult]);
  const area = cost?.saleable_sqft || 0;
  const t = cost?.totals || {};
  const set = (k, v) => setPx((p) => ({ ...p, [k]: v }));
  const total = res?.total_before_gst;
  const typeAccount = (v) => {
    const a = n(v);
    if (a != null && total != null) set("p5", String(Math.max(total - a, 0)));
  };
  const disc = res?.discount?.amount || 0;
  return (
    <div className="space-y-4" data-testid="price-card">
      <p className="text-sm text-txt-secondary" data-testid="price-area">
        Saleable area <b className="text-ink-950">{num2(area)} sq ft</b>
      </p>
      <div className="rounded-xl border border-line p-4">
        <Row
          label="Flat value"
          sub={
            cost?.cost?.flat?.mode === "per_sqft"
              ? `₹${num2(cost.cost.flat.rate)} × ${num2(area)} sq ft`
              : "fixed"
          }
          value={t.flat}
          locked
          testId="price-flat-value"
        />
        {cost?.cost?.flat?.mode === "per_sqft" &&
          area > 0 &&
          roundedNote(lineTotal(cost.cost.flat, area), t.flat, cost.rounding) && (
            <p className="text-xs text-txt-muted" data-testid="price-flat-rounded">
              {roundedNote(lineTotal(cost.cost.flat, area), t.flat, cost.rounding)}
            </p>
          )}
        <div
          className="flex flex-wrap items-center justify-between gap-2 py-1.5"
          data-testid="price-discount"
        >
          <span className="text-sm text-txt-secondary">Discount</span>
          <span className="flex items-center gap-2">
            <select
              className="input !h-8 w-28 text-sm"
              value={px.discount_mode}
              onChange={(e) => set("discount_mode", e.target.value)}
              data-testid="price-discount-mode"
            >
              <option value="per_sqft">₹ per sq ft</option>
              <option value="total">₹ total</option>
            </select>
            <AmountInput
              className="input !h-8 w-32 text-right text-sm"
              value={px.discount_mode === "per_sqft" ? px.discount_rate : px.discount_total}
              onChange={(e) =>
                set(
                  px.discount_mode === "per_sqft" ? "discount_rate" : "discount_total",
                  e.target.value,
                )
              }
              data-testid="price-discount-input"
            />
            <span className="w-28 text-right font-mono text-sm" data-testid="price-discount-other">
              {px.discount_mode === "per_sqft"
                ? inr(disc)
                : `₹${area ? (disc / area).toFixed(2) : "0.00"}/sq ft`}
            </span>
          </span>
        </div>
        {disc > 0 && (
          <Input
            className="mb-2 text-sm"
            placeholder="Discount reason (required)"
            value={discReason}
            onChange={(e) => setDiscReason(e.target.value)}
            data-testid="price-discount-reason"
          />
        )}
        <Row
          label="Flat after discount"
          value={res?.flat_after_discount}
          testId="price-flat-after-discount"
        />
        <Row
          label="Parking"
          sub={(cost?.parking_slots || []).map((s) => s.number).join(", ") || "No parking"}
          value={t.parking}
          locked
          testId="price-parking"
        />
        <Row label="Maintenance" value={t.maintenance} locked testId="price-maintenance" />
        <Row
          label="Other costs"
          sub={(cost?.cost?.others || []).map((o) => o.name).join(", ")}
          value={t.others_total}
          locked
          testId="price-others"
        />
        <Row label="Total (before GST)" value={total} strong testId="price-total-before-gst" />
      </div>
      <div
        className="grid gap-3 rounded-xl border border-line p-4 sm:grid-cols-2"
        data-testid="price-split"
      >
        <label className="text-sm text-txt-secondary">
          P5 mode ₹
          <AmountInput
            className="input mt-1"
            value={px.p5}
            onChange={(e) => set("p5", e.target.value)}
            data-testid="price-p5"
          />
        </label>
        <label className="text-sm text-txt-secondary">
          Account (RERA) ₹
          <AmountInput
            className="input mt-1"
            value={px.p5 === "" ? "" : String(res?.account ?? "")}
            onChange={(e) => typeAccount(e.target.value)}
            data-testid="price-account"
          />
        </label>
      </div>
      <div className="rounded-xl border border-line p-4" data-testid="price-gst">
        <div className="flex flex-wrap items-center justify-between gap-2 py-1.5">
          <span className="text-sm text-txt-secondary">GST on account</span>
          <Rate
            value={px.gst_account_percent ?? res?.gst_account?.percent}
            source={res?.gst_account?.source}
            onChange={(v) => set("gst_account_percent", v)}
            testId="price-gst-account-rate"
          />
          <span className="font-mono text-sm" data-testid="price-gst-account-value">
            {inr(res?.gst_account?.amount)}
          </span>
        </div>
        {t.parking > 0 && (
          <OptGst
            label="parking"
            g={res?.gst_parking}
            onChange={(v) => set("gst_parking", v)}
            testId="price-gst-parking"
          />
        )}
        {t.maintenance > 0 && (
          <OptGst
            label="maintenance"
            g={res?.gst_maintenance}
            onChange={(v) => set("gst_maintenance", v)}
            testId="price-gst-maintenance"
          />
        )}
        {(res?.others || []).map((o, i) => (
          <OptGst
            key={o.charge_type_id || o.name}
            label={o.name || "other cost"}
            g={o.gst}
            onChange={(v) =>
              setPx((p) => {
                const a = [...p.gst_others];
                a[i] = v;
                return { ...p, gst_others: a };
              })
            }
            testId={`price-gst-other-${i}`}
          />
        ))}
      </div>
      <div className="rounded-xl bg-ink-950 p-4 text-warm-50" data-testid="price-totals">
        <div className="flex justify-between py-0.5 text-sm" data-testid="price-total-gst">
          <span className="text-warm-200/80">Total GST</span>
          <span className="font-mono">{inr(res?.total_gst)}</span>
        </div>
        {[
          ["Total agreement value", res?.total_agreement_value, "price-total-agreement"],
          ["Total P5 mode", res?.total_p5, "price-total-p5"],
        ].map(([l, v, id]) => (
          <div key={id} className="flex justify-between py-0.5 text-sm" data-testid={id}>
            <span className="text-warm-200/80">{l}</span>
            <span className="font-mono">{inr(v)}</span>
          </div>
        ))}
        <div
          className="mt-2 flex justify-between border-t border-warm-200/20 pt-2"
          data-testid="price-total-deal"
        >
          <span className="label !text-warm-200/80">Total deal value</span>
          <span className="font-display text-2xl">{inr(res?.total_deal_value)}</span>
        </div>
      </div>
      {err && (
        <p className="text-sm text-brick" data-testid="price-error">
          {err.message}
        </p>
      )}
    </div>
  );
}
