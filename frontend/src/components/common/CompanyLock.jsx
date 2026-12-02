/** MC1: the company lock — stamping state, collections switched on, and any collection that failed its check (red). */
export function CompanyLock({ c }) {
  if (!c) return null;
  const st = c.stamp?.state;
  const label = c.running
    ? "Marking every record with its company · running"
    : st === "done"
      ? `Every record carries its company · ${c.enforced.length} collections locked`
      : st
        ? `Company marking: ${st}`
        : "Company marking has not run yet";
  return (
    <div className="mt-1 text-sm" data-testid="ops-company-lock">
      <p
        className={c.red ? "font-semibold text-brick" : "text-txt-muted"}
        data-testid="ops-company-lock-state"
      >
        {label}
      </p>
      {c.sweep?.at && <SweepLine s={c.sweep} />}
      {c.failed?.length > 0 && (
        <p className="font-semibold text-brick" data-testid="ops-company-lock-failed">
          Not verified (kept open, nothing hidden): {c.failed.map((f) => f.collection).join(", ")}
        </p>
      )}
    </div>
  );
}

/** MC1d: the runtime safety sweep — a locked collection with records lacking a company is unlocked at once. */
function SweepLine({ s }) {
  const hit = Object.entries(s.found || {});
  if (!hit.length && s.state === "ok") {
    return (
      <p className="text-txt-muted" data-testid="ops-company-lock-sweep">
        Safety check · last {new Date(s.at).toLocaleTimeString("en-IN")} · {s.checked} locked
        collections · all records carry their company
      </p>
    );
  }
  return (
    <p className="font-semibold text-brick" data-testid="ops-company-lock-sweep">
      Records without a company found
      {hit.length ? ` in ${hit.map(([k, n]) => `${k} (${n})`).join(", ")}` : ""} — unlocked (nothing
      hidden), marking again · {s.state}
    </p>
  );
}
