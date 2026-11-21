import { useEffect, useState } from "react";
import { Lock } from "lucide-react";
import api, { errMsg } from "@/lib/api";
import { inr, num } from "@/lib/format";
import { AmountInput } from "@/components/common/AmountInput";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

/** Phase 3J — the booking price card. Every figure comes from the server (`POST /flat-cost/{id}/price`); locked lines
 * are the flat's saved cost; only the discount, the cash / account split and the GST rates are editable. */
export const EMPTY_PRICE = {
  discount_mode: "per_sqft",
  discount_rate: "",
  discount_total: "",
  cash: "",
  gst_account_percent: null,
  maint_gst_percent: null,
  others_gst_percent: [],
};

const n = (v) => (v === "" || v == null ? null : Number(v));

export function priceBody(px, cost, accountTyped) {
  const t = cost?.totals || {};
  return {
    discount_mode: px.discount_mode,
    discount_rate: px.discount_mode === "per_sqft" ? n(px.discount_rate) || 0 : null,
    discount_total: px.discount_mode === "total" ? n(px.discount_total) || 0 : null,
    cash: n(px.cash),
    account: accountTyped ?? null,
    gst_account_percent: n(px.gst_account_percent),
    maint_gst_percent: n(px.maint_gst_percent),
    others_gst_percent: (cost?.cost?.others || []).map((_, i) => n(px.others_gst_percent[i])),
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

function RateInput({ value, auto, source, onChange, testId }) {
  return (
    <span className="inline-flex items-center gap-1.5">
      <Input
        type="number"
        min="0"
        max="28"
        step="0.5"
        className="!h-7 w-16 text-right text-sm"
        value={value ?? auto ?? ""}
        onChange={(e) => onChange(e.target.value)}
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

function usePrice(flatId, cost, px, accountTyped) {
  const [res, setRes] = useState(null);
  const [err, setErr] = useState(null);
  useEffect(() => {
    if (!flatId || !cost?.ready) return;
    const body = priceBody(px, cost, accountTyped);
    const t = setTimeout(() => {
      api
        .post(`/flat-cost/${flatId}/price`, {
          ...body,
          cash: body.cash ?? 0,
          account: accountTyped ?? null,
        })
        .then((r) => {
          setRes(r.data);
          setErr(
            body.cash == null
              ? { code: "CASH_MISSING", message: "Type the cash component (0 is allowed)" }
              : null,
          );
        })
        .catch((e) => {
          setErr({ code: e?.response?.data?.code, message: errMsg(e) });
          if (e?.response?.data?.code === "ACCOUNT_ZERO") setRes(null);
        });
    }, 180);
    return () => clearTimeout(t);
  }, [flatId, cost, px, accountTyped]);
  return { res, err };
}

export function PriceCard3J({ flatId, cost, px, setPx, discReason, setDiscReason, onResult }) {
  const [accountTyped, setAccountTyped] = useState(null);
  const { res, err } = usePrice(flatId, cost, px, accountTyped);
  useEffect(() => onResult?.(res, err), [res, err, onResult]);
  const area = cost?.saleable_sqft || 0;
  const t = cost?.totals || {};
  const set = (k, v) => setPx((p) => ({ ...p, [k]: v }));
  const fp = res?.flat_plus_parking;
  const typeCash = (v) => {
    setAccountTyped(null);
    set("cash", v);
  };
  const typeAccount = (v) => {
    const a = n(v);
    if (a == null || fp == null) return;
    setAccountTyped(null);
    set("cash", String(Math.max(fp - a, 0)));
  };
  const disc = res?.discount?.amount || 0;
  return (
    <div className="space-y-4" data-testid="price-card">
      <p className="text-sm text-txt-secondary" data-testid="price-area">
        Saleable area <b className="text-ink-950">{num(area)} sq ft</b>
      </p>
      <div className="rounded-xl border border-line p-4">
        <Row
          label="Flat value"
          sub={
            cost?.cost?.flat?.mode === "per_sqft"
              ? `₹${num(cost.cost.flat.rate)} × ${num(area)} sq ft`
              : "fixed"
          }
          value={t.flat}
          locked
          testId="price-flat-value"
        />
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
        <Row label="Flat + parking" value={fp} strong testId="price-flat-plus-parking" />
      </div>
      <div
        className="grid gap-3 rounded-xl border border-line p-4 sm:grid-cols-2"
        data-testid="price-split"
      >
        <label className="text-sm text-txt-secondary">
          Cash component ₹
          <AmountInput
            className="input mt-1"
            value={px.cash}
            onChange={(e) => typeCash(e.target.value)}
            data-testid="price-cash"
          />
        </label>
        <label className="text-sm text-txt-secondary">
          In account (RERA) ₹
          <AmountInput
            className="input mt-1"
            value={px.cash === "" ? "" : String(res?.account ?? "")}
            onChange={(e) => typeAccount(e.target.value)}
            data-testid="price-account"
          />
        </label>
      </div>
      <div className="rounded-xl border border-line p-4" data-testid="price-gst">
        <div className="flex flex-wrap items-center justify-between gap-2 py-1.5">
          <span className="text-sm text-txt-secondary">GST on account</span>
          <RateInput
            value={px.gst_account_percent}
            auto={res?.gst_account?.percent}
            source={res?.gst_account?.source}
            onChange={(v) => set("gst_account_percent", v)}
            testId="price-gst-account-rate"
          />
          <span className="font-mono text-sm" data-testid="price-gst-account-value">
            {inr(res?.gst_account?.amount)}
          </span>
        </div>
        <Row label="Maintenance" value={t.maintenance} locked testId="price-maintenance" />
        <div className="flex flex-wrap items-center justify-between gap-2 py-1.5">
          <span className="text-sm text-txt-secondary">Maintenance GST</span>
          <RateInput
            value={px.maint_gst_percent}
            auto={res?.maintenance_gst?.percent}
            source={res?.maintenance_gst?.source}
            onChange={(v) => set("maint_gst_percent", v)}
            testId="price-maint-gst-rate"
          />
          <span className="font-mono text-sm" data-testid="price-maint-gst-value">
            {inr(res?.maintenance_gst?.amount)}
          </span>
        </div>
        {(res?.others || cost?.cost?.others || []).map((o, i) => (
          <div
            key={`${o.charge_type_id}-${i}`}
            className="flex flex-wrap items-center justify-between gap-2 py-1.5"
          >
            <span className="flex items-center gap-1.5 text-sm text-txt-secondary">
              <Lock className="h-3 w-3" />
              {o.name} {inr(o.amount)}
            </span>
            <RateInput
              value={px.others_gst_percent[i]}
              auto={o.gst_percent}
              source={o.gst_source}
              onChange={(v) =>
                setPx((p) => {
                  const a = [...p.others_gst_percent];
                  a[i] = v;
                  return { ...p, others_gst_percent: a };
                })
              }
              testId={`price-other-gst-rate-${i}`}
            />
            <span className="font-mono text-sm" data-testid={`price-other-gst-value-${i}`}>
              {inr(o.gst)}
            </span>
          </div>
        ))}
      </div>
      <div className="rounded-xl bg-ink-950 p-4 text-warm-50" data-testid="price-totals">
        {[
          ["Agreement value (account + GST)", res?.agreement_value, "price-total-agreement"],
          ["Cash component", res?.cash, "price-total-cash"],
          ["Package deal cost", res?.package, "price-total-package"],
          ["Maintenance", res?.maintenance?.value, "price-total-maintenance"],
          ["Maintenance GST", res?.maintenance_gst?.amount, "price-total-maint-gst"],
          ["Other costs", res?.others_total, "price-total-others"],
          ["Other costs GST", res?.others_gst, "price-total-others-gst"],
        ].map(([l, v, id]) => (
          <div key={id} className="flex justify-between py-0.5 text-sm" data-testid={id}>
            <span className="text-warm-200/80">{l}</span>
            <span className="font-mono">{inr(v)}</span>
          </div>
        ))}
        <div
          className="mt-2 flex justify-between border-t border-warm-200/20 pt-2"
          data-testid="price-total-final"
        >
          <span className="label !text-warm-200/80">Final cost</span>
          <span className="font-display text-2xl">{inr(res?.final)}</span>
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
