import { useMemo, useState } from "react";
import { X } from "lucide-react";
import { Input } from "@/components/ui/input";
import { NativeSelect } from "@/components/common/EliteInputs";
import { DateInput } from "@/components/common/DateInput";

export const FILTER_KEYS = [
  "people",
  "modules",
  "kinds",
  "project_id",
  "tower_id",
  "q",
  "date_from",
  "date_to",
  "fields",
];

const sel = "h-9 rounded-md border bg-white px-2 text-sm";

function PeoplePicker({ people = [], value, onChange }) {
  const [q, setQ] = useState("");
  const chosen = useMemo(() => (value ? value.split(",") : []), [value]);
  const digits = q.replace(/\D/g, "");
  const hits = useMemo(() => {
    const t = q.trim().toLowerCase();
    if (!t) return [];
    return people
      .filter(
        (p) =>
          !chosen.includes(p.id) &&
          (p.name.toLowerCase().includes(t) ||
            (digits.length >= 3 && (p.phone || "").replace(/\D/g, "").includes(digits))),
      )
      .slice(0, 8);
  }, [q, people, chosen, digits]);
  const name = (id) => people.find((p) => p.id === id)?.name || id;
  return (
    <div className="relative min-w-56" data-testid="history-people-filter">
      <div className="flex flex-wrap gap-1">
        {chosen.map((id) => (
          <span
            key={id}
            className="inline-flex items-center gap-1 rounded-full bg-ink-50 px-2 py-0.5 text-xs"
            data-testid={`history-person-chip-${id}`}
          >
            {name(id)}
            <button
              type="button"
              aria-label="Remove"
              onClick={() => onChange(chosen.filter((x) => x !== id).join(","))}
            >
              <X className="h-3 w-3" />
            </button>
          </span>
        ))}
      </div>
      <Input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="Person — name or phone"
        className="mt-1 h-9"
        data-testid="history-people-search"
      />
      {hits.length > 0 && (
        <div
          className="absolute z-20 mt-1 w-72 rounded-md border bg-white shadow-lg"
          data-testid="history-people-results"
        >
          {hits.map((p) => (
            <button
              key={p.id}
              type="button"
              className="block w-full px-3 py-2 text-left text-sm hover:bg-ink-50"
              onClick={() => {
                onChange([...chosen, p.id].join(","));
                setQ("");
              }}
              data-testid={`history-people-option-${p.id}`}
            >
              {p.name}
              <span className="ml-1 text-xs text-txt-secondary">
                {[p.role, p.phone].filter(Boolean).join(" · ")}
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

export function HistoryFilters({ opts, filters, archive, setFilter }) {
  const towers = (opts?.towers || []).filter(
    (t) => !filters.project_id || t.project_id === filters.project_id,
  );
  return (
    <div
      className="flex flex-wrap items-start gap-3 rounded-xl border bg-white p-3"
      data-testid="history-filters"
    >
      <PeoplePicker
        people={opts?.people}
        value={filters.people}
        onChange={(v) => setFilter("people", v)}
      />
      <Input
        defaultValue={filters.q || ""}
        onKeyDown={(e) => e.key === "Enter" && setFilter("q", e.currentTarget.value.trim())}
        onBlur={(e) => setFilter("q", e.currentTarget.value.trim())}
        placeholder="Record — booking, receipt, flat, customer…"
        className="h-9 w-64"
        data-testid="history-record-search"
      />
      <NativeSelect
        className={sel}
        value={filters.modules || ""}
        onChange={(e) => setFilter("modules", e.target.value)}
        data-testid="history-module-filter"
      >
        <option value="">All modules</option>
        <option value="Sign-in">Sign-in</option>
        {(opts?.modules || []).map((m) => (
          <option key={m} value={m}>
            {m}
          </option>
        ))}
      </NativeSelect>
      <NativeSelect
        className={sel}
        value={filters.kinds || ""}
        onChange={(e) => setFilter("kinds", e.target.value)}
        data-testid="history-kind-filter"
      >
        <option value="">All actions</option>
        {(opts?.kinds || []).map((k) => (
          <option key={k.key} value={k.key}>
            {k.label}
          </option>
        ))}
      </NativeSelect>
      <NativeSelect
        className={sel}
        value={filters.project_id || ""}
        onChange={(e) => {
          setFilter("tower_id", "");
          setFilter("project_id", e.target.value);
        }}
        data-testid="history-project-filter"
      >
        <option value="">All projects</option>
        {(opts?.projects || []).map((p) => (
          <option key={p.id} value={p.id}>
            {p.name}
          </option>
        ))}
      </NativeSelect>
      <NativeSelect
        className={sel}
        value={filters.tower_id || ""}
        onChange={(e) => setFilter("tower_id", e.target.value)}
        data-testid="history-tower-filter"
      >
        <option value="">All towers</option>
        {towers.map((t) => (
          <option key={t.id} value={t.id}>
            {t.name}
          </option>
        ))}
      </NativeSelect>
      <label className="flex items-center gap-1 text-xs text-txt-secondary">
        From
        <DateInput
          value={filters.date_from || ""}
          onChange={(e) => setFilter("date_from", e.target.value)}
          className="h-9 w-36"
          data-testid="history-date-from"
        />
      </label>
      <label className="flex items-center gap-1 text-xs text-txt-secondary">
        To
        <DateInput
          value={filters.date_to || ""}
          onChange={(e) => setFilter("date_to", e.target.value)}
          className="h-9 w-36"
          data-testid="history-date-to"
        />
      </label>
      <label className="flex h-9 items-center gap-2 text-sm" data-testid="history-archive-toggle">
        <input
          type="checkbox"
          checked={archive}
          onChange={(e) => setFilter("archive", e.target.checked ? "1" : "")}
          data-testid="history-archive-checkbox"
        />
        Include older (archived)
      </label>
    </div>
  );
}
