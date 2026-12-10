import { useState } from "react";
import { Check, ChevronDown, Minus, ShieldAlert } from "lucide-react";
import { cn } from "@/lib/utils";

const leavesOf = (n) => (n.children ? n.children.flatMap(leavesOf) : [n]);
const ALT = { see: "any", change: "change_any" };
const codeState = (codes, has) => {
  if (!codes.length) return null;
  const k = codes.filter(has).length;
  return k === codes.length ? "on" : k ? "partial" : "off";
};
// B1b: a report leaf is on when its own code is held OR any of today's shared codes is
const leafState = (n, kind, has) =>
  (n[kind] || []).length && (n[ALT[kind]] || []).some(has) ? "on" : codeState(n[kind] || [], has);
const nodeState = (n, kind, has) => {
  const st = leavesOf(n)
    .map((l) => leafState(l, kind, has))
    .filter(Boolean);
  if (!st.length) return null;
  if (st.every((s) => s === "on")) return "on";
  return st.some((s) => s !== "off") ? "partial" : "off";
};

function Tick({ state, onClick, locked, testId, label }) {
  if (!state)
    return <span className="inline-block shrink-0" style={{ width: 44, height: 44 }} aria-hidden />;
  return (
    <button
      type="button"
      disabled={locked}
      onClick={() => onClick(state !== "on")}
      aria-pressed={state === "on" ? "true" : state === "partial" ? "mixed" : "false"}
      aria-label={label}
      title={state === "partial" ? `Partial: ${label}` : label}
      style={{ width: 44, height: 44, minWidth: 44 }}
      className={cn(
        "grid h-11 w-11 shrink-0 place-items-center rounded-xl border transition-colors",
        state === "on" && "border-ink-950 bg-ink-950 text-warm-50",
        state === "partial" && "border-gold bg-gold-light text-ink-950",
        state === "off" && "border-warm-200 bg-white text-transparent hover:border-gold",
        locked && "cursor-not-allowed opacity-70",
      )}
      data-testid={testId}
      data-state={state}
    >
      {state === "partial" ? <Minus className="h-4 w-4" /> : <Check className="h-4 w-4" />}
    </button>
  );
}

function Row({ node, depth, ctx }) {
  const { has, toggle, locked } = ctx;
  const [open, setOpen] = useState(false);
  const missing = node.children
    ? []
    : ["see", "change"].flatMap((k) =>
        (node[ALT[k]] || []).some(has) ? [] : (node[k] || []).filter((c) => !has(c)),
      );
  const held = ["see", "change"].some((k) => ["on", "partial"].includes(leafState(node, k, has)));
  const via = node.children ? [] : (node.any || []).filter(has);
  const id = node.id.replace(/[^a-z0-9]+/gi, "-");
  return (
    <div className={cn(depth === 0 && "rounded-2xl border border-warm-100 bg-white")}>
      <div
        className={cn("flex items-center gap-2 py-1.5 pr-2", depth === 0 ? "pl-3" : "")}
        style={depth ? { paddingLeft: depth * 14 } : undefined}
      >
        {node.children ? (
          <button
            type="button"
            onClick={() => setOpen(!open)}
            className="flex min-h-[44px] min-w-0 flex-1 items-center gap-2 text-left"
            aria-expanded={open}
            data-testid={`sec-toggle-${id}`}
          >
            <ChevronDown
              className={cn("h-4 w-4 shrink-0 transition-transform", !open && "-rotate-90")}
            />
            <span
              className={cn("truncate", depth === 0 ? "font-semibold text-ink-950" : "text-sm")}
            >
              {node.label}
            </span>
          </button>
        ) : (
          <div className="min-h-[44px] min-w-0 flex-1 py-1">
            <p className="text-sm text-ink-950" data-testid={`sec-label-${id}`}>
              {node.label}
            </p>
            {node.note ? (
              <p className="text-[11px] text-[var(--accent)]">{node.note}</p>
            ) : held && missing.length > 0 ? (
              <p className="text-[11px] text-txt-muted" data-testid={`sec-missing-${id}`}>
                Partial · missing {missing.join(", ")}
              </p>
            ) : null}
            {node.also_needs && (
              <p className="text-[11px] text-[var(--accent)]" data-testid={`sec-also-${id}`}>
                {node.also_needs}
              </p>
            )}
            {via.length > 0 && (
              <p className="text-[11px] text-txt-muted" data-testid={`sec-via-${id}`}>
                Open through the shared access “{via.map((c) => ctx.labels?.[c] || c).join("”, “")}”
              </p>
            )}
            {node.shares?.length > 0 && (
              <p className="text-[11px] text-txt-muted" data-testid={`sec-shares-${id}`}>
                {node.id.startsWith("reports.shared.") ? "Opens" : "Its shared code also opens"}:{" "}
                {node.shares.slice(0, 5).join(", ")}
                {node.shares.length > 5 ? ` +${node.shares.length - 5} more` : ""}
              </p>
            )}
          </div>
        )}
        <Tick
          state={nodeState(node, "see", has)}
          onClick={(on) => toggle(node, "see", on)}
          locked={locked}
          label={`See ${node.label}`}
          testId={`sec-see-${id}`}
        />
        <Tick
          state={nodeState(node, "change", has)}
          onClick={(on) => toggle(node, "change", on)}
          locked={locked}
          label={`Can change ${node.label}`}
          testId={`sec-change-${id}`}
        />
      </div>
      {node.children && open && (
        <div className={cn(depth === 0 && "border-t border-warm-100 pb-1")}>
          {node.children.map((k) => (
            <Row key={k.id} node={k} depth={depth + 1} ctx={ctx} />
          ))}
        </div>
      )}
    </div>
  );
}

function Specials({ data, has, onSet, locked }) {
  return (
    <div
      className="rounded-2xl border border-brick/30 bg-brick-50/40 p-4"
      data-testid="special-powers"
    >
      <p className="flex items-center gap-2 font-semibold text-ink-950">
        <ShieldAlert className="h-4 w-4 text-brick" />
        Special powers
      </p>
      <p className="mt-1 text-xs text-txt-secondary">
        Never given by ticking a section. Each one needs its own tick.
      </p>
      <div className="mt-3 divide-y divide-warm-100">
        {data.specials.map((s) => (
          <div key={s.id} className="flex items-center gap-3 py-2">
            <div className="min-w-0 flex-1">
              <p className="text-sm font-semibold text-ink-950">{s.label}</p>
              <p className="text-[11px] text-brick" data-testid={`special-warning-${s.id}`}>
                {s.warning}
              </p>
            </div>
            <Tick
              state={codeState(s.codes, has)}
              onClick={(on) => onSet(s.codes, on)}
              locked={locked}
              label={s.label}
              testId={`special-${s.id}`}
            />
          </div>
        ))}
        {data.not_a_code.map((s) => (
          <div key={s.label} className="py-2 text-xs text-txt-muted">
            <b className="text-txt-secondary">{s.label}</b>: {s.why}
          </div>
        ))}
      </div>
    </div>
  );
}

export function SectionAccess({ data, value, onChange, locked }) {
  const set = new Set(value);
  const has = (c) => set.has(c);
  const emit = (n) =>
    onChange(value.filter((c) => n.has(c)).concat([...n].filter((c) => !value.includes(c))));
  const onSet = (codes, on) => {
    const n = new Set(value);
    codes.forEach((c) => (on ? n.add(c) : n.delete(c)));
    emit(n);
  };
  const all = data.tree.flatMap(leavesOf);
  // B1b REQ-909: unticking a report that is open through a shared code swaps that code for the own codes of the
  // other reports it opened, so they stay open
  const toggle = (node, kind, on) => {
    const n = new Set(value);
    const mine = leavesOf(node);
    mine.forEach((l) => {
      (l[kind] || []).forEach((c) => (on ? n.add(c) : n.delete(c)));
      if (on) return;
      (l[ALT[kind]] || [])
        .filter((c) => n.has(c))
        .forEach((c) => {
          n.delete(c);
          all
            .filter((o) => !mine.includes(o) && (o[ALT[kind]] || []).includes(c))
            .forEach((o) => (o[kind] || []).forEach((x) => n.add(x)));
        });
    });
    emit(n);
  };
  const ctx = { has, toggle, locked, labels: data.code_labels };
  const extra = data.advanced_only.filter(has);
  return (
    <div className="space-y-4" data-testid="section-access">
      <div className="flex items-center justify-end gap-2 pr-2 text-[11px] font-semibold uppercase tracking-wider text-txt-muted">
        <span className="w-11 text-center">See</span>
        <span className="w-11 text-center">Change</span>
      </div>
      <div className="space-y-2">
        {data.tree.map((n) => (
          <Row key={n.id} node={n} depth={0} ctx={ctx} />
        ))}
      </div>
      <Specials data={data} has={has} onSet={onSet} locked={locked} />
      {extra.length > 0 && (
        <p className="text-xs text-txt-secondary" data-testid="advanced-only-held">
          Also held (Advanced only, kept as is): {extra.join(", ")}
        </p>
      )}
    </div>
  );
}
